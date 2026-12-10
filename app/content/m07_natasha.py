"""Модуль 7: Русскоязычный NLP с библиотекой Natasha (сегментация, морфология, лемматизация, NER и разбор ошибок)."""

from __future__ import annotations

MODULE = {
    "id": "m07",
    "order": 7,
    "title": "Русскоязычный NLP с Natasha",
    "short_title": "Natasha (NLP)",
    "description": (
        "Обработка текстов на русском языке с natasha==1.6.0: сегментация предложений и токенов (razdel), "
        "морфологический разбор и лемматизация, извлечение именованных сущностей (PER/ORG/LOC) "
        "и систематический разбор ошибок NER на реальных примерах."
    ),
    "badge": "Русский NLP",
    "prerequisites": ["m01", "m04"],
    "library_versions": ["natasha==1.6.0", "razdel==0.5.0", "slovnet==0.6.0", "pymorphy2==0.9.1"],
    "lessons": [
        {
            "id": "m07_l01",
            "title": "7.1 Сегментация, морфология и лемматизация русских текстов",
            "subtitle": "Конвейер Natasha: Doc -> Segmenter -> NewsMorphTagger -> MorphVocab",
            "duration_min": 30,
            "is_advanced": False,
            "prerequisites": ["m01_l03"],
            "edu_llm_mode": False,
            "goal": (
                "Строить полный конвейер предобработки русского текста в `Natasha`: разбивать на предложения и токены, "
                "определять части речи и падежи, получать нормальные формы (леммы)."
            ),
            "sources": [
                "Рамальо, «Python. К вершинам мастерства»: Глава 4 «Текст и байты — нормализация Unicode» (PDF 149–156)",
                "Жерон, «Прикладное машинное обучение...»: Глава 14 «Обработка естественного языка» (PDF 517–520)",
                "Официальная документация natasha==1.6.0: github.com/natasha/natasha",
            ],
            "glossary": [
                {"term": "Сегментация (razdel)", "definition": "Корректное разбиение русского текста на предложения и токены с учётом сокращений («г. Москва», «т. д.») и пунктуации."},
                {"term": "Лемматизация", "definition": "Приведение слова к словарной начальной форме («ноутбуков» -> «ноутбук», «доставляет» -> «доставлять») с учётом контекста."},
                {"term": "POS-тег (часть речи)", "definition": "Грамматическая категория токена в стандарте Universal Dependencies: `NOUN`, `VERB`, `ADJ`, `PROPN`, `PUNCT`."},
            ],
            "theory_sections": [
                {
                    "heading": "Почему `text.split()` не подходит для русского языка",
                    "body": (
                        "В русском языке у одного слова десятки словоформ (`доставка`, `доставки`, `доставке`, `доставкой`), а точки встречаются в сокращениях (`ул. Тверская`, `т.е.`). "
                        "Простой `split('.')` разорвёт предложение на `ул.`! Библиотека **Natasha** (`natasha==1.6.0`) объединяет специализированные модели для русского языка:\n"
                        "1. `Segmenter()` — разбивает `Doc(text)` на `doc.sents` и `doc.tokens`.\n"
                        "2. `NewsMorphTagger(NewsEmbedding())` — определяет часть речи (`token.pos`) и грамматические признаки (`token.feats`: падеж, число, время) в контексте.\n"
                        "3. `MorphVocab()` — выполняет `token.lemmatize(morph_vocab)` с опорой на найденную часть речи (различает «стекло»-существительное и «стекло»-глагол!).\n\n"
                        "**Важно для Python 3.12:** в нашем воспроизводимом окружении автоматически подключён адаптер `inspect.getargspec` для `pymorphy2` и зафиксирован `setuptools<80`."
                    ),
                },
                {
                    "heading": "Типичные ошибки и исправления",
                    "body": (
                        "1. **Симптом:** `token.lemma` равно `None`.\n"
                        "   **Причина:** вызвали `token.lemmatize(morph_vocab)` до `doc.tag_morph(morph_tagger)` (или забыли вызвать `lemmatize` в цикле).\n"
                        "   **Исправление:** строгий порядок: `doc.segment(seg)` -> `doc.tag_morph(morph_tagger)` -> `for t in doc.tokens: t.lemmatize(mv)`."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: сегментация и лемматизация русского отзыва",
                    "input_data": "Строка русского текста с сокращением «ул. Тверская» через input()",
                    "stdin": "Ремонт ноутбуков длится 21 день на ул. Тверская. Гарантия действует!\n",
                    "code": (
                        "import app.edu_runtime  # адаптер совместимости Python 3.12 для pymorphy2\n"
                        "from natasha import Doc, MorphVocab, NewsEmbedding, NewsMorphTagger, Segmenter  # компоненты Natasha\n\n"
                        "seg = Segmenter()  # сегментатор предложений и токенов (razdel)\n"
                        "mv = MorphVocab()  # словарь для приведения слов к леммам\n"
                        "mt = NewsMorphTagger(NewsEmbedding())  # нейросетевой морфологический анализатор\n\n"
                        "text = input()  # ввод русского текста для анализа\n"
                        "doc = Doc(text)  # создаём объект документа Natasha\n"
                        "doc.segment(seg)  # разбиваем текст на предложения и токены\n"
                        "doc.tag_morph(mt)  # определяем часть речи и грамматику каждого токена\n"
                        "for t in doc.tokens:  # проходим по всем токенам документа\n"
                        "    t.lemmatize(mv)  # приводим токен к начальной словарной форме\n\n"
                        "print('Предложений:', len(doc.sents))  # выводим число найденных предложений\n"
                        "print('Существительные (леммы):', [t.lemma for t in doc.tokens if t.pos == 'NOUN'])  # печатаем леммы существительных\n"
                    ),
                    "expected_output": "Предложений: 2\nСуществительные (леммы): ['ремонт', 'ноутбук', 'день', 'ул', 'гарантия']",
                    "line_breakdown": [
                        "`Segmenter` не разорвал предложение после `ул.` — получилось ровно 2 предложения.",
                        "Словоформы `ноутбуков` и `гарантия` корректно сведены к леммам `ноутбук`, `гарантия`.",
                    ],
                },
            ],
            "summary": (
                "Вы освоили сегментацию, морфологический разбор и лемматизацию русских текстов в `Natasha`."
            ),
            "tasks": [
                {
                    "id": "m07_c1",
                    "type": "code",
                    "title": "Извлечение лемм значимых слов русского текста",
                    "prompt": (
                        "Напишите функцию `lemmatize_content_words(text: str) -> list[str]`, которая с помощью `Natasha` "
                        "сегментирует и морфологически размечает текст, лемматизирует токены и возвращает список лемм "
                        "только для частей речи `{'NOUN', 'VERB', 'ADJ', 'PROPN'}` в порядке их появления."
                    ),
                    "input_description": (
                        "- `text` (`str`): русскоязычный текст (одно или несколько предложений)."
                    ),
                    "output_description": (
                        "- `list[str]`: список лемм (начальных форм слов в нижнем регистре) только для частей речи `{'NOUN', 'VERB', 'ADJ', 'PROPN'}` в порядке появления."
                    ),
                    "expected_example": "`lemmatize_content_words('Курьеры доставили новые ноутбуки.') -> ['курьер', 'доставить', 'новый', 'ноутбук']`",
                    "sample_cases": [
                        {"input": "'Курьеры доставили новые ноутбуки.'", "output": "['курьер', 'доставить', 'новый', 'ноутбук']", "explanation": "Существительные, глагол и прилагательное приведены к словарной форме"},
                        {"input": "'В Москве и Казани работают сервисные центры.'", "output": "содержит 'москва', 'центр'; НЕ содержит предлог 'в' и союз 'и'", "explanation": "Служебные части речи (ADP, CCONJ, PUNCT) отфильтрованы"},
                    ],
                    "starter_code": (
                        "import app.edu_runtime\n"
                        "from natasha import Doc, MorphVocab, NewsEmbedding, NewsMorphTagger, Segmenter\n\n"
                        "def lemmatize_content_words(text: str) -> list[str]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import app.edu_runtime\n"
                        "from natasha import Doc, MorphVocab, NewsEmbedding, NewsMorphTagger, Segmenter\n\n"
                        "_SEG = Segmenter()\n"
                        "_MV = MorphVocab()\n"
                        "_MT = NewsMorphTagger(NewsEmbedding())\n\n"
                        "def lemmatize_content_words(text: str) -> list[str]:\n"
                        "    doc = Doc(text)\n"
                        "    doc.segment(_SEG)\n"
                        "    doc.tag_morph(_MT)\n"
                        "    out = []\n"
                        "    for tok in doc.tokens:\n"
                        "        tok.lemmatize(_MV)\n"
                        "        if tok.pos in {'NOUN', 'VERB', 'ADJ', 'PROPN'} and tok.lemma:\n"
                        "            out.append(tok.lemma)\n"
                        "    return out\n"
                    ),
                    "solution_explanation": (
                        "Вынесение `_SEG`, `_MV`, `_MT` на уровень модуля позволяет не перезагружать веса `NewsEmbedding` при каждом вызове функции."
                    ),
                    "hints": [
                        "Создайте `doc = Doc(text)`, выполните `doc.segment(...)` и `doc.tag_morph(...)`.",
                        "Для каждого токена вызовите `tok.lemmatize(mv)` и проверьте `tok.pos in {'NOUN', 'VERB', 'ADJ', 'PROPN'}`.",
                    ],
                    "public_tests": (
                        "lemmas = lemmatize_content_words('Курьеры доставили новые ноутбуки.')\n"
                        "assert 'ноутбук' in lemmas and 'новый' in lemmas and len(lemmas) == 4\n"
                    ),
                    "hidden_tests": (
                        "lemmas = lemmatize_content_words('В Москве и Казани работают сервисные центры.')\n"
                        "assert 'москва' in lemmas and 'центр' in lemmas and 'и' not in lemmas\n"
                    ),
                },
                {
                    "id": "m07_c2",
                    "type": "code",
                    "title": "Подсчёт предложений и распределение частей речи",
                    "prompt": (
                        "Напишите функцию `analyze_ru_text(text: str) -> dict`, которая возвращает:\n"
                        "- `'sentences'`: число предложений (`len(doc.sents)`);\n"
                        "- `'tokens'`: число токенов без пунктуации (`tok.pos != 'PUNCT'`);\n"
                        "- `'pos_counts'`: словарь `{POS: count}` без `'PUNCT'`."
                    ),
                    "input_description": (
                        "- `text` (`str`): произвольный русскоязычный текст."
                    ),
                    "output_description": (
                        "- Словарь `{'sentences': int, 'tokens': int, 'pos_counts': dict[str, int]}` (пунктуация `'PUNCT'` исключена из `tokens` и `pos_counts`)."
                    ),
                    "expected_example": "`{'sentences': 2, 'tokens': 7, 'pos_counts': {'NOUN': 3, ...}}`",
                    "sample_cases": [
                        {"input": "'Офис находится на ул. Тверская. Доставка работает ежедневно!'", "output": "sentences=2, tokens>=7, 'PUNCT' не входит в pos_counts", "explanation": "Сокращение 'ул.' не разрывает первое предложение"},
                        {"input": "'Привет!'", "output": "sentences=1, tokens=1", "explanation": "Восклицательный знак не считается словом"},
                    ],
                    "starter_code": (
                        "import app.edu_runtime\n"
                        "from collections import Counter\n"
                        "from natasha import Doc, NewsEmbedding, NewsMorphTagger, Segmenter\n\n"
                        "def analyze_ru_text(text: str) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import app.edu_runtime\n"
                        "from collections import Counter\n"
                        "from natasha import Doc, NewsEmbedding, NewsMorphTagger, Segmenter\n\n"
                        "_SEG = Segmenter()\n"
                        "_MT = NewsMorphTagger(NewsEmbedding())\n\n"
                        "def analyze_ru_text(text: str) -> dict:\n"
                        "    doc = Doc(text)\n"
                        "    doc.segment(_SEG)\n"
                        "    doc.tag_morph(_MT)\n"
                        "    words = [t for t in doc.tokens if t.pos != 'PUNCT']\n"
                        "    return {\n"
                        "        'sentences': len(doc.sents),\n"
                        "        'tokens': len(words),\n"
                        "        'pos_counts': dict(Counter(t.pos for t in words)),\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "Исключение `PUNCT` очищает статистику от точек, запятых и тире."
                    ),
                    "hints": [
                        "Отфильтруйте токены: `words = [t for t in doc.tokens if t.pos != 'PUNCT']`.",
                        "Посчитайте частоты частей речи через `dict(Counter(t.pos for t in words))`.",
                    ],
                    "public_tests": (
                        "res = analyze_ru_text('Офис находится на ул. Тверская. Доставка работает ежедневно!')\n"
                        "assert res['sentences'] == 2 and res['tokens'] >= 7 and 'PUNCT' not in res['pos_counts']\n"
                    ),
                    "hidden_tests": (
                        "res = analyze_ru_text('Привет!')\n"
                        "assert res['sentences'] == 1 and res['tokens'] == 1\n"
                    ),
                },
            ],
        },
        {
            "id": "m07_l02",
            "title": "7.2 Извлечение именованных сущностей (NER) и разбор ошибок",
            "subtitle": "PER, ORG, LOC, нормализация спанов и диагностика ложных срабатываний",
            "duration_min": 35,
            "is_advanced": False,
            "prerequisites": ["m07_l01"],
            "edu_llm_mode": False,
            "goal": (
                "Извлекать и нормализовать именованные сущности (персоны, организации, локации) в `Natasha`, "
                "оценивать качество NER по Precision/Recall и находить причины типичных ошибок на нестандартных текстах."
            ),
            "sources": [
                "Официальная документация natasha==1.6.0: NewsNERTagger, Doc.spans",
                "Жерон, «Прикладное машинное обучение...»: Глава 3 «Анализ ошибок» (PDF 143–146)",
            ],
            "glossary": [
                {"term": "NER (Named Entity Recognition)", "definition": "Задача поиска и классификации именованных сущностей в тексте: `PER` (люди), `ORG` (организации), `LOC` (география)."},
                {"term": "Нормализация спана (`span.normalize`)", "definition": "Приведение найденного словосочетания к именительному падежу: `'в Санкт-Петербурге'` -> `'Санкт-Петербург'`, `'Дмитрия Орлова'` -> `'Дмитрий Орлов'`."},
            ],
            "theory_sections": [
                {
                    "heading": "Как работает NER в Natasha и где он даёт сбой",
                    "body": (
                        "`NewsNERTagger` обучен на новостных корпусах (формальный русский язык с правильной капитализацией). "
                        "Для нормализации сущностей обязателен синтаксический и морфологический этап: `segment -> tag_morph -> tag_ner -> span.normalize(mv)`.\n\n"
                        "**Разбор типичных ошибок NER на примерах:**\n"
                        "1. **Нижний регистр / чаты:** в тексте `'иван петров из москвы'` модель теряет сигнал заглавных букв -> `False Negative` (пропуск сущности).\n"
                        "2. **Англоязычные бренды и аббревиатуры:** `'WireGuard'`, `'Jira'`, `'СДЭК'` могут не распознаться как `ORG` или получить неверный тип, потому что их не было в новостной выборке.\n"
                        "3. **Пересечение ролей (метонимия):** `'Москва объявила'` — формально `LOC`, по смыслу `ORG`.\n"
                        "**Как исправлять на практике:** комбинировать нейросетевой NER `Natasha` с корпоративным словарём сущностей (гибридный постпроцессинг) и регулярно считать Precision/Recall по эталонной разметке."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: NER на корпоративном документе + демонстрация сбоя в нижнем регистре",
                    "input_data": "Строка текста с именем и городом через input() (сравнивается с .lower())",
                    "stdin": "Мария Волкова работает в офисе в Екатеринбурге.\n",
                    "code": (
                        "import app.edu_runtime  # адаптер совместимости Python 3.12 для pymorphy2\n"
                        "from natasha import Doc, MorphVocab, NewsEmbedding, NewsMorphTagger, NewsNERTagger, Segmenter  # инструменты NER\n\n"
                        "seg, mv, emb = Segmenter(), MorphVocab(), NewsEmbedding()  # инициализируем сегментатор, словарь и эмбеддинги\n"
                        "mt, nt = NewsMorphTagger(emb), NewsNERTagger(emb)  # создаём морфоанализатор и NER-модель\n\n"
                        "raw_text = input()  # ввод русского текста с сохранением заглавных букв\n"
                        "for text in [raw_text, raw_text.lower()]:  # сравниваем исходный регистр и нижний регистр\n"
                        "    d = Doc(text)  # создаём документ для текущей версии текста\n"
                        "    d.segment(seg)  # сегментируем на предложения и токены\n"
                        "    d.tag_morph(mt)  # выполняем морфологический разбор\n"
                        "    d.tag_ner(nt)  # извлекаем именованные сущности (PER, ORG, LOC)\n"
                        "    for s in d.spans:  # перебираем найденные сущности\n"
                        "        s.normalize(mv)  # приводим сущность к именительному падежу\n"
                        "    print([(s.type, s.normal) for s in d.spans])  # выводим список пар (тип, нормальная форма)\n"
                    ),
                    "expected_output": "[('PER', 'Мария Волкова'), ('LOC', 'Екатеринбург')]\n[]",
                    "line_breakdown": [
                        "На нормализованном тексте с заглавными буквами найдены и приведены к именительному падежу обе сущности (`Екатеринбурге -> Екатеринбург`).",
                        "На том же тексте в нижнем регистре модель пропустила 100% сущностей — яркий пример того, почему нельзя делать `.lower()` перед NER!",
                    ],
                },
            ],
            "summary": (
                "Вы научились извлекать сущности в `Natasha` и диагностировать сбои NER. Закрепите это в задачах и quiz!"
            ),
            "tasks": [
                {
                    "id": "m07_c3",
                    "type": "code",
                    "title": "Извлечение и нормализация сущностей по типам (PER/ORG/LOC)",
                    "prompt": (
                        "Напишите функцию `extract_entities(text: str) -> dict[str, list[str]]`, которая прогоняет `text` через `Natasha` "
                        "(сегментация, морфология, NER, нормализация спанов) и возвращает словарь с ключами `'PER'`, `'ORG'`, `'LOC'`, "
                        "где значения — отсортированные списки уникальных нормализованных сущностей (`span.normal`)."
                    ),
                    "input_description": (
                        "- `text` (`str`): русский текст с сохранением заглавных букв (имена, организации, города)."
                    ),
                    "output_description": (
                        "- Словарь `{'PER': list[str], 'ORG': list[str], 'LOC': list[str]}` с отсортированными уникальными нормализованными сущностями (`span.normal`)."
                    ),
                    "expected_example": "`{'PER': ['Алексей Смирнов'], 'ORG': ['ТехноМир'], 'LOC': ['Москва']}`",
                    "sample_cases": [
                        {"input": "'Алексей Смирнов руководит сервисом компании ТехноМир в Москве.'", "output": "'Алексей Смирнов' в PER, 'Москва' в LOC", "explanation": "'в Москве' нормализуется в именительный падеж 'Москва'"},
                        {"input": "'Дмитрий Орлов вылетел из Казани в Новосибирск.'", "output": "'Дмитрий Орлов' в PER, 'Казань' и 'Новосибирск' в LOC", "explanation": "Оба города нормализованы и отсортированы"},
                    ],
                    "starter_code": (
                        "import app.edu_runtime\n"
                        "from natasha import Doc, MorphVocab, NewsEmbedding, NewsMorphTagger, NewsNERTagger, Segmenter\n\n"
                        "def extract_entities(text: str) -> dict[str, list[str]]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import app.edu_runtime\n"
                        "from natasha import Doc, MorphVocab, NewsEmbedding, NewsMorphTagger, NewsNERTagger, Segmenter\n\n"
                        "_SEG = Segmenter()\n"
                        "_MV = MorphVocab()\n"
                        "_EMB = NewsEmbedding()\n"
                        "_MT = NewsMorphTagger(_EMB)\n"
                        "_NT = NewsNERTagger(_EMB)\n\n"
                        "def extract_entities(text: str) -> dict[str, list[str]]:\n"
                        "    doc = Doc(text)\n"
                        "    doc.segment(_SEG)\n"
                        "    doc.tag_morph(_MT)\n"
                        "    doc.tag_ner(_NT)\n"
                        "    buckets: dict[str, set[str]] = {'PER': set(), 'ORG': set(), 'LOC': set()}\n"
                        "    for span in doc.spans:\n"
                        "        span.normalize(_MV)\n"
                        "        if span.type in buckets and span.normal:\n"
                        "            buckets[span.type].add(span.normal)\n"
                        "    return {k: sorted(v) for k, v in buckets.items()}\n"
                    ),
                    "solution_explanation": (
                        "Нормализация спанов превращает `'в Москве'` и `'Москвы'` в единый ключ `'Москва'`, а `set` удаляет дубликаты."
                    ),
                    "hints": [
                        "Инициализируйте `buckets = {'PER': set(), 'ORG': set(), 'LOC': set()}`.",
                        "Для каждого `span` в `doc.spans` вызовите `span.normalize(_MV)` и добавьте `span.normal` в соответствующее множество.",
                    ],
                    "public_tests": (
                        "ents = extract_entities('Алексей Смирнов руководит сервисом компании ТехноМир в Москве.')\n"
                        "assert 'Алексей Смирнов' in ents['PER'] and 'Москва' in ents['LOC']\n"
                    ),
                    "hidden_tests": (
                        "ents = extract_entities('Дмитрий Орлов вылетел из Казани в Новосибирск.')\n"
                        "assert 'Дмитрий Орлов' in ents['PER'] and 'Казань' in ents['LOC'] and 'Новосибирск' in ents['LOC']\n"
                    ),
                },
                {
                    "id": "m07_c4",
                    "type": "code",
                    "title": "Гибридный NER со словарём доменов и расчёт Precision/Recall",
                    "prompt": (
                        "Напишите функцию `evaluate_ner_sets(predicted: set[tuple[str, str]], gold: set[tuple[str, str]]) -> dict`, "
                        "которая сравнивает множество найденных пар `(type, normal)` с эталоном `gold` и возвращает словарь:\n"
                        "`{'tp': int, 'fp': list, 'fn': list, 'precision': float, 'recall': float, 'f1': float}` "
                        "(списки `fp` и `fn` отсортированы, метрики округлены до 4 знаков, при делении на 0 возвращать `0.0`)."
                    ),
                    "input_description": (
                        "- `predicted` (`set[tuple[str, str]]`): найденные моделью пары `(тип, сущность)`.\n"
                        "- `gold` (`set[tuple[str, str]]`): эталонная разметка пар `(тип, сущность)`."
                    ),
                    "output_description": (
                        "- Словарь `{'tp': int, 'fp': list, 'fn': list, 'precision': float, 'recall': float, 'f1': float}` "
                        "(списки `fp`/`fn` отсортированы, метрики округлены до 4 знаков, при делении на 0 → `0.0`)."
                    ),
                    "expected_example": "Чётко показывает ложные срабатывания (`fp`) и пропуски (`fn`)",
                    "sample_cases": [
                        {"input": "pred={('LOC','Москва'),('ORG','СДЭК')}, gold={('LOC','Москва'),('ORG','ТехноМир')}", "output": "tp=1, fp=[('ORG','СДЭК')], fn=[('ORG','ТехноМир')], precision=0.5, recall=0.5, f1=0.5", "explanation": "1 совпадение, 1 лишняя сущность и 1 пропуск"},
                        {"input": "pred=set(), gold={('PER','Иван')}", "output": "tp=0, precision=0.0, recall=0.0, f1=0.0", "explanation": "Безопасная защита от деления на ноль"},
                    ],
                    "starter_code": (
                        "def evaluate_ner_sets(predicted: set[tuple[str, str]], gold: set[tuple[str, str]]) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "def evaluate_ner_sets(predicted: set[tuple[str, str]], gold: set[tuple[str, str]]) -> dict:\n"
                        "    tp_set = predicted & gold\n"
                        "    fp_set = predicted - gold\n"
                        "    fn_set = gold - predicted\n"
                        "    tp = len(tp_set)\n"
                        "    prec = tp / len(predicted) if predicted else 0.0\n"
                        "    rec = tp / len(gold) if gold else 0.0\n"
                        "    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0\n"
                        "    return {\n"
                        "        'tp': tp,\n"
                        "        'fp': sorted(fp_set),\n"
                        "        'fn': sorted(fn_set),\n"
                        "        'precision': round(prec, 4),\n"
                        "        'recall': round(rec, 4),\n"
                        "        'f1': round(f1, 4),\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "Разложение ошибок на `fp` (ложные срабатывания) и `fn` (пропущенные сущности) — главный инструмент анализа качества NER."
                    ),
                    "hints": [
                        "Используйте операции над множествами: `&` для TP, `-` для FP и FN.",
                        "Защитите деление на 0 проверкой `if predicted else 0.0`.",
                    ],
                    "public_tests": (
                        "res = evaluate_ner_sets({('LOC', 'Москва'), ('ORG', 'СДЭК')}, {('LOC', 'Москва'), ('ORG', 'ТехноМир')})\n"
                        "assert res['tp'] == 1 and res['fp'] == [('ORG', 'СДЭК')] and res['fn'] == [('ORG', 'ТехноМир')] and res['f1'] == 0.5\n"
                    ),
                    "hidden_tests": (
                        "res = evaluate_ner_sets(set(), {('PER', 'Иван')})\n"
                        "assert res['precision'] == 0.0 and res['recall'] == 0.0 and res['f1'] == 0.0\n"
                    ),
                },
                {
                    "id": "m07_q1",
                    "type": "quiz",
                    "quiz_kind": "bugfix",
                    "question": "Разработчик перед запуском `NewsNERTagger` в `Natasha` выполнил `text = text.lower()`, и полнота NER упала с 92% до 15%. Почему?",
                    "code_snippet": (
                        "doc = Doc(text.lower())\n"
                        "doc.segment(segmenter)\n"
                        "doc.tag_ner(ner_tagger)\n"
                    ),
                    "options": [
                        "`NewsNERTagger` опирается на заглавные буквы как один из главных признаков имён, компаний и городов; приведение к нижнему регистру разрушает этот сигнал",
                        "`Natasha` технически не принимает строчные буквы кириллицы",
                        "`Doc` сам удаляет все слова в нижнем регистре",
                        "Потому что нужно сначала вызвать `span.normalize`, а потом `doc.segment`",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "Модель NER обучена на новостных текстах с сохранением регистра. Приводите текст к нижнему регистру **после** NER "
                        "(или для поиска по леммам), но никогда не перед извлечением сущностей."
                    ),
                },
            ],
        },
    ],
}
