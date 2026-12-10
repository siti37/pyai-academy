"""Полная автоматическая верификация курса:
1. Проверка точной пропорции 80/20 по каждому модулю и по курсу в целом.
2. Проверка полноты таблицы покрытия PDF (0 строк со статусом 'Требует обработки').
3. Запуск КАЖДОГО теоретического примера кода и сверка вывода.
4. Запуск эталонного решения КАЖДОЙ из 64 кодовых задач на открытых и скрытых тестах.
5. Проверка, что стартовый код задач НЕ проходит тесты по умолчанию (не пустые тесты!).
6. Экспорт COVERAGE.md.
"""

from __future__ import annotations

import io
import re
import sys
import time
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.content import export_coverage_markdown, get_course_data
from app.datasets import ensure_datasets
from app.runner import check_task_solution, run_python_code


def _check_example_style(code: str, stdin_text: str) -> list[str]:
    """Проверяет, что пример использует input(), имеет stdin и русские комментарии на каждой непустой строке."""
    issues: list[str] = []
    if not stdin_text.strip():
        issues.append("отсутствует непустой stdin")
    if "input(" not in code:
        issues.append("в коде нет явного ввода данных через input()")
    comment_lines: dict[int, str] = {}
    try:
        for tok in tokenize.generate_tokens(io.StringIO(code).readline):
            if tok.type == tokenize.COMMENT:
                comment_lines[tok.start[0]] = tok.string
    except tokenize.TokenError as exc:
        issues.append(f"ошибка токенизации: {exc}")
        return issues

    for lineno, line in enumerate(code.splitlines(), 1):
        if not line.strip():
            continue
        comment = comment_lines.get(lineno)
        if not comment:
            issues.append(f"строка {lineno} без комментария: {line.strip()!r}")
        elif not re.search(r"[А-Яа-яЁё]", comment):
            issues.append(f"строка {lineno} комментарий не на русском: {comment!r}")
    return issues


def main() -> int:
    t_start = time.perf_counter()
    ensure_datasets()
    export_coverage_markdown(ROOT / "COVERAGE.md")
    course = get_course_data()

    print("=== 1. Проверка структуры и пропорции 80/20 ===")
    st = course["stats"]
    print(
        f"Всего: {st['modules']} модулей, {st['lessons']} уроков, "
        f"{st['total_tasks']} заданий ({st['code_tasks']} код = {st['code_pct']}%, "
        f"{st['quiz_tasks']} quiz = {st['quiz_pct']}%)"
    )
    assert st["code_pct"] == 80.0 and st["quiz_pct"] == 20.0, f"Неверная общая пропорция: {st}"

    for mod in course["modules"]:
        ms = mod["stats"]
        print(f"  [{mod['id']}] {mod['short_title']:<22} -> код={ms['code']} ({ms['code_pct']}%), quiz={ms['quiz']} ({ms['quiz_pct']}%), всего={ms['total']}")
        assert ms["code_pct"] == 80.0 and ms["quiz_pct"] == 20.0, f"Нарушена пропорция 80/20 в {mod['id']}: {ms}"
        assert ms["total"] % 5 == 0 and ms["total"] >= 5

    print("\n=== 2. Проверка таблицы покрытия PDF ===")
    rows = course["coverage_rows"]
    pending = [r for r in rows if r["status"] != "Покрыто полностью"]
    print(f"Строк покрытия: {len(rows)}, незакрытых: {len(pending)}")
    assert len(pending) == 0, f"Есть непокрытые разделы: {pending}"

    print("\n=== 3. Проверка всех теоретических примеров ===")
    ex_total = 0
    ex_failed = []
    for mod in course["modules"]:
        for lesson in mod["lessons"]:
            for idx, ex in enumerate(lesson["examples"], 1):
                ex_total += 1
                stdin_text = ex.get("stdin", "")
                style_issues = _check_example_style(ex["code"], stdin_text)
                if style_issues:
                    ex_failed.append((lesson["id"], ex["title"], "; ".join(style_issues)))
                    print(f"  FAIL style {lesson['id']} #{idx}: {ex['title']}")
                    for issue in style_issues:
                        print(f"    - {issue}")
                res = run_python_code(ex["code"], stdin_text=stdin_text, timeout_sec=25)
                if not res["ok"]:
                    ex_failed.append((lesson["id"], ex["title"], res["stderr"]))
                    print(f"  FAIL example {lesson['id']} #{idx}: {ex['title']}\n{res['stderr']}")
                else:
                    actual = res["stdout"].strip()
                    expected = ex["expected_output"].strip()
                    if actual != expected:
                        ex_failed.append((lesson["id"], ex["title"], f"output mismatch: {actual!r} != {expected!r}"))
                        print(f"  FAIL output diff in {lesson['id']} #{idx} ({ex['title']}):\n    expected: {expected!r}\n    actual:   {actual!r}")
    print(f"Проверено примеров: {ex_total}, упало: {len(ex_failed)}")

    print("\n=== 4. Проверка эталонных решений и тестов всех кодовых задач ===")
    task_total = 0
    task_failed = []
    starter_false_pass = []
    for mod in course["modules"]:
        for lesson in mod["lessons"]:
            for task in lesson["tasks"]:
                if task["type"] != "code":
                    continue
                task_total += 1
                assert task.get("output_description"), f"Нет output_description в задаче {task['id']}"
                assert len(task.get("sample_cases", [])) >= 2, f"Меньше 2 sample_cases в задаче {task['id']}"
                sol_res = check_task_solution(
                    task["solution_code"],
                    task["public_tests"],
                    task["hidden_tests"],
                    timeout_sec=25,
                )
                if not sol_res["passed"]:
                    task_failed.append((task["id"], sol_res["error"]))
                    print(f"  FAIL solution {task['id']}: {sol_res['error']}")
                else:
                    print(f"  PASS {task['id']} ({sol_res['duration_ms']} ms)")

                # Проверка, что стартовый код НЕ проходит тесты
                start_res = check_task_solution(
                    task["starter_code"],
                    task["public_tests"],
                    task["hidden_tests"],
                    timeout_sec=15,
                )
                if start_res["passed"]:
                    starter_false_pass.append(task["id"])
                    print(f"  FAIL starter unexpectedly passed {task['id']}!")

    elapsed = time.perf_counter() - t_start
    print(f"\n=== ИТОГ ({elapsed:.1f}s) ===")
    print(f"Примеры: {ex_total - len(ex_failed)}/{ex_total}")
    print(f"Кодовые задачи: {task_total - len(task_failed)}/{task_total}")
    print(f"Ложные прохождения стартового кода: {len(starter_false_pass)}")

    if ex_failed or task_failed or starter_false_pass:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
