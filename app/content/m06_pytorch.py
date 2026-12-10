"""Модуль 6: Глубокое обучение на PyTorch (главы 9–16 и приложения Г–Д О. Жерона, перенесённые на PyTorch 2.15)."""

from __future__ import annotations

MODULE = {
    "id": "m06",
    "order": 6,
    "title": "Глубокое обучение на PyTorch",
    "short_title": "PyTorch",
    "description": (
        "Тензоры, формы и устройства, автоматическое дифференцирование (autograd), Dataset/DataLoader, "
        "цикл обучения и валидации, сохранение чекпоинтов, а также глубокие архитектуры по части II книги О. Жерона "
        "(инициализация, BatchNorm, Adam, Dropout, CNN, RNN/LSTM, автокодировщики, RL, сети Хопфилда/RBM) и мини-проект."
    ),
    "badge": "Deep Learning",
    "prerequisites": ["m02", "m05"],
    "library_versions": ["torch==2.15.0", "numpy==2.5.5"],
    "lessons": [
        {
            "id": "m06_l01",
            "title": "6.1 Тензоры, размерности, устройства и autograd",
            "subtitle": "Как устроены вычисления в PyTorch и обратный режим autodiff (Жерон Гл. 9, 12 и Прил. Г)",
            "duration_min": 35,
            "is_advanced": False,
            "prerequisites": ["m05_l02"],
            "edu_llm_mode": False,
            "goal": (
                "Уверенно управлять формами тензоров (`shape`, `view`, `unsqueeze`, broadcasting), выбирать устройство (`cpu`/`cuda`/`mps`) "
                "и понимать, как `torch.autograd` вычисляет градиенты за два прохода по графу."
            ),
            "sources": [
                "Жерон, «Прикладное машинное обучение...»: Глава 9 «Графы вычислений и autodiff» (PDF 294–322, табл. 9.2), Глава 12 «Устройства CPU/GPU» (PDF 402–415), Приложение Г «Автоматическое дифференцирование» (PDF 644–651)",
                "Официальная документация PyTorch (`torch==2.15.0`): pytorch.org/docs/stable/autograd.html",
            ],
            "glossary": [
                {"term": "Тензор (Tensor)", "definition": "Многомерный числовой массив PyTorch (аналог `ndarray` в NumPy), умеющий жить на GPU/MPS и отслеживать градиенты."},
                {"term": "Форма тензора (shape)", "definition": "Кортеж длин вдоль каждой оси, например `(32, 10)` — батч из 32 объектов по 10 признаков."},
                {"term": "Autograd (reverse-mode autodiff)", "definition": "Автоматическое дифференцирование в обратном режиме (Жерон, Прил. Г, PDF 649): за 1 прямой проход и 1 обратный проход `.backward()` вычисляет частные производные сразу по миллионам весов."},
                {"term": "torch.no_grad()", "definition": "Контекстный менеджер, отключающий запись графа градиентов на валидации и инференсе (экономит RAM и ускоряет работу)."},
            ],
            "theory_sections": [
                {
                    "heading": "От статического графа TensorFlow к динамическому графу PyTorch (Жерон Гл. 9 + Прил. Г)",
                    "body": (
                        "В Гл. 9 О. Жерон разбирает графы вычислений на классическом TensorFlow 1.x (сначала строим граф, затем запускаем в `Session`). "
                        "В современном **PyTorch** граф строится **динамически** прямо во время выполнения обычного Python-кода, что делает отладку прозрачной, "
                        "но математическое ядро — **reverse-mode autodiff** (Приложение Г, PDF 644–651) — абсолютно то же!\n\n"
                        "**Числовой пример из Приложения Г (PDF 645–650):** для функции $f(x, y) = x^2 y + y + 2$ в точке $(x=3, y=4)$:\n"
                        "- Прямой проход: $n_1 = x = 3$, $n_2 = y = 4$, $n_3 = x^2 = 9$, $n_4 = x^2 y = 36$, $n_5 = y + 2 = 6$, $f = 36 + 6 = 42$.\n"
                        "- Обратный проход (`f.backward()`): $\\partial f / \\partial x = 2xy = 2 \\cdot 3 \\cdot 4 = 24$, $\\partial f / \\partial y = x^2 + 1 = 9 + 1 = 10$."
                    ),
                },
                {
                    "heading": "2. Базовый синтаксис PyTorch: тензоры, формы, типы и autograd",
                    "body": (
                        "```python\n"
                        "import torch\n\n"
                        "x = torch.tensor([[1.0, 2.0], [3.0, 4.0]], dtype=torch.float32)  # форма (2, 2)\n"
                        "x_3d = torch.randn(4, 5, 8)        # (Batch=4, Time=5, Dim=8)\n"
                        "pooled = x_3d.mean(dim=1)          # усреднение по оси Time -> форма (4, 8)\n"
                        "w = torch.randn(3, 8)              # веса линейного слоя (Out=3, In=8)\n"
                        "y = pooled @ w.T                   # матричное умножение -> форма (4, 3)\n"
                        "```\n"
                        "**Зачем `requires_grad=True`, `torch.no_grad()` и `.grad.zero_()`:**\n"
                        "- `requires_grad=True` просит PyTorch записывать операции для вычисления производных при `loss.backward()`.\n"
                        "- Обновлять веса (`x -= lr * x.grad`) нужно внутри `with torch.no_grad():`, чтобы шаг градиентного спуска не попал в граф.\n"
                        "- После шага обязательно обнуляйте `x.grad.zero_()` (или `optimizer.zero_grad()`), иначе градиенты будут складываться между итерациями."
                    ),
                },
                {
                    "heading": "3. Размерности, устройства и частые ошибки",
                    "body": (
                        "Всегда проверяйте `x.shape` и `x.dtype` (нейросети по умолчанию ждут `torch.float32`, а не `int64` или `float64`).\n"
                        "**Типичные ошибки:**\n"
                        "1. **Накопление градиентов:** `loss.backward()` **прибавляет** новые градиенты к `.grad`, а не перезаписывает! Если забыть `optimizer.zero_grad()` (или `x.grad.zero_()`), градиенты будут складываться из шага в шаг.\n"
                        "2. **Разные устройства:** `RuntimeError: Expected all tensors to be on the same device`. Всегда переносите и модель, и входной батч на один `device`."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Минимальный пример: проверка формулы Приложения Г (PDF 649) через PyTorch autograd",
                    "input_data": "x = 3.0, y = 4.0 (вводятся построчно через input())",
                    "stdin": "3.0\n4.0\n",
                    "code": (
                        "import torch  # подключаем библиотеку PyTorch\n\n"
                        "x_val = float(input())  # ввод вещественного значения x\n"
                        "y_val = float(input())  # ввод вещественного значения y\n"
                        "x = torch.tensor(x_val, requires_grad=True)  # создаём тензор x с отслеживанием градиентов\n"
                        "y = torch.tensor(y_val, requires_grad=True)  # создаём тензор y с отслеживанием градиентов\n"
                        "f = (x ** 2) * y + y + 2  # вычисляем значение функции f(x, y) = x^2*y + y + 2\n"
                        "f.backward()  # обратный проход: вычисляем частные производные df/dx и df/dy\n"
                        "print(f'f={f.item():.1f}, df/dx={x.grad.item():.1f}, df/dy={y.grad.item():.1f}')  # печатаем результат и градиенты\n"
                    ),
                    "expected_output": "f=42.0, df/dx=24.0, df/dy=10.0",
                    "line_breakdown": [
                        "`requires_grad=True` включает отслеживание операций над тензором.",
                        "`f.backward()` выполняет обратный проход и заполняет `x.grad` и `y.grad`.",
                    ],
                },
            ],
            "summary": (
                "Вы разобрались с тензорами, устройствами и `autograd`."
            ),
            "tasks": [
                {
                    "id": "m06_c1",
                    "type": "code",
                    "title": "Преобразование форм тензоров и матричное умножение батчей",
                    "prompt": (
                        "Напишите функцию `project_batch(x: torch.Tensor, weight: torch.Tensor, bias: torch.Tensor) -> tuple[torch.Tensor, tuple]`, которая:\n"
                        "1) переводит все тензоры в `torch.float32` на устройство `x.device`;\n"
                        "2) если `x` имеет 3 оси `(B, T, D)` — усредняет по оси времени `T` (`dim=1`), получая `(B, D)`; если 2 оси `(B, D)` — оставляет как есть;\n"
                        "3) вычисляет `out = x_pooled @ weight.T + bias` (где `weight` формы `(H, D)`, `bias` формы `(H,)`);\n"
                        "4) возвращает `(out, tuple(out.shape))`."
                    ),
                    "input_description": (
                        "- `x` (`torch.Tensor`): вход формы `(B, T, D)` или `(B, D)` (может быть любого числового `dtype`, включая `int64`).\n"
                        "- `weight` (`torch.Tensor`): матрица весов формы `(H, D)`.\n"
                        "- `bias` (`torch.Tensor`): вектор смещения формы `(H,)`."
                    ),
                    "output_description": (
                        "- Кортеж `(out: torch.Tensor, shape: tuple[int, int])`, где `out` имеет тип `torch.float32`, форму `(B, H)` и находится на `x.device`."
                    ),
                    "expected_example": "Для `x (4, 5, 8)`, `weight (3, 8)`, `bias (3,)` -> `shape == (4, 3)`",
                    "sample_cases": [
                        {"input": "x=ones(4, 5, 8), weight=full((3, 8), 0.5), bias=[1, 2, 3]", "output": "shape=(4, 3), out[0]=[5.0, 6.0, 7.0]", "explanation": "Среднее по T даёт 1.0, сумма 8*0.5=4.0 + bias [1,2,3] = [5,6,7]"},
                        {"input": "x=tensor([[1,2],[3,4]]) (int64), weight=eye(2), bias=zeros(2)", "output": "shape=(2, 2), dtype=torch.float32, out[1,1]=4.0", "explanation": "2D-тензор не усредняется, int64 приведён к float32"},
                    ],
                    "starter_code": (
                        "import torch\n\n"
                        "def project_batch(x: torch.Tensor, weight: torch.Tensor, bias: torch.Tensor) -> tuple[torch.Tensor, tuple]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import torch\n\n"
                        "def project_batch(x: torch.Tensor, weight: torch.Tensor, bias: torch.Tensor) -> tuple[torch.Tensor, tuple]:\n"
                        "    dev = x.device\n"
                        "    x_f = x.to(device=dev, dtype=torch.float32)\n"
                        "    w_f = weight.to(device=dev, dtype=torch.float32)\n"
                        "    b_f = bias.to(device=dev, dtype=torch.float32)\n"
                        "    if x_f.ndim == 3:\n"
                        "        x_f = x_f.mean(dim=1)\n"
                        "    out = x_f @ w_f.T + b_f\n"
                        "    return out, tuple(out.shape)\n"
                    ),
                    "solution_explanation": (
                        "Mean-pooling по временной оси `(B, T, D) -> (B, D)` — стандартный приём перед линейным классификатором в NLP и Transformers."
                    ),
                    "hints": [
                        "Приведите тензоры к `dtype=torch.float32` и `device=x.device`.",
                        "Проверьте `if x_f.ndim == 3: x_f = x_f.mean(dim=1)`.",
                        "Примените `x_f @ w_f.T + b_f`.",
                    ],
                    "public_tests": (
                        "import torch\n"
                        "x = torch.ones(4, 5, 8)\n"
                        "w = torch.full((3, 8), 0.5)\n"
                        "b = torch.tensor([1.0, 2.0, 3.0])\n"
                        "out, sh = project_batch(x, w, b)\n"
                        "assert sh == (4, 3) and torch.allclose(out[0], torch.tensor([5.0, 6.0, 7.0]))\n"
                    ),
                    "hidden_tests": (
                        "import torch\n"
                        "x2 = torch.tensor([[1, 2], [3, 4]])  # int64\n"
                        "w2 = torch.eye(2)\n"
                        "b2 = torch.zeros(2)\n"
                        "out, sh = project_batch(x2, w2, b2)\n"
                        "assert sh == (2, 2) and out.dtype == torch.float32 and float(out[1, 1]) == 4.0\n"
                    ),
                },
                {
                    "id": "m06_c2",
                    "type": "code",
                    "title": "Градиентный спуск на PyTorch autograd (без утечки графа)",
                    "prompt": (
                        "Напишите функцию `minimize_quadratic(a: float, b: float, steps: int = 100, lr: float = 0.1) -> float`, "
                        "которая с помощью `torch.autograd` находит точку минимума функции $L(x) = a (x - b)^2 + 1$ (где $a > 0$), "
                        "начиная с `x = torch.tensor(0.0, requires_grad=True)`. Не забудьте обновлять `x` внутри `with torch.no_grad():` и обнулять `x.grad.zero_()`!"
                    ),
                    "input_description": (
                        "- `a` (`float > 0`), `b` (`float`): коэффициенты параболы $L(x) = a(x - b)^2 + 1$.\n"
                        "- `steps` (`int`, по умолчанию `100`), `lr` (`float`, по умолчанию `0.1`)."
                    ),
                    "output_description": (
                        "- `float`: найденная точка минимума `x`, округлённая до 4 знаков (должна сходиться к `b`)."
                    ),
                    "expected_example": "`minimize_quadratic(1.0, 5.0, steps=100, lr=0.1)` ≈ `5.0`",
                    "sample_cases": [
                        {"input": "a=1.0, b=5.0, steps=100, lr=0.1", "output": "5.0", "explanation": "Минимум (x - 5)^2 + 1 находится в x = 5.0"},
                        {"input": "a=2.0, b=-3.5, steps=120, lr=0.05", "output": "-3.5", "explanation": "Сходится и к отрицательному минимуму"},
                    ],
                    "starter_code": (
                        "import torch\n\n"
                        "def minimize_quadratic(a: float, b: float, steps: int = 100, lr: float = 0.1) -> float:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import torch\n\n"
                        "def minimize_quadratic(a: float, b: float, steps: int = 100, lr: float = 0.1) -> float:\n"
                        "    x = torch.tensor(0.0, requires_grad=True)\n"
                        "    for _ in range(steps):\n"
                        "        loss = a * (x - b) ** 2 + 1.0\n"
                        "        loss.backward()\n"
                        "        with torch.no_grad():\n"
                        "            x -= lr * x.grad\n"
                        "        x.grad.zero_()\n"
                        "    return round(float(x.item()), 4)\n"
                    ),
                    "solution_explanation": (
                        "`with torch.no_grad(): x -= lr * x.grad` не добавляет шаг обновления в граф вычислений, а `x.grad.zero_()` очищает градиент перед следующей итерацией."
                    ),
                    "hints": [
                        "Вычислите `loss = a * (x - b) ** 2 + 1.0` и вызовите `loss.backward()`.",
                        "Внутри `with torch.no_grad():` сделайте `x -= lr * x.grad`, затем `x.grad.zero_()`.",
                    ],
                    "public_tests": (
                        "assert abs(minimize_quadratic(1.0, 5.0, steps=100, lr=0.1) - 5.0) < 1e-3\n"
                    ),
                    "hidden_tests": (
                        "assert abs(minimize_quadratic(2.0, -3.5, steps=120, lr=0.05) - (-3.5)) < 1e-3\n"
                    ),
                },
                {
                    "id": "m06_q1",
                    "type": "quiz",
                    "quiz_kind": "bugfix",
                    "question": "Что пойдёт не так в этом цикле обучения PyTorch?",
                    "code_snippet": (
                        "for xb, yb in train_loader:\n"
                        "    preds = model(xb)\n"
                        "    loss = criterion(preds, yb)\n"
                        "    loss.backward()\n"
                        "    optimizer.step()\n"
                    ),
                    "options": [
                        "Отсутствует `optimizer.zero_grad()`: градиенты будут бесконечно суммироваться между батчами",
                        "Нужно вызывать `optimizer.step()` до `loss.backward()`",
                        "`criterion` нельзя вызывать внутри цикла `for`",
                        "`loss.backward()` сам обновляет веса модели без `optimizer.step()`",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "В PyTorch `.backward()` накапливает градиенты в `param.grad` (это удобно для gradient accumulation), "
                        "поэтому в обычном шаге обучения нужно вызывать `optimizer.zero_grad()` на каждой итерации."
                    ),
                },
            ],
        },
        {
            "id": "m06_l02",
            "title": "6.2 Персептрон, MLP, Dataset/DataLoader, цикл обучения и сохранение модели",
            "subtitle": "От искусственного нейрона (Жерон Гл. 10) к воспроизводимому training loop на PyTorch",
            "duration_min": 35,
            "is_advanced": False,
            "prerequisites": ["m06_l01"],
            "edu_llm_mode": False,
            "goal": (
                "Строить многослойные сети через `nn.Module`, подавать мини-батчи через `Dataset` и `DataLoader`, "
                "разделять режимы `model.train()` / `model.eval()` и сохранять/загружать `state_dict`."
            ),
            "sources": [
                "Жерон, «Прикладное машинное обучение...»: Глава 10 «Введение в искусственные нейронные сети» (PDF 324–351, печ. 323–350)",
                "Официальная документация PyTorch (`torch==2.15.0`): nn.Module, utils.data.DataLoader",
            ],
            "glossary": [
                {"term": "MLP (Многослойный персептрон)", "definition": "Сеть из последовательных линейных слоёв (`nn.Linear`) с нелинейными функциями активации (`ReLU`, `GELU`) между ними."},
                {"term": "Dataset и DataLoader", "definition": "`Dataset` описывает доступ к одному примеру (`__len__`, `__getitem__`), а `DataLoader` формирует перемешанные мини-батчи."},
                {"term": "state_dict", "definition": "Словарь всех обучаемых весов и буферов модели — рекомендованный безопасный формат сохранения чекпоинтов (`torch.save(model.state_dict(), path)`)."},
            ],
            "theory_sections": [
                {
                    "heading": "Почему без нелинейности глубокая сеть сводится к одному слою (Гл. 10)",
                    "body": (
                        "Одиночный персептрон не решает даже задачу `XOR` (Жерон, Гл. 10, PDF 333). Добавление скрытого слоя с нелинейной активацией (`ReLU(z) = max(0, z)`) "
                        "позволяет аппроксимировать любые сложные границы решений. Если убрать активацию, композиция линейных слоёв $W_2(W_1 x)$ останется одной линейной матрицей!\n\n"
                        "**Эталонная структура цикла обучения PyTorch:**\n"
                        "1. `model.train()` -> цикл по `train_loader`: `zero_grad()` -> `forward` -> `loss` -> `backward()` -> `step()`.\n"
                        "2. `model.eval()` + `with torch.no_grad():` -> цикл по `val_loader` (отключает `Dropout` и фиксирует `BatchNorm`).\n"
                        "3. Сохранение лучшей модели: `torch.save(model.state_dict(), path)` и загрузка `model.load_state_dict(torch.load(path, weights_only=True))`."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: Dataset + DataLoader + MLP на задаче XOR",
                    "input_data": "Число эпох (120) и скорость обучения lr (0.05) построчно",
                    "stdin": "120\n0.05\n",
                    "code": (
                        "import torch  # подключаем PyTorch\n"
                        "import torch.nn as nn  # модуль слоёв и функций потерь нейросетей\n"
                        "from torch.utils.data import TensorDataset, DataLoader  # классы датасета и батч-загрузчика\n\n"
                        "epochs = int(input())  # ввод числа эпох обучения\n"
                        "lr = float(input())  # ввод скорости обучения (learning rate)\n"
                        "torch.manual_seed(42)  # фиксируем seed для воспроизводимости весов\n"
                        "X = torch.tensor([[0., 0.], [0., 1.], [1., 0.], [1., 1.]])  # входная таблица истинности XOR\n"
                        "y = torch.tensor([0, 1, 1, 0], dtype=torch.long)  # целевые метки классов XOR\n"
                        "loader = DataLoader(TensorDataset(X, y), batch_size=4, shuffle=True)  # загрузчик перемешанных батчей\n\n"
                        "model = nn.Sequential(nn.Linear(2, 8), nn.ReLU(), nn.Linear(8, 2))  # двухслойный MLP с активацией ReLU\n"
                        "opt = torch.optim.Adam(model.parameters(), lr=lr)  # оптимизатор Adam для весов модели\n"
                        "loss_fn = nn.CrossEntropyLoss()  # кросс-энтропия для классификации\n"
                        "for _ in range(epochs):  # цикл по эпохам обучения\n"
                        "    for xb, yb in loader:  # перебираем мини-батчи из DataLoader\n"
                        "        opt.zero_grad()  # обнуляем градиенты с предыдущего шага\n"
                        "        loss_fn(model(xb), yb).backward()  # считаем loss и вычисляем градиенты\n"
                        "        opt.step()  # обновляем параметры модели\n"
                        "preds = model(X).argmax(dim=1).tolist()  # выбираем индекс класса с максимальным логитом\n"
                        "print('XOR прогнозы:', preds)  # выводим предсказания на всех 4 точках XOR\n"
                    ),
                    "expected_output": "XOR прогнозы: [0, 1, 1, 0]",
                    "line_breakdown": [
                        "`nn.CrossEntropyLoss()` сам применяет `LogSoftmax`, поэтому последний слой выдаёт «сырые» логиты без `Softmax`.",
                        "Скрытый слой из 8 нейронов с `ReLU` легко решает нелинейную задачу XOR.",
                    ],
                },
            ],
            "summary": (
                "Вы освоили `Dataset`, `DataLoader`, цикл обучения и сохранение `state_dict`."
            ),
            "tasks": [
                {
                    "id": "m06_c3",
                    "type": "code",
                    "title": "Свой Dataset с нормализацией и проверка DataLoader",
                    "prompt": (
                        "Реализуйте класс `TabularDataset(Dataset)`:\n"
                        "- `__init__(self, X, y)`: сохраняет `X` как `torch.float32`, `y` как `torch.long`;\n"
                        "- `__len__(self)`: число примеров;\n"
                        "- `__getitem__(self, idx)`: возвращает кортеж `(X[idx], y[idx])`.\n"
                        "Затем напишите `make_loader(X, y, batch_size=4, shuffle=False) -> DataLoader`."
                    ),
                    "input_description": (
                        "- `X`: матрица признаков (список списков или NumPy-массив).\n"
                        "- `y`: список/массив целых меток классов.\n"
                        "- `batch_size` (`int`), `shuffle` (`bool`)."
                    ),
                    "output_description": (
                        "- `DataLoader`, выдающий батчи `(xb, yb)` с типами `xb.dtype == torch.float32` и `yb.dtype == torch.long`."
                    ),
                    "expected_example": "Батч имеет форму `(batch_size, n_features)` и тип `float32` / `int64`",
                    "sample_cases": [
                        {"input": "X=[[1,2],[3,4],[5,6]], y=[0,1,0], batch_size=2", "output": "1-й батч: xb.shape=(2, 2), float32; yb: long", "explanation": "DataLoader автоматически склеивает 2 примера в батч"},
                        {"input": "5 примеров, batch_size=2", "output": "3 батча размерами 2, 2 и 1", "explanation": "Последний неполный батч сохраняется"},
                    ],
                    "starter_code": (
                        "import torch\n"
                        "from torch.utils.data import Dataset, DataLoader\n\n"
                        "class TabularDataset(Dataset):\n"
                        "    # TODO\n"
                        "    pass\n\n"
                        "def make_loader(X, y, batch_size: int = 4, shuffle: bool = False) -> DataLoader:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import torch\n"
                        "from torch.utils.data import Dataset, DataLoader\n\n"
                        "class TabularDataset(Dataset):\n"
                        "    def __init__(self, X, y):\n"
                        "        self.X = torch.as_tensor(X, dtype=torch.float32)\n"
                        "        self.y = torch.as_tensor(y, dtype=torch.long)\n\n"
                        "    def __len__(self) -> int:\n"
                        "        return len(self.y)\n\n"
                        "    def __getitem__(self, idx: int):\n"
                        "        return self.X[idx], self.y[idx]\n\n"
                        "def make_loader(X, y, batch_size: int = 4, shuffle: bool = False) -> DataLoader:\n"
                        "    return DataLoader(TabularDataset(X, y), batch_size=batch_size, shuffle=shuffle)\n"
                    ),
                    "solution_explanation": (
                        "`torch.as_tensor(..., dtype=...)` безопасно принимает и списки Python, и массивы NumPy, гарантируя нужный тип для `nn.Linear` и `CrossEntropyLoss`."
                    ),
                    "hints": [
                        "Наследуйте `TabularDataset` от `torch.utils.data.Dataset`.",
                        "Используйте `torch.as_tensor(X, dtype=torch.float32)` и `torch.as_tensor(y, dtype=torch.long)`.",
                    ],
                    "public_tests": (
                        "import torch\n"
                        "loader = make_loader([[1, 2], [3, 4], [5, 6]], [0, 1, 0], batch_size=2)\n"
                        "xb, yb = next(iter(loader))\n"
                        "assert tuple(xb.shape) == (2, 2) and xb.dtype == torch.float32 and yb.dtype == torch.long\n"
                    ),
                    "hidden_tests": (
                        "loader = make_loader([[i, i+1] for i in range(5)], [0, 1, 0, 1, 1], batch_size=2)\n"
                        "batches = list(loader)\n"
                        "assert len(batches) == 3 and len(batches[-1][1]) == 1\n"
                    ),
                },
                {
                    "id": "m06_c4",
                    "type": "code",
                    "title": "Сохранение и загрузка весов модели с проверкой идентичности",
                    "prompt": (
                        "Напишите функцию `save_and_reload(model: nn.Module, path: str, sample_x: torch.Tensor) -> bool`, которая:\n"
                        "1) переводит `model` в `eval()` и вычисляет эталонный выход `ref` под `torch.no_grad()`;\n"
                        "2) сохраняет `model.state_dict()` в `path`;\n"
                        "3) создаёт новую копию архитектуры `copy.deepcopy(model)`, обнуляет её параметры (или загружает поверх), "
                        "загружает веса через `torch.load(path, weights_only=True)` в `loaded_model`, переводит в `eval()` и проверяет `torch.allclose(ref, loaded_out)`."
                    ),
                    "input_description": (
                        "- `model` (`nn.Module`): любая PyTorch-модель (может содержать `Dropout` / `BatchNorm`).\n"
                        "- `path` (`str`): путь для сохранения `state_dict`.\n"
                        "- `sample_x` (`torch.Tensor`): проверочный входной батч."
                    ),
                    "output_description": (
                        "- Сохраняет веса в `path` и возвращает `True`, если выходы исходной и заново загруженной (после обнуления весов) модели совпадают (`torch.allclose`)."
                    ),
                    "expected_example": "Возвращает `True`, файл существует на диске",
                    "sample_cases": [
                        {"input": "MLP с Dropout(0.5), path='ckpt_pub.pt', sample_x=(3, 4)", "output": "True, файл ckpt_pub.pt создан", "explanation": "В режиме eval() Dropout отключён, выходы совпадают точно"},
                        {"input": "Сеть с BatchNorm1d", "output": "True", "explanation": "state_dict сохраняет не только веса, но и буферы running_mean/running_var"},
                    ],
                    "starter_code": (
                        "import copy\n"
                        "import torch\n"
                        "import torch.nn as nn\n\n"
                        "def save_and_reload(model: nn.Module, path: str, sample_x: torch.Tensor) -> bool:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import copy\n"
                        "import torch\n"
                        "import torch.nn as nn\n\n"
                        "def save_and_reload(model: nn.Module, path: str, sample_x: torch.Tensor) -> bool:\n"
                        "    model.eval()\n"
                        "    with torch.no_grad():\n"
                        "        ref = model(sample_x)\n"
                        "    torch.save(model.state_dict(), path)\n"
                        "    reloaded = copy.deepcopy(model)\n"
                        "    with torch.no_grad():\n"
                        "        for p in reloaded.parameters():\n"
                        "            p.zero_()\n"
                        "    reloaded.load_state_dict(torch.load(path, weights_only=True))\n"
                        "    reloaded.eval()\n"
                        "    with torch.no_grad():\n"
                        "        out = reloaded(sample_x)\n"
                        "    return bool(torch.allclose(ref, out))\n"
                    ),
                    "solution_explanation": (
                        "Обнуление параметров перед `load_state_dict` доказывает, что совпадение выходов получено именно из загруженного файла чекпоинта."
                    ),
                    "hints": [
                        "Используйте `torch.save(model.state_dict(), path)` и `torch.load(path, weights_only=True)`.",
                        "Не забудьте `eval()` и `with torch.no_grad():` при сравнении выходов.",
                    ],
                    "public_tests": (
                        "import os, torch, torch.nn as nn\n"
                        "m = nn.Sequential(nn.Linear(4, 6), nn.Dropout(0.5), nn.ReLU(), nn.Linear(6, 2))\n"
                        "x = torch.randn(3, 4)\n"
                        "assert save_and_reload(m, 'ckpt_pub.pt', x) is True and os.path.exists('ckpt_pub.pt')\n"
                    ),
                    "hidden_tests": (
                        "import torch, torch.nn as nn\n"
                        "m = nn.Sequential(nn.Linear(3, 5), nn.BatchNorm1d(5), nn.ReLU(), nn.Linear(5, 1))\n"
                        "m(torch.randn(4, 3))  # прогреть running_mean/var\n"
                        "assert save_and_reload(m, 'ckpt_hid.pt', torch.randn(2, 3)) is True\n"
                    ),
                },
            ],
        },
        {
            "id": "m06_l03",
            "title": "6.3 Глубокие архитектуры: CNN, RNN/LSTM, автокодировщики, RL и классические ИНС",
            "subtitle": "Продвинутый урок: стабилизация глубоких сетей и обзор всех архитектур из глав 11–16 и Прил. Д О. Жерона",
            "duration_min": 45,
            "is_advanced": True,
            "prerequisites": ["m06_l01", "m06_l02"],
            "edu_llm_mode": False,
            "goal": (
                "Понимать, как решать проблему затухающих градиентов (He/Xavier, BatchNorm, Adam, Dropout), "
                "и уметь строить в PyTorch базовые блоки CNN, RNN/LSTM, автокодировщиков и Q-обучения."
            ),
            "sources": [
                "Жерон, «Прикладное машинное обучение...»: Гл. 11 «Обучение глубоких сетей» (PDF 352–401, табл. 11.1–11.2), Гл. 12 «Распределённые вычисления» (PDF 402–453), Гл. 13 «CNN» (PDF 454–485, табл. 13.2), Гл. 14 «RNN/LSTM/GRU» (PDF 486–525), Гл. 15 «Автокодировщики и VAE» (PDF 526–555), Гл. 16 «Обучение с подкреплением / DQN» (PDF 556–596), Прил. Д «Хопфилд, RBM, DBN, SOM» (PDF 652–662)",
                "Официальная документация PyTorch (`torch==2.15.0`): nn.Conv2d, nn.LSTM, nn.BatchNorm1d",
            ],
            "glossary": [
                {"term": "BatchNorm и Dropout", "definition": "`BatchNorm` нормирует активации батча и ускоряет сходимость; `Dropout` случайно зануляет часть нейронов на обучении против переобучения (Гл. 11)."},
                {"term": "CNN (Свёрточная сеть)", "definition": "Сеть со скользящими фильтрами (`nn.Conv2d`) и пулингом (`MaxPool2d`) для изображений: LeNet-5 -> AlexNet -> GoogLeNet -> ResNet со skip-связями (Гл. 13)."},
                {"term": "RNN / LSTM / GRU", "definition": "Рекуррентные сети для последовательностей и текстов; вентили LSTM/GRU спасают от затухания памяти на длинных цепочках (Гл. 14 — прямая предпосылка к Transformers!)."},
                {"term": "Автокодировщик (AE / VAE)", "definition": "Сеть «кодировщик -> узкое горлышко -> декодировщик» для сжатия, удаления шума и генерации данных без учителя (Гл. 15)."},
                {"term": "MDP и Q-обучение (RL)", "definition": "Агент учится максимизировать дисконтированную награду $\\sum \\gamma^t r_t$, обновляя оценки $Q(s, a)$ (Гл. 16)."},
            ],
            "theory_sections": [
                {
                    "heading": "Рецепт стабильного обучения глубоких сетей (Жерон Гл. 11–12, табл. 11.1–11.2)",
                    "body": (
                        "Чтобы глубокая сеть не «умерла» от затухающих или взрывных градиентов:\n"
                        "1. **Инициализация:** `kaiming_normal_` (He) для ReLU/LeakyReLU/ELU; `xavier_uniform_` для tanh/sigmoid.\n"
                        "2. **Нормализация и клиппинг:** `BatchNorm` (или `LayerNorm` в трансформерах) + `clip_grad_norm_` для RNN.\n"
                        "3. **Оптимизатор:** `Adam` / `AdamW` + планировщик скорости обучения (`CosineAnnealingLR`).\n"
                        "4. **Масштабирование на GPU (Гл. 12):** при росте моделей применяют **параллелизм данных** (копии модели на разных GPU с усреднением градиентов — `DistributedDataParallel`) "
                        "или **параллелизм модели** (разные слои на разных устройствах)."
                    ),
                },
                {
                    "heading": "Карта архитектур из глав 13–16 и Приложения Д",
                    "body": (
                        "- **CNN (Гл. 13):** вход `(B, C_in, H, W)` -> `Conv2d` с ядром $k$, шагом $s$ и отступом $p$ даёт размер $\\lfloor(H + 2p - k)/s\\rfloor + 1$. Остаточные блоки ResNet ($y = F(x) + x$) позволили обучать сети в сотни слоёв.\n"
                        "- **RNN/LSTM/GRU (Гл. 14):** вход `(B, T, D)` -> скрытое состояние `(B, H)`. В конце главы 14 Жерон вводит **эмбеддинги слов** и **Encoder-Decoder** — именно ограничение последовательной обработки RNN привело к изобретению механизма Attention и **Transformers** (Модуль 8)!\n"
                        "- **Автокодировщики (Гл. 15):** линейный AE эквивалентен PCA; шумоподавляющий (Denoising) учится восстанавливать чистый вход из зашумлённого; вариационный (VAE) добавляет регуляризацию KL-дивергенцией для генерации.\n"
                        "- **Обучение с подкреплением (Гл. 16):** Policy Gradients оптимизируют вероятности действий с дисконтированием $\\gamma$; Q-Learning и DQN приближают функцию ценности действия $Q(s, a)$.\n"
                        "- **Исторические архитектуры (Прил. Д, PDF 652–662):** ассоциативная память **сетей Хопфилда**, стохастические **машины Больцмана / RBM**, многослойные **DBN** и топологические **карты Кохонена (SOM)**."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Промежуточные формы тензоров в CNN и LSTM (PyTorch 2.15)",
                    "input_data": "Строка 1: батч, высота, ширина (2 16 16); строка 2: батч, длина, размерность (2 6 8)",
                    "stdin": "2 16 16\n2 6 8\n",
                    "code": (
                        "import torch  # подключаем PyTorch\n"
                        "import torch.nn as nn  # модуль слоёв нейросетей\n\n"
                        "b_img, h, w = map(int, input().split())  # ввод размера батча, высоты и ширины картинки\n"
                        "b_seq, t_steps, dim = map(int, input().split())  # ввод батча, числа шагов и размерности признаков\n"
                        "img = torch.randn(b_img, 1, h, w)  # генерируем батч 1-канальных изображений\n"
                        "conv = nn.Sequential(nn.Conv2d(1, 8, kernel_size=3, padding=1), nn.ReLU(), nn.MaxPool2d(2))  # свёрточный блок с пулингом\n"
                        "print('CNN выход:', tuple(conv(img).shape))  # печатаем форму выходного тензора CNN\n\n"
                        "seq = torch.randn(b_seq, t_steps, dim)  # генерируем батч последовательностей\n"
                        "lstm = nn.LSTM(input_size=dim, hidden_size=12, batch_first=True)  # слой LSTM с batch на 0-й оси\n"
                        "out, (h_n, c_n) = lstm(seq)  # прогоняем последовательность через LSTM\n"
                        "print('LSTM out:', tuple(out.shape), '| h_n:', tuple(h_n.shape))  # печатаем формы выходов LSTM\n"
                    ),
                    "expected_output": "CNN выход: (2, 8, 8, 8)\nLSTM out: (2, 6, 12) | h_n: (1, 2, 12)",
                    "line_breakdown": [
                        "`padding=1` при ядре `3x3` сохраняет размер `16x16`, а `MaxPool2d(2)` уменьшает его вдвое до `8x8`.",
                        "`batch_first=True` в `nn.LSTM` делает первой осью размер батча `B`, что совпадает с конвенцией Transformers.",
                    ],
                },
            ],
            "summary": (
                "Вы охватили все архитектуры части II книги О. Жерона и готовы проверить их на практике!"
            ),
            "tasks": [
                {
                    "id": "m06_c5",
                    "type": "code",
                    "title": "Свёрточный блок с Residual-связью (CNN + ResNet)",
                    "prompt": (
                        "Реализуйте класс `MiniResNetBlock(nn.Module)` (по Гл. 13 О. Жерона):\n"
                        "- `__init__(self, channels: int)`: два `Conv2d(channels, channels, kernel_size=3, padding=1, bias=False)` "
                        "с `BatchNorm2d(channels)` после каждой свёртки и `ReLU`;\n"
                        "- `forward(self, x)`: `out = relu(bn1(conv1(x)))`, затем `out = bn2(conv2(out))`, прибавляет skip-связь `+ x` и применяет `relu`."
                    ),
                    "input_description": (
                        "- `channels` (`int`): число каналов входного и выходного тензора.\n"
                        "- `x` (`torch.Tensor`): 4D-тензор изображений формы `(B, C, H, W)`."
                    ),
                    "output_description": (
                        "- Тензор той же формы `(B, C, H, W)` с неотрицательными значениями (после `ReLU(out + x)`)."
                    ),
                    "expected_example": "Выход имеет точно ту же форму `(B, C, H, W)`",
                    "sample_cases": [
                        {"input": "MiniResNetBlock(8) на x формы (2, 8, 12, 12)", "output": "тензор формы (2, 8, 12, 12), все значения >= 0", "explanation": "padding=1 сохраняет H и W, ReLU обнуляет отрицательные"},
                        {"input": "Нулевые веса свёртки, x=ones(1, 4, 6, 6)", "output": "выход равен x (ones)", "explanation": "Skip-связь + x пропускает вход без искажения"},
                    ],
                    "starter_code": (
                        "import torch\n"
                        "import torch.nn as nn\n\n"
                        "class MiniResNetBlock(nn.Module):\n"
                        "    def __init__(self, channels: int):\n"
                        "        super().__init__()\n"
                        "        # TODO\n\n"
                        "    def forward(self, x: torch.Tensor) -> torch.Tensor:\n"
                        "        # TODO\n"
                        "        pass\n"
                    ),
                    "solution_code": (
                        "import torch\n"
                        "import torch.nn as nn\n\n"
                        "class MiniResNetBlock(nn.Module):\n"
                        "    def __init__(self, channels: int):\n"
                        "        super().__init__()\n"
                        "        self.conv1 = nn.Conv2d(channels, channels, kernel_size=3, padding=1, bias=False)\n"
                        "        self.bn1 = nn.BatchNorm2d(channels)\n"
                        "        self.conv2 = nn.Conv2d(channels, channels, kernel_size=3, padding=1, bias=False)\n"
                        "        self.bn2 = nn.BatchNorm2d(channels)\n"
                        "        self.relu = nn.ReLU()\n\n"
                        "    def forward(self, x: torch.Tensor) -> torch.Tensor:\n"
                        "        out = self.relu(self.bn1(self.conv1(x)))\n"
                        "        out = self.bn2(self.conv2(out))\n"
                        "        return self.relu(out + x)\n"
                    ),
                    "solution_explanation": (
                        "Skip-связь `out + x` создаёт прямой путь для градиентов через десятки слоёв, решая проблему затухания."
                    ),
                    "hints": [
                        "Используйте `padding=1` при `kernel_size=3`, чтобы сохранить `H` и `W`.",
                        "Прибавляйте исходный `x` перед финальной функцией активации `self.relu(out + x)`.",
                    ],
                    "public_tests": (
                        "import torch\n"
                        "blk = MiniResNetBlock(8)\n"
                        "x = torch.randn(2, 8, 12, 12)\n"
                        "y = blk(x)\n"
                        "assert tuple(y.shape) == (2, 8, 12, 12) and (y >= 0).all()\n"
                    ),
                    "hidden_tests": (
                        "import torch\n"
                        "blk = MiniResNetBlock(4)\n"
                        "with torch.no_grad():\n"
                        "    for p in blk.parameters(): p.zero_()\n"
                        "blk.eval()\n"
                        "x = torch.ones(1, 4, 6, 6)\n"
                        "assert torch.allclose(blk(x), x), 'При нулевых весах skip-связь должна пропустить x!'\n"
                    ),
                },
                {
                    "id": "m06_c6",
                    "type": "code",
                    "title": "Линейный автокодировщик и дисконтированные награды RL",
                    "prompt": (
                        "Реализуйте две функции по главам 15 и 16 книги О. Жерона:\n"
                        "1) `class AutoEncoder(nn.Module)` с `encoder = nn.Linear(in_dim, latent_dim)` и `decoder = nn.Linear(latent_dim, in_dim)`, "
                        "где `forward(x)` возвращает кортеж `(reconstructed, latent)`.\n"
                        "2) `discount_rewards(rewards: list[float], gamma: float = 0.95) -> list[float]`, считающую дисконтированные суммарные награды с конца эпизода: "
                        "$R_t = r_t + \\gamma R_{t+1}$ (округлите элементы до 4 знаков)."
                    ),
                    "input_description": (
                        "- `AutoEncoder(in_dim, latent_dim)` принимает тензор `(B, in_dim)`.\n"
                        "- `discount_rewards(rewards, gamma)` принимает список чисел `rewards` и коэффициент дисконтирования `gamma`."
                    ),
                    "output_description": (
                        "- `AutoEncoder.forward(x)` возвращает кортеж `(reconstructed: (B, in_dim), latent: (B, latent_dim))`.\n"
                        "- `discount_rewards` возвращает список `list[float]` той же длины (значения округлены до 4 знаков)."
                    ),
                    "expected_example": "`discount_rewards([10, 0, -50], 0.8) -> [-22.0, -40.0, -50.0]` (точный пример из Гл. 16 Жерона, PDF 568!)",
                    "sample_cases": [
                        {"input": "AutoEncoder(10, 3) на x (4, 10)", "output": "recon.shape=(4, 10), z.shape=(4, 3)", "explanation": "Сжатие до 3 признаков и восстановление обратно до 10"},
                        {"input": "discount_rewards([10, 0, -50], gamma=0.8)", "output": "[-22.0, -40.0, -50.0]", "explanation": "R2=-50; R1=0+0.8*(-50)=-40; R0=10+0.8*(-40)=-22"},
                    ],
                    "starter_code": (
                        "import torch\n"
                        "import torch.nn as nn\n\n"
                        "class AutoEncoder(nn.Module):\n"
                        "    def __init__(self, in_dim: int, latent_dim: int):\n"
                        "        super().__init__()\n"
                        "        # TODO\n\n"
                        "    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:\n"
                        "        # TODO\n"
                        "        pass\n\n"
                        "def discount_rewards(rewards: list[float], gamma: float = 0.95) -> list[float]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import torch\n"
                        "import torch.nn as nn\n\n"
                        "class AutoEncoder(nn.Module):\n"
                        "    def __init__(self, in_dim: int, latent_dim: int):\n"
                        "        super().__init__()\n"
                        "        self.encoder = nn.Linear(in_dim, latent_dim)\n"
                        "        self.decoder = nn.Linear(latent_dim, in_dim)\n\n"
                        "    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:\n"
                        "        z = self.encoder(x)\n"
                        "        recon = self.decoder(z)\n"
                        "        return recon, z\n\n"
                        "def discount_rewards(rewards: list[float], gamma: float = 0.95) -> list[float]:\n"
                        "    out = [0.0] * len(rewards)\n"
                        "    running = 0.0\n"
                        "    for i in range(len(rewards) - 1, -1, -1):\n"
                        "        running = rewards[i] + gamma * running\n"
                        "        out[i] = round(float(running), 4)\n"
                        "    return out\n"
                    ),
                    "solution_explanation": (
                        "Обратный проход по наградам за $O(T)$ вычисляет вклад каждого действия в будущий итог эпизода (проблема credit assignment из Гл. 16)."
                    ),
                    "hints": [
                        "В `AutoEncoder.forward` сначала `z = self.encoder(x)`, затем `recon = self.decoder(z)`.",
                        "В `discount_rewards` идите с последнего индекса `len(rewards) - 1` до `0`.",
                    ],
                    "public_tests": (
                        "import torch\n"
                        "ae = AutoEncoder(10, 3)\n"
                        "recon, z = ae(torch.randn(4, 10))\n"
                        "assert tuple(recon.shape) == (4, 10) and tuple(z.shape) == (4, 3)\n"
                        "assert discount_rewards([10, 0, -50], 0.8) == [-22.0, -40.0, -50.0]\n"
                    ),
                    "hidden_tests": (
                        "assert discount_rewards([1, 1, 1], 0.5) == [1.75, 1.5, 1.0]\n"
                        "assert discount_rewards([], 0.9) == []\n"
                    ),
                },
                {
                    "id": "m06_q2",
                    "type": "quiz",
                    "quiz_kind": "choice",
                    "question": "Зачем в обучении глубоких сетей вызывать `model.eval()` перед валидацией и инференсом?",
                    "code_snippet": None,
                    "options": [
                        "Чтобы отключить `Dropout` и переключить `BatchNorm` на накопленные статистики, сделав прогнозы стабильными",
                        "Чтобы автоматически обнулить веса последнего слоя",
                        "Чтобы `PyTorch` автоматически включил градиенты для всех параметров",
                        "Это необязательно: `model.eval()` влияет только на вывод `print(model)`",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "Во время обучения `Dropout` случайно выключает нейроны, а `BatchNorm` использует статистики текущего батча. "
                        "Без `model.eval()` прогнозы на валидации будут случайными и нестабильными (особенно на батче из 1 элемента)."
                    ),
                },
            ],
        },
        {
            "id": "m06_l04",
            "title": "6.4 Мини-проект PyTorch: обучение и валидация нейросетевого классификатора",
            "subtitle": "Мини-проект: полный цикл train/val, ранняя остановка, оценка качества и сохранение лучшего чекпоинта",
            "duration_min": 40,
            "is_advanced": False,
            "prerequisites": ["m06_l01", "m06_l02", "m06_l03"],
            "edu_llm_mode": False,
            "goal": (
                "Собрать воспроизводимый PyTorch-пайплайн с разделением train/val, обучением MLP с `Adam`, "
                "отслеживанием лучшей валидационной метрики и сохранением лучшего чекпоинта на диск."
            ),
            "sources": [
                "Жерон, «Прикладное машинное обучение...»: Гл. 10–11 (раннее прекращение, PDF 389–390), Приложение Б",
                "Официальная документация PyTorch (`torch==2.15.0`)",
            ],
            "glossary": [
                {"term": "Чекпоинт лучшей модели", "definition": "Сохранение `state_dict` в момент минимального `val_loss` (или максимального `val_acc`), чтобы не потерять лучшее состояние при переобучении на поздних эпохах."},
            ],
            "theory_sections": [
                {
                    "heading": "Критерии готовности мини-проекта PyTorch",
                    "body": (
                        "В мини-проекте вы реализуете классификатор на нелинейно разделимых данных (`make_moons` из `scikit-learn`) "
                        "с воспроизводимым `torch.manual_seed(42)`, явным циклом `train` / `eval`, подсчётом точности на валидации "
                        "и сохранением лучшего `state_dict` на диск."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Шаблон функции оценки точности модели на валидационном DataLoader",
                    "input_data": "Число примеров (10) и размер батча (5) построчно",
                    "stdin": "10\n5\n",
                    "code": (
                        "import torch  # подключаем PyTorch\n"
                        "import torch.nn as nn  # модуль нейросетевых слоёв\n"
                        "from torch.utils.data import TensorDataset, DataLoader  # датасет и загрузчик батчей\n\n"
                        "def eval_accuracy(model: nn.Module, loader: DataLoader) -> float:  # функция оценки точности\n"
                        "    model.eval()  # переводим модель в режим валидации (выключаем Dropout/BatchNorm)\n"
                        "    correct, total = 0, 0  # счётчики верных предсказаний и всех примеров\n"
                        "    with torch.no_grad():  # отключаем запись графа градиентов для экономии памяти\n"
                        "        for xb, yb in loader:  # перебираем валидационные батчи\n"
                        "            preds = model(xb).argmax(dim=1)  # выбираем класс с наибольшим логитом\n"
                        "            correct += int((preds == yb).sum().item())  # добавляем число совпадений\n"
                        "            total += len(yb)  # увеличиваем общее число примеров\n"
                        "    return round(correct / max(total, 1), 4)  # возвращаем округлённую точность\n\n"
                        "n_samples = int(input())  # ввод числа примеров в выборке\n"
                        "batch_size = int(input())  # ввод размера мини-батча\n"
                        "torch.manual_seed(0)  # фиксируем seed для воспроизводимости\n"
                        "m = nn.Linear(2, 2)  # линейный классификатор на 2 признака и 2 класса\n"
                        "dl = DataLoader(TensorDataset(torch.randn(n_samples, 2), torch.zeros(n_samples, dtype=torch.long)), batch_size=batch_size)  # собираем DataLoader\n"
                        "print('Eval acc:', eval_accuracy(m, dl))  # выводим итоговую точность на валидации\n"
                    ),
                    "expected_output": "Eval acc: 0.4",
                    "line_breakdown": [
                        "`model.eval()` + `torch.no_grad()` — обязательная пара для валидации.",
                        "`argmax(dim=1)` выбирает индекс класса с максимальным логитом.",
                    ],
                },
            ],
            "summary": (
                "Завершите мини-проект PyTorch — дальше переходим к русскоязычному NLP (`Natasha`) и `Transformers`!"
            ),
            "tasks": [
                {
                    "id": "m06_c7",
                    "type": "code",
                    "title": "Мини-проект PyTorch (часть 1): обучение MLP на нелинейных данных с чекпоинтом",
                    "prompt": (
                        "Реализуйте функцию `train_moons_classifier(ckpt_path: str, epochs: int = 80) -> dict`:\n"
                        "1) зафиксируйте `torch.manual_seed(42)` и сгенерируйте данные `X, y = make_moons(n_samples=240, noise=0.15, random_state=42)`;\n"
                        "2) разделите на train/val (`test_size=0.25, random_state=42, stratify=y`), создайте `DataLoader` (batch_size=32);\n"
                        "3) соберите `MLP`: `Linear(2, 16) -> ReLU -> Linear(16, 16) -> ReLU -> Linear(16, 2)` и `Adam(lr=0.03)`, `CrossEntropyLoss()`;\n"
                        "4) обучите `epochs` эпох, сохраняя `state_dict` в `ckpt_path`, когда `val_acc` улучшается;\n"
                        "5) верните `{'best_val_acc': round(best_acc, 4), 'final_train_loss': round(last_loss, 4), 'ckpt_path': ckpt_path}`."
                    ),
                    "input_description": (
                        "- `ckpt_path` (`str`): путь файла для сохранения лучшего `state_dict`.\n"
                        "- `epochs` (`int`, по умолчанию `80`): число эпох обучения."
                    ),
                    "output_description": (
                        "- Сохраняет `ckpt_path` на диск и возвращает словарь `{'best_val_acc': float, 'final_train_loss': float, 'ckpt_path': str}` "
                        "с `best_val_acc >= 0.90` и `final_train_loss < 0.35`."
                    ),
                    "expected_example": "`best_val_acc >= 0.90`, файл чекпоинта сохранён",
                    "sample_cases": [
                        {"input": "ckpt_path='moons_best.pt', epochs=80", "output": "best_val_acc >= 0.90, final_train_loss < 0.35", "explanation": "MLP с двумя скрытыми слоями уверенно разделяет две дуги make_moons"},
                        {"input": "torch.load('moons_best.pt', weights_only=True)", "output": "словарь state_dict из 6 тензоров (3 weight + 3 bias)", "explanation": "Сохранён именно словарь весов, пригодный для инференса"},
                    ],
                    "starter_code": (
                        "import torch\n"
                        "import torch.nn as nn\n"
                        "from torch.utils.data import TensorDataset, DataLoader\n"
                        "from sklearn.datasets import make_moons\n"
                        "from sklearn.model_selection import train_test_split\n\n"
                        "def train_moons_classifier(ckpt_path: str, epochs: int = 80) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import torch\n"
                        "import torch.nn as nn\n"
                        "from torch.utils.data import TensorDataset, DataLoader\n"
                        "from sklearn.datasets import make_moons\n"
                        "from sklearn.model_selection import train_test_split\n\n"
                        "def train_moons_classifier(ckpt_path: str, epochs: int = 80) -> dict:\n"
                        "    torch.manual_seed(42)\n"
                        "    X, y = make_moons(n_samples=240, noise=0.15, random_state=42)\n"
                        "    X_tr, X_va, y_tr, y_va = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)\n"
                        "    tr_loader = DataLoader(TensorDataset(torch.tensor(X_tr, dtype=torch.float32), torch.tensor(y_tr, dtype=torch.long)), batch_size=32, shuffle=True)\n"
                        "    X_va_t = torch.tensor(X_va, dtype=torch.float32)\n"
                        "    y_va_t = torch.tensor(y_va, dtype=torch.long)\n\n"
                        "    model = nn.Sequential(nn.Linear(2, 16), nn.ReLU(), nn.Linear(16, 16), nn.ReLU(), nn.Linear(16, 2))\n"
                        "    opt = torch.optim.Adam(model.parameters(), lr=0.03)\n"
                        "    loss_fn = nn.CrossEntropyLoss()\n"
                        "    best_acc = -1.0\n"
                        "    last_loss = 0.0\n"
                        "    for _ in range(epochs):\n"
                        "        model.train()\n"
                        "        for xb, yb in tr_loader:\n"
                        "            opt.zero_grad()\n"
                        "            loss = loss_fn(model(xb), yb)\n"
                        "            loss.backward()\n"
                        "            opt.step()\n"
                        "            last_loss = float(loss.item())\n"
                        "        model.eval()\n"
                        "        with torch.no_grad():\n"
                        "            acc = float((model(X_va_t).argmax(dim=1) == y_va_t).float().mean().item())\n"
                        "        if acc > best_acc:\n"
                        "            best_acc = acc\n"
                        "            torch.save(model.state_dict(), ckpt_path)\n"
                        "    return {'best_val_acc': round(best_acc, 4), 'final_train_loss': round(last_loss, 4), 'ckpt_path': ckpt_path}\n"
                    ),
                    "solution_explanation": (
                        "Два скрытых слоя с `ReLU` и `Adam` быстро выучивают изогнутую границу `make_moons` с точностью выше 92% за 80 эпох."
                    ),
                    "hints": [
                        "Используйте `TensorDataset` и `DataLoader(..., batch_size=32, shuffle=True)`.",
                        "На каждой эпохе проверяйте `val_acc` под `model.eval()` и `torch.no_grad()`.",
                        "Сохраняйте `torch.save(model.state_dict(), ckpt_path)` при `acc > best_acc`.",
                    ],
                    "public_tests": (
                        "import os\n"
                        "res = train_moons_classifier('moons_best.pt', epochs=80)\n"
                        "assert res['best_val_acc'] >= 0.90 and os.path.exists('moons_best.pt')\n"
                    ),
                    "hidden_tests": (
                        "import torch\n"
                        "sd = torch.load('moons_best.pt', weights_only=True)\n"
                        "assert len(sd) >= 6 and res['final_train_loss'] < 0.35\n"
                    ),
                },
                {
                    "id": "m06_c8",
                    "type": "code",
                    "title": "Мини-проект PyTorch (часть 2): инференс из сохранённого чекпоинта",
                    "prompt": (
                        "Напишите функцию `predict_from_checkpoint(ckpt_path: str, points: list[list[float]]) -> list[tuple[int, float]]`, которая:\n"
                        "1) восстанавливает архитектуру `nn.Sequential(nn.Linear(2, 16), nn.ReLU(), nn.Linear(16, 16), nn.ReLU(), nn.Linear(16, 2))` и загружает `ckpt_path`;\n"
                        "2) в режиме `eval()` и `no_grad()` вычисляет вероятности через `torch.softmax(logits, dim=1)`;\n"
                        "3) для каждой точки возвращает кортеж `(predicted_class: int, round(confidence: float, 4))`."
                    ),
                    "input_description": (
                        "- `ckpt_path` (`str`): путь к сохранённому файлу `state_dict`.\n"
                        "- `points` (`list[list[float]]`): список 2D-координат точек, например `[[0.0, 0.5], [1.0, -0.5]]`."
                    ),
                    "output_description": (
                        "- Список `list[tuple[int, float]]` длины `len(points)`: для каждой точки `(predicted_class, confidence)`, "
                        "где `predicted_class in (0, 1)`, а `confidence` (`0.5..1.0`) округлена до 4 знаков."
                    ),
                    "expected_example": "`[(0, 0.98), (1, 0.99)]`",
                    "sample_cases": [
                        {"input": "ckpt_path, points=[[0.0, 0.5], [1.0, -0.5]]", "output": "[(class_0, conf_0), (class_1, conf_1)] (длина 2)", "explanation": "softmax превращает логиты в вероятности классов"},
                        {"input": "ckpt_path, points=[[0.2, 0.1]]", "output": "[(int, float)] (длина 1)", "explanation": "Корректная работа на батче из 1 точки"},
                    ],
                    "starter_code": (
                        "import torch\n"
                        "import torch.nn as nn\n\n"
                        "def predict_from_checkpoint(ckpt_path: str, points: list[list[float]]) -> list[tuple[int, float]]:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import torch\n"
                        "import torch.nn as nn\n\n"
                        "def predict_from_checkpoint(ckpt_path: str, points: list[list[float]]) -> list[tuple[int, float]]:\n"
                        "    model = nn.Sequential(nn.Linear(2, 16), nn.ReLU(), nn.Linear(16, 16), nn.ReLU(), nn.Linear(16, 2))\n"
                        "    model.load_state_dict(torch.load(ckpt_path, weights_only=True))\n"
                        "    model.eval()\n"
                        "    x = torch.tensor(points, dtype=torch.float32)\n"
                        "    with torch.no_grad():\n"
                        "        probs = torch.softmax(model(x), dim=1)\n"
                        "        confs, preds = probs.max(dim=1)\n"
                        "    return [(int(c.item()), round(float(p.item()), 4)) for c, p in zip(preds, confs)]\n"
                    ),
                    "solution_explanation": (
                        "`torch.softmax(..., dim=1)` переводит сырые логиты в вероятности, суммирующиеся к 1.0 для каждой точки."
                    ),
                    "hints": [
                        "Создайте точно такую же `nn.Sequential(...)` и вызовите `load_state_dict(torch.load(ckpt_path, weights_only=True))`.",
                        "Примените `probs = torch.softmax(model(x), dim=1)` и `probs.max(dim=1)`.",
                    ],
                    "public_tests": (
                        "import torch, torch.nn as nn\n"
                        "torch.manual_seed(42)\n"
                        "m = nn.Sequential(nn.Linear(2, 16), nn.ReLU(), nn.Linear(16, 16), nn.ReLU(), nn.Linear(16, 2))\n"
                        "torch.save(m.state_dict(), 'tmp_pred_ckpt.pt')\n"
                        "out = predict_from_checkpoint('tmp_pred_ckpt.pt', [[0.0, 0.5], [1.0, -0.5]])\n"
                        "assert len(out) == 2 and all(c in (0, 1) and 0.5 <= p <= 1.0 for c, p in out)\n"
                    ),
                    "hidden_tests": (
                        "out2 = predict_from_checkpoint('tmp_pred_ckpt.pt', [[0.2, 0.1]])\n"
                        "assert len(out2) == 1 and isinstance(out2[0][0], int) and isinstance(out2[0][1], float)\n"
                    ),
                },
            ],
        },
    ],
}
