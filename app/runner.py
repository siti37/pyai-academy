"""Изолированный запуск пользовательского Python-кода с лимитами времени, памяти и ФС."""

from __future__ import annotations

import json
import os
import platform
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from app.datasets import ensure_datasets

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PYTHON_BIN = str(PROJECT_ROOT / ".venv" / "bin" / "python") if (PROJECT_ROOT / ".venv" / "bin" / "python").exists() else sys.executable

DEFAULT_TIMEOUT_SEC = 20
DEFAULT_CPU_LIMIT_SEC = 18
DEFAULT_MEM_LIMIT_MB = 1536
MAX_OUTPUT_CHARS = 16000


def _build_preexec(cpu_limit: int, mem_limit_mb: int):
    def _set_limits() -> None:
        # Ограничение процессорного времени
        try:
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_limit, cpu_limit + 2))
        except (ValueError, OSError):
            pass
        # Ограничение размера создаваемых файлов (10 МБ)
        try:
            fsize = 10 * 1024 * 1024
            resource.setrlimit(resource.RLIMIT_FSIZE, (fsize, fsize))
        except (ValueError, OSError):
            pass
        # На Linux можно безопасно ограничить адресное пространство RLIMIT_AS;
        # на macOS arm64 PyTorch/BLAS резервируют большой виртуальный диапазон, поэтому ограничиваем RLIMIT_DATA.
        if platform.system() == "Linux":
            try:
                mem_bytes = mem_limit_mb * 1024 * 1024
                resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
            except (ValueError, OSError):
                pass
        else:
            try:
                data_bytes = mem_limit_mb * 1024 * 1024
                resource.setrlimit(resource.RLIMIT_DATA, (data_bytes, data_bytes))
            except (ValueError, OSError):
                pass

    return _set_limits


def _safe_env(workdir: Path) -> dict[str, str]:
    env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": str(workdir),
        "TMPDIR": str(workdir),
        "PYTHONPATH": str(PROJECT_ROOT),
        "PYTHONUNBUFFERED": "1",
        "PYTHONIOENCODING": "utf-8",
        "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "TOKENIZERS_PARALLELISM": "false",
        "HF_HUB_OFFLINE": "1",
        "DEEPEVAL_TELEMETRY_OPT_OUT": "YES",
    }
    return env


def _prepare_workdir() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="pyai_run_"))
    data_src = ensure_datasets()
    data_dst = tmp / "data"
    shutil.copytree(data_src, data_dst)
    return tmp


def _clip(text: str) -> str:
    if len(text) <= MAX_OUTPUT_CHARS:
        return text
    return text[:MAX_OUTPUT_CHARS] + f"\n... [вывод обрезан до {MAX_OUTPUT_CHARS} символов]"


def _diagnose_error(stderr: str, timed_out: bool) -> str:
    if timed_out:
        return "Превышен лимит времени выполнения (возможен бесконечный цикл или слишком тяжёлые вычисления)."
    if not stderr.strip():
        return ""
    if "SyntaxError" in stderr or "IndentationError" in stderr:
        return "Синтаксическая ошибка или неверные отступы. Проверьте двоеточия, скобки и выравнивание блоков."
    if "NameError" in stderr:
        return "Обращение к необъявленной переменной или функции. Проверьте точное имя и импорты."
    if "TypeError" in stderr:
        return "Несовместимость типов или неверное число аргументов при вызове функции."
    if "ValueError" in stderr:
        return "Некорректное значение аргумента (например, форма тензора, пустой список или неверный формат строки)."
    if "KeyError" in stderr:
        return "Ключ не найден в словаре или столбце DataFrame. Проверьте точные названия ключей."
    if "ModuleNotFoundError" in stderr or "ImportError" in stderr:
        return "Ошибка импорта. Используйте библиотеки, входящие в учебное окружение курса."
    if "EOFError" in stderr:
        return "Вызов input() не получил входную строку. Укажите тестовые строки в поле «Входные данные (stdin)» перед запуском."
    if "AssertionError" in stderr:
        return "Один из проверочных тестов не пройден — сверьте возвращаемый формат, типы и граничные случаи."
    return "Во время выполнения возникло исключение. Изучите трассировку ниже."


def run_python_code(
    code: str,
    stdin_text: str = "",
    timeout_sec: int = DEFAULT_TIMEOUT_SEC,
    mem_limit_mb: int = DEFAULT_MEM_LIMIT_MB,
) -> dict[str, Any]:
    """Выполняет произвольный код ученика в изолированной временной директории (с поддержкой stdin для input())."""
    workdir = _prepare_workdir()
    t0 = time.perf_counter()
    timed_out = False
    try:
        script_path = workdir / "student_code.py"
        preamble = "import app.edu_runtime  # noqa: F401\n"
        script_path.write_text(preamble + code, encoding="utf-8")
        try:
            proc = subprocess.run(
                [PYTHON_BIN, str(script_path)],
                cwd=str(workdir),
                env=_safe_env(workdir),
                input=stdin_text,
                capture_output=True,
                text=True,
                timeout=timeout_sec,
                preexec_fn=_build_preexec(timeout_sec, mem_limit_mb),
            )
            stdout = _clip(proc.stdout)
            stderr = _clip(proc.stderr)
            rc = proc.returncode
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            stdout = _clip((exc.stdout or "") if isinstance(exc.stdout, str) else "")
            stderr = _clip(((exc.stderr or "") if isinstance(exc.stderr, str) else "") + f"\nTimeoutError: превышен лимит {timeout_sec} сек.")
            rc = 124
    finally:
        shutil.rmtree(workdir, ignore_errors=True)

    duration_ms = int((time.perf_counter() - t0) * 1000)
    return {
        "ok": rc == 0 and not timed_out,
        "returncode": rc,
        "timed_out": timed_out,
        "stdout": stdout,
        "stderr": stderr,
        "diagnosis": "" if (rc == 0 and not timed_out) else _diagnose_error(stderr, timed_out),
        "duration_ms": duration_ms,
        "limits": {"timeout_sec": timeout_sec, "memory_limit_mb": mem_limit_mb},
    }


