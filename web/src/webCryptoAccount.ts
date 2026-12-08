/**
 * Зашифрованный личный кабинет для автономного режима GitHub Pages (Web Crypto API: AES-256-GCM + PBKDF2-SHA256).
 *
 * Когда сайт работает с FastAPI-сервером, данные шифруются и хранятся в PostgreSQL.
 * Когда сайт открыт напрямую на статическом GitHub Pages без сервера, аккаунт, профиль,
 * черновики кода и история попыток шифруются настоящим AES-256-GCM прямо в браузере
 * ключом, выведенным из пароля пользователя (PBKDF2-SHA256, 100 000 итераций).
 */

import type {
  AccountAnalytics,
  AuthResponse,
  DbStatus,
  StudentState,
  UserProfile,
} from "./types";

const VAULT_PREFIX = "pyai_enc_vault_v1:";
const INDEX_KEY = "pyai_enc_index_v1";

interface EncryptedVaultRecord {
  emailHash: string;
  saltB64: string;
  ivB64: string;
  ciphertextB64: string;
}

interface VaultPayload {
  user: UserProfile;
  state: StudentState;
}

let activeSession: {
  emailHash: string;
  saltB64: string;
  key: CryptoKey;
  payload: VaultPayload;
} | null = null;

function b64Encode(bytes: Uint8Array): string {
  let bin = "";
  for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
  return btoa(bin);
}

function b64Decode(b64: string): Uint8Array {
  const bin = atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

async function sha256Hex(text: string): Promise<string> {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text.trim().toLowerCase()));
  return Array.from(new Uint8Array(buf))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

async function deriveKey(password: string, salt: Uint8Array): Promise<CryptoKey> {
  const keyMat = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(password),
    "PBKDF2",
    false,
    ["deriveKey"]
  );
  return crypto.subtle.deriveKey(
    { name: "PBKDF2", salt: salt as BufferSource, iterations: 100000, hash: "SHA-256" },
    keyMat,
    { name: "AES-GCM", length: 256 },
    false,
    ["encrypt", "decrypt"]
  );
}

async function encryptVault(payload: VaultPayload, key: CryptoKey, emailHash: string, saltB64: string): Promise<void> {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const plain = new TextEncoder().encode(JSON.stringify(payload));
  const ct = await crypto.subtle.encrypt({ name: "AES-GCM", iv }, key, plain);
  const rec: EncryptedVaultRecord = {
    emailHash,
    saltB64,
    ivB64: b64Encode(iv),
    ciphertextB64: b64Encode(new Uint8Array(ct)),
  };
  localStorage.setItem(VAULT_PREFIX + emailHash, JSON.stringify(rec));
  const idx = new Set<string>(JSON.parse(localStorage.getItem(INDEX_KEY) || "[]"));
  idx.add(emailHash);
  localStorage.setItem(INDEX_KEY, JSON.stringify(Array.from(idx)));
}

async function decryptVault(rec: EncryptedVaultRecord, password: string): Promise<{ key: CryptoKey; payload: VaultPayload }> {
  const salt = b64Decode(rec.saltB64);
  const iv = b64Decode(rec.ivB64);
  const ct = b64Decode(rec.ciphertextB64);
  const key = await deriveKey(password, salt);
  const plainBuf = await crypto.subtle.decrypt(
    { name: "AES-GCM", iv: iv as BufferSource },
    key,
    ct as BufferSource
  );
  const payload = JSON.parse(new TextDecoder().decode(plainBuf)) as VaultPayload;
  return { key, payload };
}

export function getBrowserEncryptedDbStatus(): DbStatus {
  return {
    connected: true,
    database: "AES-256-GCM Vault (GitHub Pages)",
    version: "Web Crypto PBKDF2-SHA256 + AES-256-GCM",
    encryption: {
      enabled: true,
      cipher: "AES-256-GCM + PBKDF2-SHA256 (100k итераций)",
      custom_env_key: true,
    },
  };
}

function computeAnalytics(state: StudentState): AccountAnalytics {
  const attempts = state.attempts || [];
  const passedAtt = attempts.filter((a) => a.passed).length;
  const solvedCode = Object.entries(state.solvedTasks).filter(([k, v]) => v && !k.includes("_q")).length;
  const solvedQuiz = Object.entries(state.solvedTasks).filter(([k, v]) => v && k.includes("_q")).length;
  const days = new Set(attempts.map((a) => a.timestamp.slice(0, 10)));
  return {
    drafts_saved: Object.keys(state.drafts || {}).length,
    solved_code: solvedCode,
    solved_quiz: solvedQuiz,
    total_hints_used: Object.values(state.hintsOpened || {}).reduce((s, n) => s + n, 0),
    total_attempts: attempts.length,
    passed_attempts: passedAtt,
    success_rate_pct: attempts.length ? Math.round((1000 * passedAtt) / attempts.length) / 10 : 0,
    active_days: days.size,
    streak_days: days.size > 0 ? 1 : 0,
  };
}

async function persistActive(): Promise<void> {
  if (!activeSession) return;
  await encryptVault(activeSession.payload, activeSession.key, activeSession.emailHash, activeSession.saltB64);
}

