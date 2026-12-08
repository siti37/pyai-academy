"""Экспорт статических данных курса и учебных датасетов для публикации на GitHub Pages.

Не требует установки тяжёлых зависимостей (работает на чистом Python 3.12 в GitHub Actions).
"""

from __future__ import annotations

import base64
import json
import platform
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.content import export_coverage_markdown, get_course_data
from app.datasets import ensure_datasets


def _sanitize_task(task: dict[str, Any]) -> dict[str, Any]:
    if task["type"] == "code":
        return {
            "id": task["id"],
            "type": "code",
            "title": task["title"],
            "prompt": task["prompt"],
            "input_description": task["input_description"],
            "output_description": task.get("output_description", ""),
            "expected_example": task["expected_example"],
            "sample_cases": task.get("sample_cases", []),
            "default_stdin": task.get("default_stdin", ""),
            "starter_code": task["starter_code"],
            "hints": task["hints"],
            "public_tests": task["public_tests"],
            "has_hidden_tests": bool(task.get("hidden_tests")),
        }
    return task


def _sanitize_course(course: dict[str, Any]) -> dict[str, Any]:
    modules_clean = []
    for mod in course["modules"]:
        lessons_clean = [
            {
                "id": lsn["id"],
                "title": lsn["title"],
                "subtitle": lsn["subtitle"],
                "duration_min": lsn["duration_min"],
                "is_advanced": lsn["is_advanced"],
                "prerequisites": lsn["prerequisites"],
                "edu_llm_mode": lsn.get("edu_llm_mode", False),
                "stats": lsn["stats"],
                "task_ids": [t["id"] for t in lsn["tasks"]],
                "task_types": {t["id"]: t["type"] for t in lsn["tasks"]},
            }
            for lsn in mod["lessons"]
        ]
        modules_clean.append(
            {
                "id": mod["id"],
                "order": mod["order"],
                "title": mod["title"],
                "short_title": mod["short_title"],
                "description": mod["description"],
                "badge": mod["badge"],
                "prerequisites": mod["prerequisites"],
                "library_versions": mod["library_versions"],
                "stats": mod["stats"],
                "lessons": lessons_clean,
            }
        )
    return {
        "title": course["title"],
        "subtitle": course["subtitle"],
        "stats": course["stats"],
        "modules": modules_clean,
        "pdf_sources": course["pdf_sources"],
        "coverage_rows": course["coverage_rows"],
        "environment": {
            "python": platform.python_version(),
            "edu_llm_mode_description": (
                "Задания по Transformers, LangChain, LangGraph, Ragas и DeepEval по умолчанию работают в "
                "детерминированном учебном режиме без платных API-ключей. В уроках и README приведена инструкция "
                "переключения на реальные модели (OpenAI / Ollama / Hugging Face Hub)."
            ),
        },
    }


def export_static(out_dir: Path | None = None) -> Path:
    target = out_dir or (ROOT / "web" / "static-api")
    if target.exists():
        shutil.rmtree(target)
    (target / "lessons").mkdir(parents=True, exist_ok=True)
    (target / "solutions").mkdir(parents=True, exist_ok=True)
    (target / "checks").mkdir(parents=True, exist_ok=True)

    data_src = ensure_datasets()
    shutil.copytree(data_src, target / "data")
    export_coverage_markdown(ROOT / "COVERAGE.md")

    course = get_course_data()
    (target / "course.json").write_text(
        json.dumps(_sanitize_course(course), ensure_ascii=False),
        encoding="utf-8",
    )

    for mod in course["modules"]:
        for lesson in mod["lessons"]:
            payload = {
                "module": {
                    "id": mod["id"],
                    "order": mod["order"],
                    "title": mod["title"],
                    "short_title": mod["short_title"],
                    "library_versions": mod["library_versions"],
                },
                "lesson": {
                    **lesson,
                    "tasks": [_sanitize_task(t) for t in lesson["tasks"]],
                },
            }
            (target / "lessons" / f"{lesson['id']}.json").write_text(
                json.dumps(payload, ensure_ascii=False),
                encoding="utf-8",
            )
            for task in lesson["tasks"]:
                if task["type"] != "code":
                    continue
                (target / "solutions" / f"{task['id']}.json").write_text(
                    json.dumps(
                        {
                            "task_id": task["id"],
                            "solution_code": task["solution_code"],
                            "solution_explanation": task["solution_explanation"],
                        },
                        ensure_ascii=False,
                    ),
                    encoding="utf-8",
                )
                (target / "checks" / f"{task['id']}.json").write_text(
                    json.dumps(
                        {
                            "task_id": task["id"],
                            "public_tests": task["public_tests"],
                            "hidden_b64": base64.b64encode(
                                task.get("hidden_tests", "").encode("utf-8")
                            ).decode("ascii"),
                        },
                        ensure_ascii=False,
                    ),
                    encoding="utf-8",
                )

    return target


if __name__ == "__main__":
    p = export_static()
    print(f"Static GitHub Pages API exported to {p}")
