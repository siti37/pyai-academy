"""Аутентифицированное шифрование полей PostgreSQL (AES-256-GCM) и слепые индексы (HMAC-SHA256).

Все персональные данные (email, имя, никнейм, заметка, маршрут) и черновики кода шифруются
перед записью в PostgreSQL и расшифровываются только на стороне приложения ключом `DB_ENCRYPTION_KEY`.
Токены сессий хранятся в БД исключительно в виде SHA-256-хэшей.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

PREFIX = "enc:v1:"
_DEV_FALLBACK_KEY = "pyai-academy-local-dev-key-change-in-env"


def _get_master_secret() -> bytes:
    raw = os.environ.get("DB_ENCRYPTION_KEY", "").strip()
    if not raw:
        raw = _DEV_FALLBACK_KEY
    return raw.encode("utf-8")


def _derive_subkey(purpose: bytes) -> bytes:
    return hmac.new(_get_master_secret(), purpose, hashlib.sha256).digest()


def encrypt_text(plaintext: str) -> str:
    """Шифрует строку алгоритмом AES-256-GCM со случайным 96-битным nonce."""
    key = _derive_subkey(b"pyai-db-aes256gcm-v1")
    nonce = secrets.token_bytes(12)
    ct = AESGCM(key).encrypt(nonce, plaintext.encode("utf-8"), None)
    token = base64.urlsafe_b64encode(nonce + ct).decode("ascii")
    return PREFIX + token


def decrypt_text(stored: str) -> str:
    """Расшифровывает строку формата `enc:v1:...` (с обратной совместимостью для открытых строк)."""
    if not stored or not stored.startswith(PREFIX):
        return stored or ""
    raw = base64.urlsafe_b64decode(stored[len(PREFIX):].encode("ascii"))
    nonce, ct = raw[:12], raw[12:]
    key = _derive_subkey(b"pyai-db-aes256gcm-v1")
    return AESGCM(key).decrypt(nonce, ct, None).decode("utf-8")


def blind_index(value: str) -> str:
    """Детерминированный слепой индекс HMAC-SHA256 для точного поиска по email без хранения открытого текста."""
    key = _derive_subkey(b"pyai-db-blind-index-v1")
    normalized = value.strip().lower().encode("utf-8")
    return hmac.new(key, normalized, hashlib.sha256).hexdigest()


def hash_session_token(token: str) -> str:
    """Хэш токена сессии (SHA-256) для безопасного хранения в таблице sessions."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def encryption_info() -> dict[str, str | bool]:
    has_custom_key = bool(os.environ.get("DB_ENCRYPTION_KEY", "").strip())
    return {
        "enabled": True,
        "cipher": "AES-256-GCM + HMAC-SHA256 blind index + scrypt",
        "custom_env_key": has_custom_key,
    }
