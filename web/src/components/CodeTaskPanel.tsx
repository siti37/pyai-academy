import React, { useState } from "react";
import {
  CheckCircle2,
  Eye,
  Lightbulb,
  Play,
  RotateCcw,
  ShieldCheck,
  Terminal,
  XCircle,
} from "lucide-react";
import { api } from "../api";
import type { CheckResult, CodeTask, RunResult, SolutionResponse } from "../types";
import { CodeEditor } from "./CodeEditor";
import { MarkdownBlock } from "./MarkdownBlock";

interface CodeTaskPanelProps {
  lessonId: string;
  task: CodeTask;
  code: string;
  solved: boolean;
  hintsOpened: number;
  onChangeCode: (next: string) => void;
  onOpenHint: (nextCount: number) => void;
  onAttempt: (passed: boolean) => void;
}

export const CodeTaskPanel: React.FC<CodeTaskPanelProps> = ({
  task,
  code,
  solved,
  hintsOpened,
  onChangeCode,
  onOpenHint,
  onAttempt,
}) => {
  const [running, setRunning] = useState(false);
  const [checking, setChecking] = useState(false);
  const [stdinText, setStdinText] = useState(task.default_stdin || "");
  const [runResult, setRunResult] = useState<RunResult | null>(null);
  const [checkResult, setCheckResult] = useState<CheckResult | null>(null);
  const [solution, setSolution] = useState<SolutionResponse | null>(null);
  const [loadingSolution, setLoadingSolution] = useState(false);

  const handleRun = async () => {
    setRunning(true);
    setCheckResult(null);
    try {
      const res = await api.runCode(code, stdinText);
      setRunResult(res);
    } catch (e) {
      setRunResult({
        ok: false,
        returncode: 1,
        timed_out: false,
        stdout: "",
        stderr: String(e),
        diagnosis: "Не удалось связаться с сервером выполнения кода.",
        duration_ms: 0,
        limits: { timeout_sec: 20, memory_limit_mb: 1536 },
      });
    } finally {
      setRunning(false);
    }
  };

  const handleCheck = async () => {
    setChecking(true);
    setRunResult(null);
    try {
      const res = await api.checkTask(task.id, code);
      setCheckResult(res);
      onAttempt(res.passed);
    } catch (e) {
      setCheckResult({
        passed: false,
        compile_ok: false,
        public_passed: false,
        hidden_passed: false,
        stdout: "",
        error: String(e),
        diagnosis: "Ошибка при обращении к серверу автопроверки.",
        duration_ms: 0,
      });
    } finally {
      setChecking(false);
    }
  };

  const handleShowSolution = async () => {
    if (solution) {
      setSolution(null);
      return;
    }
    setLoadingSolution(true);
    try {
      const sol = await api.getSolution(task.id);
      setSolution(sol);
    } finally {
      setLoadingSolution(false);
    }
  };

  const handleNextHint = () => {
    if (hintsOpened < task.hints.length) {
      onOpenHint(hintsOpened + 1);
    }
  };

  return (
    <div className="card">
      <div style={{ display: "flex", justifyContent: "space-between", gap: 10, flexWrap: "wrap", marginBottom: 10 }}>
        <div>
          <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <span className="badge badge-blue">Практика с кодом (80%)</span>
            {solved && (
              <span className="badge badge-emerald">
                <CheckCircle2 size={14} /> Решено
              </span>
            )}
          </div>
          <h3 style={{ margin: "8px 0 4px", fontSize: "1.1rem" }}>{task.title}</h3>
        </div>
        <span className="badge badge-slate">
          <ShieldCheck size={14} /> Песочница: лимит 20 с / 1.5 ГБ
        </span>
      </div>

      <MarkdownBlock text={task.prompt} />

      <div className="example-io">
        <div className="io-box">
          <div className="io-label">Input (Входные данные)</div>
          <MarkdownBlock text={task.input_description} />
        </div>
        <div className="io-box">
          <div className="io-label">Output (Выходные данные)</div>
          <MarkdownBlock text={task.output_description || task.expected_example} />
        </div>
      </div>

      {task.sample_cases && task.sample_cases.length > 0 && (
        <div style={{ marginBottom: 14 }}>
          <div className="io-label" style={{ marginBottom: 6 }}>
            Примеры Input → Output
          </div>
          <div className="md-table-wrap" style={{ margin: 0 }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Input</th>
                  <th>Output</th>
                  <th>Пояснение</th>
                </tr>
              </thead>
              <tbody>
                {task.sample_cases.map((sc, idx) => (
                  <tr key={idx}>
                    <td className="mono" style={{ fontSize: "0.82rem" }}>
                      {sc.input}
                    </td>
                    <td className="mono" style={{ fontSize: "0.82rem", color: "var(--emerald)", fontWeight: 600 }}>
                      {sc.output}
                    </td>
                    <td style={{ fontSize: "0.84rem", color: "var(--ink-secondary)" }}>
                      {sc.explanation}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <details style={{ marginBottom: 12, fontSize: "0.86rem" }}>
        <summary style={{ cursor: "pointer", fontWeight: 600, color: "var(--ink-secondary)" }}>
          Открытые тесты (плюс скрытые проверки граничных случаев)
        </summary>
        <pre className="code-block">
          <code>{task.public_tests.trim()}</code>
        </pre>
      </details>

      <div className="editor-shell">
        <div className="editor-toolbar">
          <span className="mono">solution.py · Python 3.12</span>
          <span style={{ color: "#94a3b8" }}>Черновик сохраняется автоматически</span>
        </div>
        <CodeEditor value={code} onChange={onChangeCode} />
      </div>

      <details open={Boolean(task.default_stdin)} style={{ marginTop: 10 }}>
        <summary style={{ cursor: "pointer", fontSize: "0.84rem", fontWeight: 600, color: "var(--ink-secondary)" }}>
          Входные данные (stdin для input() / float(input()) при кнопке «Запустить»)
        </summary>
        <textarea
          value={stdinText}
          onChange={(e) => setStdinText(e.target.value)}
          rows={2}
          placeholder="Каждое значение для input() с новой строки..."
          className="mono"
          style={{
            width: "100%",
            marginTop: 6,
            padding: "8px 10px",
            borderRadius: 8,
            border: "1px solid var(--border-strong)",
            fontSize: "0.84rem",
            background: "var(--bg)",
          }}
        />
      </details>

      <div className="editor-actions">
        <button
          className="btn btn-primary"
          onClick={handleRun}
          disabled={running || checking}
          data-testid="btn-run"
        >
          <Play size={15} />
          {running ? "Запуск..." : "Запустить"}
        </button>

        <button
          className="btn btn-success"
          onClick={handleCheck}
          disabled={running || checking}
          data-testid="btn-check"
        >
          <CheckCircle2 size={15} />
          {checking ? "Проверка..." : "Проверить"}
        </button>

        <button
          className="btn btn-sm"
          onClick={handleNextHint}
          disabled={hintsOpened >= task.hints.length}
          data-testid="btn-hint"
        >
          <Lightbulb size={15} />
          Подсказка ({hintsOpened}/{task.hints.length})
        </button>

        <button
          className="btn btn-sm"
          onClick={handleShowSolution}
          disabled={loadingSolution}
          data-testid="btn-solution"
        >
          <Eye size={15} />
          {solution ? "Скрыть разбор" : "Разбор решения"}
        </button>

        <button
          className="btn btn-sm"
          onClick={() => onChangeCode(task.starter_code)}
          title="Вернуть стартовый код"
        >
          <RotateCcw size={14} /> Сбросить
        </button>
      </div>

      {hintsOpened > 0 && (
        <div className="hint-box" data-testid="hints-container">
          <strong>Поэтапные подсказки:</strong>
          <ol style={{ margin: "6px 0 0", paddingLeft: 18 }}>
            {task.hints.slice(0, hintsOpened).map((h, idx) => (
              <li key={idx}>
                <MarkdownBlock text={h} />
              </li>
            ))}
          </ol>
        </div>
      )}

      {runResult && (
        <div className="output-panel" data-testid="run-output">
          <div className={`output-header ${runResult.ok ? "neutral" : "fail"}`}>
            <span style={{ display: "inline-flex", alignItems: "center", gap: 7 }}>
              <Terminal size={15} />
              {runResult.ok ? "Выполнение завершено" : "Ошибка при выполнении"}
            </span>
            <span className="mono" style={{ fontSize: "0.78rem" }}>
              {runResult.duration_ms} мс · exit {runResult.returncode}
            </span>
          </div>
          <div className="output-body">
            {runResult.diagnosis && (
              <p style={{ margin: "0 0 8px", color: "var(--red)", fontWeight: 600 }}>
                {runResult.diagnosis}
              </p>
            )}
            <div className="io-label">Вывод программы (stdout)</div>
            <pre className="output-pre">{runResult.stdout || "(пустой вывод)"}</pre>
            {runResult.stderr && (
              <>
                <div className="io-label" style={{ marginTop: 10 }}>
                  Сообщения интерпретатора (stderr)
                </div>
                <pre className="output-pre">{runResult.stderr}</pre>
              </>
            )}
          </div>
        </div>
      )}

      {checkResult && (
        <div className="output-panel" data-testid="check-output">
          <div className={`output-header ${checkResult.passed ? "pass" : "fail"}`}>
            <span style={{ display: "inline-flex", alignItems: "center", gap: 7 }}>
              {checkResult.passed ? <CheckCircle2 size={16} /> : <XCircle size={16} />}
              {checkResult.passed
                ? "Все открытые и скрытые тесты пройдены!"
                : "Тесты не пройдены — разберите ошибку и попробуйте снова"}
            </span>
            <span className="mono" style={{ fontSize: "0.78rem" }}>
              {checkResult.duration_ms} мс
            </span>
          </div>
          <div className="output-body">
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 10 }}>
              <span className={`badge ${checkResult.compile_ok ? "badge-emerald" : "badge-red"}`}>
                Синтаксис и запуск: {checkResult.compile_ok ? "OK" : "Ошибка"}
              </span>
              <span className={`badge ${checkResult.public_passed ? "badge-emerald" : "badge-red"}`}>
                Открытые тесты: {checkResult.public_passed ? "Пройдены" : "Провал"}
              </span>
              <span
                className={`badge ${
                  checkResult.hidden_passed
                    ? "badge-emerald"
                    : checkResult.public_passed
                    ? "badge-red"
                    : "badge-slate"
                }`}
              >
                Скрытые тесты:{" "}
                {checkResult.hidden_passed
                  ? "Пройдены"
                  : checkResult.public_passed
                  ? "Провал"
                  : "Ожидают"}
              </span>
            </div>

            {checkResult.diagnosis && (
              <p style={{ margin: "0 0 8px", color: "var(--red)", fontWeight: 600 }}>
                Подсказка по ошибке: {checkResult.diagnosis}
              </p>
            )}

            {checkResult.error && (
              <>
                <div className="io-label">Детали проверки</div>
                <pre className="output-pre">{checkResult.error}</pre>
              </>
            )}

            {checkResult.stdout && (
              <>
                <div className="io-label" style={{ marginTop: 10 }}>
                  Вывод программы (stdout)
                </div>
                <pre className="output-pre">{checkResult.stdout}</pre>
              </>
            )}
          </div>
        </div>
      )}

      {solution && (
        <div
          style={{
            marginTop: 14,
            border: "1px solid #bfdbfe",
            borderRadius: 10,
            padding: 14,
            background: "var(--accent-soft)",
          }}
          data-testid="solution-panel"
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <strong>Эталонное решение и разбор</strong>
            <button
              className="btn btn-sm"
              onClick={() => onChangeCode(solution.solution_code)}
            >
              Подставить в редактор
            </button>
          </div>
          <pre className="code-block">
            <code>{solution.solution_code}</code>
          </pre>
          <MarkdownBlock text={solution.solution_explanation} />
        </div>
      )}
    </div>
  );
};
