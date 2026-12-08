export interface ModuleStats {
  code: number;
  quiz: number;
  total: number;
  code_pct: number;
  quiz_pct: number;
}

export interface LessonSummary {
  id: string;
  title: string;
  subtitle: string;
  duration_min: number;
  is_advanced: boolean;
  prerequisites: string[];
  edu_llm_mode: boolean;
  stats: { code: number; quiz: number; total: number };
  task_ids: string[];
  task_types: Record<string, "code" | "quiz">;
}

export interface ModuleSummary {
  id: string;
  order: number;
  title: string;
  short_title: string;
  description: string;
  badge: string;
  prerequisites: string[];
  library_versions: string[];
  stats: ModuleStats;
  lessons: LessonSummary[];
}

export interface PdfSource {
  id: string;
  filename: string;
  title: string;
  author: string;
  edition: string;
  pdf_pages: number;
  page_note: string;
  ocr_note: string;
}

export interface CoverageRow {
  file: string;
  section: string;
  pages: string;
  lessons_tasks: string;
  status: string;
}

export interface CourseData {
  title: string;
  subtitle: string;
  stats: {
    modules: number;
    lessons: number;
    code_tasks: number;
    quiz_tasks: number;
    total_tasks: number;
    code_pct: number;
    quiz_pct: number;
  };
  modules: ModuleSummary[];
  pdf_sources: PdfSource[];
  coverage_rows: CoverageRow[];
  environment: {
    python: string;
    edu_llm_mode_description: string;
  };
}

export interface SampleCase {
  input: string;
  output: string;
  explanation: string;
}

export interface CodeTask {
  id: string;
  type: "code";
  title: string;
  prompt: string;
  input_description: string;
  output_description: string;
  expected_example: string;
  sample_cases: SampleCase[];
  default_stdin: string;
  starter_code: string;
  hints: string[];
  public_tests: string;
  has_hidden_tests: boolean;
}

export interface QuizTask {
  id: string;
  type: "quiz";
  quiz_kind: "choice" | "predict" | "bugfix";
  question: string;
  code_snippet: string | null;
  options: string[];
  correct_index: number;
  explanation: string;
}

export type LessonTask = CodeTask | QuizTask;

export interface LessonExample {
  title: string;
  input_data: string;
  stdin?: string;
  code: string;
  expected_output: string;
  line_breakdown: string[];
}

export interface LessonDetail {
  id: string;
  title: string;
  subtitle: string;
  duration_min: number;
  is_advanced: boolean;
  prerequisites: string[];
  edu_llm_mode: boolean;
  goal: string;
  sources: string[];
  glossary: { term: string; definition: string }[];
  theory_sections: { heading: string; body: string }[];
  examples: LessonExample[];
  summary: string;
  stats: { code: number; quiz: number; total: number };
  tasks: LessonTask[];
}

export interface LessonResponse {
  module: {
    id: string;
    order: number;
    title: string;
    short_title: string;
    library_versions: string[];
  };
  lesson: LessonDetail;
}

export interface RunResult {
  ok: boolean;
  returncode: number;
  timed_out: boolean;
  stdout: string;
  stderr: string;
  diagnosis: string;
  duration_ms: number;
  limits: { timeout_sec: number; memory_limit_mb: number };
}

export interface CheckResult {
  passed: boolean;
  compile_ok: boolean;
  public_passed: boolean;
  hidden_passed: boolean;
  stdout: string;
  error: string;
  diagnosis: string;
  duration_ms: number;
}

export interface SolutionResponse {
  task_id: string;
  solution_code: string;
  solution_explanation: string;
}

export interface AttemptRecord {
  taskId: string;
  lessonId: string;
  type: "code" | "quiz";
  passed: boolean;
  timestamp: string;
}

export interface StudentState {
  lastLessonId: string | null;
  drafts: Record<string, string>;
  solvedTasks: Record<string, boolean>;
  quizAnswers: Record<string, number>;
  hintsOpened: Record<string, number>;
  attempts: AttemptRecord[];
}

export interface UserProfile {
  id: number;
  email: string;
  username: string;
  full_name: string;
  bio: string;
  goal_track: string;
  daily_goal_tasks: number;
  created_at: string | null;
  updated_at: string | null;
}

export interface DbStatus {
  connected: boolean;
  database: string | null;
  version: string | null;
  encryption?: {
    enabled: boolean;
    cipher: string;
    custom_env_key: boolean;
  };
  error?: string;
}

export interface AccountAnalytics {
  drafts_saved: number;
  solved_code: number;
  solved_quiz: number;
  total_hints_used: number;
  total_attempts: number;
  passed_attempts: number;
  success_rate_pct: number;
  active_days: number;
  streak_days: number;
}

export interface AuthResponse {
  authenticated: boolean;
  user: UserProfile | null;
  token?: string;
  state: StudentState | null;
  analytics: AccountAnalytics | null;
  db: DbStatus;
}
