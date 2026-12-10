"""Модуль 10: Агентные графы на LangGraph (состояние, узлы, ветвления, checkpointer и Human-in-the-Loop)."""

from __future__ import annotations

MODULE = {
    "id": "m10",
    "order": 10,
    "title": "Агентные графы на LangGraph",
    "short_title": "LangGraph",
    "description": (
        "Оркестрация многошаговых LLM-сценариев на langgraph==1.2.25: типизированное состояние (TypedDict), "
        "узлы и рёбра, условные ветвления, сохранение состояния через MemorySaver (checkpointer) "
        "и сценарии с участием человека (Human-in-the-Loop)."
    ),
    "badge": "Агенты и графы",
    "prerequisites": ["m03", "m09"],
    "library_versions": ["langgraph==1.2.25", "langgraph-checkpoint==4.3.2", "langchain-core==1.9.2"],
    "lessons": [
        {
            "id": "m10_l01",
            "title": "10.1 Состояние, узлы, переходы и условные ветвления",
            "subtitle": "StateGraph, TypedDict, add_node, add_edge и add_conditional_edges",
            "duration_min": 30,
            "is_advanced": False,
            "prerequisites": ["m09_l02"],
            "edu_llm_mode": True,
            "goal": (
                "Проектировать предсказуемые графы состояний в `LangGraph`: определять схему состояния, "
                "писать чистые узлы-функции и маршрутизировать запросы по условным рёбрам."
            ),
            "sources": [
                "Рамальо, «Python. К вершинам мастерства»: Глава 15–16 (управление потоком и состояниями)",
                "Официальная документация `langgraph==1.2.25`: StateGraph, conditional edges",
            ],
            "glossary": [
                {"term": "StateGraph", "definition": "Граф вычислений LangGraph, где каждый узел принимает общий словарь состояния (`State`) и возвращает только обновлённые поля."},
                {"term": "Условное ребро (add_conditional_edges)", "definition": "Функция-маршрутизатор, которая по текущему состоянию решает, в какой узел перейти дальше (например, автоответ или эскалация)."},
            ],
            "theory_sections": [
                {
                    "heading": "Зачем LangGraph, если уже есть цепочки LangChain?",
                    "body": (
                        "Линейная цепочка `A | B | C` хороша для прямого RAG, но в реальных приложениях нужны **ветвления, циклы перепроверки и паузы** "
                        "(например: найти документы -> проверить релевантность -> если риск высокий, перевести на человека; если ответ пуст — переформулировать запрос).\n\n"
                        "**Правило чистого узла:** узел `def my_node(state: AgentState) -> dict:` не мутирует вход на месте, а возвращает словарь-дельту `{'answer': ...}`, "
                        "которую `LangGraph` сливает с общим состоянием."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Минимальный пример: граф маршрутизации обращений (автоответ vs оператор)",
                    "input_data": "Текст обращения клиента через input()",
                    "stdin": "Возврат 75000 руб\n",
                    "code": (
                        "from typing import TypedDict  # типизированный словарь для описания состояния графа\n"
                        "from langgraph.graph import StateGraph, START, END  # конструктор графа и маркеры начала/конца\n\n"
                        "class SupportState(TypedDict):  # схема общего состояния графа поддержки\n"
                        "    query: str  # текст обращения клиента\n"
                        "    risk_high: bool  # признак высокого риска (нужен оператор)\n"
                        "    reply: str  # итоговый ответ клиенту\n\n"
                        "def classify(state: SupportState) -> dict:  # узел оценки риска по тексту обращения\n"
                        "    high = any(w in state['query'].lower() for w in ('75000', 'утечк', 'паспорт'))  # проверка стоп-слов\n"
                        "    return {'risk_high': high}  # возвращаем обновлённое поле состояния\n\n"
                        "def auto_reply(state: SupportState) -> dict:  # узел автоматического ответа\n"
                        "    return {'reply': 'Автоответ по базе знаний.'}  # формируем автоответ\n\n"
                        "def escalate(state: SupportState) -> dict:  # узел эскалации на оператора\n"
                        "    return {'reply': 'Переведено на оператора второй линии.'}  # формируем уведомление\n\n"
                        "g = StateGraph(SupportState)  # инициализируем граф со схемой SupportState\n"
                        "g.add_node('classify', classify)  # регистрируем узел классификации\n"
                        "g.add_node('auto', auto_reply)  # регистрируем узел автоответа\n"
                        "g.add_node('escalate', escalate)  # регистрируем узел эскалации\n"
                        "g.add_edge(START, 'classify')  # вход в граф ведёт в classify\n"
                        "g.add_conditional_edges('classify', lambda s: 'escalate' if s['risk_high'] else 'auto', {'escalate': 'escalate', 'auto': 'auto'})  # ветвление по флагу риска\n"
                        "g.add_edge('auto', END)  # завершаем граф после автоответа\n"
                        "g.add_edge('escalate', END)  # завершаем граф после эскалации\n"
                        "app = g.compile()  # компилируем граф в исполняемый объект\n"
                        "user_query = input()  # ввод текста обращения клиента\n"
                        "print(app.invoke({'query': user_query, 'risk_high': False, 'reply': ''})['reply'])  # запускаем граф и выводим ответ\n"
                    ),
                    "expected_output": "Переведено на оператора второй линии.",
                    "line_breakdown": [
                        "`StateGraph(SupportState)` проверяет структуру состояния графа.",
                        "`add_conditional_edges` направляет поток на основе флага `risk_high`.",
                    ],
                },
            ],
            "summary": (
                "Вы собрали первый граф с условным ветвлением. Закрепите навыки на двух задачах!"
            ),
            "tasks": [
                {
                    "id": "m10_c1",
                    "type": "code",
                    "title": "Граф классификации и маршрутизации тикета",
                    "prompt": (
                        "Напишите функцию `build_router_graph()`, возвращающую скомпилированный `StateGraph` для состояния "
                        "`TypedDict` с ключами `query: str`, `route: str`, `answer: str`:\n"
                        "- узел `'router'`: ставит `route = 'escalate'`, если в `query.lower()` есть `'утечк'` или `'50000'` или `'60000'`, иначе `route = 'kb'`;\n"
                        "- условное ребро ведёт в `'handle_escalate'` (`answer = 'ESCALATED: ' + query`) или `'handle_kb'` (`answer = 'KB_OK: ' + query`);\n"
                        "- оба конечных узла ведут в `END`."
                    ),
                    "input_description": (
                        "- `app = build_router_graph()` вызывается через `app.invoke({'query': str, 'route': '', 'answer': ''})`."
                    ),
                    "output_description": (
                        "- Итоговый словарь состояния:\n"
                        "  - если в `query` есть `'утечк'`, `'50000'` или `'60000'` → `route == 'escalate'`, `answer == 'ESCALATED: ' + query`;\n"
                        "  - иначе → `route == 'kb'`, `answer == 'KB_OK: ' + query`."
                    ),
                    "expected_example": "Для `'Возврат 60000'` -> `route == 'escalate'`, `answer.startswith('ESCALATED:')`",
                    "sample_cases": [
                        {"input": "{'query': 'Возврат 60000 рублей', 'route': '', 'answer': ''}", "output": "route='escalate', answer='ESCALATED: Возврат 60000 рублей'", "explanation": "Ключевое число 60000 переводит запрос в ветку эскалации"},
                        {"input": "{'query': 'Тариф доставки', 'route': '', 'answer': ''}", "output": "route='kb', answer='KB_OK: Тариф доставки'", "explanation": "Обычный запрос уходит в базу знаний"},
                    ],
                    "starter_code": (
                        "from typing import TypedDict\n"
                        "from langgraph.graph import StateGraph, START, END\n\n"
                        "class RouterState(TypedDict):\n"
                        "    query: str\n"
                        "    route: str\n"
                        "    answer: str\n\n"
                        "def build_router_graph():\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from typing import TypedDict\n"
                        "from langgraph.graph import StateGraph, START, END\n\n"
                        "class RouterState(TypedDict):\n"
                        "    query: str\n"
                        "    route: str\n"
                        "    answer: str\n\n"
                        "def build_router_graph():\n"
                        "    def router(state: RouterState) -> dict:\n"
                        "        low = state['query'].lower()\n"
                        "        is_esc = any(k in low for k in ('утечк', '50000', '60000'))\n"
                        "        return {'route': 'escalate' if is_esc else 'kb'}\n\n"
                        "    def handle_escalate(state: RouterState) -> dict:\n"
                        "        return {'answer': 'ESCALATED: ' + state['query']}\n\n"
                        "    def handle_kb(state: RouterState) -> dict:\n"
                        "        return {'answer': 'KB_OK: ' + state['query']}\n\n"
                        "    g = StateGraph(RouterState)\n"
                        "    g.add_node('router', router)\n"
                        "    g.add_node('handle_escalate', handle_escalate)\n"
                        "    g.add_node('handle_kb', handle_kb)\n"
                        "    g.add_edge(START, 'router')\n"
                        "    g.add_conditional_edges(\n"
                        "        'router',\n"
                        "        lambda s: s['route'],\n"
                        "        {'escalate': 'handle_escalate', 'kb': 'handle_kb'},\n"
                        "    )\n"
                        "    g.add_edge('handle_escalate', END)\n"
                        "    g.add_edge('handle_kb', END)\n"
                        "    return g.compile()\n"
                    ),
                    "solution_explanation": (
                        "Чёткое разделение узла решения (`router`) и узлов действия (`handle_escalate`, `handle_kb`) упрощает тестирование и логирование маршрутов."
                    ),
                    "hints": [
                        "Определите 3 функции-узла и зарегистрируйте их через `g.add_node(...)`.",
                        "Передайте `lambda s: s['route']` и словарь соответствий в `g.add_conditional_edges`.",
                    ],
                    "public_tests": (
                        "app = build_router_graph()\n"
                        "r1 = app.invoke({'query': 'Возврат 60000 рублей', 'route': '', 'answer': ''})\n"
                        "r2 = app.invoke({'query': 'Тариф доставки', 'route': '', 'answer': ''})\n"
                        "assert r1['route'] == 'escalate' and r1['answer'].startswith('ESCALATED:')\n"
                        "assert r2['route'] == 'kb' and r2['answer'].startswith('KB_OK:')\n"
                    ),
                    "hidden_tests": (
                        "app = build_router_graph()\n"
                        "r3 = app.invoke({'query': 'Сообщаю об утечке данных', 'route': '', 'answer': ''})\n"
                        "assert r3['route'] == 'escalate'\n"
                    ),
                },
                {
                    "id": "m10_c2",
                    "type": "code",
                    "title": "Граф с циклом переформулировки и ограничением числа попыток",
                    "prompt": (
                        "Напишите `build_retry_graph()`, собирающий `StateGraph` для `RetryState(TypedDict)` с полями "
                        "`query: str`, `attempts: int`, `found: bool`, `answer: str`:\n"
                        "- узел `'search'`: увеличивает `attempts` на 1; если `'сдэк'` в `query.lower()` ИЛИ `attempts + 1 >= 2`, ставит `found = True`, иначе `found = False`;\n"
                        "- узел `'rewrite'`: добавляет `' СДЭК'` к `query`;\n"
                        "- условное ребро после `'search'`: если `found` или `attempts >= 3` -> `'finish'`, иначе -> `'rewrite'` (а из `'rewrite'` обратно в `'search'`);\n"
                        "- узел `'finish'`: записывает `answer = f'ok:{attempts}'` и ведёт в `END`."
                    ),
                    "input_description": (
                        "- Начальное состояние `{'query': str, 'attempts': 0, 'found': False, 'answer': ''}`."
                    ),
                    "output_description": (
                        "- Итоговое состояние с заполненными `attempts`, обновлённым `query` (если был переход в `rewrite`) и `answer == f'ok:{attempts}'`."
                    ),
                    "expected_example": "Запрос `'доставка'` проходит 2 попытки (`rewrite` -> `search`) и завершается с `answer == 'ok:2'`",
                    "sample_cases": [
                        {"input": "{'query': 'доставка', 'attempts': 0, 'found': False, 'answer': ''}", "output": "attempts=2, query='доставка СДЭК', answer='ok:2'", "explanation": "На 1-й попытке 'сдэк' не было → rewrite добавил ' СДЭК' → 2-я попытка успешна"},
                        {"input": "{'query': 'тариф СДЭК', 'attempts': 0, 'found': False, 'answer': ''}", "output": "attempts=1, answer='ok:1'", "explanation": "Сработало с первой попытки без цикла"},
                    ],
                    "starter_code": (
                        "from typing import TypedDict\n"
                        "from langgraph.graph import StateGraph, START, END\n\n"
                        "class RetryState(TypedDict):\n"
                        "    query: str\n"
                        "    attempts: int\n"
                        "    found: bool\n"
                        "    answer: str\n\n"
                        "def build_retry_graph():\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from typing import TypedDict\n"
                        "from langgraph.graph import StateGraph, START, END\n\n"
                        "class RetryState(TypedDict):\n"
                        "    query: str\n"
                        "    attempts: int\n"
                        "    found: bool\n"
                        "    answer: str\n\n"
                        "def build_retry_graph():\n"
                        "    def search(state: RetryState) -> dict:\n"
                        "        att = state['attempts'] + 1\n"
                        "        ok = ('сдэк' in state['query'].lower()) or (att >= 2)\n"
                        "        return {'attempts': att, 'found': ok}\n\n"
                        "    def rewrite(state: RetryState) -> dict:\n"
                        "        return {'query': state['query'] + ' СДЭК'}\n\n"
                        "    def finish(state: RetryState) -> dict:\n"
                        "        return {'answer': f\"ok:{state['attempts']}\"}\n\n"
                        "    g = StateGraph(RetryState)\n"
                        "    g.add_node('search', search)\n"
                        "    g.add_node('rewrite', rewrite)\n"
                        "    g.add_node('finish', finish)\n"
                        "    g.add_edge(START, 'search')\n"
                        "    g.add_conditional_edges(\n"
                        "        'search',\n"
                        "        lambda s: 'finish' if (s['found'] or s['attempts'] >= 3) else 'rewrite',\n"
                        "        {'finish': 'finish', 'rewrite': 'rewrite'},\n"
                        "    )\n"
                        "    g.add_edge('rewrite', 'search')\n"
                        "    g.add_edge('finish', END)\n"
                        "    return g.compile()\n"
                    ),
                    "solution_explanation": (
                        "Явный счётчик `attempts >= 3` в условии выхода защищает агентский граф от бесконечного цикла."
                    ),
                    "hints": [
                        "Соедините `rewrite -> search`, чтобы создать цикл повторного поиска.",
                        "Проверяйте `s['found'] or s['attempts'] >= 3` в маршрутизаторе после `search`.",
                    ],
                    "public_tests": (
                        "app = build_retry_graph()\n"
                        "r1 = app.invoke({'query': 'доставка', 'attempts': 0, 'found': False, 'answer': ''})\n"
                        "assert r1['attempts'] == 2 and r1['answer'] == 'ok:2' and 'СДЭК' in r1['query']\n"
                    ),
                    "hidden_tests": (
                        "app = build_retry_graph()\n"
                        "r2 = app.invoke({'query': 'тариф СДЭК', 'attempts': 0, 'found': False, 'answer': ''})\n"
                        "assert r2['attempts'] == 1 and r2['answer'] == 'ok:1'\n"
                    ),
                },
            ],
        },
        {
            "id": "m10_l02",
            "title": "10.2 Сохранение состояния (Checkpointer) и сценарии с участием человека",
            "subtitle": "MemorySaver, thread_id, interrupt_before и подтверждение действий оператором (HITL)",
            "duration_min": 35,
            "is_advanced": False,
            "prerequisites": ["m10_l01"],
            "edu_llm_mode": True,
            "goal": (
                "Сохранять историю диалога по `thread_id` с помощью `MemorySaver` и останавливать граф перед критическим действием "
                "для одобрения человеком (`interrupt_before` + `update_state` + возобновление)."
            ),
            "sources": [
                "Официальная документация `langgraph==1.2.25`: Persistence (`MemorySaver`), Human-in-the-Loop (`interrupt_before` / `update_state`)",
            ],
            "glossary": [
                {"term": "Checkpointer (MemorySaver)", "definition": "Хранилище снимков состояния графа после каждого узла с привязкой к `config={'configurable': {'thread_id': '...'}}`."},
                {"term": "Human-in-the-Loop (HITL)", "definition": "Пауза выполнения графа перед ответственным шагом (возврат денег, отправка письма), чтобы человек проверил, поправил состояние и разрешил продолжение."},
            ],
            "theory_sections": [
                {
                    "heading": "Как устроен Human-in-the-Loop в LangGraph 1.x",
                    "body": (
                        "При компиляции графа передаётся `checkpointer=MemorySaver()` и `interrupt_before=['execute_action']`:\n"
                        "1. Первый вызов `app.invoke(init_state, config)` выполняет подготовку черновика и **ставится на паузу** прямо перед `'execute_action'`.\n"
                        "2. Оператор инспектирует снимок через `app.get_state(config)` (поле `.next` показывает `('execute_action',)`).\n"
                        "3. Оператор вносит решение: `app.update_state(config, {'approved': True})`.\n"
                        "4. Возобновление графа с места остановки: `app.invoke(None, config)` — `None` означает «продолжить с сохранённого чекпоинта»!"
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: пауза перед отправкой ответа и одобрение оператором",
                    "input_data": "Строка 1: thread_id ('t-1'); строка 2: решение оператора ('да' или 'нет')",
                    "stdin": "t-1\nда\n",
                    "code": (
                        "from typing import TypedDict  # типизированный словарь для состояния графа\n"
                        "from langgraph.checkpoint.memory import MemorySaver  # чекпоинтер в оперативной памяти\n"
                        "from langgraph.graph import StateGraph, START, END  # конструктор графа LangGraph\n\n"
                        "class ApprovalState(TypedDict):  # схема состояния сценария с подтверждением\n"
                        "    draft: str  # подготовленный черновик действия\n"
                        "    approved: bool  # решение оператора (одобрено/нет)\n"
                        "    status: str  # текущий статус заявки\n\n"
                        "def prepare(s: ApprovalState) -> dict:  # узел подготовки черновика\n"
                        "    return {'draft': 'Одобрить возврат 60000 руб.', 'status': 'pending'}  # статус ожидания\n\n"
                        "def execute(s: ApprovalState) -> dict:  # критический узел выполнения действия\n"
                        "    return {'status': 'sent' if s['approved'] else 'rejected'}  # итог зависит от решения человека\n\n"
                        "g = StateGraph(ApprovalState)  # создаём граф состояний\n"
                        "g.add_node('prepare', prepare)  # добавляем узел подготовки\n"
                        "g.add_node('execute', execute)  # добавляем узел исполнения\n"
                        "g.add_edge(START, 'prepare')  # переход со старта к подготовке\n"
                        "g.add_edge('prepare', 'execute')  # переход к исполнению\n"
                        "g.add_edge('execute', END)  # завершение графа\n"
                        "app = g.compile(checkpointer=MemorySaver(), interrupt_before=['execute'])  # ставим паузу перед execute\n"
                        "thread_id = input()  # ввод идентификатора сессии (thread_id)\n"
                        "approved = input().strip().lower() == 'да'  # ввод решения оператора (да/нет)\n"
                        "cfg = {'configurable': {'thread_id': thread_id}}  # конфигурация привязки к чекпоинту\n"
                        "app.invoke({'draft': '', 'approved': False, 'status': ''}, cfg)  # запускаем граф до точки паузы\n"
                        "print('На паузе перед:', app.get_state(cfg).next)  # смотрим, перед каким узлом остановился граф\n"
                        "app.update_state(cfg, {'approved': approved})  # записываем решение оператора в состояние\n"
                        "final = app.invoke(None, cfg)  # возобновляем выполнение с сохранённого чекпоинта\n"
                        "print('Финал:', final['status'])  # выводим итоговый статус операции\n"
                    ),
                    "expected_output": "На паузе перед: ('execute',)\nФинал: sent",
                    "line_breakdown": [
                        "`interrupt_before=['execute']` остановил граф до выполнения необратимого действия.",
                        "`app.update_state` записал решение человека, а `app.invoke(None, cfg)` продолжил выполнение.",
                    ],
                },
            ],
            "summary": (
                "Вы освоили чекпоинты и сценарии с участием человека в `LangGraph`. Закрепите их практикой!"
            ),
            "tasks": [
                {
                    "id": "m10_c3",
                    "type": "code",
                    "title": "Граф с памятью диалога по thread_id (MemorySaver)",
                    "prompt": (
                        "Реализуйте `build_memory_graph()`, использующий `Annotated[list[str], operator.add]` в `ChatState` "
                        "для поля `messages` и `MemorySaver()` при компиляции. Узел `'echo'` добавляет к `messages` строку "
                        "`'bot:' + state['messages'][-1]`. После двух вызовов в одном `thread_id` история должна содержать все 4 сообщения."
                    ),
                    "input_description": (
                        "- Последовательные вызовы `app.invoke({'messages': [str]}, {'configurable': {'thread_id': str}})`."
                    ),
                    "output_description": (
                        "- Состояние `{'messages': list[str]}` с накопленной историей внутри одного `thread_id` и полной изоляцией разных `thread_id`."
                    ),
                    "expected_example": "После 2 вызовов в одном `thread_id` длина `messages` равна 4",
                    "sample_cases": [
                        {"input": "2 вызова в thread_id='u1': ['привет'], затем ['пока']", "output": "['привет', 'bot:привет', 'пока', 'bot:пока']", "explanation": "MemorySaver + operator.add дописывают историю диалога"},
                        {"input": "Разные thread_id='tA' и 'tB'", "output": "у 'tA' только ['a', 'bot:a'], у 'tB' только ['b', 'bot:b']", "explanation": "Состояния разных пользователей не смешиваются"},
                    ],
                    "starter_code": (
                        "import operator\n"
                        "from typing import Annotated, TypedDict\n"
                        "from langgraph.checkpoint.memory import MemorySaver\n"
                        "from langgraph.graph import StateGraph, START, END\n\n"
                        "class ChatState(TypedDict):\n"
                        "    messages: Annotated[list[str], operator.add]\n\n"
                        "def build_memory_graph():\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import operator\n"
                        "from typing import Annotated, TypedDict\n"
                        "from langgraph.checkpoint.memory import MemorySaver\n"
                        "from langgraph.graph import StateGraph, START, END\n\n"
                        "class ChatState(TypedDict):\n"
                        "    messages: Annotated[list[str], operator.add]\n\n"
                        "def build_memory_graph():\n"
                        "    def echo(state: ChatState) -> dict:\n"
                        "        return {'messages': ['bot:' + state['messages'][-1]]}\n\n"
                        "    g = StateGraph(ChatState)\n"
                        "    g.add_node('echo', echo)\n"
                        "    g.add_edge(START, 'echo')\n"
                        "    g.add_edge('echo', END)\n"
                        "    return g.compile(checkpointer=MemorySaver())\n"
                    ),
                    "solution_explanation": (
                        "Редьюсер `Annotated[list[str], operator.add]` дописывает новые сообщения в список состояния, а `MemorySaver` сохраняет их между вызовами по `thread_id`."
                    ),
                    "hints": [
                        "Узел `echo` возвращает `{'messages': ['bot:' + state['messages'][-1]]}`.",
                        "Скомпилируйте граф с `checkpointer=MemorySaver()`.",
                    ],
                    "public_tests": (
                        "app = build_memory_graph()\n"
                        "cfg = {'configurable': {'thread_id': 'u1'}}\n"
                        "app.invoke({'messages': ['привет']}, cfg)\n"
                        "res = app.invoke({'messages': ['пока']}, cfg)\n"
                        "assert res['messages'] == ['привет', 'bot:привет', 'пока', 'bot:пока']\n"
                    ),
                    "hidden_tests": (
                        "app = build_memory_graph()\n"
                        "r_a = app.invoke({'messages': ['a']}, {'configurable': {'thread_id': 'tA'}})\n"
                        "r_b = app.invoke({'messages': ['b']}, {'configurable': {'thread_id': 'tB'}})\n"
                        "assert r_a['messages'] == ['a', 'bot:a'] and r_b['messages'] == ['b', 'bot:b']\n"
                    ),
                },
                {
                    "id": "m10_c4",
                    "type": "code",
                    "title": "Сценарий Human-in-the-Loop с одобрением и отклонением",
                    "prompt": (
                        "Напишите функцию `run_hitl_workflow(amount: int, human_approve: bool) -> dict`, которая:\n"
                        "1) строит `StateGraph` (`amount: int`, `approved: bool`, `result: str`) с узлами `'draft'` (ставит `result='draft_ready'`) "
                        "и `'payout'` (ставит `result='PAID'` если `approved` иначе `'CANCELLED'`), компилирует с `MemorySaver()` и `interrupt_before=['payout']`;\n"
                        "2) запускает первый шаг с `thread_id='hitl-1'`, фиксирует `paused_before = list(app.get_state(cfg).next)`;\n"
                        "3) вызывает `app.update_state(cfg, {'approved': human_approve})` и возобновляет через `app.invoke(None, cfg)`;\n"
                        "4) возвращает `{'paused_before': paused_before, 'final_result': final['result']}`."
                    ),
                    "input_description": (
                        "- `amount` (`int`): сумма выплаты.\n"
                        "- `human_approve` (`bool`): решение оператора на паузе перед узлом `'payout'` (`True` — одобрить, `False` — отклонить)."
                    ),
                    "output_description": (
                        "- Словарь `{'paused_before': ['payout'], 'final_result': 'PAID' | 'CANCELLED'}`."
                    ),
                    "expected_example": "`run_hitl_workflow(60000, True) -> {'paused_before': ['payout'], 'final_result': 'PAID'}`",
                    "sample_cases": [
                        {"input": "amount=60000, human_approve=True", "output": "{'paused_before': ['payout'], 'final_result': 'PAID'}", "explanation": "Граф встал на паузу перед payout, оператор одобрил → PAID"},
                        {"input": "amount=60000, human_approve=False", "output": "{'paused_before': ['payout'], 'final_result': 'CANCELLED'}", "explanation": "Оператор отклонил выплату → CANCELLED"},
                    ],
                    "starter_code": (
                        "from typing import TypedDict\n"
                        "from langgraph.checkpoint.memory import MemorySaver\n"
                        "from langgraph.graph import StateGraph, START, END\n\n"
                        "def run_hitl_workflow(amount: int, human_approve: bool) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from typing import TypedDict\n"
                        "from langgraph.checkpoint.memory import MemorySaver\n"
                        "from langgraph.graph import StateGraph, START, END\n\n"
                        "class PayoutState(TypedDict):\n"
                        "    amount: int\n"
                        "    approved: bool\n"
                        "    result: str\n\n"
                        "def run_hitl_workflow(amount: int, human_approve: bool) -> dict:\n"
                        "    def draft(s: PayoutState) -> dict:\n"
                        "        return {'result': 'draft_ready'}\n\n"
                        "    def payout(s: PayoutState) -> dict:\n"
                        "        return {'result': 'PAID' if s['approved'] else 'CANCELLED'}\n\n"
                        "    g = StateGraph(PayoutState)\n"
                        "    g.add_node('draft', draft)\n"
                        "    g.add_node('payout', payout)\n"
                        "    g.add_edge(START, 'draft')\n"
                        "    g.add_edge('draft', 'payout')\n"
                        "    g.add_edge('payout', END)\n"
                        "    app = g.compile(checkpointer=MemorySaver(), interrupt_before=['payout'])\n"
                        "    cfg = {'configurable': {'thread_id': 'hitl-1'}}\n"
                        "    app.invoke({'amount': amount, 'approved': False, 'result': ''}, cfg)\n"
                        "    paused_before = list(app.get_state(cfg).next)\n"
                        "    app.update_state(cfg, {'approved': human_approve})\n"
                        "    final = app.invoke(None, cfg)\n"
                        "    return {'paused_before': paused_before, 'final_result': final['result']}\n"
                    ),
                    "solution_explanation": (
                        "Чёткая точка остановки `interrupt_before=['payout']` позволяет интегрировать граф с любым UI подтверждения для оператора."
                    ),
                    "hints": [
                        "Скомпилируйте граф с `checkpointer=MemorySaver(), interrupt_before=['payout']`.",
                        "После первого `invoke` прочитайте `list(app.get_state(cfg).next)`, затем `update_state` и `invoke(None, cfg)`.",
                    ],
                    "public_tests": (
                        "assert run_hitl_workflow(60000, True) == {'paused_before': ['payout'], 'final_result': 'PAID'}\n"
                        "assert run_hitl_workflow(60000, False) == {'paused_before': ['payout'], 'final_result': 'CANCELLED'}\n"
                    ),
                    "hidden_tests": (
                        "res = run_hitl_workflow(1000, False)\n"
                        "assert res['paused_before'] == ['payout'] and res['final_result'] == 'CANCELLED'\n"
                    ),
                },
                {
                    "id": "m10_q1",
                    "type": "quiz",
                    "quiz_kind": "choice",
                    "question": "Что нужно передать первым аргументом в `app.invoke(..., config)` после `app.update_state(config, ...)` для продолжения графа с точки `interrupt_before`?",
                    "code_snippet": None,
                    "options": [
                        "`None` — это сигнал `LangGraph` продолжить выполнение с сохранённого чекпоинта для данного `thread_id`",
                        "Пустой словарь `{}` — он всегда продолжает выполнение без перезапуска с `START`",
                        "Имя следующего узла в виде строки `'payout'`",
                        "Экземпляр `MemorySaver()`",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "Передача `None` вместе с тем же `config={'configurable': {'thread_id': ...}}` возобновляет граф ровно с прерванного узла. "
                        "Передача нового словаря состояния запустит новый прогон с узла `START`."
                    ),
                },
            ],
        },
    ],
}
