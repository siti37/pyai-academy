import React, { useEffect, useMemo, useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Code2,
  HelpCircle,
  Menu,
  Play,
  Sparkles,
} from "lucide-react";
import { api } from "../api";
import type { CourseData, LessonResponse, RunResult, StudentState } from "../types";
import { CodeTaskPanel } from "./CodeTaskPanel";
import { MarkdownBlock } from "./MarkdownBlock";
import { QuizPanel } from "./QuizPanel";

interface LessonViewProps {
  course: CourseData;
  lessonId: string;
  student: StudentState;
  onSelectLesson: (lessonId: string) => void;
  onUpdateDraft: (taskId: string, code: string) => void;
  onOpenHint: (taskId: string, count: number) => void;
  onRecordAttempt: (taskId: string, lessonId: string, type: "code" | "quiz", passed: boolean) => void;
  onSaveQuizAnswer: (taskId: string, choiceIndex: number, isCorrect: boolean, lessonId: string) => void;
}

export const LessonView: React.FC<LessonViewProps> = ({
  course,
  lessonId,
  student,
  onSelectLesson,
  onUpdateDraft,
  onOpenHint,
  onRecordAttempt,
  onSaveQuizAnswer,
}) => {
  const [data, setData] = useState<LessonResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [sectionTab, setSectionTab] = useState<"theory" | "practice">("theory");
  const [activeTaskId, setActiveTaskId] = useState<string | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [exampleRuns, setExampleRuns] = useState<Record<number, RunResult | "loading">>({});

  const allLessonIds = useMemo(
    () => course.modules.flatMap((m) => m.lessons.map((l) => l.id)),
    [course]
  );

  const lessonTitleMap = useMemo(() => {
    const map: Record<string, string> = {};
    for (const m of course.modules) {
      for (const l of m.lessons) {
        map[l.id] = l.title;
      }
    }
    return map;
  }, [course]);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    setExampleRuns({});
    api
      .getLesson(lessonId)
      .then((res) => {
        if (!active) return;
        setData(res);
        setActiveTaskId(res.lesson.tasks[0]?.id ?? null);
        setSectionTab("theory");
        setLoading(false);
      })
      .catch((e) => {
        if (!active) return;
        setError(String(e));
        setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [lessonId]);

  const currentIdx = allLessonIds.indexOf(lessonId);
  const prevLessonId = currentIdx > 0 ? allLessonIds[currentIdx - 1] : null;
  const nextLessonId =
    currentIdx >= 0 && currentIdx < allLessonIds.length - 1
      ? allLessonIds[currentIdx + 1]
      : null;

  const runExample = async (idx: number, code: string, stdin = "") => {
    setExampleRuns((prev) => ({ ...prev, [idx]: "loading" }));
    try {
      const res = await api.runCode(code, stdin);
      setExampleRuns((prev) => ({ ...prev, [idx]: res }));
    } catch (e) {
      setExampleRuns((prev) => ({
        ...prev,
        [idx]: {
          ok: false,
          returncode: 1,
          timed_out: false,
          stdout: "",
          stderr: String(e),
          diagnosis: "Ошибка выполнения примера",
          duration_ms: 0,
          limits: { timeout_sec: 20, memory_limit_mb: 1536 },
        },
      }));
    }
  };

  if (loading) {
    return <div className="card">Загрузка урока...</div>;
  }
  if (error || !data) {
    return <div className="card">Не удалось загрузить урок: {error}</div>;
  }

  const { module: mod, lesson } = data;
  const activeTask = lesson.tasks.find((t) => t.id === activeTaskId) || lesson.tasks[0];

  return (
    <div>
      <div style={{ marginBottom: 12 }}>
        <button
          className="btn btn-sm mobile-sidebar-toggle"
          onClick={() => setSidebarOpen((v) => !v)}
        >
          <Menu size={15} /> {sidebarOpen ? "Скрыть оглавление" : "Оглавление курса"}
        </button>
      </div>

      <div className="lesson-layout">
        <aside className={`sidebar ${sidebarOpen ? "open" : ""}`}>
          {course.modules.map((m) => (
            <div key={m.id} className="sidebar-group">
              <div className="sidebar-group-title">
                M{m.order}. {m.short_title}
              </div>
              {m.lessons.map((l) => {
                const lSolved = l.task_ids.filter((id) => student.solvedTasks[id]).length;
                const done = lSolved === l.stats.total && l.stats.total > 0;
                return (
                  <button
                    key={l.id}
                    className={`sidebar-item ${l.id === lessonId ? "active" : ""}`}
                    onClick={() => {
                      onSelectLesson(l.id);
                      setSidebarOpen(false);
                    }}
                  >
                    <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                      {l.title}
                    </span>
                    {done ? (
                      <CheckCircle2 size={14} color="#059669" style={{ flexShrink: 0 }} />
                    ) : (
                      <span style={{ fontSize: "0.74rem", opacity: 0.75, flexShrink: 0 }}>
                        {lSolved}/{l.stats.total}
                      </span>
                    )}
                  </button>
                );
              })}
            </div>
          ))}
        </aside>

        <main className="lesson-main">
          <div className="card">
            <div style={{ display: "flex", gap: 7, flexWrap: "wrap", marginBottom: 8 }}>
              <span className="badge badge-blue">
                Модуль {mod.order}: {mod.short_title}
              </span>
              {lesson.is_advanced && <span className="badge badge-amber">Продвинутый урок</span>}
              {lesson.edu_llm_mode && (
                <span className="badge badge-purple">
                  <Sparkles size={13} /> Учебный режим LLM (детерминированный)
                </span>
              )}
              {mod.library_versions.map((v) => (
                <span key={v} className="badge badge-slate mono">
                  {v}
                </span>
              ))}
            </div>

            <h1 style={{ margin: "4px 0 6px", fontSize: "1.45rem" }}>{lesson.title}</h1>
            <p style={{ margin: "0 0 12px", color: "var(--ink-secondary)" }}>{lesson.subtitle}</p>

            <div style={{ fontSize: "0.9rem", marginBottom: 10 }}>
              <strong>Цель урока:</strong> {lesson.goal}
            </div>

            {lesson.prerequisites.length > 0 && (
              <div style={{ fontSize: "0.86rem", marginBottom: 10, display: "flex", flexWrap: "wrap", gap: 6, alignItems: "center" }}>
                <strong>Сначала пройдите:</strong>
                {lesson.prerequisites.map((pid) => (
                  <button
                    key={pid}
                    className="btn btn-sm"
                    onClick={() => onSelectLesson(pid)}
                  >
                    {lessonTitleMap[pid] || pid}
                  </button>
                ))}
              </div>
            )}

            <div style={{ fontSize: "0.83rem", color: "var(--ink-muted)" }}>
              <strong>Источники и страницы PDF:</strong>
              <ul style={{ margin: "4px 0 0", paddingLeft: 18 }}>
                {lesson.sources.map((s, idx) => (
                  <li key={idx}>{s}</li>
                ))}
              </ul>
            </div>
          </div>

          {lesson.edu_llm_mode && (
            <div className="edu-banner" data-testid="edu-llm-banner">
              <Sparkles size={18} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <strong>Учебный режим LLM активен:</strong> вызовы моделей и оценки в этом уроке выполняются
                локально и детерминированно без платных API-ключей, чтобы автопроверка была воспроизводимой.
                Инструкция по подключению реальных моделей (OpenAI / Ollama / Hugging Face Hub) дана в теории и в{" "}
                <code>README.md</code>.
              </div>
            </div>
          )}

          <div className="lesson-tabs">
            <button
              className={`tab-btn ${sectionTab === "theory" ? "active" : ""}`}
              onClick={() => setSectionTab("theory")}
              data-testid="tab-theory"
            >
              <BookOpen size={16} /> Теория и примеры ({lesson.examples.length})
            </button>
            <button
              className={`tab-btn ${sectionTab === "practice" ? "active" : ""}`}
              onClick={() => setSectionTab("practice")}
              data-testid="tab-practice"
            >
              <Code2 size={16} /> Практика ({lesson.stats.code} код · {lesson.stats.quiz} quiz)
            </button>
          </div>

          {sectionTab === "theory" && (
            <>
              {lesson.glossary.length > 0 && (
                <div className="card">
                  <h2 style={{ margin: "0 0 12px", fontSize: "1.08rem" }}>Ключевые термины урока</h2>
                  <div className="glossary-grid">
                    {lesson.glossary.map((g, idx) => (
                      <div key={idx} className="glossary-card">
                        <div className="glossary-term">{g.term}</div>
                        <div className="glossary-def">
                          <MarkdownBlock text={g.definition} />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {lesson.theory_sections.map((sec, idx) => (
                <div key={idx} className="card">
                  <h2 style={{ margin: "0 0 10px", fontSize: "1.12rem" }}>{sec.heading}</h2>
                  <MarkdownBlock text={sec.body} />
                </div>
              ))}

              <div className="card">
                <h2 style={{ margin: "0 0 6px", fontSize: "1.12rem" }}>Запускаемые примеры кода</h2>
                <p style={{ margin: "0 0 10px", fontSize: "0.88rem", color: "var(--ink-secondary)" }}>
                  Нажмите «Выполнить пример», чтобы запустить код в изолированной песочнице прямо на странице урока.
                </p>

                {lesson.examples.map((ex, idx) => {
                  const runState = exampleRuns[idx];
                  return (
                    <div key={idx} className="example-card">
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                        <strong>{ex.title}</strong>
                        <button
                          className="btn btn-sm btn-primary"
                          onClick={() => runExample(idx, ex.code, ex.stdin || "")}
                          disabled={runState === "loading"}
                        >
                          <Play size={14} />
                          {runState === "loading" ? "Запуск..." : "Выполнить пример"}
                        </button>
                      </div>

                      <div className="example-io">
                        <div className="io-box">
                          <div className="io-label">Input (Исходные данные{ex.stdin ? " / stdin" : ""})</div>
                          <MarkdownBlock text={ex.input_data} />
                          {ex.stdin && (
                            <pre className="mono" style={{ margin: "6px 0 0", fontSize: "0.8rem", background: "var(--surface-alt)", padding: "6px 8px", borderRadius: 6 }}>
                              {ex.stdin.trim()}
                            </pre>
                          )}
                        </div>
                        <div className="io-box">
                          <div className="io-label">Output (Ожидаемый результат)</div>
                          <pre className="mono" style={{ margin: 0, fontSize: "0.8rem", whiteSpace: "pre-wrap" }}>
                            {ex.expected_output}
                          </pre>
                        </div>
                      </div>

                      <pre className="code-block">
                        <code>{ex.code.trim()}</code>
                      </pre>

                      {runState && runState !== "loading" && (
                        <div className="output-panel" style={{ marginTop: 8 }}>
                          <div className={`output-header ${runState.ok ? "pass" : "fail"}`}>
                            <span>{runState.ok ? "Фактический вывод" : "Ошибка запуска"}</span>
                            <span className="mono" style={{ fontSize: "0.78rem" }}>
                              {runState.duration_ms} мс
                            </span>
                          </div>
                          <div className="output-body">
                            <pre className="output-pre">{runState.stdout || runState.stderr}</pre>
                          </div>
                        </div>
                      )}

                      <div style={{ marginTop: 10, fontSize: "0.88rem" }}>
                        <strong>Разбор ключевых строк:</strong>
                        <ul style={{ margin: "5px 0 0", paddingLeft: 18 }}>
                          {ex.line_breakdown.map((b, bi) => (
                            <li key={bi}>
                              <MarkdownBlock text={b} />
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  );
                })}
              </div>

              <div className="card" style={{ background: "var(--emerald-soft)", borderColor: "#a7f3d0" }}>
                <h2 style={{ margin: "0 0 6px", fontSize: "1.05rem", color: "#065f46" }}>
                  Краткие выводы и переход к практике
                </h2>
                <p style={{ margin: "0 0 12px", color: "#065f46" }}>{lesson.summary}</p>
                <button
                  className="btn btn-success"
                  onClick={() => setSectionTab("practice")}
                  data-testid="btn-go-practice"
                >
                  Перейти к практике урока <ArrowRight size={16} />
                </button>
              </div>
            </>
          )}

          {sectionTab === "practice" && (
            <div>
              <div className="task-pills">
                {lesson.tasks.map((t, idx) => {
                  const isSolved = Boolean(student.solvedTasks[t.id]);
                  return (
                    <button
                      key={t.id}
                      className={`task-pill ${activeTask?.id === t.id ? "active" : ""} ${
                        isSolved ? "solved" : ""
                      }`}
                      onClick={() => setActiveTaskId(t.id)}
                      data-testid={`select-task-${t.id}`}
                    >
                      {isSolved ? (
                        <CheckCircle2 size={15} />
                      ) : t.type === "code" ? (
                        <Code2 size={15} />
                      ) : (
                        <HelpCircle size={15} />
                      )}
                      {t.type === "code" ? `Код ${idx + 1}: ${t.title}` : `Quiz ${idx + 1}`}
                    </button>
                  );
                })}
              </div>

              {activeTask && activeTask.type === "code" && (
                <CodeTaskPanel
                  key={activeTask.id}
                  lessonId={lesson.id}
                  task={activeTask}
                  code={student.drafts[activeTask.id] ?? activeTask.starter_code}
                  solved={Boolean(student.solvedTasks[activeTask.id])}
                  hintsOpened={student.hintsOpened[activeTask.id] ?? 0}
                  onChangeCode={(next) => onUpdateDraft(activeTask.id, next)}
                  onOpenHint={(cnt) => onOpenHint(activeTask.id, cnt)}
                  onAttempt={(passed) => onRecordAttempt(activeTask.id, lesson.id, "code", passed)}
                />
              )}

              {activeTask && activeTask.type === "quiz" && (
                <QuizPanel
                  key={activeTask.id}
                  task={activeTask}
                  savedChoice={student.quizAnswers[activeTask.id]}
                  solved={Boolean(student.solvedTasks[activeTask.id])}
                  onAnswer={(choice, correct) =>
                    onSaveQuizAnswer(activeTask.id, choice, correct, lesson.id)
                  }
                />
              )}
            </div>
          )}

          <div style={{ display: "flex", justifyContent: "space-between", gap: 10, flexWrap: "wrap" }}>
            {prevLessonId ? (
              <button className="btn" onClick={() => onSelectLesson(prevLessonId)}>
                <ArrowLeft size={15} /> Предыдущий урок
              </button>
            ) : (
              <span />
            )}
            {nextLessonId && (
              <button
                className="btn btn-primary"
                onClick={() => onSelectLesson(nextLessonId)}
                data-testid="btn-next-lesson"
              >
                Следующий урок <ArrowRight size={15} />
              </button>
            )}
          </div>
        </main>
      </div>
    </div>
  );
};
