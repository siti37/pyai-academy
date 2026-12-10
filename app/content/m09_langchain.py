"""Модуль 9: RAG и пайплайны на LangChain (промты, структурированные ответы, чанкинг и поиск по эмбеддингам)."""

from __future__ import annotations

MODULE = {
    "id": "m09",
    "order": 9,
    "title": "RAG и пайплайны на LangChain",
    "short_title": "LangChain (RAG)",
    "description": (
        "Сборка LLM-пайплайнов на langchain==1.5.2 и langchain-core==1.9.2: шаблоны промтов (LCEL), "
        "структурированные ответы через Pydantic, загрузка и чанкинг документов, векторный поиск "
        "и RAG с проверяемой опорой на найденные фрагменты."
    ),
    "badge": "LangChain & RAG",
    "prerequisites": ["m02", "m08"],
    "library_versions": ["langchain==1.5.2", "langchain-core==1.9.2", "langchain-text-splitters==1.2.0", "pydantic==2.14.4"],
    "lessons": [
        {
            "id": "m09_l01",
            "title": "9.1 Шаблоны промтов, LCEL и структурированные ответы",
            "subtitle": "ChatPromptTemplate, оператор | (Runnable) и валидация JSON через Pydantic",
            "duration_min": 30,
            "is_advanced": False,
            "prerequisites": ["m02_l02", "m08_l02"],
            "edu_llm_mode": True,
            "goal": (
                "Собирать композиционные цепочки `prompt | model | parser` в LangChain и гарантировать строгую схему ответа с помощью `Pydantic`."
            ),
            "sources": [
                "Рамальо, «Python. К вершинам мастерства»: Глава 5 «Композиция функций» и Глава 13 «Перегрузка оператора |»",
                "Официальная документация `langchain-core==1.9.2` (ChatPromptTemplate, StrOutputParser, LCEL) и `pydantic==2.14.4`",
            ],
            "glossary": [
                {"term": "LCEL (LangChain Expression Language)", "definition": "Декларативная композиция шагов пайплайна через оператор `|` (`prompt | llm | parser`), построенная на перегрузке `__or__`."},
                {"term": "Структурированный вывод (Structured Output)", "definition": "Принуждение LLM вернуть JSON, валидируемый схемой `Pydantic BaseModel`, чтобы дальнейший код не падал на свободном тексте."},
                {"term": "Учебный режим LLM", "definition": "Детерминированная локальная модель `get_edu_chat_model()` — наследник `BaseChatModel`, работающая без платных API-ключей и дающая воспроизводимые ответы для автотестов."},
            ],
            "theory_sections": [
                {
                    "heading": "Как работает LCEL и как переключиться на реальную LLM",
                    "body": (
                        "В LangChain каждый компонент (`ChatPromptTemplate`, `BaseChatModel`, `StrOutputParser`, `RunnableLambda`) реализует единый интерфейс `.invoke(input)`. "
                        "Благодаря перегрузке оператора `|` (тема из Модуля 2!) цепочка `chain = prompt | llm | StrOutputParser()` читается слева направо как конвейер данных.\n\n"
                        "**Учебный режим vs реальная модель:**\n"
                        "- В тестах и уроках используется `llm = get_edu_chat_model()` (настоящий `BaseChatModel` из `langchain_core`).\n"
                        "- Чтобы подключить реальную модель локально, замените **одну строку** на `ChatOpenAI(model='gpt-4o-mini', temperature=0)` "
                        "(с переменной окружения `OPENAI_API_KEY`) или локальную Ollama (`ChatOllama(model='qwen2.5:7b')`)."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: LCEL-цепочка + валидация ответа через Pydantic",
                    "input_data": "Строка обращения клиента через input()",
                    "stdin": "Хочу возврат ноутбука на сумму 60000 рублей\n",
                    "code": (
                        "import json  # модуль для разбора JSON-строки ответа\n"
                        "from pydantic import BaseModel  # базовый класс схемы валидации Pydantic\n"
                        "from langchain_core.prompts import ChatPromptTemplate  # шаблон промта LangChain\n"
                        "from langchain_core.output_parsers import StrOutputParser  # парсер текстового вывода LLM\n"
                        "from app.edu_runtime import get_edu_chat_model  # учебная детерминированная LLM\n\n"
                        "class TicketRoute(BaseModel):  # описываем строгую схему ответа маршрутизатора\n"
                        "    topic: str  # тематика обращения\n"
                        "    needs_human: bool  # нужна ли эскалация на оператора\n"
                        "    confidence: float  # уверенность классификации (0..1)\n\n"
                        "query = input()  # ввод текста обращения клиента\n"
                        "prompt = ChatPromptTemplate.from_template('Классифицируй обращение и верни JSON: {query}')  # шаблон запроса\n"
                        "chain = prompt | get_edu_chat_model() | StrOutputParser()  # собираем LCEL-цепочку через оператор |\n"
                        "raw = chain.invoke({'query': query})  # запускаем цепочку на введённом обращении\n"
                        "parsed = TicketRoute(**json.loads(raw))  # валидируем JSON через модель Pydantic\n"
                        "print(parsed.topic, parsed.needs_human)  # выводим тему и флаг эскалации\n"
                    ),
                    "expected_output": "возврат True",
                    "line_breakdown": [
                        "`ChatPromptTemplate.from_template` безопасно подставляет переменные `{query}`.",
                        "`TicketRoute(**json.loads(raw))` гарантирует типы `str`, `bool`, `float` до передачи в бизнес-логику.",
                    ],
                },
            ],
            "summary": (
                "Вы собрали первую LCEL-цепочку с Pydantic-валидацией. Выполните практику и переходите к RAG!"
            ),
            "tasks": [
                {
                    "id": "m09_c1",
                    "type": "code",
                    "title": "Цепочка LCEL с Pydantic-парсингом маршрута обращения",
                    "prompt": (
                        "Определите `class RouteDecision(BaseModel)` с полями `topic: str`, `needs_human: bool`, `confidence: float` "
                        "и функцию `classify_ticket(query: str) -> RouteDecision`, которая строит LCEL-цепочку "
                        "`ChatPromptTemplate -> get_edu_chat_model() -> StrOutputParser() -> RunnableLambda(...)` "
                        "(в шаблоне обязательно укажите фразу `'верни JSON'`), парсит JSON и возвращает экземпляр `RouteDecision`."
                    ),
                    "input_description": (
                        "- `query` (`str`): текст обращения клиента (например, про VPN, возврат или утечку данных)."
                    ),
                    "output_description": (
                        "- Валидированный экземпляр `RouteDecision(topic: str, needs_human: bool, confidence: float)`."
                    ),
                    "expected_example": "`classify_ticket('Настройка VPN WireGuard') -> RouteDecision(topic='ит', needs_human=False, ...)`",
                    "sample_cases": [
                        {"input": "'Нужен ключ для WireGuard VPN'", "output": "RouteDecision(topic='ит', needs_human=False, confidence=0.92)", "explanation": "Типовой IT-запрос не требует эскалации"},
                        {"input": "'Подозрение на утечку паспортных данных'", "output": "RouteDecision(topic='безопасность', needs_human=True, confidence=0.88)", "explanation": "Инцидент безопасности автоматически помечается needs_human=True"},
                    ],
                    "starter_code": (
                        "import json\n"
                        "from pydantic import BaseModel\n"
                        "from langchain_core.prompts import ChatPromptTemplate\n"
                        "from langchain_core.output_parsers import StrOutputParser\n"
                        "from langchain_core.runnables import RunnableLambda\n"
                        "from app.edu_runtime import get_edu_chat_model\n\n"
                        "class RouteDecision(BaseModel):\n"
                        "    # TODO\n"
                        "    pass\n\n"
                        "def classify_ticket(query: str) -> RouteDecision:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import json\n"
                        "from pydantic import BaseModel\n"
                        "from langchain_core.prompts import ChatPromptTemplate\n"
                        "from langchain_core.output_parsers import StrOutputParser\n"
                        "from langchain_core.runnables import RunnableLambda\n"
                        "from app.edu_runtime import get_edu_chat_model\n\n"
                        "class RouteDecision(BaseModel):\n"
                        "    topic: str\n"
                        "    needs_human: bool\n"
                        "    confidence: float\n\n"
                        "def classify_ticket(query: str) -> RouteDecision:\n"
                        "    prompt = ChatPromptTemplate.from_template('Определи категорию обращения и верни JSON: {query}')\n"
                        "    chain = (\n"
                        "        prompt\n"
                        "        | get_edu_chat_model()\n"
                        "        | StrOutputParser()\n"
                        "        | RunnableLambda(lambda s: RouteDecision(**json.loads(s)))\n"
                        "    )\n"
                        "    return chain.invoke({'query': query})\n"
                    ),
                    "solution_explanation": (
                        "`RunnableLambda` позволяет включить любой Python-валидатор прямо в конвейер LCEL."
                    ),
                    "hints": [
                        "Опишите 3 поля в `RouteDecision(BaseModel)`: `topic: str`, `needs_human: bool`, `confidence: float`.",
                        "Соедините `prompt | get_edu_chat_model() | StrOutputParser() | RunnableLambda(...)`.",
                    ],
                    "public_tests": (
                        "r = classify_ticket('Нужен ключ для WireGuard VPN')\n"
                        "assert isinstance(r, RouteDecision) and r.topic == 'ит' and r.needs_human is False\n"
                    ),
                    "hidden_tests": (
                        "r2 = classify_ticket('Подозрение на утечку паспортных данных')\n"
                        "assert r2.topic == 'безопасность' and r2.needs_human is True\n"
                    ),
                },
                {
                    "id": "m09_c2",
                    "type": "code",
                    "title": "Разбиение документов на чанки с сохранением метаданных",
                    "prompt": (
                        "Напишите функцию `chunk_corpus(docs_json_path: str, chunk_size: int = 160, chunk_overlap: int = 30) -> list[Document]`, "
                        "которая читает `docs_json_path` (`data/ru_docs.json`), превращает каждую запись в `langchain_core.documents.Document` "
                        "(с `metadata={'doc_id': ..., 'title': ..., 'category': ...}`) и разбивает с помощью `RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)`."
                    ),
                    "input_description": (
                        "- `docs_json_path` (`str`): путь к JSON-корпусу (`'data/ru_docs.json'`).\n"
                        "- `chunk_size` (`int`, по умолчанию `160`), `chunk_overlap` (`int`, по умолчанию `30`)."
                    ),
                    "output_description": (
                        "- `list[Document]`: список чанков длиной `<= chunk_size`, у каждого чанка в `metadata` сохранены `'doc_id'`, `'title'` и `'category'`."
                    ),
                    "expected_example": "Список `Document`, у каждого чанка сохранены `doc_id` и `category` в `metadata`",
                    "sample_cases": [
                        {"input": "'data/ru_docs.json', chunk_size=160, chunk_overlap=30", "output": ">= 10 объектов Document, каждый <= 160 симв., с doc_id в metadata", "explanation": "RecursiveCharacterTextSplitter нарезает 6 документов и копирует metadata"},
                        {"input": "chunk_size=120, chunk_overlap=20", "output": "уникальные doc_id покрывают все 6 документов doc_01..doc_06", "explanation": "Ни один исходный документ не потерян"},
                    ],
                    "starter_code": (
                        "import json\n"
                        "from pathlib import Path\n"
                        "from langchain_core.documents import Document\n"
                        "from langchain_text_splitters import RecursiveCharacterTextSplitter\n\n"
                        "def chunk_corpus(docs_json_path: str, chunk_size: int = 160, chunk_overlap: int = 30) -> list[Document]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import json\n"
                        "from pathlib import Path\n"
                        "from langchain_core.documents import Document\n"
                        "from langchain_text_splitters import RecursiveCharacterTextSplitter\n\n"
                        "def chunk_corpus(docs_json_path: str, chunk_size: int = 160, chunk_overlap: int = 30) -> list[Document]:\n"
                        "    raw = json.loads(Path(docs_json_path).read_text(encoding='utf-8'))\n"
                        "    docs = [\n"
                        "        Document(\n"
                        "            page_content=item['text'],\n"
                        "            metadata={'doc_id': item['doc_id'], 'title': item['title'], 'category': item['category']},\n"
                        "        )\n"
                        "        for item in raw\n"
                        "    ]\n"
                        "    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)\n"
                        "    return splitter.split_documents(docs)\n"
                    ),
                    "solution_explanation": (
                        "`split_documents` автоматически копирует `metadata` исходного документа в каждый чанк — это позволяет цитировать точный `doc_id` в ответе RAG."
                    ),
                    "hints": [
                        "Загрузите JSON через `json.loads(Path(docs_json_path).read_text(encoding='utf-8'))`.",
                        "Создайте список `Document(page_content=..., metadata=...)` и передайте его в `splitter.split_documents(docs)`.",
                    ],
                    "public_tests": (
                        "chunks = chunk_corpus('data/ru_docs.json', chunk_size=160, chunk_overlap=30)\n"
                        "assert len(chunks) >= 10\n"
                        "assert all('doc_id' in c.metadata and len(c.page_content) <= 160 for c in chunks)\n"
                    ),
                    "hidden_tests": (
                        "chunks = chunk_corpus('data/ru_docs.json', chunk_size=120, chunk_overlap=20)\n"
                        "doc_ids = {c.metadata['doc_id'] for c in chunks}\n"
                        "assert doc_ids == {'doc_01', 'doc_02', 'doc_03', 'doc_04', 'doc_05', 'doc_06'}\n"
                    ),
                },
            ],
        },
        {
            "id": "m09_l02",
            "title": "9.2 Векторный поиск и сборка RAG с опорой на найденные фрагменты",
            "subtitle": "Как RAG соединяет поиск (Retriever) и генерацию (LLM), снижая галлюцинации",
            "duration_min": 35,
            "is_advanced": False,
            "prerequisites": ["m09_l01"],
            "edu_llm_mode": True,
            "goal": (
                "Объяснять каждый шаг RAG (чанкинг -> индексация -> поиск top-k -> сборка контекста -> генерация с цитированием) "
                "и реализовывать воспроизводимый RAG-пайплайн на LangChain."
            ),
            "sources": [
                "Официальная документация `langchain==1.5.2` и `langchain-core==1.9.2`: Retrieval-Augmented Generation",
            ],
            "glossary": [
                {"term": "RAG (Retrieval-Augmented Generation)", "definition": "Архитектура, в которой перед генерацией ответа система находит релевантные фрагменты в базе знаний и подставляет их в промт LLM."},
                {"term": "Чанкинг с перекрытием (overlap)", "definition": "Нарезка длинных документов на фрагменты с общим «нахлёстом», чтобы не разрывать важную мысль на границе чанков."},
                {"term": "Галлюцинация", "definition": "Факт в ответе LLM, которого нет в предоставленных документах; в RAG лечится строгим промтом, хорошим ретривером и оценкой Faithfulness."},
            ],
            "theory_sections": [
                {
                    "heading": "Как ответ в RAG строится на найденных фрагментах",
                    "body": (
                        "Полный путь одного вопроса пользователя в RAG:\n"
                        "1. **Индексация (один раз):** документы делятся на чанки, каждый чанк кодируется в эмбеддинг.\n"
                        "2. **Поиск (Retrieval):** вопрос пользователя кодируется тем же эмбеддером; выбираются `top_k` чанков с максимальным косинусным сходством.\n"
                        "3. **Аугментация промта:** найденные фрагменты склеиваются в блок `Контекст: [doc_01] ...` вместе с инструкцией отвечать **строго по контексту** и ссылаться на `doc_id`.\n"
                        "4. **Генерация:** LLM синтезирует ответ на основе контекста. Если релевантный фрагмент не найден (`max_score < threshold`), система честно отказывается выдумывать ответ!\n\n"
                        "**Где RAG даёт сбой:** (а) слишком мелкие чанки теряют контекст, слишком крупные — размывают эмбеддинг; "
                        "(б) ретривер не нашёл нужный документ (низкий Context Recall); (в) LLM проигнорировала контекст и придумала факт (низкий Faithfulness)."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: полный мини-RAG по базе знаний ru_docs.json",
                    "input_data": "Строка 1: вопрос пользователя; строка 2: число документов top_k (2)",
                    "stdin": "Сколько дней действует возврат исправной техники?\n2\n",
                    "code": (
                        "import json  # модуль для чтения JSON-базы знаний\n"
                        "from pathlib import Path  # удобная работа с путями к файлам\n"
                        "from langchain_core.prompts import ChatPromptTemplate  # шаблон промта\n"
                        "from langchain_core.output_parsers import StrOutputParser  # парсер ответа в строку\n"
                        "from app.edu_runtime import EduEmbeddings, cosine_sim, get_edu_chat_model  # эмбеддинги, косинусное сходство и LLM\n\n"
                        "docs = json.loads(Path('data/ru_docs.json').read_text(encoding='utf-8'))  # загружаем корпус документов\n"
                        "emb = EduEmbeddings(128)  # создаём модель векторных эмбеддингов размерности 128\n"
                        "q = input()  # ввод вопроса пользователя\n"
                        "top_k = int(input())  # ввод числа лучших документов для контекста\n"
                        "qv = emb.embed_query(q)  # переводим вопрос в векторный эмбеддинг\n"
                        "ranked = sorted(docs, key=lambda d: cosine_sim(qv, emb.embed_query(d['text'])), reverse=True)[:top_k]  # ищем top_k ближайших документов\n"
                        "ctx = '\\n'.join(f\"[{d['doc_id']}] {d['text']}\" for d in ranked)  # склеиваем найденные фрагменты с ID\n"
                        "prompt = ChatPromptTemplate.from_template('Контекст:\\n{context}\\nВопрос: {question}')  # собираем RAG-промт\n"
                        "ans = (prompt | get_edu_chat_model() | StrOutputParser()).invoke({'context': ctx, 'question': q})  # генерируем ответ по контексту\n"
                        "print(ans)  # выводим итоговый ответ со ссылкой на источники\n"
                    ),
                    "expected_output": "По данным базы знаний: [doc_01] Компания ТехноМир в Москве предоставляет 14 дней на возврат исправной техники при сохранении товарного вида и чека. (источник: doc_01, doc_02)",
                    "line_breakdown": [
                        "Поиск ранжирует документы по косинусному сходству и берёт `top_k=2`.",
                        "Ответ модели опирается на текст `[doc_01]` и явно указывает источник.",
                    ],
                },
            ],
            "summary": (
                "Вы собрали RAG-пайплайн с проверяемой опорой на документы. Закрепите навыки в задачах и quiz!"
            ),
            "tasks": [
                {
                    "id": "m09_c3",
                    "type": "code",
                    "title": "Ретривер по эмбеддингам с фильтром категории и порогом релевантности",
                    "prompt": (
                        "Напишите функцию `retrieve_chunks(query: str, chunks: list[Document], top_k: int = 2, min_score: float = 0.05, category: str | None = None) -> list[tuple[Document, float]]`, "
                        "которая (если задан `category`) сначала фильтрует чанки по `c.metadata.get('category') == category`, "
                        "вычисляет сходство через `EduEmbeddings(128)` и `cosine_sim`, оставляет только чанки с `score >= min_score` "
                        "и возвращает топ-`top_k` пар `(doc, round(score, 4))`."
                    ),
                    "input_description": (
                        "- `query` (`str`): поисковый запрос.\n"
                        "- `chunks` (`list[Document]`): список чанков с `metadata`.\n"
                        "- `top_k` (`int`), `min_score` (`float`), `category` (`str | None`): опциональный фильтр категории."
                    ),
                    "output_description": (
                        "- `list[tuple[Document, float]]`: до `top_k` пар `(чанк, округлённое_сходство)` со `score >= min_score` по убыванию."
                    ),
                    "expected_example": "Чанк из `doc_02` на 1-м месте по запросу про СДЭК",
                    "sample_cases": [
                        {"input": "query='доставка в Казань через СДЭК', top_k=2", "output": "res[0][0].metadata['doc_id'] == 'doc_02'", "explanation": "Документ про СДЭК и тарифы доставки занимает 1-е место"},
                        {"input": "query='сколько стоит', category='лояльность', min_score=-1.0", "output": "ровно 1 документ: doc_05", "explanation": "Фильтр по category ограничивает поиск нужным разделом"},
                    ],
                    "starter_code": (
                        "from langchain_core.documents import Document\n"
                        "from app.edu_runtime import EduEmbeddings, cosine_sim\n\n"
                        "def retrieve_chunks(\n"
                        "    query: str, chunks: list[Document], top_k: int = 2, min_score: float = 0.05, category: str | None = None\n"
                        ") -> list[tuple[Document, float]]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from langchain_core.documents import Document\n"
                        "from app.edu_runtime import EduEmbeddings, cosine_sim\n\n"
                        "def retrieve_chunks(\n"
                        "    query: str, chunks: list[Document], top_k: int = 2, min_score: float = 0.05, category: str | None = None\n"
                        ") -> list[tuple[Document, float]]:\n"
                        "    pool = [c for c in chunks if category is None or c.metadata.get('category') == category]\n"
                        "    if not pool:\n"
                        "        return []\n"
                        "    emb = EduEmbeddings(128)\n"
                        "    qv = emb.embed_query(query)\n"
                        "    dvs = emb.embed_documents([c.page_content for c in pool])\n"
                        "    scored = [\n"
                        "        (c, round(float(cosine_sim(qv, v)), 4))\n"
                        "        for c, v in zip(pool, dvs)\n"
                        "        if cosine_sim(qv, v) >= min_score\n"
                        "    ]\n"
                        "    scored.sort(key=lambda pair: -pair[1])\n"
                        "    return scored[:top_k]\n"
                    ),
                    "solution_explanation": (
                        "Фильтрация по метаданным (`category`) и порог `min_score` отсекают нерелевантный шум до подачи контекста в LLM."
                    ),
                    "hints": [
                        "Отфильтруйте список `pool` по `category`, если она не `None`.",
                        "Сравните `cosine_sim(qv, v) >= min_score`, отсортируйте по убыванию и возьмите `[:top_k]`.",
                    ],
                    "public_tests": (
                        "import json\n"
                        "from pathlib import Path\n"
                        "from langchain_core.documents import Document\n"
                        "raw = json.loads(Path('data/ru_docs.json').read_text(encoding='utf-8'))\n"
                        "docs = [Document(page_content=d['text'], metadata={'doc_id': d['doc_id'], 'category': d['category']}) for d in raw]\n"
                        "res = retrieve_chunks('доставка в Казань через СДЭК', docs, top_k=2)\n"
                        "assert len(res) >= 1 and res[0][0].metadata['doc_id'] == 'doc_02'\n"
                    ),
                    "hidden_tests": (
                        "res_cat = retrieve_chunks('сколько стоит', docs, top_k=2, category='лояльность', min_score=-1.0)\n"
                        "assert len(res_cat) == 1 and res_cat[0][0].metadata['doc_id'] == 'doc_05'\n"
                    ),
                },
                {
                    "id": "m09_c4",
                    "type": "code",
                    "title": "Полная функция RAG с защитой от пустого контекста и ссылками на источники",
                    "prompt": (
                        "Напишите функцию `answer_with_rag(question: str, docs: list[Document], top_k: int = 2, min_score: float = 0.08) -> dict`, которая:\n"
                        "1) находит релевантные чанки через `EduEmbeddings(128)` и `cosine_sim` (оставляя `score >= min_score`);\n"
                        "2) если ничего не найдено — возвращает `{'answer': 'Недостаточно данных в базе знаний.', 'sources': [], 'contexts': []}`;\n"
                        "3) иначе формирует строку контекста `[doc_id] текст`, запускает LCEL-цепочку `ChatPromptTemplate | get_edu_chat_model() | StrOutputParser()` "
                        "и возвращает `{'answer': str, 'sources': list[str], 'contexts': list[str]}`."
                    ),
                    "input_description": (
                        "- `question` (`str`): вопрос пользователя.\n"
                        "- `docs` (`list[Document]`): база знаний.\n"
                        "- `top_k` (`int`), `min_score` (`float`): порог отсечения нерелевантных документов."
                    ),
                    "output_description": (
                        "- Словарь `{'answer': str, 'sources': list[str], 'contexts': list[str]}`.\n"
                        "- Если ни один документ не прошёл `min_score` → `'answer': 'Недостаточно данных в базе знаний.'`, пустые `sources` и `contexts`."
                    ),
                    "expected_example": "Для вопроса о бонусах возвращает ответ про 5% / 30% и `'doc_05'` в `sources`",
                    "sample_cases": [
                        {"input": "question='Сколько процентов кэшбэка дают бонусные баллы?', top_k=1", "output": "'doc_05' в sources, ответ содержит '5%' или '30%'", "explanation": "Найден doc_05, модель сформировала ответ строго по нему"},
                        {"input": "question='квантовая гравитация на марсе', min_score=0.95", "output": "sources=[], answer='Недостаточно данных в базе знаний.'", "explanation": "Защита от галлюцинации при отсутствии релевантного контекста"},
                    ],
                    "starter_code": (
                        "from langchain_core.documents import Document\n"
                        "from langchain_core.output_parsers import StrOutputParser\n"
                        "from langchain_core.prompts import ChatPromptTemplate\n"
                        "from app.edu_runtime import EduEmbeddings, cosine_sim, get_edu_chat_model\n\n"
                        "def answer_with_rag(question: str, docs: list[Document], top_k: int = 2, min_score: float = 0.08) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from langchain_core.documents import Document\n"
                        "from langchain_core.output_parsers import StrOutputParser\n"
                        "from langchain_core.prompts import ChatPromptTemplate\n"
                        "from app.edu_runtime import EduEmbeddings, cosine_sim, get_edu_chat_model\n\n"
                        "def answer_with_rag(question: str, docs: list[Document], top_k: int = 2, min_score: float = 0.08) -> dict:\n"
                        "    emb = EduEmbeddings(128)\n"
                        "    qv = emb.embed_query(question)\n"
                        "    scored = sorted(\n"
                        "        [(d, cosine_sim(qv, emb.embed_query(d.page_content))) for d in docs],\n"
                        "        key=lambda x: -x[1],\n"
                        "    )\n"
                        "    chosen = [d for d, s in scored[:top_k] if s >= min_score]\n"
                        "    if not chosen:\n"
                        "        return {'answer': 'Недостаточно данных в базе знаний.', 'sources': [], 'contexts': []}\n"
                        "    ctx_str = '\\n'.join(f\"[{d.metadata.get('doc_id', 'doc')}] {d.page_content}\" for d in chosen)\n"
                        "    prompt = ChatPromptTemplate.from_template('Контекст:\\n{context}\\nВопрос: {question}')\n"
                        "    answer = (prompt | get_edu_chat_model() | StrOutputParser()).invoke({'context': ctx_str, 'question': question})\n"
                        "    return {\n"
                        "        'answer': answer,\n"
                        "        'sources': [d.metadata.get('doc_id', 'doc') for d in chosen],\n"
                        "        'contexts': [d.page_content for d in chosen],\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "Возврат кортежа `answer`, `sources` и `contexts` позволяет не только показать ответ пользователю, "
                        "но и сразу передать его в `Ragas` и `DeepEval` для автоматической оценки качества."
                    ),
                    "hints": [
                        "Отберите чанки с `score >= min_score`; если список пуст, сразу верните заглушку без вызова LLM.",
                        "Сформируйте шаблон `'Контекст:\\n{context}\\nВопрос: {question}'` и вызовите LCEL-цепочку.",
                    ],
                    "public_tests": (
                        "import json\n"
                        "from pathlib import Path\n"
                        "from langchain_core.documents import Document\n"
                        "raw = json.loads(Path('data/ru_docs.json').read_text(encoding='utf-8'))\n"
                        "docs = [Document(page_content=d['text'], metadata={'doc_id': d['doc_id']}) for d in raw]\n"
                        "res = answer_with_rag('Сколько процентов кэшбэка дают бонусные баллы?', docs, top_k=1)\n"
                        "assert 'doc_05' in res['sources'] and ('5%' in res['answer'] or '30%' in res['answer'])\n"
                    ),
                    "hidden_tests": (
                        "res_empty = answer_with_rag('квантовая гравитация на марсе', docs, top_k=2, min_score=0.95)\n"
                        "assert res_empty['sources'] == [] and 'Недостаточно' in res_empty['answer']\n"
                    ),
                },
                {
                    "id": "m09_q1",
                    "type": "quiz",
                    "quiz_kind": "choice",
                    "question": "Зачем при нарезке документов в `RecursiveCharacterTextSplitter` задают ненулевое перекрытие `chunk_overlap`?",
                    "code_snippet": None,
                    "options": [
                        "Чтобы факты и предложения, оказавшиеся на границе между двумя соседними чанками, не разрывались и попадали целиком хотя бы в один фрагмент",
                        "Чтобы ускорить вычисление эмбеддингов в 2 раза",
                        "Чтобы удалить все знаки препинания из текста",
                        "Чтобы LLM всегда возвращала JSON без парсера",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "Без перекрытия условие и число (например, «Бесплатная доставка действует / при заказе от 5000 рублей») "
                        "могут оказаться в разных чанках, и ретривер принесёт неполный факт."
                    ),
                },
            ],
        },
    ],
}
