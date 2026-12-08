"""FastAPI-сервер интерактивного учебного сайта «Питон и ИИ» с Личным кабинетом на PostgreSQL."""

from __future__ import annotations

import platform
import re
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from pydantic import BaseModel, Field

from app import db
from app.content import export_coverage_markdown, get_course_data, get_lesson_by_id, get_task_by_id
from app.datasets import ensure_datasets
from app.runner import check_task_solution, run_python_code

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WEB_DIST = PROJECT_ROOT / "web" / "dist"
SESSION_COOKIE = "pyai_session"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

app = FastAPI(title="Питон и ИИ — Интерактивный учебный сайт", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    ensure_datasets()
    export_coverage_markdown(PROJECT_ROOT / "COVERAGE.md")
    db.init_db()


@app.on_event("shutdown")
def _shutdown() -> None:
    db.close_pool()


def _extract_token(request: Request) -> str | None:
    cookie_tok = request.cookies.get(SESSION_COOKIE)
    if cookie_tok:
        return cookie_tok
    auth = request.headers.get("Authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return None


def get_optional_user(request: Request) -> dict[str, Any] | None:
    return db.get_user_by_session(_extract_token(request))


def require_user(request: Request) -> dict[str, Any]:
    user = get_optional_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Требуется вход в личный кабинет")
    return user


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=db.SESSION_TTL_DAYS * 86400,
        path="/",
    )


def _all_task_types() -> dict[str, str]:
    course = get_course_data()
    out: dict[str, str] = {}
    for mod in course["modules"]:
        for lsn in mod["lessons"]:
            for t in lsn["tasks"]:
                out[t["id"]] = t["type"]
    return out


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
        lessons_clean = []
        for lsn in mod["lessons"]:
            lessons_clean.append(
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
            )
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


# --- Pydantic-схемы запросов ---

class RunRequest(BaseModel):
    code: str = Field(..., max_length=40000)
    stdin: str = Field(default="", max_length=10000)


class CheckRequest(BaseModel):
    task_id: str
    code: str = Field(..., max_length=40000)


class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=120)
    username: str | None = Field(default=None, max_length=64)
    goal_track: str = Field(default="Полный маршрут: Python -> ML -> LLM", max_length=120)
    daily_goal_tasks: int = Field(default=3, ge=1, le=20)
    guest_state: dict[str, Any] | None = None


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)


class ProfileUpdateRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    username: str = Field(..., min_length=2, max_length=64)
    bio: str = Field(default="", max_length=600)
    goal_track: str = Field(..., min_length=2, max_length=120)
    daily_goal_tasks: int = Field(..., ge=1, le=20)


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=6, max_length=128)


class LastLessonRequest(BaseModel):
    lesson_id: str = Field(..., min_length=2, max_length=64)


class DraftRequest(BaseModel):
    task_id: str = Field(..., min_length=2, max_length=64)
    code: str = Field(..., max_length=40000)


class HintsRequest(BaseModel):
    task_id: str = Field(..., min_length=2, max_length=64)
    hints_opened: int = Field(..., ge=0, le=10)


class QuizAnswerRequest(BaseModel):
    task_id: str = Field(..., min_length=2, max_length=64)
    lesson_id: str = Field(..., min_length=2, max_length=64)
    choice_index: int = Field(..., ge=0, le=10)
    is_correct: bool


# --- Основные эндпоинты курса ---

@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "python": platform.python_version(), "db": db.get_db_status()}


@app.get("/api/course")
def api_course() -> dict[str, Any]:
    return _sanitize_course(get_course_data())


@app.get("/api/lessons/{lesson_id}")
def api_lesson(lesson_id: str) -> dict[str, Any]:
    found = get_lesson_by_id(lesson_id)
    if not found:
        raise HTTPException(status_code=404, detail="Урок не найден")
    mod, lesson = found
    return {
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


@app.post("/api/run")
def api_run(req: RunRequest) -> dict[str, Any]:
    return run_python_code(req.code, stdin_text=req.stdin)


@app.post("/api/check")
def api_check(req: CheckRequest, user: dict[str, Any] | None = Depends(get_optional_user)) -> dict[str, Any]:
    found = get_task_by_id(req.task_id)
    if not found:
        raise HTTPException(status_code=404, detail="Задание не найдено")
    _, lesson, task = found
    if task["type"] != "code":
        raise HTTPException(status_code=400, detail="Задание не является кодовой задачей")
    result = check_task_solution(
        user_code=req.code,
        public_tests=task["public_tests"],
        hidden_tests=task.get("hidden_tests", ""),
    )
    if user:
        db.save_draft(user["id"], task["id"], req.code)
        db.record_attempt(
            user_id=user["id"],
            task_id=task["id"],
            lesson_id=lesson["id"],
            task_type="code",
            passed=bool(result["passed"]),
            duration_ms=int(result.get("duration_ms", 0)),
        )
    return result


@app.get("/api/solution/{task_id}")
def api_solution(task_id: str) -> dict[str, Any]:
    found = get_task_by_id(task_id)
    if not found:
        raise HTTPException(status_code=404, detail="Задание не найдено")
    _, _, task = found
    if task["type"] != "code":
        raise HTTPException(status_code=400, detail="Для quiz объяснение встроено в сам вопрос")
    return {
        "task_id": task["id"],
        "solution_code": task["solution_code"],
        "solution_explanation": task["solution_explanation"],
    }


# --- Аутентификация и Личный кабинет (PostgreSQL) ---

@app.post("/api/auth/register")
def api_register(req: RegisterRequest, response: Response) -> dict[str, Any]:
    if not EMAIL_RE.match(req.email.strip()):
        raise HTTPException(status_code=400, detail="Введите корректный адрес электронной почты")
    try:
        user = db.create_user(
            email=req.email,
            password=req.password,
            full_name=req.full_name,
            username=req.username,
            goal_track=req.goal_track,
            daily_goal_tasks=req.daily_goal_tasks,
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))

    if req.guest_state:
        db.import_guest_state(user["id"], req.guest_state, _all_task_types())

    token = db.create_session(user["id"])
    _set_session_cookie(response, token)
    return {
        "authenticated": True,
        "user": user,
        "token": token,
        "state": db.load_user_state(user["id"]),
        "analytics": db.get_account_analytics(user["id"]),
        "db": db.get_db_status(),
    }


