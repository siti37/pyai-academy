import type { StudentState } from "./types";

const STORAGE_KEY = "pyai_academy_student_v1";

export const EMPTY_STATE: StudentState = {
  lastLessonId: null,
  drafts: {},
  solvedTasks: {},
  quizAnswers: {},
  hintsOpened: {},
  attempts: [],
};

export function loadStudentState(): StudentState {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return { ...EMPTY_STATE };
    const parsed = JSON.parse(raw) as Partial<StudentState>;
    return {
      lastLessonId: parsed.lastLessonId ?? null,
      drafts: parsed.drafts ?? {},
      solvedTasks: parsed.solvedTasks ?? {},
      quizAnswers: parsed.quizAnswers ?? {},
      hintsOpened: parsed.hintsOpened ?? {},
      attempts: Array.isArray(parsed.attempts) ? parsed.attempts.slice(-200) : [],
    };
  } catch {
    return { ...EMPTY_STATE };
  }
}

export function saveStudentState(state: StudentState): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    // ignore quota errors
  }
}
