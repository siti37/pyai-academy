#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

if [ ! -d "web/dist" ]; then
  echo "Сборка фронтенда..."
  (cd web && npm run build)
fi

echo "Запуск учебного сайта на http://127.0.0.1:8000"
exec .venv/bin/python -m uvicorn app.server:app --host 127.0.0.1 --port 8000
