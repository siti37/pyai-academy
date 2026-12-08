# Питон и ИИ — Интерактивный учебный сайт

Русскоязычная интерактивная платформа для изучения Python, анализа данных (`pandas`), машинного обучения (`scikit-learn`), глубокого обучения (`PyTorch`), русскоязычного NLP (`Natasha`), `Transformers`, `LangChain`, `LangGraph`, а также оценки качества LLM (`Ragas` и `DeepEval`) с итоговым проектом.

## Состав курса и пропорция 80/20

- **11 модулей, 31 урок, 80 обязательных проверяемых заданий**
- **Точно 80% практика с кодом (64 задачи)** и **20% quiz (16 вопросов)** — как в целом по курсу, так и в каждом отдельном модуле
- Полное покрытие обоих обязательных PDF (см. [`COVERAGE.md`](./COVERAGE.md) и вкладку «Покрытие PDF» в интерфейсе):
  - `9e0b5f63e42a71d0a3954af0add8e53b.pdf` — Орельен Жерон, *«Прикладное машинное обучение с помощью Scikit-Learn и TensorFlow»* (690 стр. PDF)
  - `Рамальо_Лучано_Python_К_вершинам.pdf` — Лучано Рамальо, *«Python. К вершинам мастерства»* (769 стр. PDF, выполнено полное OCR всех страниц)

## Зафиксированное Python-окружение

Зависимости зафиксированы в [`pyproject.toml`](./pyproject.toml), [`uv.lock`](./uv.lock) и [`requirements.txt`](./requirements.txt):

- `Python 3.12.3`
- `pandas==3.1.2`, `scikit-learn==1.9.1`, `torch==2.15.0`
- `natasha==1.6.0` (с `setuptools==79.0.1` и адаптером совместимости Python 3.12 в `app/edu_runtime.py`)
- `transformers==5.17.0`, `tokenizers==0.23.3`
- `langchain==1.5.2`, `langchain-core==1.9.2`, `langchain-text-splitters==1.2.0`
- `langgraph==1.2.25`, `langgraph-checkpoint==4.3.2`
- `ragas==0.4.4`, `deepeval==4.3.7`
- `fastapi==0.165.2`, `uvicorn==0.56.0`, `pytest==9.2.0`

## Быстрый запуск

### Вариант 1: через `uv` (рекомендуется)

```bash
cd pyai-academy
uv sync
cd web && npm install && npm run build && cd ..
uv run python -m uvicorn app.server:app --host 127.0.0.1 --port 8000
```

Или одной командой:

```bash
./start.sh
```

Откройте в браузере: `http://127.0.0.1:8000`

### Вариант 2: через `venv + pip`

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m uvicorn app.server:app --host 127.0.0.1 --port 8000
```

## Учебный режим LLM и переключение на реальные модели

Для воспроизводимости тестов без платных ключей и без обязательного доступа к внешним API задания модулей 8–11 по умолчанию работают в **учебном режиме**:

- `app.edu_runtime.get_edu_chat_model()` — наследник `langchain_core.language_models.chat_models.BaseChatModel` с детерминированными ответами по контексту;
- `app.edu_runtime.build_local_tiny_bert()` — локальный `PreTrainedTokenizerFast` + `BertForSequenceClassification` (`transformers==5.17.0`);
- `app.edu_runtime.get_edu_deepeval_metric()` — воспроизводимые метрики на базе `deepeval.metrics.BaseMetric`.

Чтобы запустить те же пайплайны с реальной LLM локально:

1. **OpenAI-совместимый API:** задайте `export OPENAI_API_KEY=...` и замените `get_edu_chat_model()` на `ChatOpenAI(model="gpt-4o-mini", temperature=0)` из `langchain_openai`.
2. **Локальная модель через Ollama:** установите Ollama, выполните `ollama pull qwen2.5:7b` и используйте `ChatOllama(model="qwen2.5:7b", temperature=0)`.
3. **Hugging Face Transformers:** замените `build_local_tiny_bert(...)` на `AutoTokenizer.from_pretrained("cointegrated/rubert-tiny2")` и `AutoModelForSequenceClassification.from_pretrained("cointegrated/rubert-tiny2", num_labels=...)`.

## Личный кабинет с шифрованием базы данных (PostgreSQL + GitHub Pages)

- **Шифрование в PostgreSQL (`app/crypto.py`, `app/schema.sql`, `app/db.py`):**
  - Все персональные поля (`email_enc`, `username_enc`, `full_name_enc`, `bio_enc`, `goal_track_enc`) и черновики кода (`code_enc`) шифруются алгоритмом **AES-256-GCM** со случайным nonce ключом `DB_ENCRYPTION_KEY` из `.env` (секретный ключ никогда не попадает в GitHub).
  - Поиск по email работает через слепой индекс **HMAC-SHA256** (`email_hash`), пароли хэшируются **scrypt** с индивидуальной солью, а токены сессий хранятся в таблице `sessions` только в виде SHA-256-хэшей.
  - В дампе PostgreSQL нет открытых email, имён и исходного кода учеников — только шифротекст `enc:v1:...`.
- **Публикация для всех через GitHub Pages (`.github/workflows/deploy-pages.yml`):**
  - При каждом `push` в `main` GitHub Actions экспортирует курс (`scripts/export_static.py`), собирает фронтенд (`web/build.mjs`) и публикует сайт на GitHub Pages (`https://<username>.github.io/pyai-academy/`).
  - В автономном режиме GitHub Pages (без бэкенда) работают вся теория, 31 урок, покрытие PDF, 16 quiz, запуск и проверка Python / `pandas` / `scikit-learn` в браузере (Pyodide WebAssembly) и личный кабинет с шифрованием **Web Crypto AES-256-GCM + PBKDF2-SHA256**.
  - Для общего облачного PostgreSQL и серверных модулей (`PyTorch`, `Natasha`, `Transformers`, `LangChain`, `LangGraph`, `Ragas`, `DeepEval`) предусмотрен деплой по [`Dockerfile`](./Dockerfile) и [`render.yaml`](./render.yaml) (адрес API указывается в переменной репозитория `PYAI_API_BASE`).

## Проверка целостности и автотесты курса

```bash
.venv/bin/python scripts/verify_course.py
```

Скрипт проверяет точную пропорцию 80/20 в каждом модуле и в целом, полноту таблицы покрытия PDF, запускает все 34 теоретических примера и прогоняет эталонные решения и тесты всех 64 кодовых задач в изолированной песочнице.
