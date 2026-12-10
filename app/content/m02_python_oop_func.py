"""Модуль 2: Python — модель данных, ООП, функциональный стиль, протоколы, итераторы и менеджеры контекста."""

from __future__ import annotations

MODULE = {
    "id": "m02",
    "order": 2,
    "title": "Python: модель данных, ООП и идиомы",
    "short_title": "Python: ООП и идиомы",
    "description": (
        "Глубокое освоение Python по книге Лучано Рамальо: специальные методы (dunder), ссылки и копирование, "
        "полноправные функции, замыкания и декораторы, протоколы и ABC, MRO, перегрузка операторов, "
        "итераторы, генераторы и менеджеры контекста."
    ),
    "badge": "Мастерство Python",
    "prerequisites": ["m01"],
    "library_versions": ["Python 3.12.3"],
    "lessons": [
        {
            "id": "m02_l01",
            "title": "2.1 Модель данных Python, классы и ссылки на объекты",
            "subtitle": "Специальные методы (__len__, __getitem__, __repr__), == vs is, copy/deepcopy и __slots__",
            "duration_min": 35,
            "is_advanced": False,
            "prerequisites": ["m01_l05"],
            "edu_llm_mode": False,
            "goal": (
                "Создавать «питоничные» классы, интегрированные со встроенными функциями Python, "
                "и избегать скрытых ошибок с ссылками, изменяемыми аргументами по умолчанию и копированием."
            ),
            "sources": [
                "Рамальо, «Python. К вершинам мастерства»: Глава 1 «Модель данных» (PDF 28–42), Глава 8 «Ссылки на объекты» (PDF 248–275), Глава 9 «Объект в духе Python» (PDF 276–304), Приложение А (PDF 716)",
            ],
            "glossary": [
                {"term": "Специальные (dunder) методы", "definition": "Методы вида `__len__`, `__getitem__`, `__repr__`, которые вызывает сам интерпретатор при операциях `len(x)`, `x[i]`, `repr(x)`."},
                {"term": "Переменная-ярлык", "definition": "В Python переменная — не «ящик», а ссылка (ярлык), приклеенная к объекту в памяти; два ярлыка могут указывать на один объект (синонимы)."},
                {"term": "Поверхностная vs глубокая копия", "definition": "`copy.copy` копирует только внешний контейнер, сохраняя ссылки на вложенные объекты; `copy.deepcopy` рекурсивно копирует всё дерево."},
                {"term": "__slots__", "definition": "Атрибут класса, заменяющий словарь `__dict__` каждого экземпляра компактным кортежем фиксированных полей — экономит до 50–60% RAM на миллионах объектов."},
            ],
            "theory_sections": [
                {
                    "heading": "1. Как устроен класс в Python: синтаксис с нуля",
                    "body": (
                        "Класс — это шаблон для создания объектов со своими данными (атрибутами) и поведением (методами):\n"
                        "```python\n"
                        "class Point:\n"
                        "    __slots__ = ('_x', '_y')             # фиксируем допустимые поля (экономит RAM)\n\n"
                        "    def __init__(self, x: float, y: float):  # вызывается при Point(3, 4)\n"
                        "        self._x = float(x)\n"
                        "        self._y = float(y)\n\n"
                        "    @property                            # чтение p.x без скобок, защита от записи\n"
                        "    def x(self) -> float:\n"
                        "        return self._x\n\n"
                        "    @classmethod                         # альтернативный конструктор Point.from_dict(...)\n"
                        "    def from_dict(cls, data: dict) -> 'Point':\n"
                        "        return cls(data['x'], data['y'])\n"
                        "```\n"
                        "- `self` — ссылка на конкретный созданный экземпляр.\n"
                        "- `cls` в `@classmethod` — ссылка на сам класс (`Point`), поэтому `cls(...)` работает даже в наследниках."
                    ),
                },
                {
                    "heading": "2. Модель данных и специальные (dunder) методы (Гл. 1 и Гл. 9)",
                    "body": (
                        "В Гл. 1 Рамальо показывает на примере `FrenchDeck` (стр. 29–32): достаточно реализовать всего два метода — `__len__` и `__getitem__`, "
                        "чтобы ваш класс автоматически заработал с `len()`, индексацией `deck[0]`, срезами `deck[:3]`, циклом `for`, `reversed()` и `random.choice()`!\n\n"
                        "| Выражение в коде | Какой спецметод вызывает Python | Что должен вернуть |\n"
                        "| --- | --- | --- |\n"
                        "| `repr(obj)` | `__repr__(self)` | Однозначную строку для отладки, например `Vector2D(3.0, 4.0)` |\n"
                        "| `abs(obj)` | `__abs__(self)` | Длину/модуль вектора (`math.hypot(self._x, self._y)`) |\n"
                        "| `bool(obj)` / `if obj:` | `__bool__(self)` | `True` или `False` (для вектора: `abs(self) != 0`) |\n"
                        "| `a == b` | `__eq__(self, other)` | `bool` или `NotImplemented`, если тип `other` другой |\n"
                        "| `hash(obj)` (для `set`/`dict`) | `__hash__(self)` | Целый хэш неизменяемого кортежа полей: `hash((self._x, self._y))` |"
                    ),
                },
                {
                    "heading": "3. Ссылки, изменяемость и ловушка `def f(items=[])` (Гл. 8)",
                    "body": (
                        "**`==` vs `is` (стр. 252):** `==` сравнивает **значения**, а `is` — **идентичность** (`id(a) == id(b)`). "
                        "Оператор `is` используйте почти исключительно для синглтонов (`x is None`).\n\n"
                        "**Главная ошибка новичков (стр. 259–263):**\n"
                        "Значения аргументов по умолчанию вычисляются **один раз при определении функции (`def`)**, а не при каждом вызове!\n"
                        "```python\n"
                        "# ПЛОХО: все экземпляры делят ОДИН список!\n"
                        "def __init__(self, items=[]):\n"
                        "    self.items = items\n\n"
                        "# ХОРОШО: новый список при None + защитная копия list(items)\n"
                        "def __init__(self, items=None):\n"
                        "    self.items = [] if items is None else list(items)\n"
                        "```"
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Пример 1 (базовый): __slots__, @property, __repr__ и @classmethod",
                    "input_data": "В stdin: ширина и высота прямоугольника (`3` и `5`)",
                    "stdin": "3\n5\n",
                    "code": (
                        "class Box:                                      # объявление пользовательского класса\n"
                        "    __slots__ = ('_w', '_h')                    # фиксированный набор полей (экономия RAM)\n\n"
                        "    def __init__(self, w: float, h: float):     # конструктор экземпляра\n"
                        "        self._w = float(w)                      # сохраняем ширину как float\n"
                        "        self._h = float(h)                      # сохраняем высоту как float\n\n"
                        "    @property                                   # свойство только для чтения\n"
                        "    def w(self) -> float:                       # геттер ширины (вызов b.w без скобок)\n"
                        "        return self._w                          # возвращаем скрытое поле _w\n\n"
                        "    @classmethod                                # альтернативный конструктор класса\n"
                        "    def from_pair(cls, pair: tuple[float, float]) -> 'Box':  # принимает кортеж (w, h)\n"
                        "        return cls(pair[0], pair[1])            # создаёт экземпляр через cls(...)\n\n"
                        "    def __repr__(self) -> str:                  # строковое представление для отладки\n"
                        "        return f'Box({self._w}, {self._h})'     # однозначный формат вывода\n\n"
                        "w_in = float(input())                           # ввод ширины с клавиатуры\n"
                        "h_in = float(input())                           # ввод высоты с клавиатуры\n"
                        "b = Box.from_pair((w_in, h_in))                 # создание объекта через @classmethod\n"
                        "print(repr(b), '| ширина:', b.w, '| есть __dict__:', hasattr(b, '__dict__'))  # вывод свойств\n"
                    ),
                    "expected_output": "Box(3.0, 5.0) | ширина: 3.0 | есть __dict__: False",
                    "line_breakdown": [
                        "`__slots__` убирает словарь `__dict__`, экономя память.",
                        "`@property` позволяет обращаться `b.w` как к полю, но запрещает `b.w = 10`.",
                        "`@classmethod` даёт удобный альтернативный конструктор `Box.from_pair(...)`.",
                    ],
                },
                {
                    "title": "Пример 2: коллекция с __len__, __getitem__ и защитной копией",
                    "input_data": "В stdin: элементы мини-датасета через пробел (`кот пёс лиса`) и длина среза (`2`)",
                    "stdin": "кот пёс лиса\n2\n",
                    "code": (
                        "class MiniDataset:                              # класс коллекции по модели данных Python\n"
                        "    __slots__ = ('_samples',)                   # храним только кортеж примеров\n\n"
                        "    def __init__(self, samples):                # конструктор принимает любой iterable\n"
                        "        self._samples = tuple(samples)          # защитная неизменяемая копия\n\n"
                        "    def __len__(self):                          # вызывается встроенной функцией len(ds)\n"
                        "        return len(self._samples)               # возвращаем число элементов\n\n"
                        "    def __getitem__(self, idx):                 # вызывается при ds[i] и срезах ds[:k]\n"
                        "        return self._samples[idx]               # делегируем индексацию кортежу\n\n"
                        "    def __repr__(self):                         # отладочное представление объекта\n"
                        "        return f'MiniDataset(size={len(self)})' # строка с размером датасета\n\n"
                        "items = input().split()                         # ввод элементов датасета из строки\n"
                        "k = int(input())                                # ввод длины среза\n"
                        "ds = MiniDataset(items)                         # создание экземпляра датасета\n"
                        "print(ds, '| длина:', len(ds), '| срез:', ds[:k])  # демонстрация len и среза\n"
                    ),
                    "expected_output": "MiniDataset(size=3) | длина: 3 | срез: ('кот', 'пёс')",
                    "line_breakdown": [
                        "`tuple(samples)` защищает внутреннее хранилище от изменения исходного списка снаружи.",
                        "`__getitem__` автоматически поддерживает и индексы, и срезы, и цикл `for`.",
                    ],
                },
            ],
            "summary": (
                "Вы поняли, как dunder-методы встраивают ваши классы в язык и как защитить объекты от скрытых мутаций."
            ),
            "tasks": [
                {
                    "id": "m02_c1",
                    "type": "code",
                    "title": "Хэшируемый класс Vector2D с __slots__ и @classmethod",
                    "prompt": (
                        "Реализуйте неизменяемый класс `Vector2D` с `__slots__ = ('_x', '_y')`:\n"
                        "- конструктор `Vector2D(x, y)` сохраняет `float(x)` и `float(y)`;\n"
                        "- свойства только для чтения `x` и `y`;\n"
                        "- методы `__repr__` (`Vector2D(3.0, 4.0)`), `__abs__` (`math.hypot(x, y)`), `__bool__` (`abs(self) != 0`), "
                        "`__eq__` (сравнение с другим `Vector2D` по `(x, y)`), `__hash__` (`hash((self.x, self.y))`);\n"
                        "- альтернативный конструктор `@classmethod def from_dict(cls, data: dict)` (ключи `'x'` и `'y'`)."
                    ),
                    "input_description": (
                        "- `Vector2D(x, y)`: два числа `x`, `y` (`int | float`).\n"
                        "- `Vector2D.from_dict(data)`: словарь вида `{'x': 3, 'y': 4}`."
                    ),
                    "output_description": (
                        "- Неизменяемый хэшируемый экземпляр `Vector2D` без `__dict__` (`__slots__ = ('_x', '_y')`).\n"
                        "- `repr(v) -> 'Vector2D(3.0, 4.0)'`, `abs(v) -> float`, `bool(v) -> bool`, работает в `set` и `dict`."
                    ),
                    "expected_example": "`v = Vector2D.from_dict({'x': 3, 'y': 4}); abs(v) == 5.0; hash(v)` работает",
                    "sample_cases": [
                        {"input": "Vector2D.from_dict({'x': 3, 'y': 4})", "output": "repr='Vector2D(3.0, 4.0)', abs=5.0, bool=True", "explanation": "Координаты приведены к float, длина sqrt(3^2+4^2)=5.0"},
                        {"input": "Vector2D(0, 0)", "output": "abs=0.0, bool=False", "explanation": "Нулевой вектор считается ложным (False)"},
                        {"input": "len({Vector2D(3, 4), Vector2D(3.0, 4.0)})", "output": "1", "explanation": "Одинаковые векторы равны (==) и имеют одинаковый hash"},
                    ],
                    "starter_code": (
                        "import math\n\n"
                        "class Vector2D:\n"
                        "    __slots__ = ('_x', '_y')\n\n"
                        "    def __init__(self, x: float, y: float):\n"
                        "        # TODO\n"
                        "        pass\n\n"
                        "if __name__ == '__main__':\n"
                        "    v = Vector2D.from_dict({'x': 3, 'y': 4})\n"
                        "    print(repr(v), abs(v), bool(v))\n"
                    ),
                    "solution_code": (
                        "import math\n\n"
                        "class Vector2D:\n"
                        "    __slots__ = ('_x', '_y')\n\n"
                        "    def __init__(self, x: float, y: float):\n"
                        "        self._x = float(x)\n"
                        "        self._y = float(y)\n\n"
                        "    @property\n"
                        "    def x(self) -> float:\n"
                        "        return self._x\n\n"
                        "    @property\n"
                        "    def y(self) -> float:\n"
                        "        return self._y\n\n"
                        "    @classmethod\n"
                        "    def from_dict(cls, data: dict) -> 'Vector2D':\n"
                        "        return cls(data['x'], data['y'])\n\n"
                        "    def __repr__(self) -> str:\n"
                        "        return f'Vector2D({self._x}, {self._y})'\n\n"
                        "    def __abs__(self) -> float:\n"
                        "        return math.hypot(self._x, self._y)\n\n"
                        "    def __bool__(self) -> bool:\n"
                        "        return bool(abs(self))\n\n"
                        "    def __eq__(self, other: object) -> bool:\n"
                        "        if not isinstance(other, Vector2D):\n"
                        "            return NotImplemented\n"
                        "        return (self._x, self._y) == (other._x, other._y)\n\n"
                        "    def __hash__(self) -> int:\n"
                        "        return hash((self._x, self._y))\n"
                    ),
                    "solution_explanation": (
                        "Свойства `@property` без сеттера делают атрибуты `x` и `y` неизменяемыми, поэтому объект безопасно "
                        "использовать в `set` и в качестве ключа `dict`."
                    ),
                    "hints": [
                        "Сохраните `self._x = float(x)` и `self._y = float(y)` и откройте их через `@property`.",
                        "Для `abs(v)` используйте `math.hypot(self._x, self._y)`, для `__hash__` — `hash((self._x, self._y))`.",
                        "В `__eq__` верните `NotImplemented`, если `not isinstance(other, Vector2D)`.",
                    ],
                    "public_tests": (
                        "v = Vector2D.from_dict({'x': 3, 'y': 4})\n"
                        "assert repr(v) == 'Vector2D(3.0, 4.0)'\n"
                        "assert abs(v) == 5.0 and bool(v) is True\n"
                        "assert v == Vector2D(3, 4) and len({v, Vector2D(3.0, 4.0)}) == 1\n"
                    ),
                    "hidden_tests": (
                        "z = Vector2D(0, 0)\n"
                        "assert bool(z) is False\n"
                        "assert not hasattr(z, '__dict__'), 'Должен использоваться __slots__'\n"
                        "try:\n"
                        "    z.x = 10\n"
                        "    raise AssertionError('x должен быть только для чтения')\n"
                        "except AttributeError:\n"
                        "    pass\n"
                    ),
                },
                {
                    "id": "m02_c2",
                    "type": "code",
                    "title": "Исправление ловушки изменяемых ссылок в корзине",
                    "prompt": (
                        "В классе `ExperimentQueue` ниже есть два бага из главы 8 Рамальо: "
                        "изменяемый аргумент по умолчанию `tasks=[]` и отсутствие защитного копирования переданного списка. "
                        "Исправьте класс так, чтобы разные экземпляры не делили общий список, а изменение исходного списка снаружи не ломало очередь."
                    ),
                    "input_description": (
                        "- `ExperimentQueue(tasks=None)`: опциональный список строковых названий экспериментов.\n"
                        "- `add(name: str)`: имя нового эксперимента для добавления в очередь."
                    ),
                    "output_description": (
                        "- Атрибут `self.tasks` (`list[str]`): собственный независимый список данного экземпляра.\n"
                        "- Изменение списка снаружи или создание второго `ExperimentQueue()` не влияет на `self.tasks`."
                    ),
                    "expected_example": "`q1 = ExperimentQueue(); q1.add('exp1'); q2 = ExperimentQueue(); q2.tasks == []`",
                    "sample_cases": [
                        {"input": "q1=ExperimentQueue(); q1.add('a'); q2=ExperimentQueue()", "output": "q1.tasks==['a'], q2.tasks==[]", "explanation": "У каждого экземпляра свой отдельный список"},
                        {"input": "src=['init']; q=ExperimentQueue(src); q.add('b')", "output": "src==['init'], q.tasks==['init', 'b']", "explanation": "Исходный внешний список src не мутирует"},
                    ],
                    "starter_code": (
                        "class ExperimentQueue:\n"
                        "    def __init__(self, tasks=[]):\n"
                        "        self.tasks = tasks\n\n"
                        "    def add(self, name: str) -> None:\n"
                        "        self.tasks.append(name)\n\n"
                        "if __name__ == '__main__':\n"
                        "    q1 = ExperimentQueue()\n"
                        "    q1.add('exp1')\n"
                        "    q2 = ExperimentQueue()\n"
                        "    print(q1.tasks, q2.tasks)\n"
                    ),
                    "solution_code": (
                        "class ExperimentQueue:\n"
                        "    def __init__(self, tasks: list[str] | None = None):\n"
                        "        self.tasks = [] if tasks is None else list(tasks)\n\n"
                        "    def add(self, name: str) -> None:\n"
                        "        self.tasks.append(name)\n"
                    ),
                    "solution_explanation": (
                        "Замена `tasks=[]` на `tasks=None` и копирование через `list(tasks)` полностью устраняет "
                        "неявное разделение состояния между экземплярами и внешним кодом."
                    ),
                    "hints": [
                        "Замените значение по умолчанию `tasks=[]` на `tasks=None`.",
                        "Если `tasks is None`, создайте новый пустой список `[]`.",
                        "Если список передан снаружи, скопируйте его через `list(tasks)`.",
                    ],
                    "public_tests": (
                        "q1 = ExperimentQueue(); q1.add('a')\n"
                        "q2 = ExperimentQueue()\n"
                        "assert q1.tasks == ['a'] and q2.tasks == []\n"
                    ),
                    "hidden_tests": (
                        "src = ['init']\n"
                        "q = ExperimentQueue(src)\n"
                        "q.add('second')\n"
                        "assert src == ['init'], 'Исходный список не должен изменяться!'\n"
                        "src.append('outside')\n"
                        "assert q.tasks == ['init', 'second'], 'Очередь не должна зависеть от внешнего списка!'\n"
                    ),
                },
            ],
        },
        {
            "id": "m02_l02",
            "title": "2.2 Полноправные функции, замыкания, декораторы и паттерны",
            "subtitle": "Функции как объекты, паттерн Стратегия, nonlocal, functools.wraps и lru_cache",
            "duration_min": 35,
            "is_advanced": False,
            "prerequisites": ["m02_l01"],
            "edu_llm_mode": False,
            "goal": (
                "Передавать функции как данные, упрощать паттерны проектирования (Стратегия/Команда), "
                "писать параметризованные декораторы с `functools.wraps` и кэшировать вычисления."
            ),
            "sources": [
                "Рамальо, «Python. К вершинам мастерства»: Глава 5 «Полноправные функции» (PDF 170–197), Глава 6 «Паттерны проектирования» (PDF 198–213), Глава 7 «Декораторы функций и замыкания» (PDF 214–246)",
            ],
            "glossary": [
                {"term": "Полноправный объект", "definition": "Объект, который можно создать во время выполнения, присвоить переменной, передать аргументом и вернуть из функции — в Python функции именно таковы."},
                {"term": "Замыкание (closure)", "definition": "Вложенная функция, которая «помнит» свободные переменные из внешней области видимости даже после завершения внешней функции."},
                {"term": "Декоратор", "definition": "Вызываемый объект, принимающий функцию и возвращающий обёрнутую (или модифицированную) функцию; выполняется на этапе импорта модуля."},
                {"term": "nonlocal", "definition": "Объявление во вложенной функции, разрешающее перепривязывать свободную переменную внешней области видимости."},
            ],
            "theory_sections": [
                {
                    "heading": "Функции высшего порядка и паттерн Стратегия (Гл. 5 и Гл. 6)",
                    "body": (
                        "В классическом ООП паттерн **Стратегия** (например, разные правила скидок или предобработки текста) требует абстрактного базового класса "
                        "и нескольких классов-наследников с одним методом. В Python (Гл. 6, стр. 203–208) каждая стратегия — это просто функция! "
                        "Их можно хранить в списке `promos = [fidelity_promo, bulk_promo]` и выбирать лучшую за одну строку: `max(p(order) for p in promos)`.\n\n"
                        "Для частичного применения аргументов используйте `functools.partial`, а вместо простых `lambda` — `operator.itemgetter` и `operator.attrgetter`."
                    ),
                },
                {
                    "heading": "Замыкания, `nonlocal` и правильные декораторы (Гл. 7)",
                    "body": (
                        "Когда Python компилирует тело функции, любая переменная, которой **присваивается** значение внутри функции, считается локальной. "
                        "Поэтому попытка сделать `count += 1` для внешней переменной вызовет `UnboundLocalError`, пока вы не укажете `nonlocal count` (Гл. 7, стр. 225).\n\n"
                        "**Правила идеального декоратора (стр. 227–241):**\n"
                        "1. Всегда вешайте `@functools.wraps(func)` на внутреннюю обёртку — иначе потеряются `__name__` и `__doc__`.\n"
                        "2. Для кэширования «чистых» функций используйте встроенный `@functools.lru_cache(maxsize=128)`.\n"
                        "3. Для параметризованного декоратора (`@retry(times=3)`) нужна фабрика декораторов (3 уровня вложенности)."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Минимальный пример: замыкание с nonlocal (накопительное среднее, Гл. 7)",
                    "input_data": "В stdin: числа через пробел (`10 20 30`)",
                    "stdin": "10 20 30\n",
                    "code": (
                        "def make_averager():                            # фабрика замыкания для скользящего среднего\n"
                        "    count = 0                                   # свободная переменная: число наблюдений\n"
                        "    total = 0.0                                 # свободная переменная: накопленная сумма\n"
                        "    def averager(new_value: float) -> float:    # внутренняя функция-замыкание\n"
                        "        nonlocal count, total                   # разрешаем изменять внешние переменные\n"
                        "        count += 1                              # увеличиваем счётчик наблюдений\n"
                        "        total += new_value                      # прибавляем новое значение к сумме\n"
                        "        return total / count                    # возвращаем текущее среднее\n"
                        "    return averager                             # возвращаем функцию с её состоянием\n\n"
                        "avg = make_averager()                           # создаём экземпляр замыкания\n"
                        "nums = [float(x) for x in input().split()]      # ввод последовательности чисел\n"
                        "print(*[avg(x) for x in nums])                  # пошаговый расчёт и вывод средних\n"
                    ),
                    "expected_output": "10.0 15.0 20.0",
                    "line_breakdown": [
                        "`nonlocal count, total` позволяет обновлять числа во внешней области замыкания без списка истории.",
                        "Каждый вызов `make_averager()` создаёт независимое состояние.",
                    ],
                },
            ],
            "summary": (
                "Вы освоили функциональные идиомы Python: стратегии-функции, замыкания с `nonlocal` и декораторы с `functools.wraps`."
            ),
            "tasks": [
                {
                    "id": "m02_c3",
                    "type": "code",
                    "title": "Функциональный паттерн Стратегия с регистрацией",
                    "prompt": (
                        "Создайте список `STRATEGIES = []`, декоратор `register_strategy(fn)` (добавляет `fn` в `STRATEGIES` и возвращает `fn`) "
                        "и функцию `best_discount(price: float, qty: int) -> float`, которая возвращает максимальную скидку среди всех зарегистрированных стратегий. "
                        "Зарегистрируйте через `@register_strategy` две стратегии:\n"
                        "- `bulk_discount(price, qty)`: 10% от `price * qty`, если `qty >= 5`, иначе `0.0`;\n"
                        "- `big_check_discount(price, qty)`: фиксированные `500.0`, если `price * qty >= 5000`, иначе `0.0`."
                    ),
                    "input_description": (
                        "- `register_strategy(fn)`: функция стратегии с сигнатурой `(price: float, qty: int) -> float`.\n"
                        "- `best_discount(price: float, qty: int)`: цена за единицу и количество."
                    ),
                    "output_description": (
                        "- `register_strategy(fn)` добавляет `fn` в глобальный список `STRATEGIES` и возвращает `fn`.\n"
                        "- `best_discount(price, qty)` возвращает максимальную скидку (`float`) среди всех стратегий в `STRATEGIES`."
                    ),
                    "expected_example": "`best_discount(1000, 6) -> 600.0` (10% от 6000 > 500)",
                    "sample_cases": [
                        {"input": "price=1000, qty=6", "output": "600.0", "explanation": "bulk_discount: 10% от 6000 = 600.0 > big_check_discount (500.0)"},
                        {"input": "price=2600, qty=2", "output": "500.0", "explanation": "qty < 5 (bulk=0), но сумма 5200 >= 5000 → big_check=500.0"},
                        {"input": "price=100, qty=2", "output": "0.0", "explanation": "Ни одна акция не подходит"},
                    ],
                    "starter_code": (
                        "STRATEGIES = []\n\n"
                        "def register_strategy(fn):\n"
                        "    # TODO\n"
                        "    pass\n\n"
                        "def best_discount(price: float, qty: int) -> float:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "STRATEGIES = []\n\n"
                        "def register_strategy(fn):\n"
                        "    STRATEGIES.append(fn)\n"
                        "    return fn\n\n"
                        "@register_strategy\n"
                        "def bulk_discount(price: float, qty: int) -> float:\n"
                        "    return round(price * qty * 0.10, 2) if qty >= 5 else 0.0\n\n"
                        "@register_strategy\n"
                        "def big_check_discount(price: float, qty: int) -> float:\n"
                        "    return 500.0 if price * qty >= 5000 else 0.0\n\n"
                        "def best_discount(price: float, qty: int) -> float:\n"
                        "    return max((s(price, qty) for s in STRATEGIES), default=0.0)\n"
                    ),
                    "solution_explanation": (
                        "Декоратор `register_strategy` регистрирует функции прямо при определении модуля (идея из Гл. 7, стр. 218). "
                        "При добавлении новой акции не нужно менять `best_discount`."
                    ),
                    "hints": [
                        "`register_strategy` делает `STRATEGIES.append(fn)` и возвращает `fn`.",
                        "Пометьте обе функции скидок декоратором `@register_strategy`.",
                        "В `best_discount` используйте `max((s(price, qty) for s in STRATEGIES), default=0.0)`.",
                    ],
                    "public_tests": (
                        "assert len(STRATEGIES) >= 2\n"
                        "assert best_discount(1000, 6) == 600.0\n"
                        "assert best_discount(2600, 2) == 500.0\n"
                    ),
                    "hidden_tests": (
                        "assert best_discount(100, 2) == 0.0\n"
                        "@register_strategy\n"
                        "def vip_promo(p, q): return 999.0\n"
                        "assert best_discount(100, 1) == 999.0\n"
                    ),
                },
                {
                    "id": "m02_c4",
                    "type": "code",
                    "title": "Параметризованный декоратор подсчёта вызовов с кэшем",
                    "prompt": (
                        "Напишите параметризованный декоратор `count_calls(prefix: str = 'call')`, который оборачивает функцию с помощью `functools.wraps`, "
                        "хранит счётчик вызовов в атрибуте `wrapper.calls` (начиная с 0) и добавляет к возвращаемой строке префикс `f'{prefix}#{calls}: {result}'` "
                        "(если результат не строка — преобразуйте через `str`)."
                    ),
                    "input_description": (
                        "- `prefix` (`str`, по умолчанию `'call'`): текстовый префикс ответа.\n"
                        "- Декорируемая функция `func(*args, **kwargs)`."
                    ),
                    "output_description": (
                        "- Обёрнутая функция с сохранённым `__name__` (через `@wraps(func)`) и атрибутом `wrapper.calls` (`int`).\n"
                        "- Каждый вызов возвращает строку `f'{prefix}#{calls}: {res}'`."
                    ),
                    "expected_example": "`@count_calls('ok') def greet(n): return n` -> 1-й вызов `'ok#1: Аня'`, `greet.calls == 1`",
                    "sample_cases": [
                        {"input": "@count_calls('ok') greet('Аня'), затем greet('Иван')", "output": "'ok#1: Аня', затем 'ok#2: Иван', greet.calls==2", "explanation": "Счётчик увеличивается на каждом вызове"},
                        {"input": "@count_calls() add(2, b=3)", "output": "'call#1: 5', add.calls==1", "explanation": "Работает с префиксом по умолчанию и именованными аргументами kwargs"},
                    ],
                    "starter_code": (
                        "from functools import wraps\n\n"
                        "def count_calls(prefix: str = 'call'):\n"
                        "    # TODO: верните декоратор\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from functools import wraps\n\n"
                        "def count_calls(prefix: str = 'call'):\n"
                        "    def decorator(func):\n"
                        "        @wraps(func)\n"
                        "        def wrapper(*args, **kwargs):\n"
                        "            wrapper.calls += 1\n"
                        "            res = func(*args, **kwargs)\n"
                        "            return f'{prefix}#{wrapper.calls}: {res}'\n"
                        "        wrapper.calls = 0\n"
                        "        return wrapper\n"
                        "    return decorator\n"
                    ),
                    "solution_explanation": (
                        "Фабрика `count_calls` возвращает `decorator`, который оборачивает `func` в `wrapper` с `@wraps(func)` "
                        "для сохранения `__name__` и `__doc__`."
                    ),
                    "hints": [
                        "Параметризованный декоратор требует 3 уровня: `count_calls(prefix)` -> `decorator(func)` -> `wrapper(*args, **kwargs)`.",
                        "Инициализируйте `wrapper.calls = 0` до `return wrapper`.",
                        "Не забудьте `@wraps(func)` над `wrapper`.",
                    ],
                    "public_tests": (
                        "@count_calls('ok')\n"
                        "def greet(name):\n"
                        "    '''Приветствие'''\n"
                        "    return name\n"
                        "assert greet('Аня') == 'ok#1: Аня'\n"
                        "assert greet('Иван') == 'ok#2: Иван'\n"
                        "assert greet.calls == 2 and greet.__name__ == 'greet'\n"
                    ),
                    "hidden_tests": (
                        "@count_calls()\n"
                        "def add(a, b=1): return a + b\n"
                        "assert add(2, b=3) == 'call#1: 5'\n"
                        "assert add.calls == 1 and greet.calls == 2\n"
                    ),
                },
                {
                    "id": "m02_q1",
                    "type": "quiz",
                    "quiz_kind": "predict",
                    "question": "Что произойдёт при вызове `f(3)` в этом коде (пример из главы 7 Рамальо о правилах видимости)?",
                    "code_snippet": (
                        "b = 6\n"
                        "def f(a):\n"
                        "    print(a)\n"
                        "    print(b)\n"
                        "    b = 9\n"
                        "f(3)\n"
                    ),
                    "options": [
                        "Выведет 3, затем 6",
                        "Выведет 3, затем UnboundLocalError на строке `print(b)`",
                        "Выведет 3, затем 9",
                        "SyntaxError при определении функции",
                    ],
                    "correct_index": 1,
                    "explanation": (
                        "На этапе компиляции тела функции Python видит присваивание `b = 9` и помечает `b` как **локальную** переменную "
                        "для всей функции `f`. Поэтому на строке `print(b)` локальная переменная ещё не связана со значением -> `UnboundLocalError`."
                    ),
                },
            ],
        },
        {
            "id": "m02_l03",
            "title": "2.3 Протоколы, ABC, MRO и перегрузка операторов",
            "subtitle": "Продвинутый урок: срезы, collections.abc, множественное наследование и __add__/__radd__",
            "duration_min": 40,
            "is_advanced": True,
            "prerequisites": ["m02_l01", "m02_l02"],
            "edu_llm_mode": False,
            "goal": (
                "Проектировать совместимые интерфейсы через утиную типизацию и `abc.ABC`, понимать порядок разрешения методов (MRO) "
                "и корректно перегружать бинарные операторы с возвратом `NotImplemented`."
            ),
            "sources": [
                "Рамальо, «Python. К вершинам мастерства»: Глава 10 «Рубим, перемешиваем и нарезаем последовательности» (PDF 305–337), Глава 11 «Интерфейсы: от протоколов до ABC» (PDF 338–379), Глава 12 «Наследование» (PDF 380–402), Глава 13 «Перегрузка операторов» (PDF 403–430)",
            ],
            "glossary": [
                {"term": "Утиная типизация", "definition": "Проверка поведения (наличия методов), а не конкретного класса объекта: если объект реализует `__len__` и `__getitem__`, он ведёт себя как последовательность."},
                {"term": "ABC (Abstract Base Class)", "definition": "Абстрактный базовый класс (`abc.ABC`), задающий обязательный контракт методов (`@abstractmethod`) и поддерживающий виртуальные подклассы (`register`)."},
                {"term": "MRO (Method Resolution Order)", "definition": "Линеаризованный порядок классов (`Class.__mro__`), по которому Python и `super()` ищут методы при множественном наследовании (алгоритм C3)."},
                {"term": "NotImplemented", "definition": "Специальная константа, которую возвращает `__add__`, если не умеет работать с типом правого операнда — тогда Python пробует реверсивный `__radd__`."},
            ],
            "theory_sections": [
                {
                    "heading": "Срезы в пользовательских последовательностях и ABC (Гл. 10–11)",
                    "body": (
                        "Когда вы делаете срез `v[1:3]`, Python передаёт в `__getitem__(self, index)` объект `slice(1, 3, None)`. "
                        "Чтобы срез вашего `Vector` возвращал новый `Vector`, а индексация `v[0]` — скаляр, проверяйте `isinstance(index, slice)` (Гл. 10, стр. 313).\n\n"
                        "**Абстрактные базовые классы (Гл. 11):** в `collections.abc` описаны готовые интерфейсы (`Sequence`, `Mapping`, `Iterable`, `Sized`). "
                        "Свой ABC наследуется от `abc.ABC`, помечает обязательные методы `@abstractmethod` и позволяет регистрировать сторонние классы через `@MyABC.register`."
                    ),
                },
                {
                    "heading": "Опасности наследования встроенных типов, MRO и перегрузка операторов (Гл. 12–13)",
                    "body": (
                        "**Гл. 12 (стр. 380–384):** встроенные типы C (`dict`, `list`, `str`) часто **игнорируют** переопределённые в подклассе методы (`__setitem__` не вызывается из `dict.update`). "
                        "Поэтому наследуйтесь от `collections.UserDict` / `UserList`, а не напрямую от `dict` / `list`!\n"
                        "При множественном наследовании используйте `super()` и выделяйте узкие **примеси (Mixins)**.\n\n"
                        "**Гл. 13 (стр. 407–425):** бинарные операторы `+` и `*` **не должны изменять** операнды — они возвращают новый объект. "
                        "Если тип `other` не поддерживается, возвращайте `NotImplemented` (не выбрасывайте `TypeError` напрямую!), чтобы сработал реверсивный метод `__radd__` / `__rmul__`."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: UserDict vs dict и регистронезависимые ключи",
                    "input_data": "В stdin: имя модели (`BERT`) и скорость обучения (`0.0001`)",
                    "stdin": "BERT\n0.0001\n",
                    "code": (
                        "from collections import UserDict                # базовый класс для безопасных словарей\n\n"
                        "class LowerKeyDict(UserDict):                   # словарь с автоприведением ключей к lower\n"
                        "    def __setitem__(self, key, value):          # перехватываем запись d[key] = value\n"
                        "        super().__setitem__(str(key).lower(), value)  # сохраняем ключ в нижнем регистре\n\n"
                        "    def __getitem__(self, key):                 # перехватываем чтение d[key]\n"
                        "        return super().__getitem__(str(key).lower())  # ищем ключ в нижнем регистре\n\n"
                        "model_name = input().strip()                    # ввод названия модели\n"
                        "lr_val = float(input())                         # ввод дробного learning rate\n"
                        "d = LowerKeyDict({'Model': model_name})         # инициализация словаря с ключом 'Model'\n"
                        "d.update({'LR': lr_val})                        # update() вызовет наш __setitem__\n"
                        "print(d['model'], d['lr'])                      # доступ по ключам в нижнем регистре\n"
                    ),
                    "expected_output": "BERT 0.0001",
                    "line_breakdown": [
                        "Благодаря `UserDict` метод `update()` корректно вызывает наш переопределённый `__setitem__`.",
                        "При наследовании от встроенного `dict` ключ `'LR'` остался бы в верхнем регистре.",
                    ],
                },
            ],
            "summary": (
                "Вы разобрались в протоколах, `ABC`, правильном наследовании через `UserDict` и перегрузке операторов."
            ),
            "tasks": [
                {
                    "id": "m02_c5",
                    "type": "code",
                    "title": "Абстрактный интерфейс Sampler и последовательность со срезами",
                    "prompt": (
                        "1) Определите ABC `BaseSampler(ABC)` с абстрактным методом `sample(self)` и конкретным методом `sample_many(self, n: int) -> list` (вызывает `sample()` `n` раз).\n"
                        "2) Реализуйте подкласс `CycleSampler(BaseSampler)` с `__init__(self, items)` (сохраняет `tuple(items)`, при пустом списке бросает `ValueError`), "
                        "`__len__`, `__getitem__` (при `isinstance(idx, slice)` возвращает новый `CycleSampler`, иначе элемент) и `sample()` (циклически возвращает элементы по кругу)."
                    ),
                    "input_description": (
                        "- `CycleSampler(items)`: непустая последовательность элементов (при пустой → `ValueError`).\n"
                        "- `sample_many(n: int)`: сколько элементов выбрать подряд по кругу."
                    ),
                    "output_description": (
                        "- `len(s) -> int`, `s[i] -> элемент`, `s[a:b] -> новый CycleSampler`, `s.sample_many(n) -> list`.\n"
                        "- Попытка создать `BaseSampler()` напрямую вызывает `TypeError`."
                    ),
                    "expected_example": "`s = CycleSampler(['a', 'b']); s.sample_many(3) == ['a', 'b', 'a']; isinstance(s[:1], CycleSampler)`",
                    "sample_cases": [
                        {"input": "s = CycleSampler(['a', 'b', 'c']); s.sample_many(4)", "output": "['a', 'b', 'c', 'a']", "explanation": "Элементы выдаются циклически по кругу"},
                        {"input": "type(s[:2]).__name__, len(s[:2])", "output": "('CycleSampler', 2)", "explanation": "Срез возвращает новый объект того же класса"},
                    ],
                    "starter_code": (
                        "from abc import ABC, abstractmethod\n\n"
                        "class BaseSampler(ABC):\n"
                        "    # TODO\n"
                        "    pass\n\n"
                        "class CycleSampler(BaseSampler):\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from abc import ABC, abstractmethod\n\n"
                        "class BaseSampler(ABC):\n"
                        "    @abstractmethod\n"
                        "    def sample(self):\n"
                        "        raise NotImplementedError\n\n"
                        "    def sample_many(self, n: int) -> list:\n"
                        "        return [self.sample() for _ in range(n)]\n\n"
                        "class CycleSampler(BaseSampler):\n"
                        "    def __init__(self, items):\n"
                        "        self._items = tuple(items)\n"
                        "        if not self._items:\n"
                        "            raise ValueError('Последовательность не может быть пустой')\n"
                        "        self._pos = 0\n\n"
                        "    def __len__(self) -> int:\n"
                        "        return len(self._items)\n\n"
                        "    def __getitem__(self, idx):\n"
                        "        if isinstance(idx, slice):\n"
                        "            return type(self)(self._items[idx])\n"
                        "        return self._items[idx]\n\n"
                        "    def sample(self):\n"
                        "        val = self._items[self._pos]\n"
                        "        self._pos = (self._pos + 1) % len(self._items)\n"
                        "        return val\n"
                    ),
                    "solution_explanation": (
                        "Конкретный метод `sample_many` в `BaseSampler` опирается на абстрактный `sample` (как `inspect` в `Tombola` из Гл. 11 Рамальо). "
                        "В `__getitem__` проверка `isinstance(idx, slice)` обеспечивает возврат объекта того же класса."
                    ),
                    "hints": [
                        "Пометьте `sample` в `BaseSampler` декоратором `@abstractmethod`.",
                        "В `CycleSampler.__getitem__` верните `type(self)(self._items[idx])` для объекта `slice`.",
                        "Храните индекс `self._pos` и двигайте его по модулю `len(self._items)`.",
                    ],
                    "public_tests": (
                        "s = CycleSampler(['a', 'b', 'c'])\n"
                        "assert len(s) == 3 and s[1] == 'b'\n"
                        "assert isinstance(s[:2], CycleSampler) and len(s[:2]) == 2\n"
                        "assert s.sample_many(4) == ['a', 'b', 'c', 'a']\n"
                    ),
                    "hidden_tests": (
                        "try:\n"
                        "    BaseSampler()\n"
                        "    raise AssertionError('Нельзя инстанцировать ABC напрямую')\n"
                        "except TypeError:\n"
                        "    pass\n"
                        "try:\n"
                        "    CycleSampler([])\n"
                        "    raise AssertionError('Ожидалось ValueError')\n"
                        "except ValueError:\n"
                        "    pass\n"
                    ),
                },
                {
                    "id": "m02_c6",
                    "type": "code",
                    "title": "Перегрузка операторов + и * для класса Vec",
                    "prompt": (
                        "Реализуйте класс `Vec(values)` (хранит `tuple[float, ...]`), поддерживающий:\n"
                        "- сложение `v1 + v2` (покомпонентное; для разных длин дополняйте нулями через `itertools.zip_longest(..., fillvalue=0.0)`);\n"
                        "- умножение на скаляр с обеих сторон `v * 2` и `2 * v` (`__mul__` и `__rmul__`);\n"
                        "- корректный возврат `NotImplemented` при несовместимом типе операнда;\n"
                        "- равенство `==` (с другим `Vec`) и итерацию `__iter__`."
                    ),
                    "input_description": (
                        "- `Vec(values)`: любая последовательность чисел (`list`, `tuple`, генератор).\n"
                        "- Операции `v1 + v2`, `v * scalar`, `scalar * v`."
                    ),
                    "output_description": (
                        "- Новый экземпляр `Vec` без изменения исходных векторов.\n"
                        "- При несовместимом типе операнда (`v + 10`, `v * 'a'`) методы `__add__`/`__mul__` возвращают `NotImplemented`."
                    ),
                    "expected_example": "`2 * Vec([1, 2]) == Vec([2, 4])` и `Vec([1, 2]) + Vec([3, 4, 5]) == Vec([4, 6, 5])`",
                    "sample_cases": [
                        {"input": "Vec([1, 2]) + Vec([3, 4, 5])", "output": "Vec([4.0, 6.0, 5.0])", "explanation": "Короткий вектор дополняется нулём через zip_longest"},
                        {"input": "2.5 * Vec([2, 4])", "output": "Vec([5.0, 10.0])", "explanation": "Реверсивный __rmul__ позволяет умножать число на вектор слева"},
                    ],
                    "starter_code": (
                        "from itertools import zip_longest\n"
                        "import numbers\n\n"
                        "class Vec:\n"
                        "    def __init__(self, values):\n"
                        "        self._values = tuple(float(x) for x in values)\n\n"
                        "    # TODO: __iter__, __eq__, __add__, __mul__, __rmul__\n"
                    ),
                    "solution_code": (
                        "from itertools import zip_longest\n"
                        "import numbers\n\n"
                        "class Vec:\n"
                        "    def __init__(self, values):\n"
                        "        self._values = tuple(float(x) for x in values)\n\n"
                        "    def __iter__(self):\n"
                        "        return iter(self._values)\n\n"
                        "    def __eq__(self, other):\n"
                        "        if not isinstance(other, Vec):\n"
                        "            return NotImplemented\n"
                        "        return self._values == other._values\n\n"
                        "    def __add__(self, other):\n"
                        "        if not isinstance(other, Vec):\n"
                        "            return NotImplemented\n"
                        "        return Vec(a + b for a, b in zip_longest(self, other, fillvalue=0.0))\n\n"
                        "    def __mul__(self, scalar):\n"
                        "        if not isinstance(scalar, numbers.Real):\n"
                        "            return NotImplemented\n"
                        "        return Vec(x * scalar for x in self)\n\n"
                        "    def __rmul__(self, scalar):\n"
                        "        return self * scalar\n"
                    ),
                    "solution_explanation": (
                        "Проверка `isinstance(scalar, numbers.Real)` следует «числовой башне» из Гл. 11 и Гл. 13 Рамальо, "
                        "а возврат `NotImplemented` делегирует Python вызов обратного оператора или генерацию стандартного `TypeError`."
                    ),
                    "hints": [
                        "Используйте `zip_longest(self, other, fillvalue=0.0)` в `__add__`.",
                        "В `__mul__` проверяйте `isinstance(scalar, numbers.Real)` и возвращайте `NotImplemented` для других типов.",
                        "`__rmul__` может просто вернуть `self * scalar`.",
                    ],
                    "public_tests": (
                        "assert Vec([1, 2]) + Vec([3, 4, 5]) == Vec([4, 6, 5])\n"
                        "assert Vec([1, 2]) * 3 == Vec([3, 6])\n"
                        "assert 2.5 * Vec([2, 4]) == Vec([5, 10])\n"
                    ),
                    "hidden_tests": (
                        "v = Vec([1, 2])\n"
                        "assert v.__mul__('abc') is NotImplemented\n"
                        "assert v.__add__(10) is NotImplemented\n"
                        "assert tuple(v) == (1.0, 2.0), 'Исходный вектор не должен мутировать'\n"
                    ),
                },
            ],
        },
        {
            "id": "m02_l04",
            "title": "2.4 Итераторы, генераторы, менеджеры контекста и блоки else",
            "subtitle": "Продвинутый урок: ленивые вычисления, itertools, yield from и @contextmanager",
            "duration_min": 35,
            "is_advanced": True,
            "prerequisites": ["m02_l01", "m02_l02"],
            "edu_llm_mode": False,
            "goal": (
                "Обрабатывать большие потоки данных без загрузки в RAM с помощью генераторов и `itertools`, "
                "писать свои менеджеры контекста через `__enter__/__exit__` и `@contextmanager`."
            ),
            "sources": [
                "Рамальо, «Python. К вершинам мастерства»: Глава 14 «Итерируемые объекты, итераторы и генераторы» (PDF 432–478), Глава 15 «Контекстные менеджеры и блоки else» (PDF 479–493), Приложение А `isis2json.py` (PDF 717–721)",
            ],
            "glossary": [
                {"term": "Итерируемый объект (Iterable)", "definition": "Объект, из которого `iter(obj)` умеет получить новый итератор (реализует `__iter__` или `__getitem__`)."},
                {"term": "Итератор (Iterator)", "definition": "Объект с `__next__()` (выдаёт следующий элемент или бросает `StopIteration`) и `__iter__()` (возвращает `self`)."},
                {"term": "Генератор", "definition": "Функция с `yield` или выражение `(...)`, лениво порождающая значения по одному по запросу `next()`."},
                {"term": "Менеджер контекста", "definition": "Объект с `__enter__` и `__exit__`, управляющий ресурсом в блоке `with` и гарантирующий очистку даже при исключении."},
            ],
            "theory_sections": [
                {
                    "heading": "Итерируемый объект ≠ итератор и ленивые генераторы (Гл. 14)",
                    "body": (
                        "Критическое правило Рамальо (стр. 443): **итерируемый объект не должен быть своим собственным итератором!** "
                        "Иначе повторный цикл `for` по тому же объекту окажется пустым, потому что итератор одноразовый. "
                        "Самый чистый способ реализовать `__iter__` — сделать его **генераторной функцией** с `yield`.\n\n"
                        "Для потоковой обработки файлов и датасетов (как в `isis2json.py`, Приложение А, стр. 717) комбинируйте генераторы с `itertools` "
                        "(`islice`, `chain`, `groupby`, `takewhile`) и делегированием `yield from sub_iterable`."
                    ),
                },
                {
                    "heading": "Менеджеры контекста и `else` вне `if` (Гл. 15)",
                    "body": (
                        "- `for ... else:` — блок `else` выполняется, **только если цикл НЕ прервался через `break`** (удобно для поиска элемента).\n"
                        "- `try ... else:` — выполняется, только если в `try` не было исключений.\n"
                        "- В `@contextlib.contextmanager` код **до `yield`** — это `__enter__`, значение после `yield` попадает в переменную `as ...`, "
                        "а код **после `yield`** — это `__exit__`. **Важно (стр. 488):** оборачивайте `yield` в `try ... finally`, "
                        "иначе при исключении внутри блока `with` код очистки после `yield` не выполнится!"
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: потоковый генератор чанков и @contextmanager таймер",
                    "input_data": "В stdin: слова (`a b c d e`), размер окна (`3`) и шаг (`2`)",
                    "stdin": "a b c d e\n3\n2\n",
                    "code": (
                        "from contextlib import contextmanager           # декоратор для создания менеджера контекста\n"
                        "import time                                     # модуль замера времени\n\n"
                        "@contextmanager                                 # превращает генератор в менеджер with\n"
                        "def measure_block(log: list):                   # принимает список для записи замеров\n"
                        "    t0 = time.perf_counter()                    # старт точного таймера (__enter__)\n"
                        "    try:                                        # защита очистки при исключении\n"
                        "        yield                                   # передача управления внутрь блока with\n"
                        "    finally:                                    # выполнится гарантированно (__exit__)\n"
                        "        log.append(round(time.perf_counter() - t0, 6))  # фиксация времени работы\n\n"
                        "def sliding_windows(seq, size, step):           # генератор скользящих окон\n"
                        "    for i in range(0, len(seq) - size + 1, step):  # перебор стартовых позиций окна\n"
                        "        yield seq[i:i + size]                   # ленивая выдача очередного окна\n\n"
                        "words = input().split()                         # ввод последовательности слов\n"
                        "win_size = int(input())                         # ввод целого размера окна\n"
                        "win_step = int(input())                         # ввод целого шага сдвига\n"
                        "timings = []                                    # журнал замеров времени\n"
                        "with measure_block(timings):                    # запуск блока под таймером\n"
                        "    chunks = list(sliding_windows(words, win_size, win_step))  # материализация окон\n"
                        "print('Окна:', chunks, '| Замеров:', len(timings))  # вывод окон и числа замеров\n"
                    ),
                    "expected_output": "Окна: [['a', 'b', 'c'], ['c', 'd', 'e']] | Замеров: 1",
                    "line_breakdown": [
                        "`try: yield finally:` гарантирует запись времени даже если внутри блока `with` возникнет ошибка.",
                        "`sliding_windows` возвращает генератор, вычисляющий окна лениво.",
                    ],
                },
            ],
            "summary": (
                "Вы освоили ленивые генераторы, разницу между итерируемым объектом и итератором и безопасные менеджеры контекста."
            ),
            "tasks": [
                {
                    "id": "m02_c7",
                    "type": "code",
                    "title": "Ленивый генератор плоского обхода вложенных списков (yield from)",
                    "prompt": (
                        "Напишите генераторную функцию `flatten(nested)`, которая рекурсивно разворачивает произвольно вложенные списки/кортежи "
                        "(но НЕ разбивает строки `str` и `bytes` на символы!), используя `yield from`. "
                        "Функция должна возвращать генератор."
                    ),
                    "input_description": (
                        "- `nested`: произвольно вложенная коллекция (`list`, `tuple` и др.), элементы которой могут быть числами, строками `str`, `bytes` или другими коллекциями."
                    ),
                    "output_description": (
                        "- Генератор (`types.GeneratorType`), лениво выдающий плоскую последовательность элементов (не разбивая `str` и `bytes` на символы)."
                    ),
                    "expected_example": "`list(flatten([1, [2, (3, 'мир')], [[4]]])) -> [1, 2, 3, 'мир', 4]`",
                    "sample_cases": [
                        {"input": "[1, [2, (3, 'мир')], [[4]]]", "output": "[1, 2, 3, 'мир', 4]", "explanation": "Все вложенные списки/кортежи развёрнуты, строка 'мир' осталась целой"},
                        {"input": "[b'ab', ('x', [10, []])]", "output": "[b'ab', 'x', 10]", "explanation": "Пустые вложенные списки пропускаются, bytes не дробятся"},
                    ],
                    "starter_code": (
                        "from collections.abc import Iterable\n\n"
                        "def flatten(nested):\n"
                        "    # TODO: используйте yield и yield from\n"
                        "    pass\n\n"
                        "if __name__ == '__main__':\n"
                        "    print(list(flatten([1, [2, (3, 'мир')], [[4]]])))\n"
                    ),
                    "solution_code": (
                        "from collections.abc import Iterable\n\n"
                        "def flatten(nested):\n"
                        "    for item in nested:\n"
                        "        if isinstance(item, Iterable) and not isinstance(item, (str, bytes)):\n"
                        "            yield from flatten(item)\n"
                        "        else:\n"
                        "            yield item\n"
                    ),
                    "solution_explanation": (
                        "Строки в Python тоже `Iterable`, поэтому условие `not isinstance(item, (str, bytes))` предотвращает "
                        "бесконечную рекурсию по символам. `yield from` прозрачно пробрасывает элементы из вложенного генератора."
                    ),
                    "hints": [
                        "Проверяйте `isinstance(item, Iterable) and not isinstance(item, (str, bytes))`.",
                        "Для вложенного контейнера вызывайте `yield from flatten(item)`.",
                        "Для обычного элемента (или строки) делайте `yield item`.",
                    ],
                    "public_tests": (
                        "import types\n"
                        "g = flatten([1, [2, (3, 'мир')], [[4]]])\n"
                        "assert isinstance(g, types.GeneratorType)\n"
                        "assert list(g) == [1, 2, 3, 'мир', 4]\n"
                    ),
                    "hidden_tests": (
                        "assert list(flatten([])) == []\n"
                        "assert list(flatten([b'ab', ('x', [10, []])])) == [b'ab', 'x', 10]\n"
                    ),
                },
                {
                    "id": "m02_c8",
                    "type": "code",
                    "title": "Менеджер контекста временного изменения настроек",
                    "prompt": (
                        "Напишите менеджер контекста `temp_config(cfg: dict, **overrides)` с помощью `@contextmanager`, "
                        "который на время блока `with` подменяет/добавляет ключи в словаре `cfg`, отдаёт `cfg` в `as`, "
                        "а при выходе (включая исключение!) восстанавливает точное исходное состояние `cfg` (старые значения возвращает, новые ключи удаляет)."
                    ),
                    "input_description": (
                        "- `cfg` (`dict`): исходный словарь настроек.\n"
                        "- `**overrides`: временные пары `ключ=значение`, действующие только внутри блока `with`."
                    ),
                    "output_description": (
                        "- Внутри `with` словарь `cfg` содержит обновлённые/добавленные ключи.\n"
                        "- После выхода из `with` (даже при исключении!) `cfg` полностью восстанавливается к исходному виду."
                    ),
                    "expected_example": "Внутри `with temp_config(c, lr=0.1): c['lr'] == 0.1`, после выхода `c` прежний",
                    "sample_cases": [
                        {"input": "c={'lr': 0.01}; with temp_config(c, lr=0.1, debug=True):", "output": "внутри {'lr': 0.1, 'debug': True}; после {'lr': 0.01}", "explanation": "Старый ключ вернулся, новый ключ 'debug' удалён"},
                        {"input": "Исключение RuntimeError внутри with temp_config(c, k=99)", "output": "после исключения c восстановлен к исходному", "explanation": "Блок finally гарантирует откат даже при ошибке"},
                    ],
                    "starter_code": (
                        "from contextlib import contextmanager\n\n"
                        "@contextmanager\n"
                        "def temp_config(cfg: dict, **overrides):\n"
                        "    # TODO: сохраните исходное состояние, примените overrides, восстановите в finally\n"
                        "    yield cfg\n"
                    ),
                    "solution_code": (
                        "from contextlib import contextmanager\n\n"
                        "@contextmanager\n"
                        "def temp_config(cfg: dict, **overrides):\n"
                        "    snapshot = cfg.copy()\n"
                        "    cfg.update(overrides)\n"
                        "    try:\n"
                        "        yield cfg\n"
                        "    finally:\n"
                        "        cfg.clear()\n"
                        "        cfg.update(snapshot)\n"
                    ),
                    "solution_explanation": (
                        "Снимок `snapshot = cfg.copy()` и восстановление `cfg.clear(); cfg.update(snapshot)` внутри `finally` "
                        "гарантируют откат даже при возникновении исключения и сохраняют тот же объект словаря в памяти."
                    ),
                    "hints": [
                        "Сохраните копию словаря `snapshot = cfg.copy()` до изменения.",
                        "Оберните `yield cfg` в `try ... finally:`.",
                        "В `finally` очистите `cfg` и восстановите ключи из `snapshot`.",
                    ],
                    "public_tests": (
                        "c = {'lr': 0.01}\n"
                        "with temp_config(c, lr=0.1, debug=True) as active:\n"
                        "    assert active['lr'] == 0.1 and active['debug'] is True\n"
                        "assert c == {'lr': 0.01}\n"
                    ),
                    "hidden_tests": (
                        "c = {'k': 1}\n"
                        "try:\n"
                        "    with temp_config(c, k=99, extra=2):\n"
                        "        assert c['k'] == 99\n"
                        "        raise RuntimeError('boom')\n"
                        "except RuntimeError:\n"
                        "    pass\n"
                        "assert c == {'k': 1}, 'При исключении словарь тоже должен восстановиться'\n"
                    ),
                },
                {
                    "id": "m02_q2",
                    "type": "quiz",
                    "quiz_kind": "choice",
                    "question": "Почему в книге Л. Рамальо (Гл. 12 и 14) рекомендуется НЕ делать коллекцию своим собственным итератором?",
                    "code_snippet": None,
                    "options": [
                        "Потому что итератор нельзя обходить в нескольких независимых циклах одновременно и повторно — после исчерпания он пуст",
                        "Потому что Python запрещает определять `__iter__` и `__next__` в одном классе",
                        "Потому что итераторы не работают с циклом `for`",
                        "Потому что генератор всегда расходует больше памяти, чем список",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "Итератор хранит внутреннее состояние позиции и после `StopIteration` не «перематывается» назад. "
                        "Итерируемый объект должен при каждом вызове `__iter__()` возвращать **новый** независимый итератор (например, через генераторную функцию)."
                    ),
                },
            ],
        },
    ],
}
