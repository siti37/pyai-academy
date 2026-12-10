"""Модуль 4: Анализ данных с pandas (Series, DataFrame, очистка, группировка, merge, даты и экспорт)."""

from __future__ import annotations

MODULE = {
    "id": "m04",
    "order": 4,
    "title": "Анализ данных с pandas",
    "short_title": "pandas",
    "description": (
        "Табличная аналитика на pandas 3.1.2: загрузка CSV/JSON, проверка структуры и качества данных, "
        "Series и DataFrame, фильтрация, обработка пропусков, groupby, объединение таблиц (merge), "
        "работа с датами и сохранение результатов."
    ),
    "badge": "Анализ данных",
    "prerequisites": ["m01"],
    "library_versions": ["pandas==3.1.2", "numpy==2.5.5"],
    "lessons": [
        {
            "id": "m04_l01",
            "title": "4.1 Загрузка, проверка данных, Series и DataFrame",
            "subtitle": "Первичный аудит таблиц, индексация .loc/.iloc и диагностика аномалий",
            "duration_min": 30,
            "is_advanced": False,
            "prerequisites": ["m01_l04"],
            "edu_llm_mode": False,
            "goal": (
                "Загружать табличные данные в `pandas`, оценивать их структуру (`shape`, `info`, `describe`, `isna`) "
                "и безопасно выбирать строки и столбцы через `.loc` и `.iloc`."
            ),
            "sources": [
                "Жерон, «Прикладное машинное обучение...»: Глава 2 «Загрузка данных» и «Беглый взгляд на структуру» (PDF 76–98, печ. 75–97), Приложение Б «Исследование данных» (PDF 636–637)",
                "Официальная документация pandas==3.1.2: pandas.pydata.org/docs/",
            ],
            "glossary": [
                {"term": "Series", "definition": "Одномерный маркированный массив `pandas` одного типа (один столбец таблицы с индексом)."},
                {"term": "DataFrame", "definition": "Двумерная таблица, где каждый столбец — `Series`, а строки объединены общим индексом."},
                {"term": ".loc vs .iloc", "definition": "`.loc` выбирает по **именам** меток и столбцов (правая граница включена), `.iloc` — по **целочисленным позициям** (как срезы Python)."},
                {"term": "Векторизация", "definition": "Выполнение операций сразу над всем столбцом в C/NumPy без медленных циклов `for` по строкам."},
            ],
            "theory_sections": [
                {
                    "heading": "Протокол первичной проверки таблицы (по Жерону, Гл. 2 и Прил. Б)",
                    "body": (
                        "Прежде чем строить модель или отчёт, всегда проверяйте 5 вещей:\n"
                        "1. `df.shape` и `df.head()` — размер таблицы и пример строк.\n"
                        "2. `df.dtypes` / `df.info()` — не превратились ли числа в строки из-за опечаток.\n"
                        "3. `df.isna().sum()` — где и сколько пропущенных значений.\n"
                        "4. `df.describe()` — минимумы, максимумы, медианы (сразу видны отрицательные цены и выбросы).\n"
                        "5. `df['category'].value_counts()` — распределение категориальных признаков."
                    ),
                },
                {
                    "heading": "2. Шпаргалка базового синтаксиса pandas (как писать операции в коде)",
                    "body": (
                        "```python\n"
                        "import pandas as pd\n\n"
                        "df = pd.read_csv('data/orders.csv')           # 1. Загрузка CSV в DataFrame\n"
                        "rows, cols = df.shape                         # 2. Число строк и столбцов\n"
                        "na_per_col = df.isna().sum()                  # 3. Series: сколько NaN в каждом столбце\n"
                        "clean = df.dropna(subset=['price']).copy()    # 4. Удалить строки без цены\n"
                        "clean['discount_pct'] = clean['discount_pct'].fillna(0.0)  # 5. Заполнить пропуски\n"
                        "sub = clean.loc[(clean['quantity'] >= 2) & (clean['returned'] == 0)]  # 6. Фильтр\n"
                        "clean['total'] = (clean['price'] * clean['quantity']).round(2)        # 7. Новый столбец\n"
                        "sorted_df = clean.sort_values('total', ascending=False).reset_index(drop=True)\n"
                        "```"
                    ),
                },
                {
                    "heading": "3. Типичные ошибки в pandas 3.x",
                    "body": (
                        "1. **Симптом:** цепочечное присваивание `df[df['price'] > 0]['flag'] = 1` не меняет `df` (в pandas 3.0 Copy-on-Write включён по умолчанию!).\n"
                        "   **Исправление:** всегда присваивайте одним шагом через `df.loc[df['price'] > 0, 'flag'] = 1`.\n"
                        "2. **Симптом:** `ValueError: The truth value of a Series is ambiguous`.\n"
                        "   **Причина:** использовали `and`/`or` вместо побитовых `&`/`|` со скобками: `(df['a'] > 1) & (df['b'] < 5)`."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: аудит таблицы заказов orders.csv",
                    "input_data": "В stdin: путь к CSV (`data/orders.csv`), город (`Москва`) и категория (`Ноутбуки`)",
                    "stdin": "data/orders.csv\nМосква\nНоутбуки\n",
                    "code": (
                        "import pandas as pd                             # импорт библиотеки табличного анализа pandas\n\n"
                        "csv_path = input().strip()                      # ввод пути к CSV-файлу\n"
                        "target_city = input().strip()                   # ввод города для фильтрации\n"
                        "target_cat = input().strip()                    # ввод категории для фильтрации\n"
                        "df = pd.read_csv(csv_path)                      # загрузка таблицы из CSV в DataFrame\n"
                        "print('Размер:', df.shape)                      # вывод числа строк и столбцов\n"
                        "print('Пропуски:', df.isna().sum()[df.isna().sum() > 0].to_dict())  # словарь столбцов с NaN\n"
                        "filtered = df.loc[(df['city'] == target_city) & (df['category'] == target_cat), ['order_id', 'price']]  # безопасная фильтрация через .loc\n"
                        "print(filtered.to_string(index=False))          # печать таблицы без индекса\n"
                    ),
                    "expected_output": "Размер: (12, 8)\nПропуски: {'price': 1, 'discount_pct': 1}\n order_id   price\n     1001 85000.0\n     1009 95000.0",
                    "line_breakdown": [
                        "`df.isna().sum()` считает `NaN` по каждому столбцу.",
                        "Условия объединены через `&` и заключены в круглые скобки.",
                        "`.loc[условие, столбцы]` делает безопасную выборку без цепочечного индексирования.",
                    ],
                },
            ],
            "summary": (
                "Вы освоили загрузку и первичный аудит `DataFrame`. Переходим к практике."
            ),
            "tasks": [
                {
                    "id": "m04_c1",
                    "type": "code",
                    "title": "Профилирование качества датасета",
                    "prompt": (
                        "Напишите функцию `audit_dataframe(df: pd.DataFrame) -> dict`, которая возвращает словарь:\n"
                        "- `'rows'`: число строк (`int`);\n"
                        "- `'cols'`: число столбцов (`int`);\n"
                        "- `'missing_cols'`: отсортированный список имён столбцов, где есть хотя бы один `NaN`;\n"
                        "- `'total_missing'`: общее число пропусков во всей таблице (`int`)."
                    ),
                    "input_description": (
                        "- `df` (`pd.DataFrame`): произвольная таблица (например, загруженная из `data/orders.csv`)."
                    ),
                    "output_description": (
                        "- Возвращает `dict` с 4 ключами (стандартные типы Python `int` и `list[str]`):\n"
                        "  - `'rows'`: число строк; `'cols'`: число столбцов;\n"
                        "  - `'missing_cols'`: отсортированный список имён столбцов с хотя бы одним `NaN`;\n"
                        "  - `'total_missing'`: суммарное число `NaN` во всей таблице."
                    ),
                    "expected_example": "Для `orders.csv`: `{'rows': 12, 'cols': 8, 'missing_cols': ['discount_pct', 'price'], 'total_missing': 2}`",
                    "sample_cases": [
                        {"input": "pd.read_csv('data/orders.csv')", "output": "{'rows': 12, 'cols': 8, 'missing_cols': ['discount_pct', 'price'], 'total_missing': 2}", "explanation": "В таблице 12 строк, 8 столбцов, по 1 пропуску в discount_pct и price"},
                        {"input": "pd.DataFrame({'a': [1, 2], 'b': [3, 4]})", "output": "{'rows': 2, 'cols': 2, 'missing_cols': [], 'total_missing': 0}", "explanation": "Пропусков нет → пустой список и 0"},
                    ],
                    "starter_code": (
                        "import pandas as pd\n\n"
                        "def audit_dataframe(df: pd.DataFrame) -> dict:\n"
                        "    # TODO: верните словарь профиля таблицы\n"
                        "    pass\n\n"
                        "if __name__ == '__main__':\n"
                        "    print(audit_dataframe(pd.read_csv('data/orders.csv')))\n"
                    ),
                    "solution_code": (
                        "import pandas as pd\n\n"
                        "def audit_dataframe(df: pd.DataFrame) -> dict:\n"
                        "    na_counts = df.isna().sum()\n"
                        "    return {\n"
                        "        'rows': int(df.shape[0]),\n"
                        "        'cols': int(df.shape[1]),\n"
                        "        'missing_cols': sorted(na_counts[na_counts > 0].index.tolist()),\n"
                        "        'total_missing': int(na_counts.sum()),\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "`int(...)` преобразует `np.int64` в стандартный `int` Python, что важно для последующей сериализации в JSON."
                    ),
                    "hints": [
                        "Посчитайте `na_counts = df.isna().sum()`.",
                        "Столбцы с пропусками: `sorted(na_counts[na_counts > 0].index.tolist())`.",
                        "Общее число пропусков: `int(na_counts.sum())`.",
                    ],
                    "public_tests": (
                        "import pandas as pd\n"
                        "df = pd.read_csv('data/orders.csv')\n"
                        "assert audit_dataframe(df) == {'rows': 12, 'cols': 8, 'missing_cols': ['discount_pct', 'price'], 'total_missing': 2}\n"
                    ),
                    "hidden_tests": (
                        "import pandas as pd\n"
                        "clean = pd.DataFrame({'a': [1, 2], 'b': [3, 4]})\n"
                        "assert audit_dataframe(clean) == {'rows': 2, 'cols': 2, 'missing_cols': [], 'total_missing': 0}\n"
                    ),
                },
                {
                    "id": "m04_c2",
                    "type": "code",
                    "title": "Векторный расчёт чистой выручки с фильтрацией",
                    "prompt": (
                        "Напишите функцию `compute_net_revenue(df: pd.DataFrame, min_qty: int = 1) -> pd.DataFrame`, которая:\n"
                        "1) делает копию `df` и удаляет строки с пропущенной `price`;\n"
                        "2) заполняет пропуски в `discount_pct` нулём;\n"
                        "3) фильтрует строки с `quantity >= min_qty` и `returned == 0`;\n"
                        "4) добавляет столбец `'net_revenue' = price * quantity * (1 - discount_pct / 100.0)` (округлённый до 2 знаков);\n"
                        "5) возвращает таблицу, отсортированную по `'net_revenue'` по убыванию со сброшенным индексом."
                    ),
                    "input_description": (
                        "- `df` (`pd.DataFrame`): таблица формата `data/orders.csv` (столбцы `order_id`, `price`, `quantity`, `discount_pct`, `returned`).\n"
                        "- `min_qty` (`int`, по умолчанию `1`): минимальное количество товаров в заказе."
                    ),
                    "output_description": (
                        "- Возвращает новый `pd.DataFrame` со столбцом `'net_revenue'` (`price * quantity * (1 - discount_pct / 100)`, округлённый до 2 знаков), "
                        "без пропусков `price`, без возвратов (`returned == 0`), с `quantity >= min_qty`, отсортированный по `'net_revenue'` по убыванию со сброшенным индексом."
                    ),
                    "expected_example": "Для `orders.csv` и `min_qty=2` первая строка имеет `order_id == 1002` и `net_revenue == 84000.0`",
                    "sample_cases": [
                        {"input": "orders.csv, min_qty=2", "output": "5 строк; 0-я строка: order_id=1002, net_revenue=84000.0", "explanation": "42000 * 2 * (1 - 0/100) = 84000.0"},
                        {"input": "orders.csv, min_qty=1", "output": "8 строк; все returned==0, net_revenue убывает", "explanation": "Исключены 1 строка с NaN в price и 3 возврата"},
                    ],
                    "starter_code": (
                        "import pandas as pd\n\n"
                        "def compute_net_revenue(df: pd.DataFrame, min_qty: int = 1) -> pd.DataFrame:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import pandas as pd\n\n"
                        "def compute_net_revenue(df: pd.DataFrame, min_qty: int = 1) -> pd.DataFrame:\n"
                        "    out = df.dropna(subset=['price']).copy()\n"
                        "    out['discount_pct'] = out['discount_pct'].fillna(0.0)\n"
                        "    out = out.loc[(out['quantity'] >= min_qty) & (out['returned'] == 0)].copy()\n"
                        "    out['net_revenue'] = (out['price'] * out['quantity'] * (1.0 - out['discount_pct'] / 100.0)).round(2)\n"
                        "    return out.sort_values('net_revenue', ascending=False).reset_index(drop=True)\n"
                    ),
                    "solution_explanation": (
                        "Векторная формула вычисляет выручку для всех строк разом, а `.reset_index(drop=True)` формирует чистый 0..N-1 индекс."
                    ),
                    "hints": [
                        "Используйте `df.dropna(subset=['price']).copy()` и `out['discount_pct'].fillna(0.0)`.",
                        "Отфильтруйте `(out['quantity'] >= min_qty) & (out['returned'] == 0)`.",
                        "Отсортируйте через `.sort_values('net_revenue', ascending=False).reset_index(drop=True)`.",
                    ],
                    "public_tests": (
                        "import pandas as pd\n"
                        "res = compute_net_revenue(pd.read_csv('data/orders.csv'), min_qty=2)\n"
                        "assert int(res.loc[0, 'order_id']) == 1002\n"
                        "assert float(res.loc[0, 'net_revenue']) == 84000.0\n"
                        "assert len(res) == 5\n"
                    ),
                    "hidden_tests": (
                        "import pandas as pd\n"
                        "res = compute_net_revenue(pd.read_csv('data/orders.csv'), min_qty=1)\n"
                        "assert len(res) == 8\n"
                        "assert (res['returned'] == 0).all() and res['net_revenue'].is_monotonic_decreasing\n"
                    ),
                },
            ],
        },
        {
            "id": "m04_l02",
            "title": "4.2 Группировка, объединение таблиц, даты и выгрузка результата",
            "subtitle": "groupby().agg(), pd.merge(), pd.to_datetime() и экспорт в CSV/JSON",
            "duration_min": 30,
            "is_advanced": False,
            "prerequisites": ["m04_l01"],
            "edu_llm_mode": False,
            "goal": (
                "Агрегировать данные по группам (`groupby().agg`), объединять связанные таблицы через `merge`, "
                "извлекать календарные признаки из дат и сохранять очищенные отчёты."
            ),
            "sources": [
                "Жерон, «Прикладное машинное обучение...»: Глава 2 «Комбинации атрибутов» и «Очистка данных» (PDF 94–99, печ. 93–98)",
                "Официальная документация pandas==3.1.2: merging, groupby, timeseries",
            ],
            "glossary": [
                {"term": "groupby (Split-Apply-Combine)", "definition": "Разделение таблицы по ключу, вычисление агрегата (sum, mean, count) для каждой группы и объединение в сводку."},
                {"term": "merge (JOIN)", "definition": "Объединение двух таблиц по общему ключу (`how='left'`, `'inner'`, `'outer'`), аналогично SQL JOIN."},
                {"term": "Accessor .dt", "definition": "Интерфейс столбца дат (`pd.to_datetime`) для извлечения `.dt.year`, `.dt.month`, `.dt.day_name()`."},
            ],
            "theory_sections": [
                {
                    "heading": "Объединение таблиц (`merge`), даты и агрегация",
                    "body": (
                        "В реальных задачах данные разнесены по разным таблицам (например, `orders.csv` и `customers.csv` связаны по `order_id`).\n"
                        "- Всегда указывайте `how='left'` или `how='inner'` и при возможности `validate='one_to_one'` / `'many_to_one'`, "
                        "чтобы вовремя поймать случайное размножение строк из-за дубликатов ключа!\n"
                        "- Строковые даты переводите в `datetime` через `pd.to_datetime(df['order_date'])`, после чего доступны `.dt.month`, `.dt.dayofweek` и разности дат.\n"
                        "- При выгрузке результата в CSV используйте `df.to_csv(path, index=False, encoding='utf-8')`, чтобы не сохранять лишний столбец `Unnamed: 0`."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: merge заказов и клиентов + сводка по уровню клиента",
                    "input_data": "В stdin: пути к двум таблицам (`data/orders.csv` и `data/customers.csv`)",
                    "stdin": "data/orders.csv\ndata/customers.csv\n",
                    "code": (
                        "import pandas as pd                             # импорт pandas\n\n"
                        "orders_path = input().strip()                   # ввод пути к таблице заказов\n"
                        "customers_path = input().strip()                # ввод пути к таблице клиентов\n"
                        "orders = pd.read_csv(orders_path)               # чтение CSV заказов\n"
                        "customers = pd.read_csv(customers_path)         # чтение CSV клиентов\n"
                        "merged = orders.merge(customers, on='order_id', how='inner', validate='one_to_one')  # объединение 1-к-1\n"
                        "merged['order_date'] = pd.to_datetime(merged['order_date'])  # парсинг строковых дат\n"
                        "summary = merged.groupby('customer_tier', as_index=False).agg(  # группировка по тарифу клиента\n"
                        "    orders_cnt=('order_id', 'count'),           # подсчёт числа заказов в группе\n"
                        "    avg_delivery=('delivery_days', 'mean'),     # средний срок доставки в группе\n"
                        ")                                               # завершение вызова agg\n"
                        "print(summary.sort_values('customer_tier').to_string(index=False))  # вывод сводной таблицы\n"
                    ),
                    "expected_output": "customer_tier  orders_cnt  avg_delivery\n       bronze           4      3.500000\n         gold           5      1.200000\n       silver           3      3.666667",
                    "line_breakdown": [
                        "`validate='one_to_one'` страхует от случайных дублей ключей при `merge`.",
                        "Именованная агрегация `orders_cnt=('order_id', 'count')` сразу даёт понятные имена столбцов.",
                    ],
                },
            ],
            "summary": (
                "Вы научились готовить, объединять и выгружать табличные данные в `pandas`. Закрепите материал в задачах и quiz!"
            ),
            "tasks": [
                {
                    "id": "m04_c3",
                    "type": "code",
                    "title": "Объединение таблиц и сводный отчёт по городам",
                    "prompt": (
                        "Напишите функцию `city_delivery_report(orders_path: str, customers_path: str) -> pd.DataFrame`, которая:\n"
                        "1) читает обе CSV-таблицы и объединяет их по `order_id` (`how='inner'`);\n"
                        "2) заполняет пропуски в `price` медианой столбца `price`, а в `discount_pct` — нулём;\n"
                        "3) группирует по `city` (`as_index=False`) и считает `orders_count` (число заказов), "
                        "`avg_delivery_days` (среднее `delivery_days`, округлённое до 2 знаков) и `total_sales` (сумма `price * quantity`, округлённая до 2 знаков);\n"
                        "4) сортирует по `total_sales` по убыванию и сбрасывает индекс."
                    ),
                    "input_description": (
                        "- `orders_path` (`str`): путь к CSV заказов (`'data/orders.csv'`).\n"
                        "- `customers_path` (`str`): путь к CSV клиентов (`'data/customers.csv'`)."
                    ),
                    "output_description": (
                        "- Возвращает `pd.DataFrame` со столбцами `['city', 'orders_count', 'avg_delivery_days', 'total_sales']`, "
                        "отсортированный по `total_sales` по убыванию (среднее и сумма округлены до 2 знаков, индекс сброшен)."
                    ),
                    "expected_example": "Первая строка — `'Москва'` с `orders_count == 5`",
                    "sample_cases": [
                        {"input": "'data/orders.csv', 'data/customers.csv'", "output": "5 городов; строка 0: city='Москва', orders_count=5, avg_delivery_days=1.2", "explanation": "Объединение по order_id + заполнение NaN в price медианой + groupby('city')"},
                        {"input": "Строка Санкт-Петербург", "output": "orders_count=3, total_sales > 100000", "explanation": "Заказ 1007 с пустой ценой заполнен медианой и учтён в сумме"},
                    ],
                    "starter_code": (
                        "import pandas as pd\n\n"
                        "def city_delivery_report(orders_path: str, customers_path: str) -> pd.DataFrame:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import pandas as pd\n\n"
                        "def city_delivery_report(orders_path: str, customers_path: str) -> pd.DataFrame:\n"
                        "    orders = pd.read_csv(orders_path)\n"
                        "    customers = pd.read_csv(customers_path)\n"
                        "    df = orders.merge(customers, on='order_id', how='inner')\n"
                        "    df['price'] = df['price'].fillna(df['price'].median())\n"
                        "    df['discount_pct'] = df['discount_pct'].fillna(0.0)\n"
                        "    df['gross'] = df['price'] * df['quantity']\n"
                        "    rep = df.groupby('city', as_index=False).agg(\n"
                        "        orders_count=('order_id', 'count'),\n"
                        "        avg_delivery_days=('delivery_days', 'mean'),\n"
                        "        total_sales=('gross', 'sum'),\n"
                        "    )\n"
                        "    rep['avg_delivery_days'] = rep['avg_delivery_days'].round(2)\n"
                        "    rep['total_sales'] = rep['total_sales'].round(2)\n"
                        "    return rep.sort_values('total_sales', ascending=False).reset_index(drop=True)\n"
                    ),
                    "solution_explanation": (
                        "Предварительный расчёт `df['gross']` позволяет получить общую выручку через стандартный `sum` внутри `groupby().agg`."
                    ),
                    "hints": [
                        "Сделайте `df = orders.merge(customers, on='order_id', how='inner')`.",
                        "Заполните `df['price'] = df['price'].fillna(df['price'].median())` и посчитайте `df['gross'] = df['price'] * df['quantity']`.",
                        "Выполните `groupby('city', as_index=False).agg(...)` и округлите нужные столбцы.",
                    ],
                    "public_tests": (
                        "rep = city_delivery_report('data/orders.csv', 'data/customers.csv')\n"
                        "assert rep.loc[0, 'city'] == 'Москва'\n"
                        "assert int(rep.loc[0, 'orders_count']) == 5\n"
                        "assert float(rep.loc[0, 'avg_delivery_days']) == 1.2\n"
                    ),
                    "hidden_tests": (
                        "rep = city_delivery_report('data/orders.csv', 'data/customers.csv')\n"
                        "assert len(rep) == 5\n"
                        "assert rep['total_sales'].is_monotonic_decreasing\n"
                        "spb = rep.loc[rep['city'] == 'Санкт-Петербург'].iloc[0]\n"
                        "assert int(spb['orders_count']) == 3 and float(spb['total_sales']) > 100000\n"
                    ),
                },
                {
                    "id": "m04_c4",
                    "type": "code",
                    "title": "Календарные признаки из дат и экспорт CSV без индекса",
                    "prompt": (
                        "Напишите функцию `export_weekly_summary(orders_path: str, out_csv: str) -> pd.DataFrame`, которая:\n"
                        "1) загружает `orders_path` и парсит `order_date` через `pd.to_datetime`;\n"
                        "2) добавляет столбец `iso_week` (`df['order_date'].dt.isocalendar().week.astype(int)`);\n"
                        "3) группирует по `iso_week` (`as_index=False`) с подсчётом `orders_cnt=('order_id', 'count')` и `total_qty=('quantity', 'sum')`;\n"
                        "4) сохраняет результат в `out_csv` с `index=False` и `encoding='utf-8'`, и возвращает `DataFrame`."
                    ),
                    "input_description": (
                        "- `orders_path` (`str`): путь к входному CSV с колонками `order_id`, `order_date`, `quantity`.\n"
                        "- `out_csv` (`str`): путь для сохранения итогового CSV-файла."
                    ),
                    "output_description": (
                        "- Сохраняет файл `out_csv` в UTF-8 без столбца индекса (`index=False`).\n"
                        "- Возвращает `pd.DataFrame` со столбцами `['iso_week', 'orders_cnt', 'total_qty']`, отсортированный по `iso_week`."
                    ),
                    "expected_example": "CSV без столбца `Unnamed: 0`, столбцы `['iso_week', 'orders_cnt', 'total_qty']`",
                    "sample_cases": [
                        {"input": "'data/orders.csv', 'weekly_pub.csv'", "output": "columns=['iso_week', 'orders_cnt', 'total_qty'], sum(orders_cnt)==12, sum(total_qty)==24", "explanation": "Все 12 заказов и 24 единицы товара сгруппированы по номеру недели ISO"},
                        {"input": "Повторное чтение pd.read_csv('weekly_pub.csv')", "output": "Нет столбца 'Unnamed: 0', iso_week возрастает", "explanation": "index=False гарантирует чистую таблицу при экспорте"},
                    ],
                    "starter_code": (
                        "import pandas as pd\n\n"
                        "def export_weekly_summary(orders_path: str, out_csv: str) -> pd.DataFrame:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import pandas as pd\n\n"
                        "def export_weekly_summary(orders_path: str, out_csv: str) -> pd.DataFrame:\n"
                        "    df = pd.read_csv(orders_path)\n"
                        "    df['order_date'] = pd.to_datetime(df['order_date'])\n"
                        "    df['iso_week'] = df['order_date'].dt.isocalendar().week.astype(int)\n"
                        "    summary = df.groupby('iso_week', as_index=False).agg(\n"
                        "        orders_cnt=('order_id', 'count'),\n"
                        "        total_qty=('quantity', 'sum'),\n"
                        "    ).sort_values('iso_week').reset_index(drop=True)\n"
                        "    summary.to_csv(out_csv, index=False, encoding='utf-8')\n"
                        "    return summary\n"
                    ),
                    "solution_explanation": (
                        "`dt.isocalendar().week` возвращает `UInt32`, поэтому `.astype(int)` делает тип стандартным, а `index=False` обеспечивает чистый CSV."
                    ),
                    "hints": [
                        "Преобразуйте `df['order_date'] = pd.to_datetime(df['order_date'])`.",
                        "Неделя ISO: `df['order_date'].dt.isocalendar().week.astype(int)`.",
                        "Сохраните через `summary.to_csv(out_csv, index=False, encoding='utf-8')`.",
                    ],
                    "public_tests": (
                        "import pandas as pd\n"
                        "res = export_weekly_summary('data/orders.csv', 'weekly_pub.csv')\n"
                        "loaded = pd.read_csv('weekly_pub.csv')\n"
                        "assert list(loaded.columns) == ['iso_week', 'orders_cnt', 'total_qty']\n"
                        "assert int(loaded['orders_cnt'].sum()) == 12\n"
                    ),
                    "hidden_tests": (
                        "import pandas as pd\n"
                        "loaded = pd.read_csv('weekly_pub.csv')\n"
                        "assert int(loaded['total_qty'].sum()) == 24\n"
                        "assert loaded['iso_week'].is_monotonic_increasing\n"
                    ),
                },
                {
                    "id": "m04_q1",
                    "type": "quiz",
                    "quiz_kind": "bugfix",
                    "question": "Почему этот код в `pandas` вызовет `ValueError: The truth value of a Series is ambiguous`?",
                    "code_snippet": (
                        "filtered = df[df['city'] == 'Москва' and df['price'] > 50000]\n"
                    ),
                    "options": [
                        "Оператор `and` требует один `bool`, а для поэлементного сравнения `Series` нужны `&` и круглые скобки: `(df['city'] == 'Москва') & (df['price'] > 50000)`",
                        "Столбец `'city'` нельзя сравнивать со строкой через `==`",
                        "В `pandas` нельзя фильтровать сразу по двум столбцам",
                        "Нужно заменить `==` на `is`",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "В Python `and`/`or` не перегружаются для поэлементных булевых масок `Series`. "
                        "Всегда используйте `&` (И), `|` (ИЛИ), `~` (НЕ) и заключайте каждое условие в скобки из-за приоритета операторов."
                    ),
                },
            ],
        },
    ],
}
