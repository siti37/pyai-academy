"""Модуль 3 (Продвинутый): Асинхронность, параллелизм и метапрограммирование в Python."""

from __future__ import annotations

MODULE = {
    "id": "m03",
    "order": 3,
    "title": "Python: асинхронность и метапрограммирование",
    "short_title": "Python: async и мета",
    "description": (
        "Продвинутый модуль по частям V и VI книги Л. Рамальо: сопрограммы, пулы потоков и процессов "
        "(concurrent.futures, GIL), asyncio, динамические атрибуты и свойства, дескрипторы и метаклассы."
    ),
    "badge": "Продвинутый Python",
    "prerequisites": ["m01", "m02"],
    "library_versions": ["Python 3.12.3"],
    "lessons": [
        {
            "id": "m03_l01",
            "title": "3.1 Сопрограммы, concurrent.futures, GIL и asyncio",
            "subtitle": "Продвинутый урок: когда выбирать потоки, процессы или кооперативную многозадачность asyncio",
            "duration_min": 40,
            "is_advanced": True,
            "prerequisites": ["m02_l04"],
            "edu_llm_mode": False,
            "goal": (
                "Понять, как GIL влияет на потоки и процессы, уметь ускорять I/O-задачи через `ThreadPoolExecutor` и `asyncio`, "
                "ограничивать конкурентность семафором и понимать эволюцию генераторов-сопрограмм."
            ),
            "sources": [
                "Рамальо, «Python. К вершинам мастерства»: Глава 16 «Сопрограммы» (PDF 494–535), Глава 17 «Параллелизм и будущие объекты» (PDF 536–566), Глава 18 «Применение пакета asyncio» (PDF 567–612), Приложение А (PDF 722–733)",
                "Официальная документация Python 3.12.3: docs.python.org/3.12/library/asyncio.html",
            ],
            "glossary": [
                {"term": "GIL (Global Interpreter Lock)", "definition": "Глобальная блокировка CPython, позволяющая только одному потоку выполнять байт-код Python одновременно; освобождается при I/O-ожидании и в C-расширениях (NumPy/PyTorch)."},
                {"term": "Future / Task", "definition": "Объект-обещание результата асинхронной операции, которая завершится позже."},
                {"term": "Цикл событий (Event Loop)", "definition": "Однопоточный планировщик `asyncio`, переключающий `async def`-сопрограммы в точках `await` без расходов на переключение потоков ОС."},
                {"term": "Семафор (asyncio.Semaphore)", "definition": "Ограничитель числа одновременно выполняемых асинхронных задач (защита от перегрузки API или LLM-сервера)."},
            ],
            "theory_sections": [
                {
                    "heading": "От генераторов-сопрограмм к `concurrent.futures` и `asyncio` (Гл. 16–18)",
                    "body": (
                        "В Гл. 16 Рамальо показывает исторический фундамент асинхронности в Python: генераторы умеют не только отдавать значения, "
                        "но и принимать их через `.send(value)` и делегировать выполнение через `yield from` (пример симуляции таксопарка, стр. 522 и Прил. А, стр. 722). "
                        "В современном Python 3.12 поверх этой идеи построен чистый синтаксис `async def` / `await`.\n\n"
                        "**Шпаргалка выбора инструмента конкурентности (Гл. 17–18):**\n"
                        "| Тип нагрузки | Инструмент | Почему |\n"
                        "| --- | --- | --- |\n"
                        "| Сетевые запросы к LLM/БД (сотни I/O) | `asyncio` + `Semaphore` | Один поток, минимальный расход RAM, точный контроль тайм-аутов |\n"
                        "| Блокирующий I/O со старыми библиотеками | `ThreadPoolExecutor` | Потоки освобождают GIL во время сетевого/дискового ожидания |\n"
                        "| Тяжёлые CPU-вычисления на чистом Python | `ProcessPoolExecutor` | Отдельные процессы обходят GIL, используя все ядра CPU |"
                    ),
                },
                {
                    "heading": "2. Как писать асинхронный код и пулы потоков: базовый синтаксис",
                    "body": (
                        "**Пул потоков (`ThreadPoolExecutor`):**\n"
                        "```python\n"
                        "from concurrent.futures import ThreadPoolExecutor\n\n"
                        "with ThreadPoolExecutor(max_workers=4) as pool:\n"
                        "    future = pool.submit(my_func, arg)   # запускает в фоне\n"
                        "    value = future.result()              # ждёт результат (или пробрасывает исключение)\n"
                        "```\n"
                        "**Асинхронная функция (`async def` / `await`):**\n"
                        "```python\n"
                        "import asyncio\n\n"
                        "async def load_one(name: str) -> str:\n"
                        "    await asyncio.sleep(0.01)            # отдаёт управление циклу событий\n"
                        "    return f'ok:{name}'\n\n"
                        "# Запуск нескольких корутин одновременно с тайм-аутом:\n"
                        "res = asyncio.run(asyncio.wait_for(load_one('a'), timeout=1.0))\n"
                        "```"
                    ),
                },
                {
                    "heading": "3. Типичные ошибки в `asyncio`",
                    "body": (
                        "1. **Симптом:** все `async`-задачи выполняются последовательно, ускорения нет.\n"
                        "   **Причина:** вызов блокирующего `time.sleep(1)` вместо `await asyncio.sleep(1)` замораживает весь Event Loop (Гл. 18, стр. 582).\n"
                        "   **Исправление:** используйте неблокирующие `await`-вызовы либо выносите блокирующую функцию в `await asyncio.to_thread(fn)`.\n"
                        "2. **Симптом:** `RuntimeWarning: coroutine '...' was never awaited`.\n"
                        "   **Причина:** вызвали `coro()` без `await` или `asyncio.create_task`."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: конкурентный опрос с asyncio.gather и Semaphore",
                    "input_data": "В stdin: число документов (`4`) и лимит одновременных запросов (`2`)",
                    "stdin": "4\n2\n",
                    "code": (
                        "import asyncio                                  # импорт стандартного пакета асинхронности\n\n"
                        "async def fetch_doc(doc_id: str, sem: asyncio.Semaphore) -> str:  # асинхронная корутина загрузки\n"
                        "    async with sem:                             # захват слота семафора (ограничение нагрузки)\n"
                        "        await asyncio.sleep(0.01)               # неблокирующая имитация сетевого ожидания\n"
                        "        return f'loaded:{doc_id}'               # возврат результата загрузки документа\n\n"
                        "async def main(n_docs: int, limit: int):        # главная корутина-координатор\n"
                        "    sem = asyncio.Semaphore(limit)              # создаём семафор с лимитом слотов\n"
                        "    results = await asyncio.gather(*(fetch_doc(f'd{i}', sem) for i in range(n_docs)))  # конкурентный запуск\n"
                        "    print(results)                              # вывод всех результатов в исходном порядке\n\n"
                        "n_docs = int(input())                           # ввод количества документов для загрузки\n"
                        "limit = int(input())                            # ввод лимита одновременных задач\n"
                        "asyncio.run(main(n_docs, limit))                # запуск цикла событий asyncio\n"
                    ),
                    "expected_output": "['loaded:d0', 'loaded:d1', 'loaded:d2', 'loaded:d3']",
                    "line_breakdown": [
                        "`async with sem:` гарантирует, что одновременно выполняется не более `limit` запросов.",
                        "`asyncio.gather(...)` запускает все корутины конкурентно и сохраняет исходный порядок результатов.",
                    ],
                },
            ],
            "summary": (
                "Вы разобрались, как выбирать между `asyncio`, потоками и процессами, и как безопасно ограничивать конкурентность."
            ),
            "tasks": [
                {
                    "id": "m03_c1",
                    "type": "code",
                    "title": "Параллельная обработка задач в ThreadPoolExecutor с сохранением ошибок",
                    "prompt": (
                        "Напишите функцию `run_parallel(fn, items, max_workers=4) -> tuple[list, list]`, которая с помощью "
                        "`concurrent.futures.ThreadPoolExecutor` применяет `fn` к каждому элементу `items` (сохраняя порядок `items` для успешных результатов!). "
                        "Верните `(successes, errors)`, где `successes` — список `(item, result)`, а `errors` — список `(item, type(exc).__name__)` для элементов, вызвавших исключение."
                    ),
                    "input_description": (
                        "- `fn`: вызываемая функция одного аргумента.\n"
                        "- `items` (`list`): входные элементы.\n"
                        "- `max_workers` (`int`, по умолчанию `4`): размер пула потоков."
                    ),
                    "output_description": (
                        "- Кортеж `(successes, errors)`:\n"
                        "  - `successes`: список пар `(item, result)` в исходном порядке `items`;\n"
                        "  - `errors`: список пар `(item, имя_класса_исключения)` для упавших элементов."
                    ),
                    "expected_example": "Для `fn=lambda x: 10 // x` и `[2, 0, 5]` -> `([(2, 5), (5, 2)], [(0, 'ZeroDivisionError')])`",
                    "sample_cases": [
                        {"input": "fn=lambda x: 10//x, items=[2, 0, 5]", "output": "([(2, 5), (5, 2)], [(0, 'ZeroDivisionError')])", "explanation": "0 дал ZeroDivisionError, но не уронил обработку 2 и 5"},
                        {"input": "fn=int, items=['10', 'bad', '20']", "output": "([('10', 10), ('20', 20)], [('bad', 'ValueError')])", "explanation": "Успешные сохранили порядок, ошибка зафиксирована по имени класса"},
                    ],
                    "starter_code": (
                        "from concurrent.futures import ThreadPoolExecutor\n\n"
                        "def run_parallel(fn, items: list, max_workers: int = 4) -> tuple[list, list]:\n"
                        "    # TODO: запустите задачи через submit и соберите successes и errors\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from concurrent.futures import ThreadPoolExecutor\n\n"
                        "def run_parallel(fn, items: list, max_workers: int = 4) -> tuple[list, list]:\n"
                        "    successes, errors = [], []\n"
                        "    with ThreadPoolExecutor(max_workers=max_workers) as pool:\n"
                        "        futures = [(item, pool.submit(fn, item)) for item in items]\n"
                        "        for item, fut in futures:\n"
                        "            try:\n"
                        "                successes.append((item, fut.result()))\n"
                        "            except Exception as exc:\n"
                        "                errors.append((item, type(exc).__name__))\n"
                        "    return successes, errors\n"
                    ),
                    "solution_explanation": (
                        "Сначала отправляем все задачи через `pool.submit` (чтобы они реально выполнялись параллельно), "
                        "а затем забираем результаты в исходном порядке списка `futures`, аккуратно перехватывая исключения."
                    ),
                    "hints": [
                        "Используйте контекстный менеджер `with ThreadPoolExecutor(max_workers=max_workers) as pool:`.",
                        "Сначала создайте список пар `(item, pool.submit(fn, item))`.",
                        "В цикле вызывайте `fut.result()` внутри `try ... except Exception as exc:`.",
                    ],
                    "public_tests": (
                        "ok, err = run_parallel(lambda x: 10 // x, [2, 0, 5], max_workers=2)\n"
                        "assert ok == [(2, 5), (5, 2)] and err == [(0, 'ZeroDivisionError')]\n"
                    ),
                    "hidden_tests": (
                        "ok, err = run_parallel(lambda s: int(s), ['10', 'bad', '20'])\n"
                        "assert ok == [('10', 10), ('20', 20)] and err == [('bad', 'ValueError')]\n"
                        "assert run_parallel(lambda x: x, []) == ([], [])\n"
                    ),
                },
                {
                    "id": "m03_c2",
                    "type": "code",
                    "title": "Асинхронный сборщик с лимитом конкурентности и тайм-аутом",
                    "prompt": (
                        "Напишите асинхронную функцию `async def fetch_all_limited(tasks_spec: list[tuple[str, float]], limit: int, timeout: float) -> dict[str, str]`. "
                        "Каждый элемент `tasks_spec` — пара `(name, delay_sec)`. Для каждой задачи (под `asyncio.Semaphore(limit)`) "
                        "подождите `await asyncio.sleep(delay_sec)` с ограничением `asyncio.wait_for(..., timeout=timeout)`. "
                        "Если задача успела — запишите `result[name] = 'ok'`, если случился `TimeoutError` — `result[name] = 'timeout'`."
                    ),
                    "input_description": (
                        "- `tasks_spec` (`list[tuple[str, float]]`): пары `(имя_задачи, задержка_в_секундах)`.\n"
                        "- `limit` (`int`): максимальное число одновременно работающих задач (`Semaphore(limit)`).\n"
                        "- `timeout` (`float`): максимальное время ожидания одной задачи в секундах."
                    ),
                    "output_description": (
                        "- Словарь `dict[str, str]`: `{name: 'ok' | 'timeout'}` для каждой задачи из `tasks_spec`."
                    ),
                    "expected_example": "`{'fast': 'ok', 'slow': 'timeout'}`",
                    "sample_cases": [
                        {"input": "tasks=[('fast', 0.01), ('slow', 0.2)], limit=2, timeout=0.05", "output": "{'fast': 'ok', 'slow': 'timeout'}", "explanation": "'fast' успела за 0.01с, 'slow' превысила 0.05с"},
                        {"input": "tasks=[('a', 0.02), ('b', 0.02), ('c', 0.02)], limit=3, timeout=0.1", "output": "{'a': 'ok', 'b': 'ok', 'c': 'ok'} (за ~0.02с, не 0.06с!)", "explanation": "Все 3 задачи выполнились конкурентно"},
                    ],
                    "starter_code": (
                        "import asyncio\n\n"
                        "async def fetch_all_limited(tasks_spec: list[tuple[str, float]], limit: int, timeout: float) -> dict[str, str]:\n"
                        "    # TODO: используйте Semaphore, wait_for и gather\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import asyncio\n\n"
                        "async def fetch_all_limited(tasks_spec: list[tuple[str, float]], limit: int, timeout: float) -> dict[str, str]:\n"
                        "    sem = asyncio.Semaphore(limit)\n\n"
                        "    async def worker(name: str, delay: float) -> tuple[str, str]:\n"
                        "        async with sem:\n"
                        "            try:\n"
                        "                await asyncio.wait_for(asyncio.sleep(delay), timeout=timeout)\n"
                        "                return name, 'ok'\n"
                        "            except TimeoutError:\n"
                        "                return name, 'timeout'\n\n"
                        "    pairs = await asyncio.gather(*(worker(n, d) for n, d in tasks_spec))\n"
                        "    return dict(pairs)\n"
                    ),
                    "solution_explanation": (
                        "Семафор ограничивает число одновременных задач, а `asyncio.wait_for` отменяет слишком долгую корутину, "
                        "не давая одной зависшей задаче заблокировать весь пакет."
                    ),
                    "hints": [
                        "Создайте `sem = asyncio.Semaphore(limit)` и внутреннюю `async def worker(name, delay)`.",
                        "Внутри `async with sem:` оберните `asyncio.sleep(delay)` в `asyncio.wait_for(..., timeout=timeout)`.",
                        "Запустите все задачи через `await asyncio.gather(...)` и соберите результат в `dict`.",
                    ],
                    "public_tests": (
                        "import asyncio\n"
                        "res = asyncio.run(fetch_all_limited([('fast', 0.01), ('slow', 0.2)], limit=2, timeout=0.05))\n"
                        "assert res == {'fast': 'ok', 'slow': 'timeout'}\n"
                    ),
                    "hidden_tests": (
                        "import asyncio, time\n"
                        "t0 = time.perf_counter()\n"
                        "res = asyncio.run(fetch_all_limited([('a', 0.02), ('b', 0.02), ('c', 0.02)], limit=3, timeout=0.1))\n"
                        "elapsed = time.perf_counter() - t0\n"
                        "assert res == {'a': 'ok', 'b': 'ok', 'c': 'ok'} and elapsed < 0.09, 'Задачи должны идти конкурентно'\n"
                    ),
                },
                {
                    "id": "m03_q1",
                    "type": "quiz",
                    "quiz_kind": "choice",
                    "question": "Вы хотите ускорить 200 параллельных HTTP-запросов к API модели на одном сервере. Какой механизм Python подходит лучше всего и почему?",
                    "code_snippet": None,
                    "options": [
                        "`asyncio` (или `ThreadPoolExecutor`), потому что задача ограничена вводом-выводом (I/O-bound) и GIL освобождается во время ожидания сети",
                        "Только `ProcessPoolExecutor`, потому что GIL блокирует даже ожидание ответа по сети",
                        "Обычный цикл `for`, потому что Python не умеет выполнять сетевые запросы конкурентно",
                        "Создание 200 процессов ОС — это расходует меньше памяти, чем корутины `asyncio`",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "Как подробно показано в Гл. 17–18 Рамальо, при сетевых операциях (I/O-bound) `asyncio` позволяет обслуживать сотни и тысячи "
                        "запросов в одном потоке с минимальным расходом памяти, а в `ThreadPoolExecutor` потоки освобождают GIL при ожидании сокета."
                    ),
                },
            ],
        },
        {
            "id": "m03_l02",
            "title": "3.2 Динамические атрибуты, свойства, дескрипторы и метаклассы",
            "subtitle": "Продвинутый урок: __getattr__, @property, протокол дескрипторов и метапрограммирование классов",
            "duration_min": 40,
            "is_advanced": True,
            "prerequisites": ["m02_l01", "m02_l03"],
            "edu_llm_mode": False,
            "goal": (
                "Понимать механизмы, на которых построены ORM, Pydantic, dataclasses и PyTorch `nn.Module`: "
                "динамический доступ к атрибутам, свойства, дескрипторы и кастомизация создания классов."
            ),
            "sources": [
                "Рамальо, «Python. К вершинам мастерства»: Глава 19 «Динамические атрибуты и свойства» (PDF 614–652), Глава 20 «Дескрипторы атрибутов» (PDF 653–681), Глава 21 «Метапрограммирование классов» и Послесловие (PDF 682–712), Приложение А (PDF 734–738)",
            ],
            "glossary": [
                {"term": "__getattr__", "definition": "Запасной метод, который Python вызывает только если обычный поиск атрибута в экземпляре и классе не нашёл имя."},
                {"term": "Дескриптор", "definition": "Класс с `__get__`, `__set__` или `__delete__`, чьи экземпляры объявляются атрибутами управляемого класса для переиспользуемой валидации полей."},
                {"term": "__set_name__", "definition": "Хук Python 3.6+, автоматически сообщающий дескриптору имя атрибута в управляемом классе (современная замена ручных метаклассов из Гл. 21)."},
                {"term": "Метакласс", "definition": "«Класс для классов» (по умолчанию `type`), позволяющий перехватывать и настраивать создание классов при выполнении оператора `class`."},
            ],
            "theory_sections": [
                {
                    "heading": "Динамические атрибуты (`FrozenJSON`) и свойства `@property` (Гл. 19)",
                    "body": (
                        "В Гл. 19 Рамальо строит обёртку `FrozenJSON` для чтения вложенного JSON через точку (`feed.schedule.events[0].name`) "
                        "с помощью `__getattr__` и `__new__` (стр. 617–624), а затем вводит `@property` для валидации полей заказа `LineItem` (стр. 634).\n\n"
                        "**Важно:** свойство (`property`) — это **переопределяющий дескриптор** на уровне класса. Даже если записать значение напрямую в `obj.__dict__['weight']`, "
                        "обращение `obj.weight` всё равно пройдёт через свойство класса (стр. 639)."
                    ),
                },
                {
                    "heading": "Дескрипторы и метапрограммирование классов (Гл. 20–21)",
                    "body": (
                        "Когда в классе 5 полей с одинаковой проверкой «число > 0», копировать 5 `@property` неудобно. "
                        "Решение из Гл. 20 (рис. 20.2, стр. 655): вынести проверку в **дескриптор** `PositiveNumber`, реализующий `__set_name__`, `__get__` и `__set__`.\n\n"
                        "**Зачем знать метаклассы и `__init_subclass__` (Гл. 21):**\n"
                        "- В Python сам класс — объект класса `type`. Декораторы классов и хук `__init_subclass__` решают 90% задач настройки классов проще и безопаснее метаклассов.\n"
                        "- Метаклассы (`class Meta(type):`) нужны в редких случаях фреймворков (например, `abc.ABCMeta`, `EnumMeta`, `pydantic.BaseModel`). "
                        "Совет Рамальо (стр. 705): *не пишите метакласс, если достаточно декоратора класса или дескриптора*."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: дескриптор валидации с __set_name__ (Гл. 20)",
                    "input_data": "В stdin: learning rate (`0.001`) и weight_decay (`0.01`)",
                    "stdin": "0.001\n0.01\n",
                    "code": (
                        "class PositiveFloat:                            # класс-дескриптор для проверки чисел > 0\n"
                        "    def __set_name__(self, owner, name):        # вызывается при создании управляемого класса\n"
                        "        self.storage_name = '_' + name          # формируем имя скрытого поля хранения\n\n"
                        "    def __get__(self, instance, owner=None):    # вызывается при чтении атрибута cfg.lr\n"
                        "        if instance is None:                    # обращение через класс TrainConfig.lr\n"
                        "            return self                         # возвращаем сам дескриптор\n"
                        "        return getattr(instance, self.storage_name)  # читаем значение из экземпляра\n\n"
                        "    def __set__(self, instance, value):         # вызывается при записи cfg.lr = value\n"
                        "        if value <= 0:                          # проверка ограничения > 0\n"
                        "            raise ValueError(f'{self.storage_name[1:]} должен быть > 0')  # ошибка валидации\n"
                        "        setattr(instance, self.storage_name, float(value))  # сохранение проверенного float\n\n"
                        "class TrainConfig:                              # управляемый класс конфигурации обучения\n"
                        "    lr = PositiveFloat()                        # подключаем дескриптор для lr\n"
                        "    weight_decay = PositiveFloat()              # подключаем дескриптор для weight_decay\n"
                        "    def __init__(self, lr, weight_decay):       # конструктор конфига\n"
                        "        self.lr = lr                            # запись проходит через __set__ дескриптора\n"
                        "        self.weight_decay = weight_decay        # запись также проверяется дескриптором\n\n"
                        "lr_in = float(input())                          # ввод дробного learning rate\n"
                        "wd_in = float(input())                          # ввод дробного weight_decay\n"
                        "cfg = TrainConfig(lr_in, wd_in)                 # создание проверенного конфига\n"
                        "print(cfg.lr, cfg.weight_decay)                 # вывод сохранённых параметров\n"
                    ),
                    "expected_output": "0.001 0.01",
                    "line_breakdown": [
                        "`__set_name__` вызывается автоматически при создании класса `TrainConfig` и даёт каждому дескриптору уникальное имя хранения.",
                        "Присваивание `self.lr = lr` в `__init__` сразу проходит валидацию через `__set__`.",
                    ],
                },
            ],
            "summary": (
                "Вы прошли всю книгу Л. Рамальо от модели данных до метапрограммирования! "
                "Закрепите дескрипторы и динамический доступ, а дальше переходим к анализу данных в `pandas`."
            ),
            "tasks": [
                {
                    "id": "m03_c3",
                    "type": "code",
                    "title": "Обёртка AttrDict для доступа к вложенному JSON через точку",
                    "prompt": (
                        "По мотивам `FrozenJSON` из Гл. 19 Рамальо реализуйте класс `AttrDict(data: dict)`: "
                        "доступ `obj.key` возвращает значение по ключу `'key'`; если значение — словарь, оборачивайте его в `AttrDict`; "
                        "если список — оборачивайте словари внутри списка в `AttrDict`; если ключа нет — выбрасывайте `AttributeError`."
                    ),
                    "input_description": (
                        "- `data` (`dict`): произвольный (возможно вложенный) словарь, содержащий словари, списки и примитивы."
                    ),
                    "output_description": (
                        "- Экземпляр `AttrDict`, поддерживающий чтение `obj.key` (включая вложенные `dict` и `list`).\n"
                        "- При обращении к несуществующему атрибуту выбрасывает `AttributeError`."
                    ),
                    "expected_example": "`a.model.name == 'bert'` и `a.model.layers[0].id == 1`",
                    "sample_cases": [
                        {"input": "AttrDict({'model': {'name': 'bert', 'layers': [{'id': 1}, {'id': 2}]}})", "output": "cfg.model.name=='bert', cfg.model.layers[1].id==2", "explanation": "Вложенные dict и элементы списков оборачиваются рекурсивно"},
                        {"input": "AttrDict({'x': 10}).missing", "output": "AttributeError", "explanation": "Отсутствующий ключ даёт стандартный AttributeError"},
                    ],
                    "starter_code": (
                        "class AttrDict:\n"
                        "    def __init__(self, data: dict):\n"
                        "        self._data = dict(data)\n\n"
                        "    # TODO: __getattr__ и вспомогательное оборачивание\n"
                    ),
                    "solution_code": (
                        "class AttrDict:\n"
                        "    def __init__(self, data: dict):\n"
                        "        self._data = dict(data)\n\n"
                        "    @classmethod\n"
                        "    def _wrap(cls, value):\n"
                        "        if isinstance(value, dict):\n"
                        "            return cls(value)\n"
                        "        if isinstance(value, list):\n"
                        "            return [cls._wrap(v) for v in value]\n"
                        "        return value\n\n"
                        "    def __getattr__(self, name: str):\n"
                        "        if name in self._data:\n"
                        "            return self._wrap(self._data[name])\n"
                        "        raise AttributeError(f'Нет поля {name!r}')\n"
                    ),
                    "solution_explanation": (
                        "`__getattr__` срабатывает для всех имён, не найденных в `self.__dict__` (где лежит `_data`), "
                        "а рекурсивный `_wrap` прозрачно оборачивает вложенные словари и списки."
                    ),
                    "hints": [
                        "Проверьте `if name in self._data:` внутри `__getattr__`, иначе `raise AttributeError(...)`.",
                        "Напишите `@classmethod def _wrap(cls, value)` для рекурсивной обработки `dict` и `list`.",
                    ],
                    "public_tests": (
                        "cfg = AttrDict({'model': {'name': 'bert', 'layers': [{'id': 1}, {'id': 2}]}})\n"
                        "assert cfg.model.name == 'bert' and cfg.model.layers[1].id == 2\n"
                    ),
                    "hidden_tests": (
                        "cfg = AttrDict({'x': 10})\n"
                        "try:\n"
                        "    _ = cfg.missing\n"
                        "    raise AssertionError('Ожидался AttributeError')\n"
                        "except AttributeError:\n"
                        "    pass\n"
                    ),
                },
                {
                    "id": "m03_c4",
                    "type": "code",
                    "title": "Дескриптор BoundedNumber и авто-реестр классов (__init_subclass__)",
                    "prompt": (
                        "1) Напишите дескриптор `BoundedNumber(min_val, max_val)`, проверяющий, что присваиваемое число лежит в `[min_val, max_val]` "
                        "(иначе `ValueError`), с поддержкой `__set_name__`.\n"
                        "2) Создайте базовый класс `PluginBase` с словарём класса `REGISTRY = {}`, в который любой подкласс автоматически регистрируется "
                        "по своему имени (`cls.__name__`) через `__init_subclass__`."
                    ),
                    "input_description": (
                        "- `BoundedNumber(min_val, max_val)`: границы допустимого диапазона `[min_val, max_val]`.\n"
                        "- Подкласс `class MyClass(PluginBase):` с дескрипторным полем."
                    ),
                    "output_description": (
                        "- Чтение и запись поля в `[min_val, max_val]` сохраняет `float`; выход за границы бросает `ValueError`.\n"
                        "- Подкласс автоматически появляется в `PluginBase.REGISTRY[cls.__name__]`."
                    ),
                    "expected_example": "`'MyPlugin' in PluginBase.REGISTRY` и присваивание `threshold = 1.5` бросает `ValueError`",
                    "sample_cases": [
                        {"input": "class Scorer(PluginBase): threshold = BoundedNumber(0.0, 1.0); Scorer(0.75)", "output": "s.threshold==0.75, 'Scorer' in PluginBase.REGISTRY", "explanation": "Значение в диапазоне принято, класс зарегистрирован"},
                        {"input": "BadCheck(11) при BoundedNumber(0, 10)", "output": "ValueError", "explanation": "11 > 10 — дескриптор блокирует некорректное присваивание"},
                    ],
                    "starter_code": (
                        "class BoundedNumber:\n"
                        "    def __init__(self, min_val: float, max_val: float):\n"
                        "        self.min_val = min_val\n"
                        "        self.max_val = max_val\n\n"
                        "    # TODO: __set_name__, __get__, __set__\n\n"
                        "class PluginBase:\n"
                        "    REGISTRY: dict[str, type] = {}\n"
                        "    # TODO: __init_subclass__\n"
                    ),
                    "solution_code": (
                        "class BoundedNumber:\n"
                        "    def __init__(self, min_val: float, max_val: float):\n"
                        "        self.min_val = min_val\n"
                        "        self.max_val = max_val\n\n"
                        "    def __set_name__(self, owner, name):\n"
                        "        self.storage = '_' + name\n\n"
                        "    def __get__(self, instance, owner=None):\n"
                        "        if instance is None:\n"
                        "            return self\n"
                        "        return getattr(instance, self.storage)\n\n"
                        "    def __set__(self, instance, value):\n"
                        "        if not (self.min_val <= value <= self.max_val):\n"
                        "            raise ValueError(f'Значение {value} вне [{self.min_val}, {self.max_val}]')\n"
                        "        setattr(instance, self.storage, float(value))\n\n"
                        "class PluginBase:\n"
                        "    REGISTRY: dict[str, type] = {}\n\n"
                        "    def __init_subclass__(cls, **kwargs):\n"
                        "        super().__init_subclass__(**kwargs)\n"
                        "        PluginBase.REGISTRY[cls.__name__] = cls\n"
                    ),
                    "solution_explanation": (
                        "Связка дескриптора (`__set_name__`) и `__init_subclass__` позволяет писать декларативные модели "
                        "и системы плагинов без сложностей ручных метаклассов."
                    ),
                    "hints": [
                        "В `BoundedNumber.__set__` проверьте `self.min_val <= value <= self.max_val`.",
                        "В `PluginBase.__init_subclass__(cls, **kwargs)` запишите `PluginBase.REGISTRY[cls.__name__] = cls`.",
                    ],
                    "public_tests": (
                        "class Scorer(PluginBase):\n"
                        "    threshold = BoundedNumber(0.0, 1.0)\n"
                        "    def __init__(self, t): self.threshold = t\n"
                        "s = Scorer(0.75)\n"
                        "assert s.threshold == 0.75 and PluginBase.REGISTRY['Scorer'] is Scorer\n"
                    ),
                    "hidden_tests": (
                        "class BadCheck(PluginBase):\n"
                        "    alpha = BoundedNumber(0, 10)\n"
                        "    def __init__(self, a): self.alpha = a\n"
                        "try:\n"
                        "    BadCheck(11)\n"
                        "    raise AssertionError('Ожидалось ValueError')\n"
                        "except ValueError:\n"
                        "    pass\n"
                    ),
                },
            ],
        },
    ],
}
