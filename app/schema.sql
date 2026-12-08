-- Схема зашифрованной базы данных PostgreSQL для Личного кабинета «Питон и ИИ»
-- Все персональные поля и черновики кода хранятся в виде шифротекста AES-256-GCM (enc:v1:...).
-- Поиск по email выполняется по слепому индексу HMAC-SHA256 (email_hash).
-- Токены сессий хранятся только в виде SHA-256-хэша (token_hash).

CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    email_hash VARCHAR(64) NOT NULL UNIQUE,
    email_enc TEXT NOT NULL,
    username_enc TEXT NOT NULL,
    full_name_enc TEXT NOT NULL,
    bio_enc TEXT NOT NULL,
    goal_track_enc TEXT NOT NULL,
    daily_goal_tasks INTEGER NOT NULL DEFAULT 3 CHECK (daily_goal_tasks BETWEEN 1 AND 20),
    password_hash TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash VARCHAR(64) PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_expires_at ON sessions(expires_at);

CREATE TABLE IF NOT EXISTS user_progress (
    user_id BIGINT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    last_lesson_id VARCHAR(64),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS task_drafts (
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    task_id VARCHAR(64) NOT NULL,
    code_enc TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, task_id)
);

CREATE TABLE IF NOT EXISTS task_solutions (
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    task_id VARCHAR(64) NOT NULL,
    task_type VARCHAR(16) NOT NULL CHECK (task_type IN ('code', 'quiz')),
    solved BOOLEAN NOT NULL DEFAULT FALSE,
    quiz_choice INTEGER,
    hints_opened INTEGER NOT NULL DEFAULT 0,
    solved_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (user_id, task_id)
);

CREATE TABLE IF NOT EXISTS attempt_history (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    task_id VARCHAR(64) NOT NULL,
    lesson_id VARCHAR(64) NOT NULL,
    task_type VARCHAR(16) NOT NULL CHECK (task_type IN ('code', 'quiz')),
    passed BOOLEAN NOT NULL,
    duration_ms INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_attempt_history_user_time
    ON attempt_history(user_id, created_at DESC);
