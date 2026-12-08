import { checkInBrowserPython, runInBrowserPython } from "./pyodideRunner";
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
import { webCryptoAccount } from "./webCryptoAccount";

const CONFIGURED_API_BASE =
  (typeof window !== "undefined" && (window as any).__PYAI_API_BASE__) || "";

let modePromise: Promise<"server" | "static"> | null = null;

async function detectMode(): Promise<"server" | "static"> {
  if (modePromise) return modePromise;
  modePromise = (async () => {
    try {
      const resp = await fetch(`${CONFIGURED_API_BASE}/api/health`, {
        credentials: "include",
      });
      if (resp.ok) {
        const ct = resp.headers.get("content-type") || "";
        if (ct.includes("application/json")) return "server";
      }
    } catch {
      // Static GitHub Pages mode
    }
    return "static";
  })();
  return modePromise;
}

async function fetchJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${CONFIGURED_API_BASE}${url}`, {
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

async function fetchStaticJson<T>(relPath: string): Promise<T> {
  const res = await fetch(`./static-api/${relPath}`);
  if (!res.ok) throw new Error(`Не удалось загрузить ${relPath} (HTTP ${res.status})`);
  return res.json() as Promise<T>;
}

export const api = {
  getCourse: async (): Promise<CourseData> => {
    if ((await detectMode()) === "static") {
      return fetchStaticJson<CourseData>("course.json");
    }
    return fetchJson<CourseData>("/api/course");
  },

  getLesson: async (lessonId: string): Promise<LessonResponse> => {
    if ((await detectMode()) === "static") {
      return fetchStaticJson<LessonResponse>(`lessons/${encodeURIComponent(lessonId)}.json`);
    }
    return fetchJson<LessonResponse>(`/api/lessons/${encodeURIComponent(lessonId)}`);
  },

  runCode: async (code: string, stdin = ""): Promise<RunResult> => {
    if ((await detectMode()) === "static") {
      return runInBrowserPython(code, stdin);
    }
    return fetchJson<RunResult>("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code, stdin }),
    });
  },

  checkTask: async (taskId: string, code: string): Promise<CheckResult> => {
    if ((await detectMode()) === "static") {
      const res = await checkInBrowserPython(taskId, code);
      await webCryptoAccount.saveDraft(taskId, code);
      await webCryptoAccount.recordAttempt(taskId, taskId.split("_")[0] + "_l01", "code", res.passed);
      return res;
    }
    return fetchJson<CheckResult>("/api/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ task_id: taskId, code }),
    });
  },

  getSolution: async (taskId: string): Promise<SolutionResponse> => {
    if ((await detectMode()) === "static") {
      return fetchStaticJson<SolutionResponse>(`solutions/${encodeURIComponent(taskId)}.json`);
    }
    return fetchJson<SolutionResponse>(`/api/solution/${encodeURIComponent(taskId)}`);
  },

  // Аутентификация и Личный кабинет (зашифрованный PostgreSQL на сервере / AES-256-GCM Vault на GitHub Pages)
  getMe: async (): Promise<AuthResponse> => {
    if ((await detectMode()) === "static") {
      return webCryptoAccount.getMe();
    }
    return fetchJson<AuthResponse>("/api/auth/me");
  },

  register: async (payload: {
    email: string;
    password: string;
    full_name: string;
    username?: string;
    goal_track?: string;
    daily_goal_tasks?: number;
    guest_state?: StudentState | null;
  }): Promise<AuthResponse> => {
    if ((await detectMode()) === "static") {
      return webCryptoAccount.register(payload);
    }
    return fetchJson<AuthResponse>("/api/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  },

  login: async (email: string, password: string): Promise<AuthResponse> => {
    if ((await detectMode()) === "static") {
      return webCryptoAccount.login(email, password);
    }
    return fetchJson<AuthResponse>("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
  },

  logout: async (): Promise<{ ok: boolean }> => {
    if ((await detectMode()) === "static") {
      return webCryptoAccount.logout();
    }
    return fetchJson<{ ok: boolean }>("/api/auth/logout", {
      method: "POST",
    });
  },

  updateProfile: async (payload: {
    full_name: string;
    username: string;
    bio: string;
    goal_track: string;
    daily_goal_tasks: number;
  }): Promise<{ user: UserProfile; analytics: AccountAnalytics }> => {
    if ((await detectMode()) === "static") {
      return webCryptoAccount.updateProfile(payload);
    }
    return fetchJson<{ user: UserProfile; analytics: AccountAnalytics }>("/api/account/profile", {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  },

  changePassword: async (
    current_password: string,
    new_password: string
  ): Promise<{ ok: boolean; message: string }> => {
    if ((await detectMode()) === "static") {
      return webCryptoAccount.changePassword(current_password, new_password);
    }
    return fetchJson<{ ok: boolean; message: string }>("/api/account/password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ current_password, new_password }),
    });
  },

  saveLastLesson: async (lesson_id: string): Promise<{ ok: boolean }> => {
    if ((await detectMode()) === "static") {
      await webCryptoAccount.saveLastLesson(lesson_id);
      return { ok: true };
    }
    return fetchJson<{ ok: boolean }>("/api/account/last-lesson", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lesson_id }),
    });
  },

  saveDraft: async (task_id: string, code: string): Promise<{ ok: boolean }> => {
    if ((await detectMode()) === "static") {
      await webCryptoAccount.saveDraft(task_id, code);
      return { ok: true };
    }
    return fetchJson<{ ok: boolean }>("/api/account/draft", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ task_id, code }),
    });
  },

  saveHints: async (task_id: string, hints_opened: number): Promise<{ ok: boolean }> => {
    if ((await detectMode()) === "static") {
      await webCryptoAccount.saveHints(task_id, hints_opened);
      return { ok: true };
    }
    return fetchJson<{ ok: boolean }>("/api/account/hints", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ task_id, hints_opened }),
    });
  },

  saveQuizAnswer: async (payload: {
    task_id: string;
    lesson_id: string;
    choice_index: number;
    is_correct: boolean;
  }): Promise<{ ok: boolean; analytics: AccountAnalytics }> => {
    if ((await detectMode()) === "static") {
      const a = await webCryptoAccount.recordAttempt(
        payload.task_id,
        payload.lesson_id,
        "quiz",
        payload.is_correct,
        payload.choice_index
      );
      return { ok: true, analytics: a! };
    }
    return fetchJson<{ ok: boolean; analytics: AccountAnalytics }>("/api/account/quiz-answer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  },

  resetProgress: async (): Promise<{
    ok: boolean;
    state: StudentState;
    analytics: AccountAnalytics;
  }> => {
    if ((await detectMode()) === "static") {
      return webCryptoAccount.resetProgress();
    }
    return fetchJson<{ ok: boolean; state: StudentState; analytics: AccountAnalytics }>(
      "/api/account/progress",
      { method: "DELETE" }
    );
  },
};
