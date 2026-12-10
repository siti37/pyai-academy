"""Модуль 5: Классическое машинное обучение с scikit-learn (главы 1–8 и приложения А, Б, В О. Жерона)."""

from __future__ import annotations

MODULE = {
    "id": "m05",
    "order": 5,
    "title": "Классическое ML с scikit-learn",
    "short_title": "scikit-learn",
    "description": (
        "Полный цикл машинного обучения по части I книги Орельена Жерона (Гл. 1–8, Прил. А–В): "
        "разбиение данных и защита от утечки, предобработка признаков, регрессия и классификация, метрики, "
        "градиентный спуск и регуляризация, SVM, деревья, ансамбли, PCA и мини-проект с Pipeline + GridSearchCV."
    ),
    "badge": "Классический ML",
    "prerequisites": ["m01", "m04"],
    "library_versions": ["scikit-learn==1.9.1", "pandas==3.1.2", "numpy==2.5.5"],
    "lessons": [
        {
            "id": "m05_l01",
            "title": "5.1 Основы МО, разбиение, подготовка признаков и защита от утечки данных",
            "subtitle": "Типы задач МО, стратификация, ColumnTransformer, Pipeline и data leakage",
            "duration_min": 35,
            "is_advanced": False,
            "prerequisites": ["m04_l02"],
            "edu_llm_mode": False,
            "goal": (
                "Отличать типы задач МО, правильно разделять выборку до любых преобразований, "
                "собирать воспроизводимый `ColumnTransformer` + `Pipeline` и исключать утечку данных."
            ),
            "sources": [
                "Жерон, «Прикладное машинное обучение...»: Предисловие (PDF 16–25), Глава 1 «Введение в МО» (PDF 28–63, печ. 27–62), Глава 2 «Полный проект МО» (PDF 64–112, печ. 63–111), Приложение Б (PDF 634–640)",
                "Официальная документация scikit-learn==1.9.1: compose.ColumnTransformer, pipeline.Pipeline",
            ],
            "glossary": [
                {"term": "Переобучение (Overfitting)", "definition": "Модель «зазубрила» шум обучающей выборки: ошибка на train близка к 0, а на новых данных (test) — высокая."},
                {"term": "Утечка данных (Data Leakage)", "definition": "Проникновение информации из тестовой выборки в обучение (например, вычисление `StandardScaler.fit` на всём датасете до `train_test_split`)."},
                {"term": "Стратифицированное разбиение", "definition": "Разбиение (`stratify=y`), сохраняющее одинаковые пропорции классов в train и test."},
                {"term": "Теорема NFL (No Free Lunch)", "definition": "Не существует модели, лучшей априори для любых данных (Жерон, Гл. 1, PDF 62) — выбор всегда подтверждается валидацией."},
            ],
            "theory_sections": [
                {
                    "heading": "Главные причины провала ML-проекта (Жерон, Гл. 1, PDF 51–60)",
                    "body": (
                        "Орельен Жерон выделяет 6 корневых проблем машинного обучения:\n"
                        "1. Недостаточный объём данных и 2. Нерепрезентативная выборка (смещение отбора).\n"
                        "3. Плохое качество данных (пропуски, выбросы) и 4. Несущественные признаки.\n"
                        "5. **Переобучение** (лечится упрощением модели, регуляризацией и добавлением данных) и 6. **Недообучение** (лечится более выразительной моделью и инженерией признаков).\n\n"
                        "**Защита от утечки (Data Snooping Bias, Гл. 2, PDF 82–107):** отложите тестовый набор **до** масштабирования, заполнения пропусков (`SimpleImputer`) и кодирования категорий (`OneHotEncoder`). "
                        "Объедините все шаги в `Pipeline`: тогда `.fit(X_train, y_train)` обучит препроцессор только на train, а `.predict(X_test)` применит уже выученные статистики!"
                    ),
                },
                {
                    "heading": "Числовой пример: как масштабирование влияет на признаки",
                    "body": (
                        "Стандартизация (`StandardScaler`) переводит признак $x$ в $z = (x - \\mu) / \\sigma$. "
                        "Для вектора `[10, 20, 30]`: среднее $\\mu = 20$, стандартное отклонение $\\sigma = \\sqrt{((10-20)^2 + 0 + (30-20)^2)/3} \\approx 8.165$, "
                        "значит значения переходят в `[-1.225, 0.0, +1.225]`. Без этого признак «доход в рублях» (100 000) полностью подавит признак «число комнат» (2) в линейных моделях и SVM."
                    ),
                },
                {
                    "heading": "Пошаговый синтаксис scikit-learn: от train_test_split к Pipeline",
                    "body": (
                        "```python\n"
                        "from sklearn.model_selection import train_test_split\n"
                        "from sklearn.compose import ColumnTransformer\n"
                        "from sklearn.pipeline import Pipeline\n"
                        "from sklearn.impute import SimpleImputer\n"
                        "from sklearn.preprocessing import StandardScaler, OneHotEncoder\n\n"
                        "# 1. Сначала разделяем данные (с stratify=y для классификации!):\n"
                        "X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)\n\n"
                        "# 2. Описываем обработку разных типов столбцов:\n"
                        "num_pipe = Pipeline([('imp', SimpleImputer(strategy='median')), ('sc', StandardScaler())])\n"
                        "cat_pipe = Pipeline([('imp', SimpleImputer(strategy='most_frequent')), ('ohe', OneHotEncoder(handle_unknown='ignore', sparse_output=False))])\n"
                        "prep = ColumnTransformer([('num', num_pipe, num_cols), ('cat', cat_pipe, cat_cols)])\n"
                        "```"
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: ColumnTransformer + Pipeline для housing.csv без утечки",
                    "input_data": "В stdin: путь к CSV (`data/housing.csv`), доля теста (`0.25`) и alpha Ridge (`1.0`)",
                    "stdin": "data/housing.csv\n0.25\n1.0\n",
                    "code": (
                        "import pandas as pd                             # импорт pandas для чтения таблицы\n"
                        "from sklearn.compose import ColumnTransformer   # раздельная обработка типов столбцов\n"
                        "from sklearn.impute import SimpleImputer        # заполнение пропусков\n"
                        "from sklearn.linear_model import Ridge          # линейная модель с L2-регуляризацией\n"
                        "from sklearn.model_selection import train_test_split  # разбиение на train и test\n"
                        "from sklearn.pipeline import Pipeline           # объединение шагов в единый конвейер\n"
                        "from sklearn.preprocessing import OneHotEncoder, StandardScaler  # кодирование и масштабирование\n\n"
                        "csv_path = input().strip()                      # ввод пути к датасету\n"
                        "test_ratio = float(input())                     # ввод доли тестовой выборки (float)\n"
                        "alpha_val = float(input())                      # ввод силы регуляризации alpha\n"
                        "df = pd.read_csv(csv_path)                      # загрузка данных в DataFrame\n"
                        "X = df.drop(columns=['price_m'])                # матрица признаков без целевой колонки\n"
                        "y = df['price_m']                               # целевой вектор цен\n"
                        "X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_ratio, random_state=42)  # разбиение ДО скейлинга\n\n"
                        "num_cols = ['rooms', 'area_m2', 'distance_km', 'income_k']  # список числовых признаков\n"
                        "cat_cols = ['district', 'ocean_near']           # список категориальных признаков\n"
                        "prep = ColumnTransformer([                      # препроцессор для смешанных признаков\n"
                        "    ('num', Pipeline([('imp', SimpleImputer(strategy='median')), ('sc', StandardScaler())]), num_cols),  # медиана + скейлер\n"
                        "    ('cat', OneHotEncoder(handle_unknown='ignore'), cat_cols),  # one-hot кодирование категорий\n"
                        "])                                              # завершение ColumnTransformer\n"
                        "pipe = Pipeline([('prep', prep), ('model', Ridge(alpha=alpha_val))])  # сборка итогового Pipeline\n"
                        "pipe.fit(X_train, y_train)                      # обучение строго на обучающей выборке\n"
                        "print('R2 на тесте:', round(float(pipe.score(X_test, y_test)), 3))  # оценка на отложенном тесте\n"
                    ),
                    "expected_output": "R2 на тесте: 0.974",
                    "line_breakdown": [
                        "`train_test_split` выполнен **до** `pipe.fit`, поэтому статистики скейлера берутся строго из `X_train`.",
                        "`OneHotEncoder(handle_unknown='ignore')` защищает от падения, если на тесте встретится новая категория.",
                    ],
                },
            ],
            "summary": (
                "Вы освоили правильное разбиение данных и конвейеры предобработки без утечки."
            ),
            "tasks": [
                {
                    "id": "m05_c1",
                    "type": "code",
                    "title": "Стратифицированное разбиение и проверка баланса классов",
                    "prompt": (
                        "Напишите функцию `make_stratified_split(X, y, test_size=0.25, random_state=42)`, которая разбивает данные "
                        "с помощью `train_test_split(..., stratify=y)` и возвращает словарь:\n"
                        "`{'X_train': ..., 'X_test': ..., 'y_train': ..., 'y_test': ..., 'train_pos_rate': round(доля единиц в y_train, 3), 'test_pos_rate': round(доля единиц в y_test, 3)}`."
                    ),
                    "input_description": (
                        "- `X`: матрица признаков (NumPy/DataFrame) размера `(n_samples, n_features)`.\n"
                        "- `y`: одномерный массив бинарных меток `0` и `1`.\n"
                        "- `test_size` (`float`, по умолчанию `0.25`), `random_state` (`int`, по умолчанию `42`)."
                    ),
                    "output_description": (
                        "- Словарь с ключами `'X_train'`, `'X_test'`, `'y_train'`, `'y_test'`, `'train_pos_rate'` и `'test_pos_rate'` (доли класса `1`, округлённые до 3 знаков)."
                    ),
                    "expected_example": "`abs(res['train_pos_rate'] - res['test_pos_rate']) < 0.05`",
                    "sample_cases": [
                        {"input": "40 строк (8 единиц, 32 нуля), test_size=0.25", "output": "train_pos_rate=0.2, test_pos_rate=0.2", "explanation": "Пропорция 20% сохранена точно в обеих выборках"},
                        {"input": "50 строк (15 единиц, 35 нулей), test_size=0.2", "output": "len(X_test)=10, test_pos_rate=0.3", "explanation": "Стратификация сохраняет 30% положительного класса"},
                    ],
                    "starter_code": (
                        "import numpy as np\n"
                        "from sklearn.model_selection import train_test_split\n\n"
                        "def make_stratified_split(X, y, test_size: float = 0.25, random_state: int = 42) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import numpy as np\n"
                        "from sklearn.model_selection import train_test_split\n\n"
                        "def make_stratified_split(X, y, test_size: float = 0.25, random_state: int = 42) -> dict:\n"
                        "    X_train, X_test, y_train, y_test = train_test_split(\n"
                        "        X, y, test_size=test_size, random_state=random_state, stratify=y\n"
                        "    )\n"
                        "    return {\n"
                        "        'X_train': X_train,\n"
                        "        'X_test': X_test,\n"
                        "        'y_train': y_train,\n"
                        "        'y_test': y_test,\n"
                        "        'train_pos_rate': round(float(np.mean(y_train)), 3),\n"
                        "        'test_pos_rate': round(float(np.mean(y_test)), 3),\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "Параметр `stratify=y` гарантирует одинаковую долю положительного класса в train и test даже на несбалансированных данных."
                    ),
                    "hints": [
                        "Передайте `stratify=y` в `train_test_split`.",
                        "Доля единиц в бинарном массиве — это `float(np.mean(y_train))`.",
                    ],
                    "public_tests": (
                        "import numpy as np\n"
                        "X = np.arange(80).reshape(40, 2)\n"
                        "y = np.array([1]*8 + [0]*32)\n"
                        "res = make_stratified_split(X, y, test_size=0.25, random_state=42)\n"
                        "assert res['train_pos_rate'] == 0.2 and res['test_pos_rate'] == 0.2\n"
                    ),
                    "hidden_tests": (
                        "import numpy as np\n"
                        "X = np.arange(100).reshape(50, 2)\n"
                        "y = np.array([1]*15 + [0]*35)\n"
                        "res = make_stratified_split(X, y, test_size=0.2, random_state=7)\n"
                        "assert len(res['X_test']) == 10 and res['test_pos_rate'] == 0.3\n"
                    ),
                },
                {
                    "id": "m05_c2",
                    "type": "code",
                    "title": "Сборка препроцессора ColumnTransformer для смешанных признаков",
                    "prompt": (
                        "Напишите функцию `build_preprocessor(num_cols: list[str], cat_cols: list[str]) -> ColumnTransformer`, "
                        "которая для числовых столбцов применяет `Pipeline` из `SimpleImputer(strategy='median')` и `StandardScaler()`, "
                        "а для категориальных — `Pipeline` из `SimpleImputer(strategy='most_frequent')` и `OneHotEncoder(handle_unknown='ignore', sparse_output=False)`."
                    ),
                    "input_description": (
                        "- `num_cols` (`list[str]`): имена числовых столбцов.\n"
                        "- `cat_cols` (`list[str]`): имена категориальных столбцов."
                    ),
                    "output_description": (
                        "- Необученный `ColumnTransformer`, который после `.fit_transform(df)` выдаёт плотный NumPy-массив без `NaN` и устойчив к неизвестным категориям на тесте."
                    ),
                    "expected_example": "`prep.fit_transform(df)` возвращает плотный массив без NaN",
                    "sample_cases": [
                        {"input": "df={'a': [1.0, None, 3.0], 'c': ['x', 'y', None]}", "output": "массив формы (3, 3), 0 значений NaN", "explanation": "1 числовой столбец + 2 one-hot столбца для 'x' и 'y'"},
                        {"input": "test={'a': [None], 'c': ['unknown_lang']} после fit на ['ru', 'en']", "output": "массив формы (1, 3) без ошибок", "explanation": "handle_unknown='ignore' кодирует новую категорию нулями"},
                    ],
                    "starter_code": (
                        "from sklearn.compose import ColumnTransformer\n"
                        "from sklearn.impute import SimpleImputer\n"
                        "from sklearn.pipeline import Pipeline\n"
                        "from sklearn.preprocessing import OneHotEncoder, StandardScaler\n\n"
                        "def build_preprocessor(num_cols: list[str], cat_cols: list[str]) -> ColumnTransformer:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from sklearn.compose import ColumnTransformer\n"
                        "from sklearn.impute import SimpleImputer\n"
                        "from sklearn.pipeline import Pipeline\n"
                        "from sklearn.preprocessing import OneHotEncoder, StandardScaler\n\n"
                        "def build_preprocessor(num_cols: list[str], cat_cols: list[str]) -> ColumnTransformer:\n"
                        "    num_pipe = Pipeline([\n"
                        "        ('imputer', SimpleImputer(strategy='median')),\n"
                        "        ('scaler', StandardScaler()),\n"
                        "    ])\n"
                        "    cat_pipe = Pipeline([\n"
                        "        ('imputer', SimpleImputer(strategy='most_frequent')),\n"
                        "        ('ohe', OneHotEncoder(handle_unknown='ignore', sparse_output=False)),\n"
                        "    ])\n"
                        "    return ColumnTransformer([\n"
                        "        ('num', num_pipe, num_cols),\n"
                        "        ('cat', cat_pipe, cat_cols),\n"
                        "    ])\n"
                    ),
                    "solution_explanation": (
                        "Раздельная обработка числовых и категориальных столбцов внутри `ColumnTransformer` позволяет безопасно встроить его в любой `Pipeline`."
                    ),
                    "hints": [
                        "Создайте `num_pipe` и `cat_pipe` через `Pipeline([...])`.",
                        "Укажите `sparse_output=False` в `OneHotEncoder` (синтаксис `scikit-learn` 1.2+).",
                    ],
                    "public_tests": (
                        "import numpy as np, pandas as pd\n"
                        "df = pd.DataFrame({'a': [1.0, None, 3.0], 'c': ['x', 'y', None]})\n"
                        "prep = build_preprocessor(['a'], ['c'])\n"
                        "out = prep.fit_transform(df)\n"
                        "assert out.shape == (3, 3) and not np.isnan(out).any()\n"
                    ),
                    "hidden_tests": (
                        "import numpy as np, pandas as pd\n"
                        "train = pd.DataFrame({'a': [10.0, 20.0], 'c': ['ru', 'en']})\n"
                        "test = pd.DataFrame({'a': [None], 'c': ['unknown_lang']})\n"
                        "prep = build_preprocessor(['a'], ['c']).fit(train)\n"
                        "out = prep.transform(test)\n"
                        "assert out.shape == (1, 3) and not np.isnan(out).any()\n"
                    ),
                },
                {
                    "id": "m05_q1",
                    "type": "quiz",
                    "quiz_kind": "bugfix",
                    "question": "В чём скрытая методологическая ошибка (утечка данных) в этом коде оценки модели?",
                    "code_snippet": (
                        "scaler = StandardScaler()\n"
                        "X_scaled = scaler.fit_transform(X)\n"
                        "X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2)\n"
                        "model = LogisticRegression().fit(X_train, y_train)\n"
                        "print(model.score(X_test, y_test))\n"
                    ),
                    "options": [
                        "`StandardScaler.fit_transform(X)` посчитал среднее и дисперсию с учётом `X_test` до разбиения — это data leakage",
                        "`StandardScaler` нельзя применять перед `LogisticRegression`",
                        "`train_test_split` не работает с массивами NumPy",
                        "Нужно сначала обучить `LogisticRegression`, а затем масштабировать `X`",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "Статистики препроцессинга (среднее, дисперсия, медианы, словари категорий) должны вычисляться **исключительно на обучающей выборке** "
                        "или внутри `Pipeline` при кросс-валидации, иначе метрика на тесте окажется искусственно завышенной."
                    ),
                },
            ],
        },
        {
            "id": "m05_l02",
            "title": "5.2 Классификация, регрессия, градиентный спуск, регуляризация и метрики",
            "subtitle": "RMSE/MAE, матрица ошибок, Precision/Recall/F1/ROC-AUC, BGD/SGD и Ridge/Lasso/ElasticNet",
            "duration_min": 40,
            "is_advanced": False,
            "prerequisites": ["m05_l01"],
            "edu_llm_mode": False,
            "goal": (
                "Выводить и интерпретировать метрики регрессии и классификации на числовых примерах, "
                "понимать градиентный спуск и выбирать регуляризацию (L1/L2) против переобучения."
            ),
            "sources": [
                "Жерон, «Прикладное машинное обучение...»: Глава 3 «Классификация» (PDF 122–152, печ. 121–151), Глава 4 «Обучение моделей» (PDF 154–199, печ. 153–198, табл. 4.1)",
                "Официальная документация scikit-learn==1.9.1: metrics, linear_model",
            ],
            "glossary": [
                {"term": "RMSE", "definition": "Корень из среднеквадратической ошибки $\\sqrt{\\frac{1}{m}\\sum(\\hat{y}_i - y_i)^2}$ — в тех же единицах, что целевая переменная, сильнее штрафует крупные промахи."},
                {"term": "Precision и Recall", "definition": "Точность $P = TP / (TP + FP)$ (доля верных среди срабатываний); Полнота $R = TP / (TP + FN)$ (доля найденных среди всех реальных положительных)."},
                {"term": "F1-мера", "definition": "Гармоническое среднее точности и полноты: $F_1 = 2 P R / (P + R)$; высока только когда обе метрики высоки."},
                {"term": "Регуляризация (Ridge / Lasso)", "definition": "Добавление штрафа к функции потерь: L2 (Ridge) сжимает все веса к нулю, L1 (Lasso) зануляет неважные признаки."},
            ],
            "theory_sections": [
                {
                    "heading": "Откуда берутся значения метрик: числовой разбор (Гл. 2, 3, 4)",
                    "body": (
                        "**Пример 1 — RMSE (Жерон, ур. 2.1, PDF 69):** пусть истинные цены `y = [10, 20, 30]`, прогнозы `y_hat = [12, 18, 36]`. "
                        "Ошибки: `[+2, -2, +6]`, квадраты: `[4, 4, 36]`, среднее MSE = `44 / 3 = 14.67`, корень RMSE = `3.83`. Заметьте, один промах на 6 дал 82% всей суммы квадратов!\n\n"
                        "**Пример 2 — Классификация при дисбалансе (Гл. 3, PDF 128–138):** из 100 писем 10 — спам. "
                        "Модель пометила 8 писем как спам: из них 6 действительно спам (`TP=6`), 2 — обычные (`FP=2`), 4 спама пропущено (`FN=4`), 88 обычных угадано (`TN=88`).\n"
                        "- `Accuracy = (6+88)/100 = 0.94` (выглядит высокой, но даже «глупая» модель «всё не спам» дала бы 0.90!).\n"
                        "- `Precision = 6 / (6+2) = 0.75`, `Recall = 6 / (6+4) = 0.60`, `F1 = 2 * 0.75 * 0.60 / (0.75 + 0.60) = 0.667`.\n"
                        "Меняя порог вероятности `predict_proba[:, 1] >= threshold`, мы балансируем между Precision и Recall (PR-кривая и ROC-AUC)."
                    ),
                },
                {
                    "heading": "Градиентный спуск и регуляризация линейных моделей (Гл. 4, PDF 161–195)",
                    "body": (
                        "Линейная регрессия имеет точное **нормальное уравнение** $\\hat{\\theta} = (X^T X)^{-1} X^T y$ (сложность $O(n^3)$ по числу признаков), "
                        "но при тысячах признаков применяют **градиентный спуск**: пакетный (BGD — весь датасет на шаг), стохастический (SGD — по 1 примеру) "
                        "и мини-пакетный (Mini-batch — основа глубокого обучения!).\n\n"
                        "Для борьбы с переобучением полиномиальных моделей к MSE добавляют штраф:\n"
                        "- **Ridge (L2):** $+ \\alpha \\sum \\theta_j^2$ — базовый выбор по умолчанию.\n"
                        "- **Lasso (L1):** $+ \\alpha \\sum |\\theta_j|$ — автоматически отбирает признаки.\n"
                        "- **ElasticNet:** комбинация L1 и L2."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Минимальный пример: сравнение порогов классификации и расчёт F1/ROC-AUC",
                    "input_data": "В stdin: метки (`1 1 1 0 0 0`), вероятности (`0.92 0.65 0.42 0.55 0.20 0.10`) и пороги (`0.4 0.5 0.7`)",
                    "stdin": "1 1 1 0 0 0\n0.92 0.65 0.42 0.55 0.20 0.10\n0.4 0.5 0.7\n",
                    "code": (
                        "from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score  # импорт метрик классификации\n\n"
                        "y_true = [int(x) for x in input().split()]      # ввод истинных бинарных меток (0/1)\n"
                        "probs = [float(x) for x in input().split()]     # ввод предсказанных вероятностей класса 1\n"
                        "thresholds = [float(x) for x in input().split()]  # ввод списка проверяемых порогов\n"
                        "for thr in thresholds:                          # перебор каждого порога вероятности\n"
                        "    pred = [1 if p >= thr else 0 for p in probs]  # перевод вероятностей в классы 0/1\n"
                        "    print(f'thr={thr}: P={precision_score(y_true, pred):.2f} R={recall_score(y_true, pred):.2f} F1={f1_score(y_true, pred):.2f}')  # печать P, R и F1\n"
                        "print('ROC-AUC:', round(float(roc_auc_score(y_true, probs)), 3))  # интегральная метрика ROC-AUC\n"
                    ),
                    "expected_output": "thr=0.4: P=0.75 R=1.00 F1=0.86\nthr=0.5: P=0.67 R=0.67 F1=0.67\nthr=0.7: P=1.00 R=0.33 F1=0.50\nROC-AUC: 0.889",
                    "line_breakdown": [
                        "Снижение порога до `0.4` подняло полноту `R` до `1.00`, а повышение до `0.7` подняло точность `P` до `1.00`.",
                        "`ROC-AUC` не зависит от одного конкретного порога и оценивает качество ранжирования вероятностей.",
                    ],
                },
            ],
            "summary": (
                "Вы освоили ключевые метрики, градиентный спуск и регуляризацию. Реализуйте градиентный спуск и подбор порога в практике!"
            ),
            "tasks": [
                {
                    "id": "m05_c3",
                    "type": "code",
                    "title": "Пакетный градиентный спуск для линейной регрессии на NumPy",
                    "prompt": (
                        "Реализуйте функцию `fit_linear_gd(X: np.ndarray, y: np.ndarray, lr: float = 0.05, epochs: int = 500) -> tuple[np.ndarray, float]`, "
                        "обучающую модель `y_hat = X @ w + b` минимизацией MSE с нуля на NumPy:\n"
                        "- инициализируйте `w = np.zeros(X.shape[1])`, `b = 0.0`;\n"
                        "- на каждой эпохе: `err = X @ w + b - y`, `grad_w = (2 / m) * (X.T @ err)`, `grad_b = (2 / m) * np.sum(err)`;\n"
                        "- обновите `w -= lr * grad_w`, `b -= lr * grad_b` и верните `(w, float(b))`."
                    ),
                    "input_description": (
                        "- `X` (`np.ndarray`): матрица признаков формы `(m, n)`.\n"
                        "- `y` (`np.ndarray`): вектор целевых чисел формы `(m,)`.\n"
                        "- `lr` (`float`, скорость обучения), `epochs` (`int`, число итераций)."
                    ),
                    "output_description": (
                        "- Кортеж `(w, b)`, где `w` (`np.ndarray` формы `(n,)`) — обученные веса признаков, `b` (`float`) — свободный член (смещение)."
                    ),
                    "expected_example": "Для `y = 3*x + 2` веса сходятся к `w ≈ [3.0], b ≈ 2.0`",
                    "sample_cases": [
                        {"input": "X=[[1],[2],[3],[4]], y=[5,8,11,14], lr=0.05, epochs=1000", "output": "w ≈ [3.0], b ≈ 2.0", "explanation": "Точная линейная зависимость y = 3x + 2"},
                        {"input": "2 признака: y = 2*x1 - 1.5*x2 + 0.5", "output": "w ≈ [2.0, -1.5], b ≈ 0.5", "explanation": "Векторная формула X.T @ err работает для любого числа признаков n"},
                    ],
                    "starter_code": (
                        "import numpy as np\n\n"
                        "def fit_linear_gd(X: np.ndarray, y: np.ndarray, lr: float = 0.05, epochs: int = 500) -> tuple[np.ndarray, float]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import numpy as np\n\n"
                        "def fit_linear_gd(X: np.ndarray, y: np.ndarray, lr: float = 0.05, epochs: int = 500) -> tuple[np.ndarray, float]:\n"
                        "    m, n = X.shape\n"
                        "    w = np.zeros(n, dtype=float)\n"
                        "    b = 0.0\n"
                        "    for _ in range(epochs):\n"
                        "        err = X @ w + b - y\n"
                        "        grad_w = (2.0 / m) * (X.T @ err)\n"
                        "        grad_b = (2.0 / m) * float(np.sum(err))\n"
                        "        w -= lr * grad_w\n"
                        "        b -= lr * grad_b\n"
                        "    return w, float(b)\n"
                    ),
                    "solution_explanation": (
                        "Векторная формула градиента MSE совпадает с уравнением 4.6 из главы 4 книги О. Жерона (PDF 164)."
                    ),
                    "hints": [
                        "Размер выборки `m, n = X.shape`, начальные веса `w = np.zeros(n)` и `b = 0.0`.",
                        "Ошибка `err = X @ w + b - y`, градиенты `(2.0 / m) * (X.T @ err)` и `(2.0 / m) * np.sum(err)`.",
                    ],
                    "public_tests": (
                        "import numpy as np\n"
                        "X = np.array([[1.0], [2.0], [3.0], [4.0]])\n"
                        "y = np.array([5.0, 8.0, 11.0, 14.0])\n"
                        "w, b = fit_linear_gd(X, y, lr=0.05, epochs=1000)\n"
                        "assert abs(w[0] - 3.0) < 1e-2 and abs(b - 2.0) < 1e-2\n"
                    ),
                    "hidden_tests": (
                        "import numpy as np\n"
                        "X = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [2.0, 1.0]])\n"
                        "y = 2.0 * X[:, 0] - 1.5 * X[:, 1] + 0.5\n"
                        "w, b = fit_linear_gd(X, y, lr=0.1, epochs=1500)\n"
                        "assert np.allclose(w, [2.0, -1.5], atol=1e-2) and abs(b - 0.5) < 1e-2\n"
                    ),
                },
                {
                    "id": "m05_c4",
                    "type": "code",
                    "title": "Подбор оптимального порога классификации по F1-мере",
                    "prompt": (
                        "Напишите функцию `best_f1_threshold(y_true: list[int], probs: list[float], candidates: list[float]) -> tuple[float, float]`, "
                        "которая для каждого порога `t` из `candidates` вычисляет предсказания `[1 if p >= t else 0 for p in probs]` и `f1_score(..., zero_division=0)`, "
                        "и возвращает `(лучший_порог, round(лучший_f1, 4))` (при равенстве F1 берите меньший порог)."
                    ),
                    "input_description": (
                        "- `y_true` (`list[int]`): истинные метки 0/1.\n"
                        "- `probs` (`list[float]`): предсказанные вероятности класса 1.\n"
                        "- `candidates` (`list[float]`): список проверяемых порогов."
                    ),
                    "output_description": (
                        "- Кортеж `(best_threshold: float, best_f1: float)`, где `best_f1` округлён до 4 знаков; при равных F1 выбирается меньший порог."
                    ),
                    "expected_example": "`best_f1_threshold([1, 1, 0, 0], [0.9, 0.45, 0.3, 0.1], [0.3, 0.4, 0.6]) -> (0.4, 1.0)`",
                    "sample_cases": [
                        {"input": "y=[1,1,0,0], probs=[0.9,0.45,0.3,0.1], candidates=[0.3,0.4,0.6]", "output": "(0.4, 1.0)", "explanation": "При пороге 0.4 предсказания [1,1,0,0] дают идеальный F1=1.0"},
                        {"input": "y=[1,1,1,0,0], probs=[0.8,0.6,0.35,0.4,0.1], candidates=[0.5,0.3,0.7]", "output": "(0.3, 0.8571)", "explanation": "Порог 0.3 даёт TP=3, FP=1, FN=0 → F1 = 6/7 ≈ 0.8571"},
                    ],
                    "starter_code": (
                        "from sklearn.metrics import f1_score\n\n"
                        "def best_f1_threshold(y_true: list[int], probs: list[float], candidates: list[float]) -> tuple[float, float]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from sklearn.metrics import f1_score\n\n"
                        "def best_f1_threshold(y_true: list[int], probs: list[float], candidates: list[float]) -> tuple[float, float]:\n"
                        "    best_thr = sorted(candidates)[0]\n"
                        "    best_score = -1.0\n"
                        "    for thr in sorted(candidates):\n"
                        "        preds = [1 if p >= thr else 0 for p in probs]\n"
                        "        score = float(f1_score(y_true, preds, zero_division=0))\n"
                        "        if score > best_score:\n"
                        "            best_score = score\n"
                        "            best_thr = thr\n"
                        "    return float(best_thr), round(best_score, 4)\n"
                    ),
                    "solution_explanation": (
                        "Сортировка `sorted(candidates)` гарантирует, что при равном F1 сохранится меньший порог (строгое `score > best_score`)."
                    ),
                    "hints": [
                        "Перебирайте `sorted(candidates)` и считайте `f1_score(y_true, preds, zero_division=0)`.",
                        "Обновляйте `best_score` и `best_thr` только при строгом `score > best_score`.",
                    ],
                    "public_tests": (
                        "assert best_f1_threshold([1, 1, 0, 0], [0.9, 0.45, 0.3, 0.1], [0.3, 0.4, 0.6]) == (0.4, 1.0)\n"
                    ),
                    "hidden_tests": (
                        "thr, f1 = best_f1_threshold([1, 1, 1, 0, 0], [0.8, 0.6, 0.35, 0.4, 0.1], [0.5, 0.3, 0.7])\n"
                        "assert thr == 0.3 and abs(f1 - 0.8571) < 1e-3\n"
                    ),
                },
                {
                    "id": "m05_q2",
                    "type": "quiz",
                    "quiz_kind": "choice",
                    "question": "В задаче диагностики редкого заболевания (1% положительных случаев) модель всегда предсказывает «здоров» (`0`). Какими будут `Accuracy` и `Recall`?",
                    "code_snippet": None,
                    "options": [
                        "Accuracy = 99%, Recall = 0% — поэтому на несбалансированных классах нельзя ориентироваться только на Accuracy",
                        "Accuracy = 50%, Recall = 50%",
                        "Accuracy = 99%, Recall = 99%",
                        "Accuracy = 1%, Recall = 100%",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "Как показывает О. Жерон в главе 3 (PDF 127–131), при сильном дисбалансе `Accuracy` вводит в заблуждение: "
                        "константный классификатор угадывает 99% здоровых, но пропускает 100% больных (`TP = 0 -> Recall = 0`)."
                    ),
                },
            ],
        },
        {
            "id": "m05_l03",
            "title": "5.3 SVM, деревья решений, ансамбли и понижение размерности (PCA)",
            "subtitle": "Продвинутый урок: ядра RBF, CART/Джини, бэггинг/бустинг/стекинг и проекция PCA",
            "duration_min": 40,
            "is_advanced": True,
            "prerequisites": ["m05_l01", "m05_l02"],
            "edu_llm_mode": False,
            "goal": (
                "Выбирать и настраивать нелинейные модели (SVM, деревья, Random Forest, Gradient Boosting), "
                "понимать двойственную задачу SVM и сжимать пространство признаков с помощью PCA."
            ),
            "sources": [
                "Жерон, «Прикладное машинное обучение...»: Глава 5 «SVM» (PDF 200–223, табл. 5.1), Глава 6 «Деревья» (PDF 224–239), Глава 7 «Ансамбли и случайные леса» (PDF 240–266), Глава 8 «Понижение размерности» (PDF 268–291), Приложение В «Двойственная задача SVM» (PDF 641–643)",
                "Официальная документация scikit-learn==1.9.1: svm, tree, ensemble, decomposition.PCA",
            ],
            "glossary": [
                {"term": "Опорные векторы (SVM)", "definition": "Ближайшие к разделяющей полосе объекты, которые целиком определяют границу решения; ядерный трюк (RBF/Poly) работает через двойственную задачу Лагранжа (Прил. В)."},
                {"term": "Загрязнённость Джини", "definition": "$G_i = 1 - \\sum_k p_{i,k}^2$ — мера «чистоты» узла дерева решений (`0`, когда в узле только один класс)."},
                {"term": "Бэггинг vs Бустинг", "definition": "Бэггинг (Random Forest) обучает деревья **параллельно** на бутстрэп-подвыборках и снижает дисперсию; бустинг (AdaBoost, Gradient Boosting) строит деревья **последовательно** на ошибках предыдущих и снижает смещение."},
                {"term": "PCA (метод главных компонент)", "definition": "Линейная проекция данных на ортогональные оси максимальной дисперсии через SVD, сохраняющая заданную долю информации (например, 95%)."},
            ],
            "theory_sections": [
                {
                    "heading": "SVM, деревья и ансамбли: когда что выбирать (Гл. 5–7)",
                    "body": (
                        "- **SVM (`SVC`, `LinearSVC`, Гл. 5 + Прил. В):** максимизирует ширину «улицы» между классами. **Критично требует `StandardScaler`!** "
                        "Увеличение `C` и `gamma` делает границу сложнее (риск переобучения); уменьшение — регуляризирует модель.\n"
                        "- **Деревья (`DecisionTreeClassifier`, Гл. 6):** не требуют масштабирования и легко интерпретируются, но неустойчивы и переобучаются без ограничения `max_depth` / `min_samples_leaf`.\n"
                        "- **Ансамбли (Гл. 7):** `RandomForestClassifier` (бэггинг + случайные подмножества признаков + OOB-оценка `oob_score=True`), "
                        "`GradientBoostingClassifier` (последовательное исправление остатков) и `StackingClassifier` (мета-модель поверх прогнозов базовых моделей)."
                    ),
                },
                {
                    "heading": "Проклятие размерности и PCA (Гл. 8, PDF 269–289)",
                    "body": (
                        "В пространствах с сотнями и тысячами признаков (например, изображения или текстовые эмбеддинги) точки становятся далеки друг от друга, "
                        "что замедляет обучение и усиливает переобучение. `PCA(n_components=0.95)` автоматически выбирает минимальное число главных компонент, "
                        "объясняющих не менее 95% дисперсии (`pca.explained_variance_ratio_.sum()`). "
                        "Для нелинейных многообразий применяют `KernelPCA`, `LLE`, а для 2D-визуализации — `t-SNE`."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: сравнение RandomForest и SVC + сжатие PCA",
                    "input_data": "В stdin: число примеров (`200`), число фолдов CV (`4`) и доля дисперсии PCA (`0.95`)",
                    "stdin": "200\n4\n0.95\n",
                    "code": (
                        "from sklearn.datasets import make_classification  # генератор синтетической выборки\n"
                        "from sklearn.decomposition import PCA           # метод главных компонент (сжатие)\n"
                        "from sklearn.ensemble import RandomForestClassifier  # ансамбль случайного леса\n"
                        "from sklearn.model_selection import cross_val_score  # кросс-валидация моделей\n"
                        "from sklearn.pipeline import Pipeline           # конвейер без утечки данных\n"
                        "from sklearn.preprocessing import StandardScaler  # стандартизация признаков\n"
                        "from sklearn.svm import SVC                     # метод опорных векторов с ядром RBF\n\n"
                        "n_samples = int(input())                        # ввод числа объектов датасета\n"
                        "cv_folds = int(input())                         # ввод количества фолдов CV\n"
                        "pca_var = float(input())                        # ввод целевой доли дисперсии PCA\n"
                        "X, y = make_classification(n_samples=n_samples, n_features=12, n_informative=4, random_state=42)  # генерация X, y\n"
                        "rf_acc = cross_val_score(RandomForestClassifier(n_estimators=50, random_state=42), X, y, cv=cv_folds).mean()  # оценка RF\n"
                        "svm_pipe = Pipeline([('sc', StandardScaler()), ('pca', PCA(n_components=pca_var)), ('svc', SVC(C=1.0))])  # конвейер PCA+SVM\n"
                        "svm_acc = cross_val_score(svm_pipe, X, y, cv=cv_folds).mean()  # оценка PCA+SVM на CV\n"
                        "print(f'RF CV acc={rf_acc:.3f} | PCA+SVM CV acc={svm_acc:.3f}')  # сравнительный вывод\n"
                    ),
                    "expected_output": "RF CV acc=0.800 | PCA+SVM CV acc=0.760",
                    "line_breakdown": [
                        "`StandardScaler` и `PCA` стоят внутри `Pipeline`, поэтому на каждом фолде CV обучаются только на train-части.",
                        "`PCA(n_components=pca_var)` подбирает число компонент автоматически по введённому порогу дисперсии.",
                    ],
                },
            ],
            "summary": (
                "Вы освоили нелинейные классификаторы, ансамбли и понижение размерности."
            ),
            "tasks": [
                {
                    "id": "m05_c5",
                    "type": "code",
                    "title": "Сравнение SVM, Random Forest и Gradient Boosting на кросс-валидации",
                    "prompt": (
                        "Напишите функцию `benchmark_classifiers(X, y, cv=4) -> dict[str, float]`, которая оценивает 3 конвейера на `cross_val_score(..., scoring='f1')`:\n"
                        "- `'svm'`: `Pipeline([('scaler', StandardScaler()), ('clf', SVC(kernel='rbf', C=1.0, random_state=42))])`;\n"
                        "- `'rf'`: `RandomForestClassifier(n_estimators=60, max_depth=6, random_state=42)`;\n"
                        "- `'gb'`: `GradientBoostingClassifier(n_estimators=60, max_depth=3, random_state=42)`.\n"
                        "Верните словарь `{имя: round(float(mean_f1), 4)}`."
                    ),
                    "input_description": (
                        "- `X`, `y`: матрица признаков и бинарные метки классификации.\n"
                        "- `cv` (`int`, по умолчанию `4`): число фолдов кросс-валидации."
                    ),
                    "output_description": (
                        "- Словарь `{'svm': float, 'rf': float, 'gb': float}` со средними F1-оценками (округлёнными до 4 знаков)."
                    ),
                    "expected_example": "`{'svm': 0.85, 'rf': 0.88, 'gb': 0.87}`",
                    "sample_cases": [
                        {"input": "make_classification(n_samples=160, n_features=8, random_state=42), cv=4", "output": "{'svm': ..., 'rf': ..., 'gb': ...} (все значения в [0.6, 1.0])", "explanation": "SVM обёрнут в Pipeline со StandardScaler, леса и бустинг работают напрямую"},
                        {"input": "make_classification(n_samples=120, n_features=6, random_state=0), cv=3", "output": "Все 3 значения типа float > 0.6", "explanation": "Корректная работа при произвольном cv"},
                    ],
                    "starter_code": (
                        "from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier\n"
                        "from sklearn.model_selection import cross_val_score\n"
                        "from sklearn.pipeline import Pipeline\n"
                        "from sklearn.preprocessing import StandardScaler\n"
                        "from sklearn.svm import SVC\n\n"
                        "def benchmark_classifiers(X, y, cv: int = 4) -> dict[str, float]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier\n"
                        "from sklearn.model_selection import cross_val_score\n"
                        "from sklearn.pipeline import Pipeline\n"
                        "from sklearn.preprocessing import StandardScaler\n"
                        "from sklearn.svm import SVC\n\n"
                        "def benchmark_classifiers(X, y, cv: int = 4) -> dict[str, float]:\n"
                        "    models = {\n"
                        "        'svm': Pipeline([('scaler', StandardScaler()), ('clf', SVC(kernel='rbf', C=1.0, random_state=42))]),\n"
                        "        'rf': RandomForestClassifier(n_estimators=60, max_depth=6, random_state=42),\n"
                        "        'gb': GradientBoostingClassifier(n_estimators=60, max_depth=3, random_state=42),\n"
                        "    }\n"
                        "    return {\n"
                        "        name: round(float(cross_val_score(est, X, y, cv=cv, scoring='f1').mean()), 4)\n"
                        "        for name, est in models.items()\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "SVM обёрнут в `Pipeline` со `StandardScaler`, а древесные ансамбли инвариантны к масштабу признаков."
                    ),
                    "hints": [
                        "Сложите три модели в словарь `models = {'svm': ..., 'rf': ..., 'gb': ...}`.",
                        "Для каждой модели вызовите `cross_val_score(est, X, y, cv=cv, scoring='f1').mean()`.",
                    ],
                    "public_tests": (
                        "from sklearn.datasets import make_classification\n"
                        "X, y = make_classification(n_samples=160, n_features=8, n_informative=4, random_state=42)\n"
                        "res = benchmark_classifiers(X, y, cv=4)\n"
                        "assert set(res.keys()) == {'svm', 'rf', 'gb'}\n"
                        "assert all(0.6 <= v <= 1.0 for v in res.values())\n"
                    ),
                    "hidden_tests": (
                        "from sklearn.datasets import make_classification\n"
                        "X, y = make_classification(n_samples=120, n_features=6, n_informative=4, random_state=0)\n"
                        "res = benchmark_classifiers(X, y, cv=3)\n"
                        "assert all(isinstance(v, float) and v > 0.6 for v in res.values())\n"
                    ),
                },
                {
                    "id": "m05_c6",
                    "type": "code",
                    "title": "Сжатие матрицы признаков через StandardScaler + PCA",
                    "prompt": (
                        "Напишите функцию `compress_with_pca(X, variance_target=0.95) -> tuple[np.ndarray, int, float]`, которая:\n"
                        "1) стандартизирует `X` через `StandardScaler`;\n"
                        "2) применяет `PCA(n_components=variance_target, random_state=42)`;\n"
                        "3) возвращает `(X_reduced, int(n_components), round(float(explained_sum), 4))`."
                    ),
                    "input_description": (
                        "- `X` (`np.ndarray`): числовая матрица признаков.\n"
                        "- `variance_target` (`float`, по умолчанию `0.95`): целевая доля сохраняемой дисперсии."
                    ),
                    "output_description": (
                        "- Кортеж `(X_reduced: np.ndarray, n_components: int, explained_sum: float)`, где `explained_sum >= variance_target` (округлено до 4 знаков)."
                    ),
                    "expected_example": "Для 10 сильно коррелированных признаков `n_components < 10` и `explained_sum >= 0.95`",
                    "sample_cases": [
                        {"input": "Матрица (80, 5), составленная из 2 независимых факторов, variance_target=0.95", "output": "X_red.shape==(80, 2), k<=2, var>=0.95", "explanation": "PCA находит 2 главные оси вместо 5 избыточных столбцов"},
                        {"input": "Случайная матрица (50, 6), variance_target=0.80", "output": "1 <= k <= 6, var >= 0.80", "explanation": "Автоматический выбор минимального k"},
                    ],
                    "starter_code": (
                        "import numpy as np\n"
                        "from sklearn.decomposition import PCA\n"
                        "from sklearn.preprocessing import StandardScaler\n\n"
                        "def compress_with_pca(X: np.ndarray, variance_target: float = 0.95) -> tuple[np.ndarray, int, float]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import numpy as np\n"
                        "from sklearn.decomposition import PCA\n"
                        "from sklearn.preprocessing import StandardScaler\n\n"
                        "def compress_with_pca(X: np.ndarray, variance_target: float = 0.95) -> tuple[np.ndarray, int, float]:\n"
                        "    X_sc = StandardScaler().fit_transform(X)\n"
                        "    pca = PCA(n_components=variance_target, random_state=42)\n"
                        "    X_red = pca.fit_transform(X_sc)\n"
                        "    return X_red, int(pca.n_components_), round(float(pca.explained_variance_ratio_.sum()), 4)\n"
                    ),
                    "solution_explanation": (
                        "Стандартизация перед PCA выравнивает масштабы осей, чтобы признаки с большими числами не перетягивали первую главную компоненту."
                    ),
                    "hints": [
                        "Сначала `X_sc = StandardScaler().fit_transform(X)`.",
                        "Число выбранных компонент хранится в `pca.n_components_`, а суммарная дисперсия — в `pca.explained_variance_ratio_.sum()`.",
                    ],
                    "public_tests": (
                        "import numpy as np\n"
                        "rng = np.random.default_rng(42)\n"
                        "base = rng.normal(size=(80, 2))\n"
                        "X = np.hstack([base, base * 2 + 0.01 * rng.normal(size=(80, 2)), base[:, :1] * -3])\n"
                        "X_red, k, var = compress_with_pca(X, 0.95)\n"
                        "assert X_red.shape == (80, k) and k <= 2 and var >= 0.95\n"
                    ),
                    "hidden_tests": (
                        "import numpy as np\n"
                        "rng = np.random.default_rng(7)\n"
                        "X = rng.normal(size=(50, 6))\n"
                        "X_red, k, var = compress_with_pca(X, 0.80)\n"
                        "assert 1 <= k <= 6 and var >= 0.80\n"
                    ),
                },
            ],
        },
        {
            "id": "m05_l04",
            "title": "5.4 Мини-проект scikit-learn: полный конвейер прогноза цен на жильё",
            "subtitle": "Мини-проект: Feature Engineering, Pipeline, GridSearchCV и честная проверка на hold-out тесте",
            "duration_min": 45,
            "is_advanced": False,
            "prerequisites": ["m05_l01", "m05_l02", "m05_l03"],
            "edu_llm_mode": False,
            "goal": (
                "Самостоятельно собрать, настроить через `GridSearchCV` и оценить на отложенном тесте полный ML-пайплайн "
                "по контрольному перечню из главы 2 и Приложения Б книги О. Жерона."
            ),
            "sources": [
                "Жерон, «Прикладное машинное обучение...»: Глава 2 «Точная настройка модели» и «Оценка системы» (PDF 107–120, печ. 106–119), Приложение Б (PDF 634–640)",
                "Официальная документация scikit-learn==1.9.1: model_selection.GridSearchCV",
            ],
            "glossary": [
                {"term": "GridSearchCV", "definition": "Систематический перебор сетки гиперпараметров с кросс-валидацией внутри каждого варианта."},
                {"term": "Hold-out test", "definition": "Неприкосновенная тестовая выборка, используемая ровно один раз в конце для финальной оценки обобщающей способности."},
            ],
            "theory_sections": [
                {
                    "heading": "Архитектура мини-проекта (по Приложению Б О. Жерона)",
                    "body": (
                        "В этом мини-проекте вы проходите все 8 этапов контрольного перечня на датасете недвижимости `data/housing.csv`:\n"
                        "1. Постановка задачи: регрессия цены `price_m` (млн руб.), главная метрика — **RMSE** (чем ниже, тем лучше).\n"
                        "2. Отделение тестовой выборки (25%) **до** любых вычислений.\n"
                        "3. Инженерия признаков: добавление осмысленных отношений (например, `area_per_room = area_m2 / rooms`).\n"
                        "4. `ColumnTransformer` + `Pipeline` с `Ridge` и `RandomForestRegressor`.\n"
                        "5. Подбор гиперпараметров в `GridSearchCV` с `scoring='neg_root_mean_squared_error'` и финальная проверка на тесте."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Проверка синтаксиса GridSearchCV внутри Pipeline",
                    "input_data": "В stdin: путь к CSV (`data/housing.csv`), кандидаты alpha (`0.1 1.0 10.0`) и число фолдов (`4`)",
                    "stdin": "data/housing.csv\n0.1 1.0 10.0\n4\n",
                    "code": (
                        "import pandas as pd                             # импорт pandas для загрузки датасета\n"
                        "from sklearn.linear_model import Ridge          # модель гребневой регрессии\n"
                        "from sklearn.model_selection import GridSearchCV  # поиск гиперпараметров по сетке\n"
                        "from sklearn.pipeline import Pipeline           # конвейер предобработки и модели\n"
                        "from sklearn.preprocessing import StandardScaler  # масштабирование числовых признаков\n\n"
                        "csv_path = input().strip()                      # ввод пути к CSV-файлу\n"
                        "alphas = [float(x) for x in input().split()]    # ввод сетки значений alpha\n"
                        "cv_folds = int(input())                         # ввод числа фолдов кросс-валидации\n"
                        "df = pd.read_csv(csv_path)                      # чтение таблицы недвижимости\n"
                        "X = df[['rooms', 'area_m2', 'distance_km', 'income_k']]  # отбор числовых признаков\n"
                        "y = df['price_m']                               # целевая переменная (цена)\n"
                        "pipe = Pipeline([('sc', StandardScaler()), ('model', Ridge())])  # конвейер со скейлером\n"
                        "gs = GridSearchCV(pipe, {'model__alpha': alphas}, cv=cv_folds, scoring='neg_root_mean_squared_error')  # настройка перебора\n"
                        "gs.fit(X, y)                                    # запуск перебора по сетке с CV\n"
                        "print('Лучший alpha:', gs.best_params_['model__alpha'], '| CV RMSE:', round(float(-gs.best_score_), 3))  # печать лучшего результата\n"
                    ),
                    "expected_output": "Лучший alpha: 0.1 | CV RMSE: 0.604",
                    "line_breakdown": [
                        "Двойное подчёркивание `model__alpha` адресует гиперпараметр `alpha` шага `'model'` внутри `Pipeline`.",
                        "Поскольку `GridSearchCV` всегда **максимизирует** метрику, RMSE передаётся со знаком минус (`neg_root_mean_squared_error`).",
                    ],
                },
            ],
            "summary": (
                "Выполните две завершающие задачи мини-проекта `scikit-learn` — и вы готовы к нейросетям в `PyTorch`!"
            ),
            "tasks": [
                {
                    "id": "m05_c7",
                    "type": "code",
                    "title": "Мини-проект (часть 1): Feature Engineering + Pipeline + GridSearchCV",
                    "prompt": (
                        "Реализуйте функцию `train_housing_pipeline(csv_path: str) -> dict`:\n"
                        "1) загрузите `csv_path`, добавьте признак `area_per_room = area_m2 / rooms`;\n"
                        "2) разделите `X, y` (`price_m`) на `train/test` (`test_size=0.25, random_state=42`);\n"
                        "3) соберите `Pipeline` с `ColumnTransformer` (числовые: `SimpleImputer` + `StandardScaler`, категориальные `district`, `ocean_near`: `OneHotEncoder(handle_unknown='ignore')`) и моделью `Ridge()`;\n"
                        "4) подберите `model__alpha` из `[0.05, 0.2, 1.0, 5.0]` через `GridSearchCV(..., cv=4, scoring='neg_root_mean_squared_error')` на `X_train, y_train`;\n"
                        "5) оцените лучшую модель на `X_test, y_test` по RMSE и верните словарь:\n"
                        "`{'best_alpha': float, 'cv_rmse': round(..., 4), 'test_rmse': round(..., 4), 'model': gs.best_estimator_}`."
                    ),
                    "input_description": (
                        "- `csv_path` (`str`): путь к файлу датасета недвижимости (`'data/housing.csv'`)."
                    ),
                    "output_description": (
                        "- Словарь `{'best_alpha': float, 'cv_rmse': float, 'test_rmse': float, 'model': Pipeline}`.\n"
                        "- `test_rmse < 2.0`, а обученный `model` умеет предсказывать цену для новых квартир через `.predict(sample_df)`."
                    ),
                    "expected_example": "`test_rmse < 2.0`, обученный `Pipeline` в ключе `'model'`",
                    "sample_cases": [
                        {"input": "'data/housing.csv'", "output": "best_alpha in [0.05..5.0], cv_rmse < 3.0, test_rmse < 2.0", "explanation": "GridSearchCV подбирает регуляризацию без утечки данных"},
                        {"input": "model.predict(квартира в Центре, 65 м², 2 комн.)", "output": "прогноз в диапазоне [12.0, 26.0] млн руб.", "explanation": "Обученный Pipeline сам масштабирует и кодирует новые строки"},
                    ],
                    "starter_code": (
                        "import numpy as np\n"
                        "import pandas as pd\n"
                        "from sklearn.compose import ColumnTransformer\n"
                        "from sklearn.impute import SimpleImputer\n"
                        "from sklearn.linear_model import Ridge\n"
                        "from sklearn.metrics import root_mean_squared_error\n"
                        "from sklearn.model_selection import GridSearchCV, train_test_split\n"
                        "from sklearn.pipeline import Pipeline\n"
                        "from sklearn.preprocessing import OneHotEncoder, StandardScaler\n\n"
                        "def train_housing_pipeline(csv_path: str) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import numpy as np\n"
                        "import pandas as pd\n"
                        "from sklearn.compose import ColumnTransformer\n"
                        "from sklearn.impute import SimpleImputer\n"
                        "from sklearn.linear_model import Ridge\n"
                        "from sklearn.metrics import root_mean_squared_error\n"
                        "from sklearn.model_selection import GridSearchCV, train_test_split\n"
                        "from sklearn.pipeline import Pipeline\n"
                        "from sklearn.preprocessing import OneHotEncoder, StandardScaler\n\n"
                        "def train_housing_pipeline(csv_path: str) -> dict:\n"
                        "    df = pd.read_csv(csv_path)\n"
                        "    df['area_per_room'] = df['area_m2'] / df['rooms']\n"
                        "    X = df.drop(columns=['price_m'])\n"
                        "    y = df['price_m']\n"
                        "    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)\n"
                        "    num_cols = ['rooms', 'area_m2', 'distance_km', 'income_k', 'area_per_room']\n"
                        "    cat_cols = ['district', 'ocean_near']\n"
                        "    prep = ColumnTransformer([\n"
                        "        ('num', Pipeline([('imp', SimpleImputer(strategy='median')), ('sc', StandardScaler())]), num_cols),\n"
                        "        ('cat', OneHotEncoder(handle_unknown='ignore'), cat_cols),\n"
                        "    ])\n"
                        "    pipe = Pipeline([('prep', prep), ('model', Ridge())])\n"
                        "    gs = GridSearchCV(pipe, {'model__alpha': [0.05, 0.2, 1.0, 5.0]}, cv=4, scoring='neg_root_mean_squared_error')\n"
                        "    gs.fit(X_train, y_train)\n"
                        "    preds = gs.best_estimator_.predict(X_test)\n"
                        "    test_rmse = float(root_mean_squared_error(y_test, preds))\n"
                        "    return {\n"
                        "        'best_alpha': float(gs.best_params_['model__alpha']),\n"
                        "        'cv_rmse': round(float(-gs.best_score_), 4),\n"
                        "        'test_rmse': round(test_rmse, 4),\n"
                        "        'model': gs.best_estimator_,\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "Весь препроцессинг инкапсулирован в `Pipeline`, поэтому кросс-валидация в `GridSearchCV` полностью защищена от утечки."
                    ),
                    "hints": [
                        "Добавьте `df['area_per_room'] = df['area_m2'] / df['rooms']` и включите его в `num_cols`.",
                        "Обучайте `GridSearchCV` только на `X_train, y_train`.",
                        "На `X_test` посчитайте `root_mean_squared_error(y_test, gs.best_estimator_.predict(X_test))`.",
                    ],
                    "public_tests": (
                        "res = train_housing_pipeline('data/housing.csv')\n"
                        "assert res['best_alpha'] in [0.05, 0.2, 1.0, 5.0]\n"
                        "assert res['test_rmse'] < 2.0 and res['cv_rmse'] < 3.0\n"
                    ),
                    "hidden_tests": (
                        "import pandas as pd\n"
                        "res = train_housing_pipeline('data/housing.csv')\n"
                        "sample = pd.DataFrame([{'district': 'Центр', 'rooms': 2, 'area_m2': 65, 'distance_km': 2.0, 'income_k': 200, 'ocean_near': 'да', 'area_per_room': 32.5}])\n"
                        "pred = float(res['model'].predict(sample)[0])\n"
                        "assert 12.0 <= pred <= 26.0, f'Нереалистичный прогноз: {pred}'\n"
                    ),
                },
                {
                    "id": "m05_c8",
                    "type": "code",
                    "title": "Мини-проект (часть 2): анализ ошибок и отчёт о переобучении",
                    "prompt": (
                        "Напишите функцию `diagnose_regression(y_train, pred_train, y_test, pred_test) -> dict`, которая вычисляет:\n"
                        "- `'train_rmse'` и `'test_rmse'` (округлённые до 4 знаков);\n"
                        "- `'max_abs_error'` на тесте (округлённая до 4 знаков);\n"
                        "- `'status'`: `'overfit'`, если `test_rmse > train_rmse * 1.5`; `'underfit'`, если оба `> 5.0`; иначе `'balanced'`."
                    ),
                    "input_description": (
                        "- `y_train`, `pred_train`: истинные и предсказанные значения на обучении.\n"
                        "- `y_test`, `pred_test`: истинные и предсказанные значения на тесте."
                    ),
                    "output_description": (
                        "- Словарь `{'train_rmse': float, 'test_rmse': float, 'max_abs_error': float, 'status': 'overfit' | 'underfit' | 'balanced'}`."
                    ),
                    "expected_example": "При `train_rmse=0.5, test_rmse=2.0` -> `status == 'overfit'`",
                    "sample_cases": [
                        {"input": "train_rmse=0.5, test_rmse=2.0", "output": "{'train_rmse': 0.5, 'test_rmse': 2.0, 'max_abs_error': 2.0, 'status': 'overfit'}", "explanation": "2.0 > 0.5 * 1.5 → явное переобучение"},
                        {"input": "train_rmse=6.0, test_rmse=6.0", "output": "status == 'underfit'", "explanation": "Обе ошибки выше 5.0 → модель недообучена"},
                        {"input": "train_rmse=1.0, test_rmse=1.2", "output": "status == 'balanced'", "explanation": "Ошибки близки и невысоки"},
                    ],
                    "starter_code": (
                        "import numpy as np\n"
                        "from sklearn.metrics import root_mean_squared_error\n\n"
                        "def diagnose_regression(y_train, pred_train, y_test, pred_test) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import numpy as np\n"
                        "from sklearn.metrics import root_mean_squared_error\n\n"
                        "def diagnose_regression(y_train, pred_train, y_test, pred_test) -> dict:\n"
                        "    tr = float(root_mean_squared_error(y_train, pred_train))\n"
                        "    te = float(root_mean_squared_error(y_test, pred_test))\n"
                        "    max_err = float(np.max(np.abs(np.asarray(y_test) - np.asarray(pred_test))))\n"
                        "    if te > tr * 1.5:\n"
                        "        status = 'overfit'\n"
                        "    elif tr > 5.0 and te > 5.0:\n"
                        "        status = 'underfit'\n"
                        "    else:\n"
                        "        status = 'balanced'\n"
                        "    return {\n"
                        "        'train_rmse': round(tr, 4),\n"
                        "        'test_rmse': round(te, 4),\n"
                        "        'max_abs_error': round(max_err, 4),\n"
                        "        'status': status,\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "Сравнение ошибки на обучающем и тестовом наборе — базовый диагностический шаг кривых обучения из главы 4 Жерона."
                    ),
                    "hints": [
                        "Вычислите `root_mean_squared_error` для train и test.",
                        "Максимальная ошибка: `float(np.max(np.abs(np.asarray(y_test) - np.asarray(pred_test))))`.",
                        "Проверьте сначала `te > tr * 1.5`, затем `tr > 5.0 and te > 5.0`.",
                    ],
                    "public_tests": (
                        "r = diagnose_regression([10, 20], [10.5, 19.5], [10, 20], [12, 18])\n"
                        "assert r['status'] == 'overfit' and r['max_abs_error'] == 2.0\n"
                    ),
                    "hidden_tests": (
                        "assert diagnose_regression([10, 20], [11, 19], [10, 20], [11.2, 18.8])['status'] == 'balanced'\n"
                        "assert diagnose_regression([10, 20], [16, 26], [10, 20], [16, 26])['status'] == 'underfit'\n"
                    ),
                },
            ],
        },
    ],
}
