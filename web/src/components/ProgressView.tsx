import React from "react";
import { ArrowRight, CheckCircle2, RotateCcw, XCircle } from "lucide-react";
import type { CourseData, StudentState } from "../types";

interface ProgressViewProps {
  course: CourseData;
  student: StudentState;
  onOpenLesson: (lessonId: string) => void;
  onResetProgress: () => void;
}

export const ProgressView: React.FC<ProgressViewProps> = ({
  course,
  student,
  onOpenLesson,
  onResetProgress,
}) => {
  const allCodeIds: string[] = [];
  const allQuizIds: string[] = [];
  const lessonNames: Record<string, string> = {};

  for (const mod of course.modules) {
    for (const l of mod.lessons) {
      lessonNames[l.id] = l.title;
      for (const tid of l.task_ids) {
        if (l.task_types[tid] === "code") allCodeIds.push(tid);
        else allQuizIds.push(tid);
      }
    }
  }

  const solvedCode = allCodeIds.filter((id) => student.solvedTasks[id]).length;
  const solvedQuiz = allQuizIds.filter((id) => student.solvedTasks[id]).length;
  const totalSolved = solvedCode + solvedQuiz;
  const totalTasks = course.stats.total_tasks;
  const pct = totalTasks ? Math.round((100 * totalSolved) / totalTasks) : 0;

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, flexWrap: "wrap", marginBottom: 18 }}>
        <div>
          <h1 style={{ margin: "0 0 4px", fontSize: "1.55rem" }}>Прогресс обучения</h1>
          <p style={{ margin: 0, color: "var(--ink-secondary)" }}>
            Все черновики кода, попытки, ответы quiz и последний открытый урок сохраняются автоматически в браузере.
          </p>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          {student.lastLessonId && (
            <button className="btn btn-primary" onClick={() => onOpenLesson(student.lastLessonId!)}>
              Открыть последний урок <ArrowRight size={15} />
            </button>
          )}
          <button
            className="btn btn-sm"
            onClick={() => {
              if (window.confirm("Сбросить весь прогресс и черновики кода?")) {
                onResetProgress();
              }
            }}
          >
            <RotateCcw size={14} /> Сбросить прогресс
          </button>
        </div>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-label">Общий прогресс курса</div>
          <div className="stat-value" data-testid="progress-total">
            {totalSolved} / {totalTasks} ({pct}%)
          </div>
          <div className="stat-sub">Все обязательные проверяемые задания</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Практика с кодом (80%)</div>
          <div className="stat-value">
            {solvedCode} / {course.stats.code_tasks}
          </div>
          <div className="stat-sub">Исполняемый Python-код + открытые и скрытые тесты</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Вопросы Quiz (20%)</div>
          <div className="stat-value">
            {solvedQuiz} / {course.stats.quiz_tasks}
          </div>
          <div className="stat-sub">Понимание, прогноз результата и поиск ошибок</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Последний открытый урок</div>
          <div className="stat-value" style={{ fontSize: "1rem", marginTop: 6 }}>
            {student.lastLessonId ? lessonNames[student.lastLessonId] || student.lastLessonId : "Ещё не начат"}
          </div>
          <div className="stat-sub">Всего попыток: {student.attempts.length}</div>
        </div>
      </div>

      <div className="card" style={{ marginBottom: 20 }}>
        <h2 style={{ margin: "0 0 12px", fontSize: "1.1rem" }}>Прогресс по модулям (баланс 80/20 в каждом)</h2>
        <div className="md-table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Модуль</th>
                <th>Код (80%)</th>
                <th>Quiz (20%)</th>
                <th>Выполнено</th>
                <th>Перейти</th>
              </tr>
            </thead>
            <tbody>
              {course.modules.map((mod) => {
                const mCodeIds = mod.lessons.flatMap((l) =>
                  l.task_ids.filter((id) => l.task_types[id] === "code")
                );
                const mQuizIds = mod.lessons.flatMap((l) =>
                  l.task_ids.filter((id) => l.task_types[id] === "quiz")
                );
                const sCode = mCodeIds.filter((id) => student.solvedTasks[id]).length;
                const sQuiz = mQuizIds.filter((id) => student.solvedTasks[id]).length;
                return (
                  <tr key={mod.id}>
                    <td>
                      <strong>M{mod.order}. {mod.title}</strong>
                    </td>
                    <td>
                      {sCode} / {mod.stats.code}
                    </td>
                    <td>
                      {sQuiz} / {mod.stats.quiz}
                    </td>
                    <td>
                      <strong>
                        {sCode + sQuiz} / {mod.stats.total}
                      </strong>
                    </td>
                    <td>
                      <button
                        className="btn btn-sm"
                        onClick={() => onOpenLesson(mod.lessons[0].id)}
                      >
                        Открыть
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <h2 style={{ margin: "0 0 12px", fontSize: "1.1rem" }}>Журнал последних попыток</h2>
        {student.attempts.length === 0 ? (
          <p style={{ margin: 0, color: "var(--ink-muted)" }}>
            Пока нет зафиксированных попыток. Откройте первый урок и нажмите «Проверить».
          </p>
        ) : (
          <div className="md-table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Время</th>
                  <th>Урок</th>
                  <th>Задание</th>
                  <th>Тип</th>
                  <th>Результат</th>
                </tr>
              </thead>
              <tbody>
                {[...student.attempts].reverse().slice(0, 20).map((att, idx) => (
                  <tr key={idx}>
                    <td className="mono" style={{ fontSize: "0.8rem" }}>
                      {new Date(att.timestamp).toLocaleString("ru-RU")}
                    </td>
                    <td>{lessonNames[att.lessonId] || att.lessonId}</td>
                    <td className="mono">{att.taskId}</td>
                    <td>{att.type === "code" ? "Код" : "Quiz"}</td>
                    <td>
                      {att.passed ? (
                        <span className="badge badge-emerald">
                          <CheckCircle2 size={13} /> Пройдено
                        </span>
                      ) : (
                        <span className="badge badge-red">
                          <XCircle size={13} /> Ошибка
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