_HARNESS_TEMPLATE = r'''
import io, json, sys, traceback
from contextlib import redirect_stdout
import app.edu_runtime  # noqa: F401

user_code = open("student_code.py", "r", encoding="utf-8").read()
pub_tests = open("public_tests.py", "r", encoding="utf-8").read()
hid_tests = open("hidden_tests.py", "r", encoding="utf-8").read()

ns = {"__name__": "__student__"}
result = {
    "compile_ok": False,
    "stdout": "",
    "compile_error": "",
    "public_passed": False,
    "public_error": "",
    "hidden_passed": False,
    "hidden_error": "",
}

buf = io.StringIO()
try:
    with redirect_stdout(buf):
        exec(compile(user_code, "student_code.py", "exec"), ns)
    result["compile_ok"] = True
except Exception:
    result["compile_error"] = traceback.format_exc()
result["stdout"] = buf.getvalue()

if result["compile_ok"]:
    try:
        with redirect_stdout(buf):
            exec(compile(pub_tests, "public_tests.py", "exec"), ns)
        result["public_passed"] = True
    except AssertionError as e:
        msg = str(e) or traceback.format_exc().splitlines()[-1]
        result["public_error"] = f"Открытый тест не пройден: {msg}"
    except Exception:
        result["public_error"] = traceback.format_exc()

    if result["public_passed"]:
        try:
            with redirect_stdout(buf):
                exec(compile(hid_tests, "hidden_tests.py", "exec"), ns)
            result["hidden_passed"] = True
        except AssertionError as e:
            msg = str(e) or "проверьте граничные случаи и обработку некорректных входов"
            result["hidden_error"] = f"Скрытый тест не пройден: {msg}"
        except Exception as e:
            result["hidden_error"] = f"Ошибка на скрытом тесте: {type(e).__name__}: {e}"
    result["stdout"] = buf.getvalue()

print("__PYAI_JSON__" + json.dumps(result, ensure_ascii=False))
'''


def check_task_solution(
    user_code: str,
    public_tests: str,
    hidden_tests: str,
    timeout_sec: int = DEFAULT_TIMEOUT_SEC,
    mem_limit_mb: int = DEFAULT_MEM_LIMIT_MB,
) -> dict[str, Any]:
    """Выполняет автопроверку решения ученика на открытых и скрытых тестах в изоляции."""
    workdir = _prepare_workdir()
    t0 = time.perf_counter()
    timed_out = False
    try:
        (workdir / "student_code.py").write_text(user_code, encoding="utf-8")
        (workdir / "public_tests.py").write_text(public_tests, encoding="utf-8")
        (workdir / "hidden_tests.py").write_text(hidden_tests, encoding="utf-8")
        harness_path = workdir / "_harness.py"
        harness_path.write_text(_HARNESS_TEMPLATE, encoding="utf-8")
        try:
            proc = subprocess.run(
                [PYTHON_BIN, str(harness_path)],
                cwd=str(workdir),
                env=_safe_env(workdir),
                capture_output=True,
                text=True,
                timeout=timeout_sec,
                preexec_fn=_build_preexec(timeout_sec, mem_limit_mb),
            )
            raw_out = proc.stdout
            raw_err = proc.stderr
        except subprocess.TimeoutExpired:
            timed_out = True
            raw_out = ""
            raw_err = f"TimeoutError: превышен лимит времени {timeout_sec} сек."
    finally:
        shutil.rmtree(workdir, ignore_errors=True)

    duration_ms = int((time.perf_counter() - t0) * 1000)

    if timed_out:
        return {
            "passed": False,
            "compile_ok": False,
            "public_passed": False,
            "hidden_passed": False,
            "stdout": "",
            "error": raw_err,
            "diagnosis": _diagnose_error(raw_err, True),
            "duration_ms": duration_ms,
        }

    marker = "__PYAI_JSON__"
    if marker in raw_out:
        payload_str = raw_out.split(marker, 1)[1].strip().splitlines()[0]
        data = json.loads(payload_str)
        passed = bool(data["compile_ok"] and data["public_passed"] and data["hidden_passed"])
        err = data["compile_error"] or data["public_error"] or data["hidden_error"]
        return {
            "passed": passed,
            "compile_ok": data["compile_ok"],
            "public_passed": data["public_passed"],
            "hidden_passed": data["hidden_passed"],
            "stdout": _clip(data.get("stdout", "")),
            "error": _clip(err),
            "diagnosis": "" if passed else _diagnose_error(err, False),
            "duration_ms": duration_ms,
        }

    err_msg = _clip(raw_err or raw_out or "Неизвестная ошибка выполнения в песочнице.")
    return {
        "passed": False,
        "compile_ok": False,
        "public_passed": False,
        "hidden_passed": False,
        "stdout": "",
        "error": err_msg,
        "diagnosis": _diagnose_error(err_msg, False),
        "duration_ms": duration_ms,
    }
