/**
 * Запуск Python и проверка задач прямо в браузере через Pyodide (WebAssembly)
 * для автономного режима GitHub Pages (когда нет запущенного FastAPI-сервера).
 */

import type { CheckResult, RunResult } from "./types";

declare global {
  interface Window {
    loadPyodide?: (opts?: { indexURL?: string }) => Promise<any>;
  }
}

let pyodidePromise: Promise<any> | null = null;
const loadedPkgs = new Set<string>();

const SERVER_ONLY_LIBS = ["torch", "natasha", "transformers", "langchain", "langgraph", "ragas", "deepeval"];

function detectServerOnlyLib(code: string): string | null {
  for (const lib of SERVER_ONLY_LIBS) {
    const re = new RegExp(`(^|\\n)\\s*(from\\s+${lib}\\b|import\\s+${lib}\\b)`);
    if (re.test(code)) return lib;
  }
  return null;
}

async function ensurePyodide(): Promise<any> {
  if (pyodidePromise) return pyodidePromise;
  pyodidePromise = (async () => {
    if (!window.loadPyodide) {
      await new Promise<void>((resolve, reject) => {
        const script = document.createElement("script");
        script.src = "https://cdn.jsdelivr.net/pyodide/v0.27.4/full/pyodide.js";
        script.onload = () => resolve();
        script.onerror = () => reject(new Error("Не удалось загрузить Pyodide CDN"));
        document.head.appendChild(script);
      });
    }
    const py = await window.loadPyodide!({
      indexURL: "https://cdn.jsdelivr.net/pyodide/v0.27.4/full/",
    });
    // Смонтировать встроенные учебные датасеты в виртуальную папку data/
    py.FS.mkdirTree("data");
    for (const fname of ["orders.csv", "customers.csv", "housing.csv", "ru_docs.json"]) {
      try {
        const resp = await fetch(`./static-api/data/${fname}`);
        if (resp.ok) {
          py.FS.writeFile(`data/${fname}`, await resp.text());
        }
      } catch {
        // ignore
      }
    }
    return py;
  })();
  return pyodidePromise;
}

async function ensurePackagesForCode(py: any, code: string): Promise<void> {
  const map: Array<[RegExp, string]> = [
    [/\bnumpy\b/, "numpy"],
    [/\bpandas\b/, "pandas"],
    [/\bsklearn\b/, "scikit-learn"],
  ];
  const needed: string[] = [];
  for (const [re, pkg] of map) {
    if (re.test(code) && !loadedPkgs.has(pkg)) {
      needed.push(pkg);
    }
  }
  if (needed.length > 0) {
    await py.loadPackage(needed);
    needed.forEach((p) => loadedPkgs.add(p));
  }
}

export async function runInBrowserPython(code: string, stdinText = ""): Promise<RunResult> {
  const t0 = performance.now();
  const heavy = detectServerOnlyLib(code);
  if (heavy) {
    return {
      ok: false,
      returncode: 1,
      timed_out: false,
      stdout: "",
      stderr: `Библиотека '${heavy}' требует серверного окружения Python (FastAPI + .venv).`,
      diagnosis:
        "На статическом GitHub Pages в браузере (Pyodide) работают Python 3.12, NumPy, pandas и scikit-learn. Для PyTorch/Natasha/Transformers/LangChain/LangGraph/Ragas/DeepEval запустите сервер через ./start.sh или задеплойте бэкенд по Dockerfile/render.yaml.",
      duration_ms: Math.round(performance.now() - t0),
      limits: { timeout_sec: 20, memory_limit_mb: 512 },
    };
  }
  try {
    const py = await ensurePyodide();
    await ensurePackagesForCode(py, code);
    py.globals.set("__pyai_code", code);
    py.globals.set("__pyai_stdin", stdinText || "");
    const rawJson = await py.runPythonAsync(`
import io, json, sys, traceback
from contextlib import redirect_stdout, redirect_stderr

_out, _err = io.StringIO(), io.StringIO()
_orig_stdin = sys.stdin
sys.stdin = io.StringIO(__pyai_stdin)
_ok = True
try:
    with redirect_stdout(_out), redirect_stderr(_err):
        exec(compile(__pyai_code, "solution.py", "exec"), {"__name__": "__main__"})
except Exception:
    _ok = False
    _err.write(traceback.format_exc())
finally:
    sys.stdin = _orig_stdin

json.dumps({"ok": _ok, "stdout": _out.getvalue(), "stderr": _err.getvalue()}, ensure_ascii=False)
`);
    const parsed = JSON.parse(String(rawJson));
    return {
      ok: Boolean(parsed.ok),
      returncode: parsed.ok ? 0 : 1,
      timed_out: false,
      stdout: parsed.stdout || "",
      stderr: parsed.stderr || "",
      diagnosis: parsed.ok
        ? ""
        : parsed.stderr.includes("EOFError")
        ? "Вызов input() не получил входную строку — заполните поле stdin под редактором."
        : "Во время выполнения в браузере возникла ошибка. Изучите traceback ниже.",
      duration_ms: Math.round(performance.now() - t0),
      limits: { timeout_sec: 20, memory_limit_mb: 512 },
    };
  } catch (e) {
    return {
      ok: false,
      returncode: 1,
      timed_out: false,
      stdout: "",
      stderr: String(e),
      diagnosis: "Ошибка инициализации Pyodide в браузере.",
      duration_ms: Math.round(performance.now() - t0),
      limits: { timeout_sec: 20, memory_limit_mb: 512 },
    };
  }
}

