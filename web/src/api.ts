import type {
  AccountAnalytics,
  AuthResponse,
  CheckResult,
  CourseData,
  LessonResponse,
  RunResult,
  SolutionResponse,
  StudentState,
  UserProfile,
} from "./types";

async function fetchJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    credentials: "include",
    ...init,
  });
  if (!res.ok) {
    let msg = `HTTP ${res.status}`;
    try {
      const errJson = await res.json();
      if (errJson?.detail) msg = String(errJson.detail);
    } catch {
      const txt = await res.text();
      if (txt) msg = txt;
    }
    throw new Error(msg);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getCourse: () => fetchJson<CourseData>("/api/course"),
  getLesson: (lessonId: string) =>
    fetchJson<LessonResponse>(`/api/lessons/${encodeURIComponent(lessonId)}`),
  runCode: (code: string, stdin = "") =>
    fetchJson<RunResult>("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code, stdin }),
    }),
  checkTask: (taskId: string, code: string) =>
    fetchJson<CheckResult>("/api/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ task_id: taskId, code }),
    }),
  getSolution: (taskId: string) =>
    fetchJson<SolutionResponse>(`/api/solution/${encodeURIComponent(taskId)}`),

  // Аутентификация и Личный кабинет (PostgreSQL)
  getMe: () => fetchJson<AuthResponse>("/api/auth/me"),
  register: (payload: {
    email: string;
    password: string;
    full_name: string;
    username?: string;
    goal_track?: string;
    daily_goal_tasks?: number;
    guest_state?: StudentState | null;
  }) =>
    fetchJson<AuthResponse>("/api/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  login: (email: string, password: string) =>
    fetchJson<AuthResponse>("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    }),
  logout: () =>
    fetchJson<{ ok: boolean }>("/api/auth/logout", {
      method: "POST",
    }),
  updateProfile: (payload: {
    full_name: string;
    username: string;
    bio: string;
    goal_track: string;
    daily_goal_tasks: number;
  }) =>
    fetchJson<{ user: UserProfile; analytics: AccountAnalytics }>("/api/account/profile", {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  changePassword: (current_password: string, new_password: string) =>
    fetchJson<{ ok: boolean; message: string }>("/api/account/password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ current_password, new_password }),
    }),
  saveLastLesson: (lesson_id: string) =>
    fetchJson<{ ok: boolean }>("/api/account/last-lesson", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lesson_id }),
    }),
  saveDraft: (task_id: string, code: string) =>
    fetchJson<{ ok: boolean }>("/api/account/draft", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ task_id, code }),
    }),
  saveHints: (task_id: string, hints_opened: number) =>
    fetchJson<{ ok: boolean }>("/api/account/hints", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ task_id, hints_opened }),
    }),
  saveQuizAnswer: (payload: {
    task_id: string;
    lesson_id: string;
    choice_index: number;
    is_correct: boolean;
  }) =>
    fetchJson<{ ok: boolean; analytics: AccountAnalytics }>("/api/account/quiz-answer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  resetProgress: () =>
    fetchJson<{ ok: boolean; state: StudentState; analytics: AccountAnalytics }>(
      "/api/account/progress",
      { method: "DELETE" }
    ),
};
