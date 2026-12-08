import React, { useState } from "react";
import {
  ArrowRight,
  CheckCircle2,
  Database,
  Flame,
  KeyRound,
  LogIn,
  LogOut,
  RotateCcw,
  Save,
  User,
  UserPlus,
} from "lucide-react";
import { api } from "../api";
import type {
  AccountAnalytics,
  AuthResponse,
  CourseData,
  DbStatus,
  StudentState,
  UserProfile,
} from "../types";

const GOAL_TRACKS = [
  "Полный маршрут: Python -> ML -> LLM",
  "Python + анализ данных (pandas)",
  "Машинное обучение и PyTorch",
  "NLP (Natasha, Transformers) и RAG/LLM",
];

interface AccountViewProps {
  course: CourseData;
  user: UserProfile | null;
  analytics: AccountAnalytics | null;
  dbStatus: DbStatus | null;
  student: StudentState;
  onAuthSuccess: (res: AuthResponse) => void;
  onProfileUpdated: (user: UserProfile, analytics: AccountAnalytics) => void;
  onLogout: () => void;
  onOpenLesson: (lessonId: string) => void;
  onResetProgress: () => void;
}

export const AccountView: React.FC<AccountViewProps> = ({
  course,
  user,
  analytics,
  dbStatus,
  student,
  onAuthSuccess,
  onProfileUpdated,
  onLogout,
  onOpenLesson,
  onResetProgress,
}) => {
  const [authTab, setAuthTab] = useState<"login" | "register">("register");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [goalTrack, setGoalTrack] = useState(GOAL_TRACKS[0]);
  const [dailyGoal, setDailyGoal] = useState(3);
  const [importGuest, setImportGuest] = useState(true);
  const [authError, setAuthError] = useState<string | null>(null);
  const [authBusy, setAuthBusy] = useState(false);

  // Редактирование профиля
  const [editName, setEditName] = useState(user?.full_name || "");
  const [editUsername, setEditUsername] = useState(user?.username || "");
  const [editBio, setEditBio] = useState(user?.bio || "");
  const [editTrack, setEditTrack] = useState(user?.goal_track || GOAL_TRACKS[0]);
  const [editDailyGoal, setEditDailyGoal] = useState(user?.daily_goal_tasks || 3);
  const [profileMsg, setProfileMsg] = useState<string | null>(null);
  const [profileErr, setProfileErr] = useState<string | null>(null);
  const [savingProfile, setSavingProfile] = useState(false);

  // Смена пароля
  const [curPw, setCurPw] = useState("");
  const [newPw, setNewPw] = useState("");
  const [pwMsg, setPwMsg] = useState<string | null>(null);
  const [pwErr, setPwErr] = useState<string | null>(null);
  const [savingPw, setSavingPw] = useState(false);

  React.useEffect(() => {
    if (user) {
      setEditName(user.full_name);
      setEditUsername(user.username);
      setEditBio(user.bio);
      setEditTrack(user.goal_track);
      setEditDailyGoal(user.daily_goal_tasks);
    }
  }, [user]);

  const handleAuthSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError(null);
    setAuthBusy(true);
    try {
      if (authTab === "register") {
        const res = await api.register({
          email,
          password,
          full_name: fullName,
          goal_track: goalTrack,
          daily_goal_tasks: dailyGoal,
          guest_state: importGuest ? student : null,
        });
        onAuthSuccess(res);
      } else {
        const res = await api.login(email, password);
        onAuthSuccess(res);
      }
      setPassword("");
    } catch (err) {
      setAuthError(err instanceof Error ? err.message : String(err));
    } finally {
      setAuthBusy(false);
    }
  };

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setProfileErr(null);
    setProfileMsg(null);
    setSavingProfile(true);
    try {
      const res = await api.updateProfile({
        full_name: editName,
        username: editUsername,
        bio: editBio,
        goal_track: editTrack,
        daily_goal_tasks: editDailyGoal,
      });
      onProfileUpdated(res.user, res.analytics);
      setProfileMsg("Профиль сохранён в PostgreSQL.");
    } catch (err) {
      setProfileErr(err instanceof Error ? err.message : String(err));
    } finally {
      setSavingProfile(false);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwErr(null);
    setPwMsg(null);
    setSavingPw(true);
    try {
      const res = await api.changePassword(curPw, newPw);
      setPwMsg(res.message);
      setCurPw("");
      setNewPw("");
    } catch (err) {
      setPwErr(err instanceof Error ? err.message : String(err));
    } finally {
      setSavingPw(false);
    }
  };

  const guestSolvedCount = Object.values(student.solvedTasks).filter(Boolean).length;

  // --- ГОСТЬ: форма входа и регистрации ---
  if (!user) {
    return (
      <div className="account-auth-grid">
        <div className="card">
          <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
            <button
              className={`btn btn-sm ${authTab === "register" ? "btn-primary" : ""}`}
              onClick={() => {
                setAuthTab("register");
                setAuthError(null);
              }}
              data-testid="tab-register"
            >
              <UserPlus size={15} /> Регистрация
            </button>
            <button
              className={`btn btn-sm ${authTab === "login" ? "btn-primary" : ""}`}
              onClick={() => {
                setAuthTab("login");
                setAuthError(null);
              }}
              data-testid="tab-login"
            >
              <LogIn size={15} /> Вход
            </button>
          </div>

          <h1 style={{ margin: "0 0 6px", fontSize: "1.4rem" }}>
            {authTab === "register" ? "Создать личный кабинет" : "Вход в личный кабинет"}
          </h1>
          <p style={{ margin: "0 0 16px", color: "var(--ink-secondary)", fontSize: "0.9rem" }}>
            Профиль, черновики Python-кода, ответы quiz и история всех попыток хранятся в базе данных{" "}
            <strong>PostgreSQL</strong>.
          </p>

          <form onSubmit={handleAuthSubmit} className="form-stack">
            {authTab === "register" && (
              <label className="form-field">
                <span>Имя и фамилия</span>
                <input
                  type="text"
                  required
                  minLength={2}
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Например, Анна Соколова"
                  data-testid="input-fullname"
                />
              </label>
            )}

            <label className="form-field">
              <span>Электронная почта (Email)</span>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="student@example.com"
                data-testid="input-email"
              />
            </label>

            <label className="form-field">
              <span>Пароль {authTab === "register" ? "(минимум 6 символов)" : ""}</span>
              <input
                type="password"
                required
                minLength={authTab === "register" ? 6 : 1}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                data-testid="input-password"
              />
            </label>

            {authTab === "register" && (
              <>
                <label className="form-field">
                  <span>Цель обучения</span>
                  <select value={goalTrack} onChange={(e) => setGoalTrack(e.target.value)}>
                    {GOAL_TRACKS.map((t) => (
                      <option key={t} value={t}>
                        {t}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="form-field">
                  <span>Дневная цель (заданий в день)</span>
                  <input
                    type="number"
                    min={1}
                    max={20}
                    value={dailyGoal}
                    onChange={(e) => setDailyGoal(Number(e.target.value) || 3)}
                  />
                </label>

                {guestSolvedCount > 0 && (
                  <label style={{ display: "flex", alignItems: "center", gap: 8, fontSize: "0.86rem" }}>
                    <input
                      type="checkbox"
                      checked={importGuest}
                      onChange={(e) => setImportGuest(e.target.checked)}
                    />
                    <span>
                      Перенести текущий гостевой прогресс ({guestSolvedCount} решённых заданий) в PostgreSQL
                    </span>
                  </label>
                )}
              </>
            )}

            {authError && (
              <div className="alert-error" data-testid="auth-error">
                {authError}
              </div>
            )}

            <button
              type="submit"
              className="btn btn-primary"
              disabled={authBusy}
              data-testid="btn-auth-submit"
            >
              {authBusy
                ? "Подключение к PostgreSQL..."
                : authTab === "register"
                ? "Зарегистрироваться"
                : "Войти в кабинет"}
            </button>
          </form>
        </div>

        <div className="card" style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <Database size={20} color="var(--accent)" />
            <h2 style={{ margin: 0, fontSize: "1.1rem" }}>Хранилище PostgreSQL</h2>
          </div>

          <div
            style={{
              padding: "10px 12px",
              borderRadius: 9,
              background: dbStatus?.connected ? "var(--emerald-soft)" : "var(--red-soft)",
              color: dbStatus?.connected ? "#065f46" : "#991b1b",
              fontSize: "0.86rem",
            }}
          >
            {dbStatus?.connected ? (
              <>
                <strong>Подключено:</strong> БД <code className="mono">{dbStatus.database}</code> ·{" "}
                {dbStatus.version}
                {dbStatus.encryption?.enabled && (
                  <div style={{ marginTop: 4 }}>
                    <strong>Шифрование БД:</strong>{" "}
                    <code className="mono">{dbStatus.encryption.cipher}</code>
                  </div>
                )}
              </>
            ) : (
              <>
                <strong>Нет подключения к PostgreSQL</strong>
                {dbStatus?.error ? `: ${dbStatus.error}` : ""}
              </>
            )}
          </div>

          <ul style={{ margin: 0, paddingLeft: 18, fontSize: "0.9rem", color: "var(--ink-secondary)" }}>
            <li>
              <strong>Надёжное хранение в таблицах PostgreSQL:</strong> <code>users</code>,{" "}
              <code>sessions</code>, <code>user_progress</code>, <code>task_drafts</code>,{" "}
              <code>task_solutions</code>, <code>attempt_history</code>.
            </li>
            <li>
              <strong>Безопасные сессии:</strong> пароли хэшируются через <code>scrypt</code> с уникальной солью,
              сессии выдаются через <code>HttpOnly</code> cookie.
            </li>
            <li>
              <strong>Синхронизация между устройствами:</strong> черновики кода и прогресс доступны после
              перезагрузки и входа с любого браузера.
            </li>
            <li>
              <strong>Персональная аналитика:</strong> серия дней активности (streak), процент успешных попыток и
              дневная цель.
            </li>
          </ul>
        </div>
      </div>
    );
  }

  // --- АВТОРИЗОВАННЫЙ ПОЛЬЗОВАТЕЛЬ ---
  const initials = user.full_name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0]?.toUpperCase() || "")
    .join("");
  const totalSolved = Object.values(student.solvedTasks).filter(Boolean).length;
  const pct = course.stats.total_tasks
    ? Math.round((100 * totalSolved) / course.stats.total_tasks)
    : 0;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
      <div className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 16, flexWrap: "wrap" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <div className="avatar-circle">{initials || <User size={24} />}</div>
          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
              <h1 style={{ margin: 0, fontSize: "1.35rem" }} data-testid="account-fullname">
                {user.full_name}
              </h1>
              <span className="badge badge-emerald">
                <Database size={13} /> {dbStatus?.database || "pyai_academy"} · AES-256-GCM
              </span>
            </div>
            <div style={{ fontSize: "0.86rem", color: "var(--ink-secondary)", marginTop: 3 }}>
              <span className="mono">@{user.username}</span> · {user.email}
              {user.created_at && ` · с ${new Date(user.created_at).toLocaleDateString("ru-RU")}`}
            </div>
            <div style={{ fontSize: "0.84rem", color: "var(--accent)", marginTop: 4, fontWeight: 600 }}>
              Маршрут: {user.goal_track} · Цель: {user.daily_goal_tasks} заданий/день
            </div>
          </div>
        </div>

        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <button
            className="btn btn-primary"
            onClick={() => onOpenLesson(student.lastLessonId || "m01_l01")}
          >
            Продолжить обучение <ArrowRight size={15} />
          </button>
          <button className="btn" onClick={onLogout} data-testid="btn-logout">
            <LogOut size={15} /> Выйти
          </button>
        </div>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-label">Прогресс по курсу</div>
          <div className="stat-value">
            {totalSolved} / {course.stats.total_tasks} ({pct}%)
          </div>
          <div className="stat-sub">
            Код: {analytics?.solved_code ?? 0}/{course.stats.code_tasks} · Quiz:{" "}
            {analytics?.solved_quiz ?? 0}/{course.stats.quiz_tasks}
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Серия активности (Streak)</div>
          <div className="stat-value" style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <Flame size={22} color="#d97706" /> {analytics?.streak_days ?? 0} дн.
          </div>
          <div className="stat-sub">Всего активных дней: {analytics?.active_days ?? 0}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Точность проверок</div>
          <div className="stat-value">{analytics?.success_rate_pct ?? 0}%</div>
          <div className="stat-sub">
            Успешных попыток: {analytics?.passed_attempts ?? 0} из {analytics?.total_attempts ?? 0}
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Сохранено в PostgreSQL</div>
          <div className="stat-value">{analytics?.drafts_saved ?? 0}</div>
          <div className="stat-sub">
            Черновиков кода · Подсказок открыто: {analytics?.total_hints_used ?? 0}
          </div>
        </div>
      </div>

      <div className="account-auth-grid">
        <div className="card">
          <h2 style={{ margin: "0 0 12px", fontSize: "1.1rem" }}>Настройки профиля</h2>
          <form onSubmit={handleSaveProfile} className="form-stack">
            <label className="form-field">
              <span>Имя и фамилия</span>
              <input
                type="text"
                required
                minLength={2}
                value={editName}
                onChange={(e) => setEditName(e.target.value)}
                data-testid="edit-fullname"
              />
            </label>
            <label className="form-field">
              <span>Никнейм</span>
              <input
                type="text"
                required
                minLength={2}
                value={editUsername}
                onChange={(e) => setEditUsername(e.target.value)}
              />
            </label>
            <label className="form-field">
              <span>О себе / заметка</span>
              <textarea
                rows={3}
                value={editBio}
                onChange={(e) => setEditBio(e.target.value)}
                placeholder="Например: изучаю Python и RAG для рабочего проекта"
              />
            </label>
            <label className="form-field">
              <span>Учебный маршрут</span>
              <select value={editTrack} onChange={(e) => setEditTrack(e.target.value)}>
                {GOAL_TRACKS.map((t) => (
                  <option key={t} value={t}>
                    {t}
                  </option>
                ))}
              </select>
            </label>
            <label className="form-field">
              <span>Дневная цель (заданий в день)</span>
              <input
                type="number"
                min={1}
                max={20}
                value={editDailyGoal}
                onChange={(e) => setEditDailyGoal(Number(e.target.value) || 3)}
              />
            </label>

            {profileMsg && (
              <div className="alert-ok">
                <CheckCircle2 size={15} /> {profileMsg}
              </div>
            )}
            {profileErr && <div className="alert-error">{profileErr}</div>}

            <button type="submit" className="btn btn-primary" disabled={savingProfile} data-testid="btn-save-profile">
              <Save size={15} /> {savingProfile ? "Сохранение..." : "Сохранить в PostgreSQL"}
            </button>
          </form>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div className="card">
            <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12 }}>
              <KeyRound size={18} color="var(--accent)" />
              <h2 style={{ margin: 0, fontSize: "1.1rem" }}>Смена пароля</h2>
            </div>
            <form onSubmit={handleChangePassword} className="form-stack">
              <label className="form-field">
                <span>Текущий пароль</span>
                <input
                  type="password"
                  required
                  value={curPw}
                  onChange={(e) => setCurPw(e.target.value)}
                />
              </label>
              <label className="form-field">
                <span>Новый пароль (минимум 6 символов)</span>
                <input
                  type="password"
                  required
                  minLength={6}
                  value={newPw}
                  onChange={(e) => setNewPw(e.target.value)}
                />
              </label>
              {pwMsg && (
                <div className="alert-ok">
                  <CheckCircle2 size={15} /> {pwMsg}
                </div>
              )}
              {pwErr && <div className="alert-error">{pwErr}</div>}
              <button type="submit" className="btn" disabled={savingPw}>
                {savingPw ? "Обновление..." : "Обновить пароль"}
              </button>
            </form>
          </div>

          <div className="card">
            <h2 style={{ margin: "0 0 8px", fontSize: "1.05rem" }}>Управление данными аккаунта</h2>
            <p style={{ margin: "0 0 12px", fontSize: "0.86rem", color: "var(--ink-secondary)" }}>
              Все ваши черновики и история попыток синхронизируются с PostgreSQL автоматически.
              Если хотите пройти курс заново, вы можете очистить прогресс этого аккаунта в БД.
            </p>
            <button
              className="btn btn-sm"
              onClick={() => {
                if (window.confirm("Удалить весь прогресс и черновики этого аккаунта в PostgreSQL?")) {
                  onResetProgress();
                }
              }}
            >
              <RotateCcw size={14} /> Сбросить прогресс в PostgreSQL
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