export async function checkInBrowserPython(taskId: string, userCode: string): Promise<CheckResult> {
  const t0 = performance.now();
  const heavy = detectServerOnlyLib(userCode);
  if (heavy) {
    return {
      passed: false,
      compile_ok: false,
      public_passed: false,
      hidden_passed: false,
      stdout: "",
      error: `Автопроверка с библиотекой '${heavy}' требует серверного окружения Python (./start.sh или облачный FastAPI).`,
      diagnosis:
        "В браузерном режиме GitHub Pages проверяются все задачи по Python (M1–M3), pandas (M4) и scikit-learn (M5). Для модулей M6–M11 подключите бэкенд.",
      duration_ms: Math.round(performance.now() - t0),
    };
  }

  const checkResp = await fetch(`./static-api/checks/${encodeURIComponent(taskId)}.json`);
  if (!checkResp.ok) {
    return {
      passed: false,
      compile_ok: false,
      public_passed: false,
      hidden_passed: false,
      stdout: "",
      error: "Не найден пакет тестов задачи",
      diagnosis: "Обновите страницу или проверьте сборку static-api.",
      duration_ms: Math.round(performance.now() - t0),
    };
  }
  const checkData = await checkResp.json();
  const pubTests = String(checkData.public_tests || "");
  const hidBytes = Uint8Array.from(atob(String(checkData.hidden_b64 || "")), (c) => c.charCodeAt(0));
  const hidTests = new TextDecoder().decode(hidBytes);

  const heavyInTests = detectServerOnlyLib(pubTests + "\n" + hidTests);
  if (heavyInTests) {
    return {
      passed: false,
      compile_ok: false,
      public_passed: false,
      hidden_passed: false,
      stdout: "",
      error: `Тесты этой задачи используют серверную библиотеку '${heavyInTests}'.`,
      diagnosis:
        "Запустите локальный сервер ./start.sh или разверните бэкенд по render.yaml/Dockerfile для автопроверки модулей PyTorch / Natasha / Transformers / LangChain / LangGraph / Ragas / DeepEval.",
      duration_ms: Math.round(performance.now() - t0),
    };
  }

  const py = await ensurePyodide();
  await ensurePackagesForCode(py, userCode + "\n" + pubTests + "\n" + hidTests);
  py.globals.set("__u_code", userCode);
  py.globals.set("__p_tests", pubTests);
  py.globals.set("__h_tests", hidTests);

  const rawJson = await py.runPythonAsync(`
import io, json, traceback
from contextlib import redirect_stdout

ns = {"__name__": "__student__"}
res = {"compile_ok": False, "public_passed": False, "hidden_passed": False, "stdout": "", "error": ""}
buf = io.StringIO()
try:
    with redirect_stdout(buf):
        exec(compile(__u_code, "solution.py", "exec"), ns)
    res["compile_ok"] = True
except Exception:
    res["error"] = traceback.format_exc()

if res["compile_ok"]:
    try:
        with redirect_stdout(buf):
            exec(compile(__p_tests, "public_tests.py", "exec"), ns)
        res["public_passed"] = True
    except AssertionError as e:
        res["error"] = f"Открытый тест не пройден: {e or 'проверьте возвращаемое значение'}"
    except Exception:
        res["error"] = traceback.format_exc()

    if res["public_passed"]:
        try:
            with redirect_stdout(buf):
                exec(compile(__h_tests, "hidden_tests.py", "exec"), ns)
            res["hidden_passed"] = True
        except AssertionError as e:
            res["error"] = f"Скрытый тест не пройден: {e or 'проверьте граничные случаи'}"
        except Exception as e:
            res["error"] = f"Ошибка на скрытом тесте: {type(e).__name__}: {e}"

res["stdout"] = buf.getvalue()
json.dumps(res, ensure_ascii=False)
`);
  const parsed = JSON.parse(String(rawJson));
  const passed = Boolean(parsed.compile_ok && parsed.public_passed && parsed.hidden_passed);
  return {
    passed,
    compile_ok: Boolean(parsed.compile_ok),
    public_passed: Boolean(parsed.public_passed),
    hidden_passed: Boolean(parsed.hidden_passed),
    stdout: parsed.stdout || "",
    error: parsed.error || "",
    diagnosis: passed ? "" : "Проверьте детали ошибки и граничные случаи.",
    duration_ms: Math.round(performance.now() - t0),
  };
}
