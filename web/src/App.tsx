import React, { useEffect, useRef, useState } from "react";
import { BarChart3, BookOpen, FileCheck2, Map, User } from "lucide-react";
import { api } from "./api";
import { AccountView } from "./components/AccountView";
import { CourseMap } from "./components/CourseMap";
import { CoverageView } from "./components/CoverageView";
import { LessonView } from "./components/LessonView";
import { ProgressView } from "./components/ProgressView";
import { EMPTY_STATE, loadStudentState, saveStudentState } from "./storage";
import type {
  AccountAnalytics,
  AuthResponse,
  CourseData,
  DbStatus,
  StudentState,
  UserProfile,
} from "./types";

type PageView = "map" | "lesson" | "progress" | "coverage" | "account";

export const App: React.FC = () => {
  const [course, setCourse] = useState<CourseData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [view, setView] = useState<PageView>("map");
  const [student, setStudent] = useState<StudentState>(() => loadStudentState());
  const [activeLessonId, setActiveLessonId] = useState<string>(
    () => loadStudentState().lastLessonId || "m01_l01"
  );
  const [user, setUser] = useState<UserProfile | null>(null);
  const [analytics, setAnalytics] = useState<AccountAnalytics | null>(null);
  const [dbStatus, setDbStatus] = useState<DbStatus | null>(null);
  const draftTimersRef = useRef<Record<string, number>>({});

  useEffect(() => {
    api
      .getCourse()
      .then((c) => {
        setCourse(c);
        if (!student.lastLessonId && c.modules[0]?.lessons[0]) {
          setActiveLessonId(c.modules[0].lessons[0].id);
        }
      })
      .catch((e) => setError(String(e)));

    api
      .getMe()
      .then((res) => {
        setDbStatus(res.db);
        if (res.authenticated && res.user) {
          setUser(res.user);
          setAnalytics(res.analytics);
          if (res.state) {
            setStudent(res.state);
            if (res.state.lastLessonId) {
              setActiveLessonId(res.state.lastLessonId);
            }
          }
        }
      })
      .catch(() => {
        // Гостевой режим при недоступности /api/auth/me
      });
  }, []);

  useEffect(() => {
    if (!user) {
      saveStudentState(student);
    }
  }, [student, user]);

  const refreshAnalytics = () => {
    if (!user) return;
    api
      .getMe()
      .then((res) => {
        if (res.authenticated) {
          setAnalytics(res.analytics);
          setDbStatus(res.db);
        }
      })
      .catch(() => {});
  };

  const openLesson = (lessonId: string) => {
    setActiveLessonId(lessonId);
    setView("lesson");
    setStudent((prev) => ({ ...prev, lastLessonId: lessonId }));
    if (user) {
      api.saveLastLesson(lessonId).catch(() => {});
    }
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const updateDraft = (taskId: string, code: string) => {
    setStudent((prev) => ({
      ...prev,
      drafts: { ...prev.drafts, [taskId]: code },
    }));
    if (user) {
      const prevTimer = draftTimersRef.current[taskId];
      if (prevTimer) window.clearTimeout(prevTimer);
      draftTimersRef.current[taskId] = window.setTimeout(() => {
        api.saveDraft(taskId, code).catch(() => {});
      }, 600);
    }
  };

  const openHint = (taskId: string, count: number) => {
    setStudent((prev) => ({
      ...prev,
      hintsOpened: { ...prev.hintsOpened, [taskId]: count },
    }));
    if (user) {
      api.saveHints(taskId, count).then(refreshAnalytics).catch(() => {});
    }
  };

  const recordAttempt = (
    taskId: string,
    lessonId: string,
    type: "code" | "quiz",
    passed: boolean
  ) => {
    setStudent((prev) => ({
      ...prev,
      solvedTasks: passed ? { ...prev.solvedTasks, [taskId]: true } : prev.solvedTasks,
      attempts: [
        ...prev.attempts.slice(-199),
        { taskId, lessonId, type, passed, timestamp: new Date().toISOString() },
      ],
    }));
    if (user) {
      refreshAnalytics();
    }
  };

  const saveQuizAnswer = (
    taskId: string,
    choiceIndex: number,
    isCorrect: boolean,
    lessonId: string
  ) => {
    setStudent((prev) => ({
      ...prev,
      quizAnswers: { ...prev.quizAnswers, [taskId]: choiceIndex },
      solvedTasks: isCorrect ? { ...prev.solvedTasks, [taskId]: true } : prev.solvedTasks,
      attempts: [
        ...prev.attempts.slice(-199),
        { taskId, lessonId, type: "quiz", passed: isCorrect, timestamp: new Date().toISOString() },
      ],
    }));
    if (user) {
      api
        .saveQuizAnswer({
          task_id: taskId,
          lesson_id: lessonId,
          choice_index: choiceIndex,
          is_correct: isCorrect,
        })
        .then((res) => setAnalytics(res.analytics))
        .catch(() => {});
    }
  };

  const handleAuthSuccess = (res: AuthResponse) => {
    setUser(res.user);
    setAnalytics(res.analytics);
    setDbStatus(res.db);
    if (res.state) {
      setStudent(res.state);
      if (res.state.lastLessonId) {
        setActiveLessonId(res.state.lastLessonId);
      }
    }
  };

  const handleLogout = async () => {
    try {
      await api.logout();
    } catch {
      // ignore
    }
    setUser(null);
    setAnalytics(null);
    const local = loadStudentState();
    setStudent(local);
    setActiveLessonId(local.lastLessonId || "m01_l01");
  };

  const resetProgress = async () => {
    if (user) {
      try {
        const res = await api.resetProgress();
        setStudent(res.state);
        setAnalytics(res.analytics);
        setActiveLessonId("m01_l01");
        return;
      } catch {
        // fallback
      }
    }
    setStudent({ ...EMPTY_STATE });
  };

  const solvedCount = Object.values(student.solvedTasks).filter(Boolean).length;
  const totalTasks = course?.stats.total_tasks ?? 0;
  const pct = totalTasks ? Math.round((100 * solvedCount) / totalTasks) : 0;

  return (
    <div>
      <header className="topbar">
        <div className="topbar-inner">
          <button className="brand" onClick={() => setView("map")}>
            <span className="brand-mark">Py</span>
            <span>Питон и ИИ</span>
          </button>

          <nav className="nav-tabs" aria-label="Основная навигация">
            <button
              className={`nav-btn ${view === "map" ? "active" : ""}`}
              onClick={() => setView("map")}
              data-testid="nav-map"
            >
              <Map size={16} /> Карта курса
            </button>
            <button
              className={`nav-btn ${view === "lesson" ? "active" : ""}`}
              onClick={() => openLesson(activeLessonId)}
              data-testid="nav-lesson"
            >
              <BookOpen size={16} /> Урок
            </button>
            <button
              className={`nav-btn ${view === "progress" ? "active" : ""}`}
              onClick={() => setView("progress")}
              data-testid="nav-progress"
            >
              <BarChart3 size={16} /> Прогресс
            </button>
            <button
              className={`nav-btn ${view === "coverage" ? "active" : ""}`}
              onClick={() => setView("coverage")}
              data-testid="nav-coverage"
            >
              <FileCheck2 size={16} /> Покрытие PDF
            </button>
            <button
              className={`nav-btn ${view === "account" ? "active" : ""}`}
              onClick={() => setView("account")}
              data-testid="nav-account"
            >
              <User size={16} /> {user ? user.username : "Личный кабинет"}
            </button>
          </nav>

          <div className="header-progress">
            <span>
              {solvedCount}/{totalTasks} ({pct}%)
            </span>
            <div className="mini-bar">
              <div className="mini-bar-fill" style={{ width: `${pct}%` }} />
            </div>
          </div>
        </div>
      </header>

      <main className="page">
        {error && <div className="card">Ошибка загрузки курса: {error}</div>}
        {!course && !error && <div className="card">Загрузка интерактивного курса...</div>}

        {course && view === "map" && (
          <CourseMap
            course={course}
            student={student}
            onOpenLesson={openLesson}
            onOpenCoverage={() => setView("coverage")}
          />
        )}

        {course && view === "lesson" && (
          <LessonView
            course={course}
            lessonId={activeLessonId}
            student={student}
            onSelectLesson={openLesson}
            onUpdateDraft={updateDraft}
            onOpenHint={openHint}
            onRecordAttempt={recordAttempt}
            onSaveQuizAnswer={saveQuizAnswer}
          />
        )}

        {course && view === "progress" && (
          <ProgressView
            course={course}
            student={student}
            onOpenLesson={openLesson}
            onResetProgress={resetProgress}
          />
        )}

        {course && view === "coverage" && <CoverageView course={course} />}

        {course && view === "account" && (
          <AccountView
            course={course}
            user={user}
            analytics={analytics}
            dbStatus={dbStatus}
            student={student}
            onAuthSuccess={handleAuthSuccess}
            onProfileUpdated={(u, a) => {
              setUser(u);
              setAnalytics(a);
            }}
            onLogout={handleLogout}
            onOpenLesson={openLesson}
            onResetProgress={resetProgress}
          />
        )}
      </main>
    </div>
  );
};