export const webCryptoAccount = {
  getMe(): AuthResponse {
    if (!activeSession) {
      return {
        authenticated: false,
        user: null,
        state: null,
        analytics: null,
        db: getBrowserEncryptedDbStatus(),
      };
    }
    return {
      authenticated: true,
      user: activeSession.payload.user,
      state: activeSession.payload.state,
      analytics: computeAnalytics(activeSession.payload.state),
      db: getBrowserEncryptedDbStatus(),
    };
  },

  async register(p: {
    email: string;
    password: string;
    full_name: string;
    username?: string;
    goal_track?: string;
    daily_goal_tasks?: number;
    guest_state?: StudentState | null;
  }): Promise<AuthResponse> {
    const emailHash = await sha256Hex(p.email);
    if (localStorage.getItem(VAULT_PREFIX + emailHash)) {
      throw new Error("Пользователь с таким email уже зарегистрирован в этом браузере");
    }
    const salt = crypto.getRandomValues(new Uint8Array(16));
    const saltB64 = b64Encode(salt);
    const key = await deriveKey(p.password, salt);
    const now = new Date().toISOString();
    const user: UserProfile = {
      id: Date.now(),
      email: p.email.trim().toLowerCase(),
      username: (p.username || p.email.split("@")[0]).trim(),
      full_name: p.full_name.trim(),
      bio: "",
      goal_track: p.goal_track || "Полный маршрут: Python -> ML -> LLM",
      daily_goal_tasks: p.daily_goal_tasks || 3,
      created_at: now,
      updated_at: now,
    };
    const state: StudentState = p.guest_state
      ? { ...p.guest_state }
      : { lastLessonId: "m01_l01", drafts: {}, solvedTasks: {}, quizAnswers: {}, hintsOpened: {}, attempts: [] };
    activeSession = { emailHash, saltB64, key, payload: { user, state } };
    await persistActive();
    return this.getMe();
  },

  async login(email: string, password: string): Promise<AuthResponse> {
    const emailHash = await sha256Hex(email);
    const raw = localStorage.getItem(VAULT_PREFIX + emailHash);
    if (!raw) throw new Error("Неверный email или пароль");
    const rec = JSON.parse(raw) as EncryptedVaultRecord;
    try {
      const { key, payload } = await decryptVault(rec, password);
      activeSession = { emailHash, saltB64: rec.saltB64, key, payload };
      return this.getMe();
    } catch {
      throw new Error("Неверный email или пароль");
    }
  },

  logout(): { ok: boolean } {
    activeSession = null;
    return { ok: true };
  },

  async updateProfile(p: {
    full_name: string;
    username: string;
    bio: string;
    goal_track: string;
    daily_goal_tasks: number;
  }): Promise<{ user: UserProfile; analytics: AccountAnalytics }> {
    if (!activeSession) throw new Error("Требуется вход в личный кабинет");
    activeSession.payload.user = {
      ...activeSession.payload.user,
      ...p,
      updated_at: new Date().toISOString(),
    };
    await persistActive();
    return {
      user: activeSession.payload.user,
      analytics: computeAnalytics(activeSession.payload.state),
    };
  },

  async changePassword(currentPassword: string, newPassword: string): Promise<{ ok: boolean; message: string }> {
    if (!activeSession) throw new Error("Требуется вход в личный кабинет");
    const raw = localStorage.getItem(VAULT_PREFIX + activeSession.emailHash);
    if (!raw) throw new Error("Аккаунт не найден");
    try {
      await decryptVault(JSON.parse(raw) as EncryptedVaultRecord, currentPassword);
    } catch {
      throw new Error("Неверный текущий пароль");
    }
    const newSalt = crypto.getRandomValues(new Uint8Array(16));
    const newSaltB64 = b64Encode(newSalt);
    const newKey = await deriveKey(newPassword, newSalt);
    activeSession.saltB64 = newSaltB64;
    activeSession.key = newKey;
    await persistActive();
    return { ok: true, message: "Пароль и ключ шифрования AES-256-GCM успешно обновлены" };
  },

  async saveLastLesson(lessonId: string): Promise<void> {
    if (!activeSession) return;
    activeSession.payload.state.lastLessonId = lessonId;
    await persistActive();
  },

  async saveDraft(taskId: string, code: string): Promise<void> {
    if (!activeSession) return;
    activeSession.payload.state.drafts[taskId] = code;
    await persistActive();
  },

  async saveHints(taskId: string, count: number): Promise<void> {
    if (!activeSession) return;
    activeSession.payload.state.hintsOpened[taskId] = Math.max(
      activeSession.payload.state.hintsOpened[taskId] || 0,
      count
    );
    await persistActive();
  },

  async recordAttempt(taskId: string, lessonId: string, type: "code" | "quiz", passed: boolean, quizChoice?: number): Promise<AccountAnalytics | null> {
    if (!activeSession) return null;
    const st = activeSession.payload.state;
    if (passed) st.solvedTasks[taskId] = true;
    if (quizChoice !== undefined) st.quizAnswers[taskId] = quizChoice;
    st.attempts = [
      ...st.attempts.slice(-199),
      { taskId, lessonId, type, passed, timestamp: new Date().toISOString() },
    ];
    await persistActive();
    return computeAnalytics(st);
  },

  async resetProgress(): Promise<{ ok: boolean; state: StudentState; analytics: AccountAnalytics }> {
    if (!activeSession) throw new Error("Требуется вход");
    activeSession.payload.state = {
      lastLessonId: "m01_l01",
      drafts: {},
      solvedTasks: {},
      quizAnswers: {},
      hintsOpened: {},
      attempts: [],
    };
    await persistActive();
    return {
      ok: true,
      state: activeSession.payload.state,
      analytics: computeAnalytics(activeSession.payload.state),
    };
  },
};
