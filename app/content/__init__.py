"""Агрегатор курса: сборка всех 11 модулей, статистика 80/20 и генерация COVERAGE.md."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from app.content import (
    coverage,
    m01_python_basics,
    m02_python_oop_func,
    m03_python_async_meta,
    m04_pandas,
    m05_sklearn,
    m06_pytorch,
    m07_natasha,
    m08_transformers,
    m09_langchain,
    m10_langgraph,
    m11_eval_capstone,
)

RAW_MODULES = [
    m01_python_basics.MODULE,
    m02_python_oop_func.MODULE,
    m03_python_async_meta.MODULE,
    m04_pandas.MODULE,
    m05_sklearn.MODULE,
    m06_pytorch.MODULE,
    m07_natasha.MODULE,
    m08_transformers.MODULE,
    m09_langchain.MODULE,
    m10_langgraph.MODULE,
    m11_eval_capstone.MODULE,
]


def _compute_module_stats(mod: dict[str, Any]) -> dict[str, Any]:
    code_count = 0
    quiz_count = 0
    for lesson in mod["lessons"]:
        l_code = sum(1 for t in lesson["tasks"] if t["type"] == "code")
        l_quiz = sum(1 for t in lesson["tasks"] if t["type"] == "quiz")
        lesson["stats"] = {"code": l_code, "quiz": l_quiz, "total": l_code + l_quiz}
        code_count += l_code
        quiz_count += l_quiz
    total = code_count + quiz_count
    return {
        "code": code_count,
        "quiz": quiz_count,
        "total": total,
        "code_pct": round(100.0 * code_count / total, 1) if total else 0.0,
        "quiz_pct": round(100.0 * quiz_count / total, 1) if total else 0.0,
    }


def get_course_data() -> dict[str, Any]:
    modules = []
    total_code = 0
    total_quiz = 0
    total_lessons = 0
    for mod in RAW_MODULES:
        stats = _compute_module_stats(mod)
        total_code += stats["code"]
        total_quiz += stats["quiz"]
        total_lessons += len(mod["lessons"])
        modules.append({**mod, "stats": stats})
    total_tasks = total_code + total_quiz
    return {
        "title": "Питон и ИИ: с нуля до LLM-приложений",
        "subtitle": (
            "Интерактивный курс от основ Python и анализа данных до классического ML, PyTorch, "
            "русскоязычного NLP, Transformers, RAG на LangChain, агентных графов LangGraph и оценки качества в Ragas и DeepEval."
        ),
        "stats": {
            "modules": len(modules),
            "lessons": total_lessons,
            "code_tasks": total_code,
            "quiz_tasks": total_quiz,
            "total_tasks": total_tasks,
            "code_pct": round(100.0 * total_code / total_tasks, 1) if total_tasks else 0.0,
            "quiz_pct": round(100.0 * total_quiz / total_tasks, 1) if total_tasks else 0.0,
        },
        "modules": modules,
        "pdf_sources": coverage.PDF_SOURCES,
        "coverage_rows": coverage.COVERAGE_ROWS,
    }


def get_lesson_by_id(lesson_id: str) -> tuple[dict[str, Any], dict[str, Any]] | None:
    course = get_course_data()
    for mod in course["modules"]:
        for lesson in mod["lessons"]:
            if lesson["id"] == lesson_id:
                return mod, lesson
    return None


def get_task_by_id(task_id: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]] | None:
    course = get_course_data()
    for mod in course["modules"]:
        for lesson in mod["lessons"]:
            for task in lesson["tasks"]:
                if task["id"] == task_id:
                    return mod, lesson, task
    return None


def export_coverage_markdown(target: Path) -> Path:
    lines = [
        "# Таблица покрытия обязательных PDF-материалов",
        "",
        "## Использованные PDF-источники",
        "",
    ]
    for src in coverage.PDF_SOURCES:
        lines.append(
            f"- **{src['filename']}** — *{src['author']}, «{src['title']}»* ({src['edition']}, {src['pdf_pages']} стр. PDF). "
            f"{src['page_note']} {src['ocr_note']}"
        )
    lines.extend(
        [
            "",
            "## Покрытие по главам, подразделам и приложениям",
            "",
            "| Файл | Глава или подраздел | Страницы PDF | Уроки и задания | Статус |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for row in coverage.COVERAGE_ROWS:
        lines.append(
            f"| {row['file']} | {row['section']} | {row['pages']} | {row['lessons_tasks']} | {row['status']} |"
        )
    lines.append("")
    target.write_text("\n".join(lines), encoding="utf-8")
    return target
