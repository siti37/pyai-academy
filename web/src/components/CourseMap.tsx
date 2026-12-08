import React from "react";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Code2,
  HelpCircle,
  Sparkles,
} from "lucide-react";
import type { CourseData, StudentState } from "../types";

interface CourseMapProps {
  course: CourseData;
  student: StudentState;
  onOpenLesson: (lessonId: string) => void;
  onOpenCoverage: () => void;
}

export const CourseMap: React.FC<CourseMapProps> = ({
  course,
  student,
  onOpenLesson,
  onOpenCoverage,
}) => {
  const resumeLessonId = student.lastLessonId || course.modules[0]?.lessons[0]?.id;
  const solvedCount = Object.values(student.solvedTasks).filter(Boolean).length;

  return (
    <div>
      <section className="hero">
        <h1>{course.title}</h1>
        <p>{course.subtitle}</p>
        <div className="hero-metrics">
          <div className="hero-pill">
            <BookOpen size={16} />
            <span>
              <strong>{course.stats.modules}</strong> модулей · <strong>{course.stats.lessons}</strong> уроков
            </span>
          </div>
          <div className="hero-pill" data-testid="ratio-banner">
            <Code2 size={16} />
            <span>
              Практика <strong>80 / 20</strong>: {course.stats.code_tasks} код ({course.stats.code_pct}%) ·{" "}
              {course.stats.quiz_tasks} quiz ({course.stats.quiz_pct}%)
            </span>
          </div>
          <div className="hero-pill">
            <CheckCircle2 size={16} />
            <span>
              Решено: <strong>{solvedCount}</strong> / {course.stats.total_tasks}
            </span>
          </div>
        </div>
        <div className="hero-actions">
          {resumeLessonId && (
            <button
              className="btn btn-hero-light"
              onClick={() => onOpenLesson(resumeLessonId)}
              data-testid="btn-start-resume"
            >
              {student.lastLessonId ? "Продолжить обучение" : "Начать с урока 1.1"}
              <ArrowRight size={16} />
            </button>
          )}
          <button className="btn btn-hero-ghost" onClick={onOpenCoverage}>
            Таблица покрытия 2 PDF ({course.coverage_rows.length} разделов)
          </button>
        </div>
      </section>

      <div className="edu-banner" style={{ marginBottom: 20 }}>
        <Sparkles size={18} style={{ flexShrink: 0, marginTop: 2 }} />
        <div>
          <strong>Учебный режим без платных ключей:</strong> {course.environment.edu_llm_mode_description}
        </div>
      </div>

      <div className="module-grid">
        {course.modules.map((mod) => {
          const modTaskIds = mod.lessons.flatMap((l) => l.task_ids);
          const modSolved = modTaskIds.filter((id) => student.solvedTasks[id]).length;
          return (
            <article key={mod.id} className="card">
              <div className="module-card-header">
                <div>
                  <div className="module-num">Модуль {mod.order}</div>
                  <h2>{mod.title}</h2>
                </div>
                <span className="badge badge-blue">{mod.badge}</span>
              </div>

              <p className="module-desc">{mod.description}</p>

              <div className="module-meta">
                <span className="badge badge-emerald">
                  <Code2 size={13} /> {mod.stats.code} код ({mod.stats.code_pct}%)
                </span>
                <span className="badge badge-purple">
                  <HelpCircle size={13} /> {mod.stats.quiz} quiz ({mod.stats.quiz_pct}%)
                </span>
                <span className="badge badge-slate">
                  Выполнено: {modSolved}/{mod.stats.total}
                </span>
                {mod.prerequisites.length > 0 && (
                  <span className="badge badge-slate">
                    База: {mod.prerequisites.map((p) => p.toUpperCase()).join(", ")}
                  </span>
                )}
              </div>

              <div className="module-meta" style={{ marginBottom: 12 }}>
                {mod.library_versions.map((lib) => (
                  <span key={lib} className="badge badge-slate mono">
                    {lib}
                  </span>
                ))}
              </div>

              <div className="lesson-list">
                {mod.lessons.map((lesson) => {
                  const lSolved = lesson.task_ids.filter((id) => student.solvedTasks[id]).length;
                  const allDone = lSolved === lesson.stats.total && lesson.stats.total > 0;
                  return (
                    <button
                      key={lesson.id}
                      className="lesson-row"
                      onClick={() => onOpenLesson(lesson.id)}
                      data-testid={`open-lesson-${lesson.id}`}
                    >
                      <div>
                        <div className="lesson-row-title">
                          {allDone && <CheckCircle2 size={15} color="#059669" />}
                          <span>{lesson.title}</span>
                          {lesson.is_advanced && (
                            <span className="badge badge-amber">Продвинутый</span>
                          )}
                          {lesson.edu_llm_mode && (
                            <span className="badge badge-purple">Учебный LLM</span>
                          )}
                        </div>
                        <div className="lesson-row-sub">
                          {lesson.subtitle} · ~{lesson.duration_min} мин
                        </div>
                      </div>
                      <span className="badge badge-slate">
                        {lSolved}/{lesson.stats.total}
                      </span>
                    </button>
                  );
                })}
              </div>
            </article>
          );
        })}
      </div>
    </div>
  );
};