@app.post("/api/auth/login")
def api_login(req: LoginRequest, response: Response) -> dict[str, Any]:
    user = db.authenticate_user(req.email, req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    token = db.create_session(user["id"])
    _set_session_cookie(response, token)
    return {
        "authenticated": True,
        "user": user,
        "token": token,
        "state": db.load_user_state(user["id"]),
        "analytics": db.get_account_analytics(user["id"]),
        "db": db.get_db_status(),
    }


@app.post("/api/auth/logout")
def api_logout(request: Request, response: Response) -> dict[str, Any]:
    tok = _extract_token(request)
    if tok:
        db.delete_session(tok)
    response.delete_cookie(key=SESSION_COOKIE, path="/")
    return {"ok": True}


@app.get("/api/auth/me")
def api_me(user: dict[str, Any] | None = Depends(get_optional_user)) -> dict[str, Any]:
    db_info = db.get_db_status()
    if not user:
        return {"authenticated": False, "user": None, "state": None, "analytics": None, "db": db_info}
    return {
        "authenticated": True,
        "user": user,
        "state": db.load_user_state(user["id"]),
        "analytics": db.get_account_analytics(user["id"]),
        "db": db_info,
    }


@app.patch("/api/account/profile")
def api_update_profile(
    req: ProfileUpdateRequest, user: dict[str, Any] = Depends(require_user)
) -> dict[str, Any]:
    updated = db.update_user_profile(
        user_id=user["id"],
        full_name=req.full_name,
        username=req.username,
        bio=req.bio,
        goal_track=req.goal_track,
        daily_goal_tasks=req.daily_goal_tasks,
    )
    return {"user": updated, "analytics": db.get_account_analytics(user["id"])}


@app.post("/api/account/password")
def api_change_password(
    req: PasswordChangeRequest, user: dict[str, Any] = Depends(require_user)
) -> dict[str, Any]:
    try:
        db.change_user_password(user["id"], req.current_password, req.new_password)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"ok": True, "message": "Пароль успешно обновлён в PostgreSQL"}


@app.put("/api/account/last-lesson")
def api_save_last_lesson(
    req: LastLessonRequest, user: dict[str, Any] = Depends(require_user)
) -> dict[str, Any]:
    db.save_last_lesson(user["id"], req.lesson_id)
    return {"ok": True}


@app.put("/api/account/draft")
def api_save_draft(req: DraftRequest, user: dict[str, Any] = Depends(require_user)) -> dict[str, Any]:
    db.save_draft(user["id"], req.task_id, req.code)
    return {"ok": True}


@app.put("/api/account/hints")
def api_save_hints(req: HintsRequest, user: dict[str, Any] = Depends(require_user)) -> dict[str, Any]:
    db.save_hints(user["id"], req.task_id, req.hints_opened)
    return {"ok": True}


@app.post("/api/account/quiz-answer")
def api_save_quiz(req: QuizAnswerRequest, user: dict[str, Any] = Depends(require_user)) -> dict[str, Any]:
    db.record_attempt(
        user_id=user["id"],
        task_id=req.task_id,
        lesson_id=req.lesson_id,
        task_type="quiz",
        passed=req.is_correct,
        quiz_choice=req.choice_index,
    )
    return {"ok": True, "analytics": db.get_account_analytics(user["id"])}


@app.delete("/api/account/progress")
def api_reset_progress(user: dict[str, Any] = Depends(require_user)) -> dict[str, Any]:
    db.reset_user_progress(user["id"])
    return {
        "ok": True,
        "state": db.load_user_state(user["id"]),
        "analytics": db.get_account_analytics(user["id"]),
    }


if WEB_DIST.exists():
    assets_dir = WEB_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        candidate = WEB_DIST / full_path
        if full_path and candidate.exists() and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(WEB_DIST / "index.html"))
