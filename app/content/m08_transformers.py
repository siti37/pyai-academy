"""Модуль 8: Трансформеры (токенизация, эмбеддинги, Self-Attention, предобученные модели и базовое дообучение)."""

from __future__ import annotations

MODULE = {
    "id": "m08",
    "order": 8,
    "title": "Трансформеры (Transformers)",
    "short_title": "Transformers",
    "description": (
        "Архитектура современных языковых моделей с transformers==5.17.0 и PyTorch: подсловная токенизация "
        "(WordPiece/BPE), эмбеддинги, механизм масштабируемого самовнимания (Scaled Dot-Product Attention), "
        "запуск предобученных моделей и базовое дообучение на небольшом датасете."
    ),
    "badge": "Transformers",
    "prerequisites": ["m06", "m07"],
    "library_versions": ["transformers==5.17.0", "tokenizers==0.23.3", "torch==2.15.0"],
    "lessons": [
        {
            "id": "m08_l01",
            "title": "8.1 Токенизация, эмбеддинги и механизм самовнимания (Self-Attention)",
            "subtitle": "От эмбеддингов слов и RNN (Жерон Гл. 14) к параллельному Self-Attention",
            "duration_min": 35,
            "is_advanced": False,
            "prerequisites": ["m06_l02", "m07_l01"],
            "edu_llm_mode": False,
            "goal": (
                "Понять, зачем нужна подсловная токенизация, как строятся векторные эмбеддинги "
                "и как пошагово вычисляется формула Scaled Dot-Product Attention."
            ),
            "sources": [
                "Жерон, «Прикладное машинное обучение...»: Глава 14 «Векторные представления слов и кодировщик-декодировщик» (PDF 517–523, печ. 516–522)",
                "Официальная документация Hugging Face `transformers==5.17.0` и `tokenizers==0.23.3`",
            ],
            "glossary": [
                {"term": "Подсловная токенизация (BPE / WordPiece)", "definition": "Разбиение редких слов на частые части (`'переоформление'` -> `['пере', '##оформл', '##ение']`), чтобы словарь оставался компактным и не было `[UNK]`."},
                {"term": "Эмбеддинг (Embedding)", "definition": "Плотный числовой вектор фиксированной размерности $d$, кодирующий смысл токена или предложения; близкие по смыслу тексты имеют высокое косинусное сходство."},
                {"term": "Self-Attention (Q, K, V)", "definition": "Механизм сопоставления каждого токена со всеми остальными за один матричный шаг: $\\text{Attention}(Q,K,V)=\\text{softmax}\\left(\\frac{QK^T}{\\sqrt{d_k}}\\right)V$."},
            ],
            "theory_sections": [
                {
                    "heading": "Зачем Transformers заменили RNN и откуда берётся $\\sqrt{d_k}$",
                    "body": (
                        "В Гл. 14 О. Жерон объясняет проблему RNN: слова обрабатываются **последовательно**, поэтому на длинных текстах градиент затухает, "
                        "а обучение нельзя распараллелить вдоль длины текста. **Трансформер** заменяет рекуррентность на **Self-Attention**:\n"
                        "1. Каждый токен проецируется в три вектора: **Query** ($Q$, что ищем), **Key** ($K$, что предлагаем), **Value** ($V$, какую информацию передаём).\n"
                        "2. Скалярные произведения $Q K^T$ измеряют релевантность пар токенов.\n"
                        "3. **Числовой пример деления на $\\sqrt{d_k}$:** если $d_k = 64$, а элементы $Q, K$ имеют дисперсию 1, то дисперсия скалярного произведения равна 64 (разброс ±8). "
                        "В `softmax([8, -8])` вероятности схлопнутся в `[1.0, 0.0]` с нулевыми градиентами! Деление на $\\sqrt{64} = 8$ возвращает дисперсию к 1."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Минимальный пример: формы тензоров в Scaled Dot-Product Attention",
                    "input_data": "Размер батча, длина последовательности и размерность d_k через пробел (1 3 4)",
                    "stdin": "1 3 4\n",
                    "code": (
                        "import math  # модуль математических функций (квадратный корень)\n"
                        "import torch  # подключаем PyTorch для тензорных операций\n\n"
                        "b, seq_len, d_k = map(int, input().split())  # ввод батча B, длины T и размерности d_k\n"
                        "torch.manual_seed(0)  # фиксируем seed для воспроизводимости\n"
                        "Q = torch.randn(b, seq_len, d_k)  # матрица запросов Query формы (B, T, d_k)\n"
                        "K = torch.randn(b, seq_len, d_k)  # матрица ключей Key формы (B, T, d_k)\n"
                        "V = torch.randn(b, seq_len, d_k)  # матрица значений Value формы (B, T, d_k)\n"
                        "scores = (Q @ K.transpose(-2, -1)) / math.sqrt(Q.size(-1))  # скалярные произведения QK^T / sqrt(d_k)\n"
                        "weights = torch.softmax(scores, dim=-1)  # нормируем оценки внимания в вероятности по строкам\n"
                        "context = weights @ V  # взвешенная сумма векторов значений V\n"
                        "print('weights shape:', tuple(weights.shape), '| row sum:', round(float(weights[0, 0].sum()), 4))  # форма и сумма весов\n"
                        "print('context shape:', tuple(context.shape))  # печатаем итоговую форму контекста\n"
                    ),
                    "expected_output": "weights shape: (1, 3, 3) | row sum: 1.0\ncontext shape: (1, 3, 4)",
                    "line_breakdown": [
                        "`K.transpose(-2, -1)` меняет последние две оси `(B, T, D) -> (B, D, T)` для матричного умножения.",
                        "Каждая строка матрицы весов `weights` суммируется строго к `1.0`.",
                    ],
                },
            ],
            "summary": (
                "Вы поняли математику внимания и работу токенизатора. Реализуйте Attention с маской и токенизацию батча!"
            ),
            "tasks": [
                {
                    "id": "m08_c1",
                    "type": "code",
                    "title": "Реализация Scaled Dot-Product Attention с поддержкой attention_mask",
                    "prompt": (
                        "Напишите функцию `scaled_dot_product_attention(Q, K, V, mask=None) -> tuple[torch.Tensor, torch.Tensor]`, "
                        "которая вычисляет `scores = (Q @ K.transpose(-2, -1)) / math.sqrt(Q.size(-1))`. "
                        "Если передана булева или 0/1 маска `mask` формы `(B, T)` (где `0` — PAD-токены), замаскируйте соответствующие столбцы `scores` "
                        "значением `-1e9` до `softmax(..., dim=-1)`. Верните `(output, weights)`."
                    ),
                    "input_description": (
                        "- `Q, K, V` (`torch.Tensor`): 3D-тензоры формы `(B, T, D)`.\n"
                        "- `mask` (`torch.Tensor | None`): опциональная маска формы `(B, T)`, где `1` — реальный токен, `0` — PAD."
                    ),
                    "output_description": (
                        "- Кортеж `(output: (B, T, D), weights: (B, T, T))`.\n"
                        "- Каждая строка `weights` суммируется к `1.0`, а на позициях с `mask == 0` вес внимания равен `0.0`."
                    ),
                    "expected_example": "Веса внимания на позициях, где `mask == 0`, равны `0.0`",
                    "sample_cases": [
                        {"input": "Q=K=ones(1,3,4), V=arange(12).reshape(1,3,4), mask=[[1,1,0]]", "output": "out.shape=(1,3,4), weights[0,0]≈[0.5, 0.5, 0.0]", "explanation": "3-й токен замаскирован (-1e9 до softmax), вес распределился поровну 0.5/0.5"},
                        {"input": "Q, K, V формы (2, 4, 8), mask=None", "output": "weights.sum(dim=-1) == ones(2, 4)", "explanation": "Без маски все строки весов нормированы к 1"},
                    ],
                    "starter_code": (
                        "import math\n"
                        "import torch\n\n"
                        "def scaled_dot_product_attention(\n"
                        "    Q: torch.Tensor, K: torch.Tensor, V: torch.Tensor, mask: torch.Tensor | None = None\n"
                        ") -> tuple[torch.Tensor, torch.Tensor]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import math\n"
                        "import torch\n\n"
                        "def scaled_dot_product_attention(\n"
                        "    Q: torch.Tensor, K: torch.Tensor, V: torch.Tensor, mask: torch.Tensor | None = None\n"
                        ") -> tuple[torch.Tensor, torch.Tensor]:\n"
                        "    d_k = Q.size(-1)\n"
                        "    scores = (Q @ K.transpose(-2, -1)) / math.sqrt(d_k)\n"
                        "    if mask is not None:\n"
                        "        key_mask = mask.unsqueeze(1)  # (B, 1, T)\n"
                        "        scores = scores.masked_fill(key_mask == 0, -1e9)\n"
                        "    weights = torch.softmax(scores, dim=-1)\n"
                        "    out = weights @ V\n"
                        "    return out, weights\n"
                    ),
                    "solution_explanation": (
                        "Расширение `mask.unsqueeze(1)` до `(B, 1, T)` позволяет broadcasting занулить веса всех ключей на PAD-позициях для каждого запроса."
                    ),
                    "hints": [
                        "Посчитайте `scores = (Q @ K.transpose(-2, -1)) / math.sqrt(Q.size(-1))`.",
                        "Для маски используйте `scores = scores.masked_fill(mask.unsqueeze(1) == 0, -1e9)`.",
                    ],
                    "public_tests": (
                        "import torch\n"
                        "Q = torch.ones(1, 3, 4); K = torch.ones(1, 3, 4); V = torch.arange(12.0).reshape(1, 3, 4)\n"
                        "mask = torch.tensor([[1, 1, 0]])\n"
                        "out, w = scaled_dot_product_attention(Q, K, V, mask)\n"
                        "assert tuple(out.shape) == (1, 3, 4) and float(w[0, 0, 2]) < 1e-6\n"
                        "assert abs(float(w[0, 0, 0]) - 0.5) < 1e-4\n"
                    ),
                    "hidden_tests": (
                        "import torch\n"
                        "torch.manual_seed(1)\n"
                        "Q, K, V = torch.randn(2, 4, 8), torch.randn(2, 4, 8), torch.randn(2, 4, 8)\n"
                        "out, w = scaled_dot_product_attention(Q, K, V)\n"
                        "assert torch.allclose(w.sum(dim=-1), torch.ones(2, 4), atol=1e-5)\n"
                    ),
                },
                {
                    "id": "m08_c2",
                    "type": "code",
                    "title": "Токенизация батча с padding и attention_mask в Hugging Face",
                    "prompt": (
                        "Напишите функцию `encode_ru_batch(texts: list[str], max_length: int = 12) -> dict`, которая строит локальный "
                        "`PreTrainedTokenizerFast` через `build_local_tiny_bert(texts)` (из `app.edu_runtime`), кодирует `texts` с "
                        "`padding=True, truncation=True, max_length=max_length, return_tensors='pt'` и возвращает словарь:\n"
                        "`{'input_ids_shape': tuple, 'attention_mask_shape': tuple, 'pad_tokens_count': int}`."
                    ),
                    "input_description": (
                        "- `texts` (`list[str]`): список русских текстов разной длины.\n"
                        "- `max_length` (`int`, по умолчанию `12`): максимальное число токенов после обрезки (`truncation=True`)."
                    ),
                    "output_description": (
                        "- Словарь `{'input_ids_shape': tuple, 'attention_mask_shape': tuple, 'pad_tokens_count': int}`."
                    ),
                    "expected_example": "У более коротких фраз в `attention_mask` появляются нули (`pad_tokens_count > 0`)",
                    "sample_cases": [
                        {"input": "['привет', 'доставка ноутбука в москву за два дня'], max_length=12", "output": "input_ids_shape[0]==2, pad_tokens_count > 0", "explanation": "Короткая фраза 'привет' дополнена PAD-токенами до длины второй фразы"},
                        {"input": "['один два три четыре пять шесть семь'], max_length=4", "output": "input_ids_shape[1] <= 4", "explanation": "truncation=True обрезает длинную последовательность до max_length"},
                    ],
                    "starter_code": (
                        "from app.edu_runtime import build_local_tiny_bert\n\n"
                        "def encode_ru_batch(texts: list[str], max_length: int = 12) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from app.edu_runtime import build_local_tiny_bert\n\n"
                        "def encode_ru_batch(texts: list[str], max_length: int = 12) -> dict:\n"
                        "    tokenizer, _ = build_local_tiny_bert(texts)\n"
                        "    enc = tokenizer(texts, padding=True, truncation=True, max_length=max_length, return_tensors='pt')\n"
                        "    pad_cnt = int((enc['attention_mask'] == 0).sum().item())\n"
                        "    return {\n"
                        "        'input_ids_shape': tuple(enc['input_ids'].shape),\n"
                        "        'attention_mask_shape': tuple(enc['attention_mask'].shape),\n"
                        "        'pad_tokens_count': pad_cnt,\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "`padding=True` выравнивает батч по длине самой длинной фразы (не выше `max_length`), помечая добавленные позиции нулями в `attention_mask`."
                    ),
                    "hints": [
                        "Получите токенизатор: `tokenizer, _ = build_local_tiny_bert(texts)`.",
                        "Число PAD-токенов равно `int((enc['attention_mask'] == 0).sum().item())`.",
                    ],
                    "public_tests": (
                        "res = encode_ru_batch(['привет', 'доставка ноутбука в москву за два дня'], max_length=12)\n"
                        "assert res['input_ids_shape'][0] == 2 and res['input_ids_shape'] == res['attention_mask_shape']\n"
                        "assert res['pad_tokens_count'] > 0\n"
                    ),
                    "hidden_tests": (
                        "res = encode_ru_batch(['один два три четыре пять шесть семь'], max_length=4)\n"
                        "assert res['input_ids_shape'][1] <= 4\n"
                    ),
                },
            ],
        },
        {
            "id": "m08_l02",
            "title": "8.2 Запуск моделей Transformers и базовое дообучение (Fine-tuning)",
            "subtitle": "BertForSequenceClassification: инференс, цикл дообучения и переключение на реальные чекпоинты Hub",
            "duration_min": 35,
            "is_advanced": False,
            "prerequisites": ["m08_l01", "m06_l02"],
            "edu_llm_mode": True,
            "goal": (
                "Запускать классификацию текстов через `transformers.BertForSequenceClassification`, выполнять базовое дообучение "
                "на небольшом русскоязычном датасете и знать, как подключить реальную предобученную модель вроде `cointegrated/rubert-tiny2`."
            ),
            "sources": [
                "Официальная документация Hugging Face `transformers==5.17.0`: AutoTokenizer, AutoModelForSequenceClassification, Fine-tuning",
                "Жерон, «Прикладное машинное обучение...»: Глава 11 «Повторное использование заранее обученных слоёв» (PDF 367–376)",
            ],
            "glossary": [
                {"term": "Дообучение (Fine-tuning)", "definition": "Адаптация предобученной языковой модели под вашу задачу (например, классификацию обращений) с малым learning rate (обычно `2e-5 .. 5e-5` для крупных моделей)."},
                {"term": "Логиты (logits)", "definition": "Ненормированные оценки классов на выходе классификационной «головы» трансформера до применения `softmax`."},
            ],
            "theory_sections": [
                {
                    "heading": "Учебный офлайн-режим vs реальные модели Hugging Face",
                    "body": (
                        "В учебном режиме на сайте мы используем компактную **реальную** архитектуру `BertForSequenceClassification` (`transformers==5.17.0`) "
                        "с 2 слоями внимания (`build_local_tiny_bert`), которая обучается и запускается на CPU за доли секунды без скачивания сотен мегабайт.\n\n"
                        "**Как переключиться на реальную предобученную модель (локально с интернетом):**\n"
                        "```python\n"
                        "from transformers import AutoTokenizer, AutoModelForSequenceClassification\n"
                        "model_id = 'cointegrated/rubert-tiny2'  # лёгкий русскоязычный BERT (~118 MB)\n"
                        "tokenizer = AutoTokenizer.from_pretrained(model_id)\n"
                        "model = AutoModelForSequenceClassification.from_pretrained(model_id, num_labels=2)\n"
                        "```\n"
                        "Весь остальной код (токенизация, `outputs = model(**batch, labels=y)`, `outputs.loss.backward()`) остаётся **абсолютно идентичным**!"
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: прямой проход и loss в BertForSequenceClassification",
                    "input_data": "Число фраз (4), сами фразы построчно и строка меток классов (0 0 1 1)",
                    "stdin": "4\nгде курьер доставка\nтариф сдэк казань\nхочу возврат ноутбука\nгарантийный ремонт чек\n0 0 1 1\n",
                    "code": (
                        "import torch  # подключаем PyTorch\n"
                        "from app.edu_runtime import build_local_tiny_bert  # локальная компактная модель BERT\n\n"
                        "n = int(input())  # ввод количества текстов в батче\n"
                        "texts = [input() for _ in range(n)]  # построчный ввод n текстов обращений\n"
                        "labels = torch.tensor(list(map(int, input().split())), dtype=torch.long)  # ввод целевых меток классов\n"
                        "tok, model = build_local_tiny_bert(texts, num_labels=2)  # создаём токенизатор и классификатор BERT\n"
                        "enc = tok(texts, padding=True, truncation=True, return_tensors='pt')  # токенизируем батч с паддингом\n"
                        "out = model(**enc, labels=labels)  # прямой проход и автоматический расчёт CrossEntropyLoss\n"
                        "print('logits shape:', tuple(out.logits.shape), '| loss > 0:', float(out.loss) > 0)  # печатаем форму логитов и проверку loss\n"
                    ),
                    "expected_output": "logits shape: (4, 2) | loss > 0: True",
                    "line_breakdown": [
                        "При передаче `labels=labels` модель `BertForSequenceClassification` сама вычисляет `CrossEntropyLoss` и возвращает его в `out.loss`.",
                    ],
                },
            ],
            "summary": (
                "Вы освоили работу с `Transformers` и базовое дообучение. Переходим к практике и quiz!"
            ),
            "tasks": [
                {
                    "id": "m08_c3",
                    "type": "code",
                    "title": "Дообучение классификатора BertForSequenceClassification на мини-датасете",
                    "prompt": (
                        "Напишите функцию `finetune_tiny_classifier(texts: list[str], labels: list[int], epochs: int = 35) -> dict`, которая:\n"
                        "1) создаёт `(tokenizer, model)` через `build_local_tiny_bert(texts, num_labels=len(set(labels)))`;\n"
                        "2) токенизирует `texts` с `padding=True, truncation=True, return_tensors='pt'`;\n"
                        "3) обучает модель `epochs` шагов с `AdamW(model.parameters(), lr=5e-3)`, записывая `start_loss` (на 1-й эпохе) и `end_loss` (на последней);\n"
                        "4) в режиме `eval()` вычисляет точность `train_acc` на тех же примерах и возвращает `{'start_loss': ..., 'end_loss': ..., 'train_acc': ..., 'model': model, 'tokenizer': tokenizer}`."
                    ),
                    "input_description": (
                        "- `texts` (`list[str]`): обучающие тексты.\n"
                        "- `labels` (`list[int]`): целочисленные метки классов `0..K-1`.\n"
                        "- `epochs` (`int`, по умолчанию `35`): число шагов оптимизации `AdamW`."
                    ),
                    "output_description": (
                        "- Словарь `{'start_loss': float, 'end_loss': float, 'train_acc': float, 'model': BertForSequenceClassification, 'tokenizer': PreTrainedTokenizerFast}`.\n"
                        "- `end_loss < start_loss` и `train_acc >= 0.83`."
                    ),
                    "expected_example": "`end_loss < start_loss` и `train_acc >= 0.85`",
                    "sample_cases": [
                        {"input": "6 фраз (доставка=0 / возврат=1), epochs=35", "output": "end_loss < start_loss, train_acc >= 0.83", "explanation": "Дообучение снижает CrossEntropyLoss и поднимает точность"},
                        {"input": "4 фразы (vpn=0 / бонусы=1), epochs=35", "output": "end_loss < 0.4, train_acc == 1.0", "explanation": "Модель безошибочно разделяет 2 тематики"},
                    ],
                    "starter_code": (
                        "import torch\n"
                        "from app.edu_runtime import build_local_tiny_bert\n\n"
                        "def finetune_tiny_classifier(texts: list[str], labels: list[int], epochs: int = 35) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import torch\n"
                        "from app.edu_runtime import build_local_tiny_bert\n\n"
                        "def finetune_tiny_classifier(texts: list[str], labels: list[int], epochs: int = 35) -> dict:\n"
                        "    tok, model = build_local_tiny_bert(texts, num_labels=len(set(labels)))\n"
                        "    enc = tok(texts, padding=True, truncation=True, return_tensors='pt')\n"
                        "    y = torch.tensor(labels, dtype=torch.long)\n"
                        "    opt = torch.optim.AdamW(model.parameters(), lr=5e-3)\n"
                        "    start_loss = None\n"
                        "    end_loss = 0.0\n"
                        "    model.train()\n"
                        "    for _ in range(epochs):\n"
                        "        opt.zero_grad()\n"
                        "        out = model(**enc, labels=y)\n"
                        "        val = float(out.loss.item())\n"
                        "        if start_loss is None:\n"
                        "            start_loss = val\n"
                        "        out.loss.backward()\n"
                        "        opt.step()\n"
                        "        end_loss = val\n"
                        "    model.eval()\n"
                        "    with torch.no_grad():\n"
                        "        preds = model(**enc).logits.argmax(dim=1)\n"
                        "        acc = float((preds == y).float().mean().item())\n"
                        "    return {\n"
                        "        'start_loss': round(start_loss or 0.0, 4),\n"
                        "        'end_loss': round(end_loss, 4),\n"
                        "        'train_acc': round(acc, 4),\n"
                        "        'model': model,\n"
                        "        'tokenizer': tok,\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "Оптимизатор `AdamW` (с раздельным weight decay) — стандарт для дообучения всех трансформеров."
                    ),
                    "hints": [
                        "Передавайте `**enc, labels=y` прямо в `model(...)`.",
                        "Зафиксируйте `start_loss` на первой итерации, а `end_loss` обновляйте на каждой.",
                    ],
                    "public_tests": (
                        "texts = ['курьер доставка москва', 'тариф сдэк казань', 'доставка заказа домой', 'возврат ноутбука чек', 'гарантийный ремонт сервис', 'возврат денег товар']\n"
                        "labels = [0, 0, 0, 1, 1, 1]\n"
                        "res = finetune_tiny_classifier(texts, labels, epochs=35)\n"
                        "assert res['end_loss'] < res['start_loss'] and res['train_acc'] >= 0.83\n"
                    ),
                    "hidden_tests": (
                        "texts = ['vpn wireguard ключ', 'jira доступ сеть', 'кэшбэк бонусы баллы', 'программа лояльности скидка']\n"
                        "res = finetune_tiny_classifier(texts, [0, 0, 1, 1], epochs=35)\n"
                        "assert res['end_loss'] < 0.4 and res['train_acc'] == 1.0\n"
                    ),
                },
                {
                    "id": "m08_c4",
                    "type": "code",
                    "title": "Семантический поиск ближайшего документа по эмбеддингам",
                    "prompt": (
                        "Напишите функцию `rank_by_embeddings(query: str, docs: list[str], top_k: int = 2) -> list[tuple[int, float]]`, "
                        "использующую `EduEmbeddings(dim=128)` и `cosine_sim` (из `app.edu_runtime`): "
                        "вычислите косинусное сходство запроса со всеми документами и верните топ-`top_k` пар `(doc_index, round(score, 4))`, "
                        "отсортированных по убыванию сходства."
                    ),
                    "input_description": (
                        "- `query` (`str`): поисковый запрос.\n"
                        "- `docs` (`list[str]`): список текстов документов.\n"
                        "- `top_k` (`int`, по умолчанию `2`): сколько лучших документов вернуть."
                    ),
                    "output_description": (
                        "- Список `list[tuple[int, float]]` длины `<= top_k`: пары `(индекс_документа, косинусное_сходство)`, отсортированные по убыванию сходства (округление до 4 знаков)."
                    ),
                    "expected_example": "Документ про доставку занимает 1-е место по запросу `'стоимость курьерской доставки'`",
                    "sample_cases": [
                        {"input": "query='сколько стоит курьерская доставка в Москве', 3 документа, top_k=2", "output": "[(1, score_1), (..., score_2)] где индекс 1 — документ про доставку", "explanation": "Максимальное косинусное сходство у релевантного документа"},
                        {"input": "query='получить ключ VPN', 2 документа, top_k=1", "output": "[(1, score)]", "explanation": "top_k=1 возвращает ровно один самый близкий документ"},
                    ],
                    "starter_code": (
                        "from app.edu_runtime import EduEmbeddings, cosine_sim\n\n"
                        "def rank_by_embeddings(query: str, docs: list[str], top_k: int = 2) -> list[tuple[int, float]]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from app.edu_runtime import EduEmbeddings, cosine_sim\n\n"
                        "def rank_by_embeddings(query: str, docs: list[str], top_k: int = 2) -> list[tuple[int, float]]:\n"
                        "    emb = EduEmbeddings(dim=128)\n"
                        "    q_vec = emb.embed_query(query)\n"
                        "    d_vecs = emb.embed_documents(docs)\n"
                        "    scored = [(i, round(float(cosine_sim(q_vec, v)), 4)) for i, v in enumerate(d_vecs)]\n"
                        "    scored.sort(key=lambda x: -x[1])\n"
                        "    return scored[:top_k]\n"
                    ),
                    "solution_explanation": (
                        "Векторный поиск сравнивает не точное совпадение строк, а угол между векторами — это основа retrieval в RAG."
                    ),
                    "hints": [
                        "Получите `q_vec = emb.embed_query(query)` и `d_vecs = emb.embed_documents(docs)`.",
                        "Отсортируйте пары `(i, score)` по `-score` и возьмите срез `[:top_k]`.",
                    ],
                    "public_tests": (
                        "docs = ['Настройка VPN WireGuard через Jira', 'Курьерская доставка по Москве стоит 390 рублей', 'Бонусные баллы кэшбэк 5%']\n"
                        "top = rank_by_embeddings('сколько стоит курьерская доставка в Москве', docs, top_k=2)\n"
                        "assert len(top) == 2 and top[0][0] == 1 and top[0][1] > top[1][1]\n"
                    ),
                    "hidden_tests": (
                        "docs = ['Возврат техники 14 дней', 'Ключ доступа WireGuard VPN']\n"
                        "assert rank_by_embeddings('получить ключ VPN', docs, top_k=1)[0][0] == 1\n"
                    ),
                },
                {
                    "id": "m08_q1",
                    "type": "quiz",
                    "quiz_kind": "choice",
                    "question": "Зачем в формуле Scaled Dot-Product Attention $\\text{softmax}(QK^T / \\sqrt{d_k}) V$ выполняется деление на $\\sqrt{d_k}$?",
                    "code_snippet": None,
                    "options": [
                        "Чтобы дисперсия скалярных произведений не росла с размерностью $d_k$ и `softmax` не попадал в область насыщения с исчезающими градиентами",
                        "Чтобы уменьшить длину последовательности токенов в $\\sqrt{d_k}$ раз",
                        "Чтобы заменить необходимость использования `attention_mask`",
                        "Чтобы преобразовать целые ID токенов в дробные числа",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "При больших $d_k$ (например, 64 или 128) значения $QK^T$ имеют большой разброс; `softmax` превращает их почти в one-hot вектор, "
                        "где производная близка к нулю и сеть перестаёт обучаться."
                    ),
                },
            ],
        },
    ],
}
