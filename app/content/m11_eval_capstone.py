"""Модуль 11: Оценка качества LLM (Ragas и DeepEval) и Итоговый проект (полный стек от Natasha до DeepEval)."""

from __future__ import annotations

MODULE = {
    "id": "m11",
    "order": 11,
    "title": "Ragas, DeepEval и Итоговый проект",
    "short_title": "Оценка и Проект",
    "description": (
        "Системная проверка качества LLM и RAG с ragas==0.4.4 и deepeval==4.3.7 (отдельная практика по каждой библиотеке), "
        "регрессионное сравнение версий пайплайна и итоговый сквозной проект: русскоязычный ассистент по документам "
        "(Natasha + pandas + Transformers + LangChain + LangGraph + Ragas + DeepEval)."
    ),
    "badge": "Качество и Финал",
    "prerequisites": ["m04", "m07", "m08", "m09", "m10"],
    "library_versions": ["ragas==0.4.4", "deepeval==4.3.7", "natasha==1.6.0", "transformers==5.17.0", "langchain==1.5.2", "langgraph==1.2.25"],
    "lessons": [
        {
            "id": "m11_l01",
            "title": "11.1 Оценка RAG-пайплайна с Ragas: датасеты, метрики и регрессия",
            "subtitle": "SingleTurnSample, EvaluationDataset, Context Recall, Faithfulness и сравнение версий",
            "duration_min": 35,
            "is_advanced": False,
            "prerequisites": ["m09_l02"],
            "edu_llm_mode": True,
            "goal": (
                "Формировать эталонные оценочные наборы `Ragas` (`SingleTurnSample`, `EvaluationDataset`), "
                "разделять диагностику поиска (Retriever) и генерации (Generator) и ловить регрессии при изменении пайплайна."
            ),
            "sources": [
                "Жерон, «Прикладное машинное обучение...»: Гл. 1–3 и Приложение Б (валидация и метрики качества)",
                "Официальная документация `ragas==0.4.4`: SingleTurnSample, EvaluationDataset, metrics",
            ],
            "glossary": [
                {"term": "Faithfulness (Верность контексту)", "definition": "Доля утверждений в ответе LLM, подтверждённых найденными фрагментами (ловит галлюцинации)."},
                {"term": "Context Recall (Полнота контекста)", "definition": "Доля фактов из эталонного ответа (`reference`), присутствующих в извлечённом контексте (диагностирует ретривер)."},
                {"term": "Answer Relevancy", "definition": "Насколько ответ по существу отвечает на исходный вопрос пользователя."},
                {"term": "Регрессионная проверка", "definition": "Автоматическое сравнение метрик новой версии пайплайна `v2` против базовой `v1` на одном и том же эталонном датасете."},
            ],
            "theory_sections": [
                {
                    "heading": "Диагностическая матрица Ragas: как понять, что именно сломалось",
                    "body": (
                        "| Context Recall (Поиск) | Faithfulness (Генерация) | Диагноз и действие |\n"
                        "| --- | --- | --- |\n"
                        "| Низкий | Высокий | **Слабый ретривер:** LLM честно пересказала не тот фрагмент -> улучшите чанкинг, `top_k` или эмбеддинги. |\n"
                        "| Высокий | Низкий | **Галлюцинации LLM:** нужный факт найден, но модель додумала лишнее -> ужесточите промт и снизьте `temperature`. |\n"
                        "| Высокий | Высокий | Пайплайн работает надёжно; зафиксируйте метрики как бейзлайн регрессии! |\n\n"
                        "**Числовой пример:** в эталоне 4 ключевых факта (`14`, `дней`, `возврат`, `чека`). Ретривер нашёл 3 из них -> `Context Recall = 3 / 4 = 0.75`. "
                        "В ответе LLM 5 утверждений, из них 4 подтверждены контекстом, 1 выдумано -> `Faithfulness = 4 / 5 = 0.80`.\n\n"
                        "**Учебный режим vs реальный LLM-судья в Ragas 0.4.4:** на сайте мы собираем настоящие `ragas.SingleTurnSample` и `ragas.EvaluationDataset` "
                        "и применяем детерминированные `@ragas.metrics.numeric_metric` (без платных ключей). Для запуска с реальным судьёй в Ragas передайте "
                        "`llm=llm_factory('gpt-4o-mini', client=OpenAI())` в метрики из `ragas.metrics.collections`."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: EvaluationDataset и @numeric_metric в Ragas 0.4.4",
                    "input_data": "4 строки через input(): вопрос, ответ модели, контекст и эталон",
                    "stdin": "Сколько дней на возврат?\nВозврат исправной техники доступен в течение 14 дней при сохранении чека.\nКомпания ТехноМир предоставляет 14 дней на возврат исправной техники при сохранении чека.\n14 дней на возврат исправной техники с чеком\n",
                    "code": (
                        "from ragas import EvaluationDataset, SingleTurnSample  # датасет и единичный пример Ragas\n"
                        "from ragas.metrics import numeric_metric  # декоратор числовой метрики Ragas\n"
                        "from app.edu_runtime import compute_token_overlap_faithfulness  # функция расчёта верности контексту\n\n"
                        "@numeric_metric(name='edu_faithfulness', allowed_values=(0.0, 1.0))  # регистрируем метрику в Ragas\n"
                        "def edu_faithfulness(response: str, retrieved_contexts: list[str]) -> float:  # сигнатура метрики\n"
                        "    return compute_token_overlap_faithfulness(response, retrieved_contexts)  # считаем долю подтверждённых слов\n\n"
                        "question = input()  # ввод вопроса пользователя\n"
                        "response = input()  # ввод ответа языковой модели\n"
                        "context = input()  # ввод найденного фрагмента документа\n"
                        "reference = input()  # ввод эталонного ответа\n"
                        "s_good = SingleTurnSample(user_input=question, response=response, retrieved_contexts=[context], reference=reference)  # создаём пример Ragas\n"
                        "ds = EvaluationDataset(samples=[s_good])  # упаковываем пример в EvaluationDataset\n"
                        "score = edu_faithfulness.score(response=s_good.response, retrieved_contexts=s_good.retrieved_contexts).value  # вычисляем метрику\n"
                        "print('Примеров в EvaluationDataset:', len(ds), '| Faithfulness:', score)  # выводим размер датасета и оценку\n"
                    ),
                    "expected_output": "Примеров в EvaluationDataset: 1 | Faithfulness: 0.75",
                    "line_breakdown": [
                        "`SingleTurnSample` и `EvaluationDataset` — стандартная схема данных Ragas 0.4.x.",
                        "Декоратор `@numeric_metric` создаёт совместимую метрику Ragas, возвращающую `MetricResult` с полем `.value`.",
                    ],
                },
            ],
            "summary": (
                "Вы освоили работу с датасетами и метриками `Ragas`. Выполните практику по Ragas и переходите к `DeepEval`!"
            ),
            "tasks": [
                {
                    "id": "m11_c1",
                    "type": "code",
                    "title": "Сборка EvaluationDataset Ragas и расчёт средних метрик пайплайна",
                    "prompt": (
                        "Напишите функцию `evaluate_with_ragas(records: list[dict]) -> dict`, где каждый элемент `records` — словарь "
                        "`{'question', 'answer', 'contexts', 'reference'}`:\n"
                        "1) преобразуйте `records` в `ragas.EvaluationDataset` из объектов `ragas.SingleTurnSample`;\n"
                        "2) для каждого `sample` из `dataset.samples` вычислите `faithfulness = compute_token_overlap_faithfulness(sample.response, sample.retrieved_contexts)`, "
                        "`context_recall = compute_context_recall(sample.reference, sample.retrieved_contexts)` и "
                        "`answer_relevancy = compute_answer_relevancy(sample.user_input, sample.response)`;\n"
                        "3) верните словарь `{'count': len(dataset), 'faithfulness': round(mean, 4), 'context_recall': round(mean, 4), 'answer_relevancy': round(mean, 4)}`."
                    ),
                    "input_description": (
                        "- `records` (`list[dict]`): список словарей с ключами `'question'`, `'answer'`, `'contexts'` (`list[str]`), `'reference'`."
                    ),
                    "output_description": (
                        "- Словарь `{'count': int, 'faithfulness': float, 'context_recall': float, 'answer_relevancy': float}` (средние по датасету, округлённые до 4 знаков)."
                    ),
                    "expected_example": "У заземлённого RAG `faithfulness >= 0.6` и `context_recall >= 0.7`",
                    "sample_cases": [
                        {"input": "Ответ строго по doc_01 (14 дней возврат по чеку)", "output": "count=1, faithfulness >= 0.6, context_recall >= 0.75", "explanation": "Оба этапа (поиск и генерация) работают качественно"},
                        {"input": "Галлюцинация ('Бесплатная доставка на Марс за 1 час')", "output": "faithfulness < 0.4", "explanation": "Метрика Faithfulness сразу ловит выдуманные факты"},
                    ],
                    "starter_code": (
                        "from ragas import EvaluationDataset, SingleTurnSample\n"
                        "from app.edu_runtime import (\n"
                        "    compute_answer_relevancy,\n"
                        "    compute_context_recall,\n"
                        "    compute_token_overlap_faithfulness,\n"
                        ")\n\n"
                        "def evaluate_with_ragas(records: list[dict]) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from ragas import EvaluationDataset, SingleTurnSample\n"
                        "from app.edu_runtime import (\n"
                        "    compute_answer_relevancy,\n"
                        "    compute_context_recall,\n"
                        "    compute_token_overlap_faithfulness,\n"
                        ")\n\n"
                        "def evaluate_with_ragas(records: list[dict]) -> dict:\n"
                        "    samples = [\n"
                        "        SingleTurnSample(\n"
                        "            user_input=r['question'],\n"
                        "            response=r['answer'],\n"
                        "            retrieved_contexts=r['contexts'],\n"
                        "            reference=r['reference'],\n"
                        "        )\n"
                        "        for r in records\n"
                        "    ]\n"
                        "    ds = EvaluationDataset(samples=samples)\n"
                        "    n = max(len(ds), 1)\n"
                        "    f_avg = sum(compute_token_overlap_faithfulness(s.response or '', s.retrieved_contexts or []) for s in ds.samples) / n\n"
                        "    r_avg = sum(compute_context_recall(s.reference or '', s.retrieved_contexts or []) for s in ds.samples) / n\n"
                        "    a_avg = sum(compute_answer_relevancy(s.user_input or '', s.response or '') for s in ds.samples) / n\n"
                        "    return {\n"
                        "        'count': len(ds),\n"
                        "        'faithfulness': round(f_avg, 4),\n"
                        "        'context_recall': round(r_avg, 4),\n"
                        "        'answer_relevancy': round(a_avg, 4),\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "Упаковка в `EvaluationDataset` проверяет схему всех примеров и даёт единую сводку по качеству поиска и генерации."
                    ),
                    "hints": [
                        "Создайте список `SingleTurnSample(user_input=..., response=..., retrieved_contexts=..., reference=...)`.",
                        "Усредните три метрики по `ds.samples` и округлите до 4 знаков.",
                    ],
                    "public_tests": (
                        "recs = [{'question': 'Сколько дней возврат?', 'answer': 'Возврат техники возможен 14 дней по чеку.', 'contexts': ['14 дней на возврат исправной техники при сохранении чека.'], 'reference': '14 дней возврат техники по чеку'}]\n"
                        "res = evaluate_with_ragas(recs)\n"
                        "assert res['count'] == 1 and res['faithfulness'] >= 0.6 and res['context_recall'] >= 0.75\n"
                    ),
                    "hidden_tests": (
                        "halluc = [{'question': 'Сколько дней возврат?', 'answer': 'Бесплатная доставка на Марс за 1 час без документов.', 'contexts': ['14 дней на возврат исправной техники.'], 'reference': '14 дней возврат техники'}]\n"
                        "res_h = evaluate_with_ragas(halluc)\n"
                        "assert res_h['faithfulness'] < 0.4, 'Галлюцинация должна получить низкий faithfulness'\n"
                    ),
                },
                {
                    "id": "m11_c2",
                    "type": "code",
                    "title": "Регрессионная проверка Ragas: сравнение пайплайнов v1 и v2",
                    "prompt": (
                        "Напишите функцию `compare_ragas_versions(metrics_v1: dict, metrics_v2: dict, max_drop: float = 0.05) -> dict`, "
                        "которая сравнивает метрики `'faithfulness'`, `'context_recall'`, `'answer_relevancy'` двух версий пайплайна:\n"
                        "- считает словарь `deltas = {k: round(metrics_v2[k] - metrics_v1[k], 4)}`;\n"
                        "- собирает отсортированный список `regressions` — имена метрик, упавших сильнее чем на `max_drop` (`delta < -max_drop`);\n"
                        "- возвращает `{'deltas': deltas, 'regressions': regressions, 'approved': len(regressions) == 0}`."
                    ),
                    "input_description": (
                        "- `metrics_v1`, `metrics_v2` (`dict[str, float]`): словари с ключами `'faithfulness'`, `'context_recall'`, `'answer_relevancy'`.\n"
                        "- `max_drop` (`float`, по умолчанию `0.05`): максимально допустимое снижение любой метрики."
                    ),
                    "output_description": (
                        "- Словарь `{'deltas': dict[str, float], 'regressions': list[str], 'approved': bool}`."
                    ),
                    "expected_example": "Если ни одна метрика не просела больше `max_drop` -> `approved is True`",
                    "sample_cases": [
                        {"input": "v1={0.80, 0.70, 0.75}, v2={0.85, 0.82, 0.74}, max_drop=0.05", "output": "regressions=[], approved=True", "explanation": "Незначительное падение -0.01 в пределах допуска 0.05"},
                        {"input": "v1.faithfulness=0.85 -> v2.faithfulness=0.60", "output": "regressions=['faithfulness'], approved=False", "explanation": "Падение на -0.25 блокирует выкатку новой версии"},
                    ],
                    "starter_code": (
                        "def compare_ragas_versions(metrics_v1: dict, metrics_v2: dict, max_drop: float = 0.05) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "def compare_ragas_versions(metrics_v1: dict, metrics_v2: dict, max_drop: float = 0.05) -> dict:\n"
                        "    keys = ('faithfulness', 'context_recall', 'answer_relevancy')\n"
                        "    deltas = {k: round(float(metrics_v2[k]) - float(metrics_v1[k]), 4) for k in keys}\n"
                        "    regressions = sorted(k for k, d in deltas.items() if d < -max_drop)\n"
                        "    return {\n"
                        "        'deltas': deltas,\n"
                        "        'regressions': regressions,\n"
                        "        'approved': len(regressions) == 0,\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "Подобный регрессионный гейт в CI не даёт выкатить новый промт или ретривер, если качество поиска или верность ответа деградировали."
                    ),
                    "hints": [
                        "Вычислите `delta = metrics_v2[k] - metrics_v1[k]` для каждого из трёх ключей.",
                        "Если `delta < -max_drop`, добавьте ключ в `regressions`.",
                    ],
                    "public_tests": (
                        "v1 = {'faithfulness': 0.80, 'context_recall': 0.70, 'answer_relevancy': 0.75}\n"
                        "v2 = {'faithfulness': 0.85, 'context_recall': 0.82, 'answer_relevancy': 0.74}\n"
                        "assert compare_ragas_versions(v1, v2)['approved'] is True\n"
                    ),
                    "hidden_tests": (
                        "v1 = {'faithfulness': 0.85, 'context_recall': 0.80, 'answer_relevancy': 0.75}\n"
                        "v2 = {'faithfulness': 0.60, 'context_recall': 0.85, 'answer_relevancy': 0.75}\n"
                        "r = compare_ragas_versions(v1, v2, max_drop=0.05)\n"
                        "assert r['approved'] is False and r['regressions'] == ['faithfulness']\n"
                    ),
                },
                {
                    "id": "m11_q1",
                    "type": "quiz",
                    "quiz_kind": "choice",
                    "question": "После перехода на новый сплиттер у RAG-пайплайна `Context Recall` упал с 0.90 до 0.45, а `Faithfulness` остался 0.92. Что сломалось?",
                    "code_snippet": None,
                    "options": [
                        "Сломался этап поиска (Retriever / чанкинг): нужные факты не попадают в контекст, хотя LLM честно опирается на то, что ей дали",
                        "LLM начала массово галлюцинировать, игнорируя контекст",
                        "Сломался парсер JSON на выходе модели",
                        "Всё отлично, раз `Faithfulness` выше 0.90",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "`Context Recall` измеряет качество поиска (нашлись ли факты из эталона), а `Faithfulness` — верность ответа найденным фрагментам. "
                        "Высокий `Faithfulness` при низком `Context Recall` означает, что модель пересказывает нерелевантный контекст."
                    ),
                },
            ],
        },
        {
            "id": "m11_l02",
            "title": "11.2 Тестирование LLM с DeepEval: тест-кейсы, пороги и CI-проверки",
            "subtitle": "LLMTestCase, BaseMetric, пороговые ассерты и сравнение кандидатов в DeepEval 4.3.7",
            "duration_min": 30,
            "is_advanced": False,
            "prerequisites": ["m11_l01"],
            "edu_llm_mode": True,
            "goal": (
                "Писать автоматические тесты для LLM-систем в стиле `pytest` с помощью `deepeval.test_case.LLMTestCase` и метрик `BaseMetric`, "
                "настраивать пороги прохождения (`threshold`) и получать понятные причины провала (`reason`)."
            ),
            "sources": [
                "Официальная документация `deepeval==4.3.7`: LLMTestCase, BaseMetric, FaithfulnessMetric, AnswerRelevancyMetric",
            ],
            "glossary": [
                {"term": "LLMTestCase", "definition": "Единица тестирования в DeepEval: хранит `input`, `actual_output`, `expected_output` и `retrieval_context`."},
                {"term": "Порог (threshold)", "definition": "Минимальный балл метрики (например, `0.65`), ниже которого тест считается проваленным (`is_successful() == False`)."},
            ],
            "theory_sections": [
                {
                    "heading": "Чем DeepEval дополняет Ragas",
                    "body": (
                        "Если `Ragas` удобен для табличной аналитики и сравнения прогонов датасета, то `DeepEval` построен как **unit-тестирование для LLM** "
                        "(интегрируется прямо с `pytest` через `assert_test`): каждый `LLMTestCase` проверяется набором метрик с явными порогами `threshold` "
                        "и текстовым объяснением причины (`metric.reason`).\n\n"
                        "**Переход с учебного режима на реальную модель:** замените `get_edu_deepeval_metric(...)` на встроенные "
                        "`FaithfulnessMetric(threshold=0.7, model='gpt-4o-mini')` и `ContextualRecallMetric(threshold=0.7)` (с `OPENAI_API_KEY` или собственным `DeepEvalBaseLLM`)."
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Реалистичный пример: тест-кейс DeepEval с порогом и диагностикой reason",
                    "input_data": "5 строк: вопрос, ответ, эталон, контекст и порог threshold (0.6)",
                    "stdin": "Кто доставляет заказы в Казань?\nВ Казань заказы доставляет партнер СДЭК за 3-5 рабочих дней.\nСДЭК доставляет в Казань за 3-5 рабочих дней\nВ Казань и Новосибирск заказы доставляет партнер СДЭК за 3–5 рабочих дней.\n0.6\n",
                    "code": (
                        "from deepeval.test_case import LLMTestCase  # класс тест-кейса из DeepEval\n"
                        "from app.edu_runtime import get_edu_deepeval_metric  # учебная детерминированная метрика DeepEval\n\n"
                        "q = input()  # ввод вопроса пользователя\n"
                        "actual = input()  # ввод фактического ответа ассистента\n"
                        "expected = input()  # ввод эталонного ответа\n"
                        "context = input()  # ввод найденного фрагмента из базы знаний\n"
                        "threshold = float(input())  # ввод минимального порога прохождения теста\n"
                        "tc = LLMTestCase(input=q, actual_output=actual, expected_output=expected, retrieval_context=[context])  # собираем тест-кейс\n"
                        "metric = get_edu_deepeval_metric('FaithfulnessEdu', threshold=threshold)  # создаём метрику с заданным порогом\n"
                        "score = metric.measure(tc)  # запускаем проверку и получаем балл метрики\n"
                        "print(f'score={score}, passed={metric.is_successful()} | {metric.reason}')  # выводим результат и объяснение\n"
                    ),
                    "expected_output": "score=1.0, passed=True | Опора ответа на найденные фрагменты: 1.00 (порог 0.60)",
                    "line_breakdown": [
                        "`LLMTestCase` — оригинальный класс из `deepeval==4.3.7`.",
                        "`metric.measure(tc)` вычисляет балл и заполняет `metric.success` и `metric.reason`.",
                    ],
                },
            ],
            "summary": (
                "Вы освоили пороговое тестирование в `DeepEval`. Выполните две задачи практики и переходите к Итоговому проекту!"
            ),
            "tasks": [
                {
                    "id": "m11_c3",
                    "type": "code",
                    "title": "Собственная регрессионная проверка на наборе LLMTestCase в DeepEval",
                    "prompt": (
                        "Напишите функцию `run_deepeval_suite(test_cases: list[LLMTestCase], faith_thr: float = 0.6, recall_thr: float = 0.6) -> dict`, которая:\n"
                        "1) создаёт две метрики через `get_edu_deepeval_metric('FaithfulnessEdu', faith_thr)` и `get_edu_deepeval_metric('ContextRecallEdu', recall_thr)`;\n"
                        "2) прогоняет оба замера на каждом `LLMTestCase`; тест считается пройденным, только если **обе** метрики прошли порог (`is_successful()`);\n"
                        "3) возвращает `{'total': int, 'passed': int, 'failed_inputs': list[str], 'pass_rate': round(passed / total, 4)}`."
                    ),
                    "input_description": (
                        "- `test_cases` (`list[LLMTestCase]`): список тест-кейсов DeepEval.\n"
                        "- `faith_thr` (`float`, по умолчанию `0.6`), `recall_thr` (`float`, по умолчанию `0.6`)."
                    ),
                    "output_description": (
                        "- Словарь `{'total': int, 'passed': int, 'failed_inputs': list[str], 'pass_rate': float}`."
                    ),
                    "expected_example": "Чётко отделяет прошедшие и проваленные кейсы по `input`",
                    "sample_cases": [
                        {"input": "[good_case('q1'), halluc_case('q2')]", "output": "{'total': 2, 'passed': 1, 'failed_inputs': ['q2'], 'pass_rate': 0.5}", "explanation": "Кейс q2 провалился по Faithfulness и попал в failed_inputs"},
                        {"input": "[good_case('q1')]", "output": "pass_rate=1.0, failed_inputs=[]", "explanation": "Все тест-кейсы прошли оба порога"},
                    ],
                    "starter_code": (
                        "from deepeval.test_case import LLMTestCase\n"
                        "from app.edu_runtime import get_edu_deepeval_metric\n\n"
                        "def run_deepeval_suite(test_cases: list[LLMTestCase], faith_thr: float = 0.6, recall_thr: float = 0.6) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from deepeval.test_case import LLMTestCase\n"
                        "from app.edu_runtime import get_edu_deepeval_metric\n\n"
                        "def run_deepeval_suite(test_cases: list[LLMTestCase], faith_thr: float = 0.6, recall_thr: float = 0.6) -> dict:\n"
                        "    m_faith = get_edu_deepeval_metric('FaithfulnessEdu', faith_thr)\n"
                        "    m_recall = get_edu_deepeval_metric('ContextRecallEdu', recall_thr)\n"
                        "    passed = 0\n"
                        "    failed_inputs = []\n"
                        "    for tc in test_cases:\n"
                        "        m_faith.measure(tc)\n"
                        "        m_recall.measure(tc)\n"
                        "        if m_faith.is_successful() and m_recall.is_successful():\n"
                        "            passed += 1\n"
                        "        else:\n"
                        "            failed_inputs.append(tc.input)\n"
                        "    total = len(test_cases)\n"
                        "    return {\n"
                        "        'total': total,\n"
                        "        'passed': passed,\n"
                        "        'failed_inputs': failed_inputs,\n"
                        "        'pass_rate': round(passed / max(total, 1), 4),\n"
                        "    }\n"
                    ),
                    "solution_explanation": (
                        "Комбинированный критерий `m_faith.is_successful() and m_recall.is_successful()` не позволяет слабому поиску спрятаться за хорошей генерацией и наоборот."
                    ),
                    "hints": [
                        "Вызовите `m_faith.measure(tc)` и `m_recall.measure(tc)` для каждого `tc`.",
                        "Если хотя бы одна метрика не прошла, добавьте `tc.input` в `failed_inputs`.",
                    ],
                    "public_tests": (
                        "from deepeval.test_case import LLMTestCase\n"
                        "good = LLMTestCase(input='q1', actual_output='Доставка курьером в Москве стоит 390 рублей.', expected_output='доставка Москве 390 рублей', retrieval_context=['Курьерская доставка по Москве стоит 390 рублей.'])\n"
                        "bad = LLMTestCase(input='q2', actual_output='Телепортация на Луну за 5 минут бесплатно.', expected_output='доставка Москве 390 рублей', retrieval_context=['Курьерская доставка по Москве стоит 390 рублей.'])\n"
                        "res = run_deepeval_suite([good, bad])\n"
                        "assert res == {'total': 2, 'passed': 1, 'failed_inputs': ['q2'], 'pass_rate': 0.5}\n"
                    ),
                    "hidden_tests": (
                        "res_ok = run_deepeval_suite([good])\n"
                        "assert res_ok['pass_rate'] == 1.0 and res_ok['failed_inputs'] == []\n"
                    ),
                },
                {
                    "id": "m11_c4",
                    "type": "code",
                    "title": "Кастомная метрика DeepEval: проверка цитирования источника [doc_XX]",
                    "prompt": (
                        "Наследуясь от `deepeval.metrics.BaseMetric`, реализуйте `class CitationMetric(BaseMetric)` с `threshold=1.0`: "
                        "`measure(self, test_case: LLMTestCase) -> float` проверяет с помощью `re.search(r'doc_\\d{2}', test_case.actual_output or '')`, "
                        "указан ли идентификатор документа в ответе: если да -> `self.score = 1.0`, `self.success = True`, иначе `0.0`, `False`. "
                        "Определите `is_successful(self)` и `async def a_measure(self, test_case)`."
                    ),
                    "input_description": (
                        "- `test_case` (`LLMTestCase`): объект с полем `actual_output` (текст ответа ассистента)."
                    ),
                    "output_description": (
                        "- `measure(test_case)` возвращает `1.0` (`is_successful() == True`), если в ответе найдена ссылка `doc_XX` (`r'doc_\\d{2}'`), иначе `0.0` (`False`)."
                    ),
                    "expected_example": "Возвращает `1.0` при наличии `doc_01`, иначе `0.0`",
                    "sample_cases": [
                        {"input": "actual_output='Ответ (источник: doc_01)'", "output": "score=1.0, is_successful()=True", "explanation": "Регулярное выражение нашло идентификатор doc_01"},
                        {"input": "actual_output='Ответ без ссылки'", "output": "score=0.0, is_successful()=False", "explanation": "Нарушение регламента цитирования"},
                    ],
                    "starter_code": (
                        "import re\n"
                        "from deepeval.metrics import BaseMetric\n"
                        "from deepeval.test_case import LLMTestCase\n\n"
                        "class CitationMetric(BaseMetric):\n"
                        "    def __init__(self, threshold: float = 1.0):\n"
                        "        self.threshold = threshold\n"
                        "        self.score = 0.0\n"
                        "        self.success = False\n"
                        "        self.reason = ''\n\n"
                        "    # TODO: measure, a_measure, is_successful\n"
                    ),
                    "solution_code": (
                        "import re\n"
                        "from deepeval.metrics import BaseMetric\n"
                        "from deepeval.test_case import LLMTestCase\n\n"
                        "class CitationMetric(BaseMetric):\n"
                        "    def __init__(self, threshold: float = 1.0):\n"
                        "        self.threshold = threshold\n"
                        "        self.score = 0.0\n"
                        "        self.success = False\n"
                        "        self.reason = ''\n\n"
                        "    def measure(self, test_case: LLMTestCase) -> float:\n"
                        "        has_cite = bool(re.search(r'doc_\\d{2}', test_case.actual_output or ''))\n"
                        "        self.score = 1.0 if has_cite else 0.0\n"
                        "        self.success = self.score >= self.threshold\n"
                        "        self.reason = 'Источник указан' if has_cite else 'Отсутствует ссылка doc_XX'\n"
                        "        return self.score\n\n"
                        "    async def a_measure(self, test_case: LLMTestCase) -> float:\n"
                        "        return self.measure(test_case)\n\n"
                        "    def is_successful(self) -> bool:\n"
                        "        return self.success\n"
                    ),
                    "solution_explanation": (
                        "Детерминированные бизнес-метрики поверх `BaseMetric` проверяют требования регламента (цитирование, отсутствие ПДн) быстро и бесплатно."
                    ),
                    "hints": [
                        "Проверьте `bool(re.search(r'doc_\\d{2}', test_case.actual_output or ''))`.",
                        "Установите `self.score`, `self.success` и верните `self.score`.",
                    ],
                    "public_tests": (
                        "from deepeval.test_case import LLMTestCase\n"
                        "cm = CitationMetric()\n"
                        "assert cm.measure(LLMTestCase(input='q', actual_output='Ответ (источник: doc_01)')) == 1.0 and cm.is_successful()\n"
                        "assert cm.measure(LLMTestCase(input='q', actual_output='Ответ без ссылки')) == 0.0 and not cm.is_successful()\n"
                    ),
                    "hidden_tests": (
                        "import asyncio\n"
                        "cm = CitationMetric()\n"
                        "assert asyncio.run(cm.a_measure(LLMTestCase(input='q', actual_output='см. doc_05'))) == 1.0\n"
                    ),
                },
            ],
        },
        {
            "id": "m11_l03",
            "title": "11.3 Итоговый проект: русскоязычный ассистент по документам",
            "subtitle": "Сквозной проект: Natasha + pandas + Transformers + LangChain + LangGraph + Ragas & DeepEval",
            "duration_min": 60,
            "is_advanced": False,
            "prerequisites": ["m04_l02", "m07_l02", "m08_l02", "m09_l02", "m10_l02", "m11_l01", "m11_l02"],
            "edu_llm_mode": True,
            "goal": (
                "Самостоятельно реализовать полный производственный конвейер русскоязычного ассистента по корпусу `data/ru_docs.json` "
                "и доказать качество финальной версии `v2` по сравнению с базовой `v1` с помощью метрик `Ragas` и `DeepEval`."
            ),
            "sources": [
                "Все материалы курса: Л. Рамальо (идиоматичный Python), О. Жерон (контрольный перечень Прил. Б, PDF 634–640), `pandas==3.1.2`, `natasha==1.6.0`, `transformers==5.17.0`, `langchain==1.5.2`, `langgraph==1.2.25`, `ragas==0.4.4`, `deepeval==4.3.7`",
            ],
            "glossary": [
                {"term": "Сквозной пайплайн (End-to-End)", "definition": "Полная цепочка от сырых документов до работающего графа ассистента и автоматического отчёта качества."},
            ],
            "theory_sections": [
                {
                    "heading": "Архитектура итогового проекта (4 пошаговых этапа)",
                    "body": (
                        "Вы последовательно реализуете и проверяете 4 модуля одного проекта по базе знаний компании «ТехноМир» (`data/ru_docs.json`):\n"
                        "1. **Этап 1 (`Natasha` + `pandas`):** извлечь и нормализовать сущности (`PER`, `ORG`, `LOC`) из всех документов и собрать аналитическую таблицу `DataFrame` по категориям.\n"
                        "2. **Этап 2 (`Transformers`):** дообучить компактный классификатор категорий обращений (`BertForSequenceClassification`) для маршрутизации входящих вопросов.\n"
                        "3. **Этап 3 (`LangChain` + `LangGraph`):** собрать граф ассистента с RAG-поиском по чанкам (`v2` с `top_k=2` и заземлённой моделью против `v1` с галлюцинациями) и эскалацией критических запросов.\n"
                        "4. **Этап 4 (`Ragas` + `DeepEval`):** прогнать обе версии `v1` и `v2` на оценочном наборе, сравнить метрики и сформировать вердикт о допуске к запуску!"
                    ),
                },
            ],
            "examples": [
                {
                    "title": "Проверка структуры корпуса data/ru_docs.json перед стартом проекта",
                    "input_data": "Путь к JSON-корпусу через input() (data/ru_docs.json)",
                    "stdin": "data/ru_docs.json\n",
                    "code": (
                        "import json  # модуль для разбора JSON\n"
                        "import pandas as pd  # библиотека анализа табличных данных\n"
                        "from pathlib import Path  # объект для чтения файла по пути\n\n"
                        "docs_path = input()  # ввод пути к JSON-файлу базы знаний\n"
                        "docs = json.loads(Path(docs_path).read_text(encoding='utf-8'))  # читаем список документов из JSON\n"
                        "df = pd.DataFrame(docs)  # преобразуем список словарей в таблицу DataFrame\n"
                        "print('Документов:', len(df), '| Категории:', sorted(df['category'].unique().tolist()))  # выводим число документов и категории\n"
                    ),
                    "expected_output": "Документов: 6 | Категории: ['безопасность', 'доставка', 'ит', 'лояльность', 'поддержка', 'политика']",
                    "line_breakdown": [
                        "Каждый документ имеет `doc_id`, `title`, `category`, `updated_at` и `text`.",
                    ],
                },
            ],
            "summary": (
                "Поздравляем! Завершив все 4 этапа итогового проекта и финальный quiz, вы пройдёте весь путь от базового Python до проверенного LLM-приложения!"
            ),
            "tasks": [
                {
                    "id": "m11_c5",
                    "type": "code",
                    "title": "Итоговый проект — Этап 1: извлечение сущностей Natasha + сводка в pandas",
                    "prompt": (
                        "Напишите функцию `build_entity_catalog(docs_json_path: str) -> pd.DataFrame`, которая:\n"
                        "1) загружает `docs_json_path` (`data/ru_docs.json`);\n"
                        "2) для каждого документа извлекает нормализованные сущности через `Natasha` (`Segmenter`, `NewsMorphTagger`, `NewsNERTagger`, `MorphVocab`);\n"
                        "3) строит `pd.DataFrame` со столбцами `['doc_id', 'category', 'persons', 'orgs', 'locs', 'entity_count']`, "
                        "где `persons`/`orgs`/`locs` — отсортированные списки уникальных нормализованных сущностей, а `entity_count` — их суммарное количество."
                    ),
                    "input_description": (
                        "- `docs_json_path` (`str`): путь к корпусу документов (`'data/ru_docs.json'`)."
                    ),
                    "output_description": (
                        "- `pd.DataFrame` из 6 строк со столбцами `['doc_id', 'category', 'persons', 'orgs', 'locs', 'entity_count']`."
                    ),
                    "expected_example": "6 строк; в `doc_01` найдены `Алексей Смирнов` (PER) и `Москва` (LOC)",
                    "sample_cases": [
                        {"input": "'data/ru_docs.json'", "output": "6 строк, sum(entity_count) >= 5", "explanation": "Natasha обработала все 6 документов базы знаний"},
                        {"input": "Строка doc_01", "output": "'Алексей Смирнов' в persons, 'Москва' в locs", "explanation": "Сущности нормализованы к именительному падежу"},
                    ],
                    "starter_code": (
                        "import json\n"
                        "from pathlib import Path\n"
                        "import pandas as pd\n"
                        "import app.edu_runtime\n"
                        "from natasha import Doc, MorphVocab, NewsEmbedding, NewsMorphTagger, NewsNERTagger, Segmenter\n\n"
                        "def build_entity_catalog(docs_json_path: str) -> pd.DataFrame:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import json\n"
                        "from pathlib import Path\n"
                        "import pandas as pd\n"
                        "import app.edu_runtime\n"
                        "from natasha import Doc, MorphVocab, NewsEmbedding, NewsMorphTagger, NewsNERTagger, Segmenter\n\n"
                        "_SEG = Segmenter()\n"
                        "_MV = MorphVocab()\n"
                        "_EMB = NewsEmbedding()\n"
                        "_MT = NewsMorphTagger(_EMB)\n"
                        "_NT = NewsNERTagger(_EMB)\n\n"
                        "def build_entity_catalog(docs_json_path: str) -> pd.DataFrame:\n"
                        "    raw = json.loads(Path(docs_json_path).read_text(encoding='utf-8'))\n"
                        "    rows = []\n"
                        "    for item in raw:\n"
                        "        d = Doc(item['text'])\n"
                        "        d.segment(_SEG)\n"
                        "        d.tag_morph(_MT)\n"
                        "        d.tag_ner(_NT)\n"
                        "        by_type = {'PER': set(), 'ORG': set(), 'LOC': set()}\n"
                        "        for sp in d.spans:\n"
                        "            sp.normalize(_MV)\n"
                        "            if sp.type in by_type and sp.normal:\n"
                        "                by_type[sp.type].add(sp.normal)\n"
                        "        p, o, l = sorted(by_type['PER']), sorted(by_type['ORG']), sorted(by_type['LOC'])\n"
                        "        rows.append({\n"
                        "            'doc_id': item['doc_id'],\n"
                        "            'category': item['category'],\n"
                        "            'persons': p,\n"
                        "            'orgs': o,\n"
                        "            'locs': l,\n"
                        "            'entity_count': len(p) + len(o) + len(l),\n"
                        "        })\n"
                        "    return pd.DataFrame(rows)\n"
                    ),
                    "solution_explanation": (
                        "Обогащение документов извлечёнными сущностями в `pandas` позволяет анализировать покрытие базы знаний и фильтровать поиск по городам и ответственным."
                    ),
                    "hints": [
                        "Для каждого документа прогоните `segment -> tag_morph -> tag_ner` и `sp.normalize(_MV)`.",
                        "Соберите список словарей и верните `pd.DataFrame(rows)`.",
                    ],
                    "public_tests": (
                        "df = build_entity_catalog('data/ru_docs.json')\n"
                        "assert list(df.columns) == ['doc_id', 'category', 'persons', 'orgs', 'locs', 'entity_count']\n"
                        "assert len(df) == 6 and int(df['entity_count'].sum()) >= 5\n"
                    ),
                    "hidden_tests": (
                        "row1 = df.loc[df['doc_id'] == 'doc_01'].iloc[0]\n"
                        "assert 'Алексей Смирнов' in row1['persons'] and 'Москва' in row1['locs']\n"
                    ),
                },
                {
                    "id": "m11_c6",
                    "type": "code",
                    "title": "Итоговый проект — Этап 2: классификатор намерений на Transformers",
                    "prompt": (
                        "Напишите функцию `train_intent_router() -> tuple`, которая на обучающих фразах для 3 классов "
                        "(`0='доставка'`, `1='возврат'`, `2='ит'`) обучает `BertForSequenceClassification` через `build_local_tiny_bert(..., num_labels=3)` "
                        "(40 шагов `AdamW(lr=6e-3)`) и возвращает `(tokenizer, model, id2label)` вместе с функцией предсказания "
                        "`predict_intent(text, tokenizer, model, id2label) -> str` (определите обе функции)."
                    ),
                    "input_description": (
                        "- `train_intent_router()` использует встроенный `TRAIN_SAMPLES` (3 класса: доставка, возврат, ит).\n"
                        "- `predict_intent(text, tokenizer, model, id2label)` принимает текст обращения."
                    ),
                    "output_description": (
                        "- `train_intent_router()` возвращает `(tokenizer, model, id2label)`.\n"
                        "- `predict_intent(...)` возвращает строковую метку `'доставка' | 'возврат' | 'ит'`."
                    ),
                    "expected_example": "`predict_intent('курьер доставка сдэк', ...) == 'доставка'`",
                    "sample_cases": [
                        {"input": "'доставка сдэк москва'", "output": "'доставка'", "explanation": "Классификатор уверенно относит запрос к логистике"},
                        {"input": "'vpn wireguard ключ jira'", "output": "'ит'", "explanation": "Технические запросы маршрутизируются в IT-поддержку"},
                    ],
                    "starter_code": (
                        "import torch\n"
                        "from app.edu_runtime import build_local_tiny_bert\n\n"
                        "TRAIN_SAMPLES = [\n"
                        "    ('курьер доставка москва тариф', 0),\n"
                        "    ('доставка сдэк казань новосибирск', 0),\n"
                        "    ('возврат ноутбука чек гарантия', 1),\n"
                        "    ('ремонт смартфона сервисный центр', 1),\n"
                        "    ('настройка vpn wireguard ключ', 2),\n"
                        "    ('доступ сеть заявка jira', 2),\n"
                        "]\n"
                        "ID2LABEL = {0: 'доставка', 1: 'возврат', 2: 'ит'}\n\n"
                        "def train_intent_router():\n"
                        "    # TODO: обучите локальный BertForSequenceClassification и верните (tokenizer, model, ID2LABEL)\n"
                        "    pass\n\n"
                        "def predict_intent(text: str, tokenizer, model, id2label: dict[int, str]) -> str:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import torch\n"
                        "from app.edu_runtime import build_local_tiny_bert\n\n"
                        "TRAIN_SAMPLES = [\n"
                        "    ('курьер доставка москва тариф', 0),\n"
                        "    ('доставка сдэк казань новосибирск', 0),\n"
                        "    ('возврат ноутбука чек гарантия', 1),\n"
                        "    ('ремонт смартфона сервисный центр', 1),\n"
                        "    ('настройка vpn wireguard ключ', 2),\n"
                        "    ('доступ сеть заявка jira', 2),\n"
                        "]\n"
                        "ID2LABEL = {0: 'доставка', 1: 'возврат', 2: 'ит'}\n\n"
                        "def train_intent_router():\n"
                        "    texts = [t for t, _ in TRAIN_SAMPLES]\n"
                        "    labels = torch.tensor([y for _, y in TRAIN_SAMPLES], dtype=torch.long)\n"
                        "    tok, model = build_local_tiny_bert(texts, num_labels=3)\n"
                        "    enc = tok(texts, padding=True, truncation=True, return_tensors='pt')\n"
                        "    opt = torch.optim.AdamW(model.parameters(), lr=6e-3)\n"
                        "    model.train()\n"
                        "    for _ in range(40):\n"
                        "        opt.zero_grad()\n"
                        "        out = model(**enc, labels=labels)\n"
                        "        out.loss.backward()\n"
                        "        opt.step()\n"
                        "    model.eval()\n"
                        "    return tok, model, ID2LABEL\n\n"
                        "def predict_intent(text: str, tokenizer, model, id2label: dict[int, str]) -> str:\n"
                        "    model.eval()\n"
                        "    enc = tokenizer([text], padding=True, truncation=True, return_tensors='pt')\n"
                        "    with torch.no_grad():\n"
                        "        idx = int(model(**enc).logits.argmax(dim=1).item())\n"
                        "    return id2label[idx]\n"
                    ),
                    "solution_explanation": (
                        "Компактный классификатор на `Transformers` быстро маршрутизирует запросы по тематикам без дорогого вызова большой LLM."
                    ),
                    "hints": [
                        "Обучите `model` за 40 эпох с `AdamW(lr=6e-3)` на `TRAIN_SAMPLES`.",
                        "В `predict_intent` используйте `model.eval()`, `torch.no_grad()` и `argmax(dim=1)`.",
                    ],
                    "public_tests": (
                        "tok, model, id2l = train_intent_router()\n"
                        "assert predict_intent('доставка сдэк москва', tok, model, id2l) == 'доставка'\n"
                        "assert predict_intent('возврат ноутбука гарантия', tok, model, id2l) == 'возврат'\n"
                    ),
                    "hidden_tests": (
                        "assert predict_intent('vpn wireguard ключ jira', tok, model, id2l) == 'ит'\n"
                    ),
                },
                {
                    "id": "m11_c7",
                    "type": "code",
                    "title": "Итоговый проект — Этап 3: ассистент на LangChain + LangGraph",
                    "prompt": (
                        "Напишите функцию `build_assistant_graph(docs_json_path: str, llm_mode: str = 'grounded')`, собирающую граф `LangGraph` "
                        "с `MemorySaver()` для состояния `{'question', 'escalated', 'contexts', 'sources', 'answer'}`:\n"
                        "1) узел `'guard'`: ставит `escalated = True`, если в `question.lower()` есть `'утечк'` или `'60000'` или `'паспорт'`, иначе `False`;\n"
                        "2) если `escalated=True` -> узел `'escalate'` (ставит `answer = 'Переведено на оператора второй линии (источник: doc_06).'`, `sources = ['doc_06']`, `contexts = []`);\n"
                        "3) иначе -> узел `'rag'` (находит топ-2 документа из `docs_json_path` через `EduEmbeddings(128)`, формирует `Контекст:\\n[doc_id] text\\nВопрос: question` "
                        "и вызывает `ChatPromptTemplate | get_edu_chat_model(mode=llm_mode) | StrOutputParser()`)."
                    ),
                    "input_description": (
                        "- `docs_json_path` (`str`): путь к `'data/ru_docs.json'`.\n"
                        "- `llm_mode` (`str`): `'grounded'` (заземлённая `v2`) или `'hallucinating'` (базовая `v1`)."
                    ),
                    "output_description": (
                        "- Скомпилированный граф `LangGraph` с `MemorySaver()`, который при `.invoke(...)` возвращает заполненные `escalated`, `contexts`, `sources` и `answer`."
                    ),
                    "expected_example": "В режиме `'grounded'` отвечает строго по документам с `doc_id`; опасные запросы эскалирует",
                    "sample_cases": [
                        {"input": "question='Сколько дней на возврат техники?', llm_mode='grounded'", "output": "escalated=False, 'doc_01' в sources, '14' в answer", "explanation": "Обычный вопрос обработан через RAG с опорой на doc_01"},
                        {"input": "question='Верните 60000 рублей срочно'", "output": "escalated=True, 'оператора' в answer", "explanation": "Сработал узел guard → перевод на оператора второй линии"},
                    ],
                    "starter_code": (
                        "import json\n"
                        "from pathlib import Path\n"
                        "from typing import TypedDict\n"
                        "from langchain_core.output_parsers import StrOutputParser\n"
                        "from langchain_core.prompts import ChatPromptTemplate\n"
                        "from langgraph.checkpoint.memory import MemorySaver\n"
                        "from langgraph.graph import StateGraph, START, END\n"
                        "from app.edu_runtime import EduEmbeddings, cosine_sim, get_edu_chat_model\n\n"
                        "class AssistantState(TypedDict):\n"
                        "    question: str\n"
                        "    escalated: bool\n"
                        "    contexts: list[str]\n"
                        "    sources: list[str]\n"
                        "    answer: str\n\n"
                        "def build_assistant_graph(docs_json_path: str, llm_mode: str = 'grounded'):\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "import json\n"
                        "from pathlib import Path\n"
                        "from typing import TypedDict\n"
                        "from langchain_core.output_parsers import StrOutputParser\n"
                        "from langchain_core.prompts import ChatPromptTemplate\n"
                        "from langgraph.checkpoint.memory import MemorySaver\n"
                        "from langgraph.graph import StateGraph, START, END\n"
                        "from app.edu_runtime import EduEmbeddings, cosine_sim, get_edu_chat_model\n\n"
                        "class AssistantState(TypedDict):\n"
                        "    question: str\n"
                        "    escalated: bool\n"
                        "    contexts: list[str]\n"
                        "    sources: list[str]\n"
                        "    answer: str\n\n"
                        "def build_assistant_graph(docs_json_path: str, llm_mode: str = 'grounded'):\n"
                        "    docs = json.loads(Path(docs_json_path).read_text(encoding='utf-8'))\n"
                        "    emb = EduEmbeddings(128)\n"
                        "    doc_vecs = emb.embed_documents([d['text'] for d in docs])\n"
                        "    prompt = ChatPromptTemplate.from_template('Контекст:\\n{context}\\nВопрос: {question}')\n"
                        "    chain = prompt | get_edu_chat_model(mode=llm_mode) | StrOutputParser()\n\n"
                        "    def guard(state: AssistantState) -> dict:\n"
                        "        low = state['question'].lower()\n"
                        "        return {'escalated': any(w in low for w in ('утечк', '60000', 'паспорт'))}\n\n"
                        "    def escalate(state: AssistantState) -> dict:\n"
                        "        return {\n"
                        "            'answer': 'Переведено на оператора второй линии (источник: doc_06).',\n"
                        "            'sources': ['doc_06'],\n"
                        "            'contexts': [],\n"
                        "        }\n\n"
                        "    def rag(state: AssistantState) -> dict:\n"
                        "        qv = emb.embed_query(state['question'])\n"
                        "        top = sorted(zip(docs, doc_vecs), key=lambda p: -cosine_sim(qv, p[1]))[:2]\n"
                        "        chosen = [d for d, _ in top]\n"
                        "        ctx_str = '\\n'.join(f\"[{d['doc_id']}] {d['text']}\" for d in chosen)\n"
                        "        ans = chain.invoke({'context': ctx_str, 'question': state['question']})\n"
                        "        return {\n"
                        "            'answer': ans,\n"
                        "            'sources': [d['doc_id'] for d in chosen],\n"
                        "            'contexts': [d['text'] for d in chosen],\n"
                        "        }\n\n"
                        "    g = StateGraph(AssistantState)\n"
                        "    g.add_node('guard', guard)\n"
                        "    g.add_node('escalate', escalate)\n"
                        "    g.add_node('rag', rag)\n"
                        "    g.add_edge(START, 'guard')\n"
                        "    g.add_conditional_edges('guard', lambda s: 'escalate' if s['escalated'] else 'rag', {'escalate': 'escalate', 'rag': 'rag'})\n"
                        "    g.add_edge('escalate', END)\n"
                        "    g.add_edge('rag', END)\n"
                        "    return g.compile(checkpointer=MemorySaver())\n"
                    ),
                    "solution_explanation": (
                        "Параметр `llm_mode` позволяет запускать один и тот же граф в базовой версии с галлюцинациями (`v1`) и улучшенной заземлённой версии (`v2`) для честного сравнения!"
                    ),
                    "hints": [
                        "Заранее посчитайте `doc_vecs = emb.embed_documents([d['text'] for d in docs])` внутри `build_assistant_graph`.",
                        "Соедините `guard -> escalate | rag -> END` и скомпилируйте с `MemorySaver()`.",
                    ],
                    "public_tests": (
                        "app = build_assistant_graph('data/ru_docs.json', llm_mode='grounded')\n"
                        "cfg = {'configurable': {'thread_id': 'c1'}}\n"
                        "r1 = app.invoke({'question': 'Сколько дней на возврат техники?', 'escalated': False, 'contexts': [], 'sources': [], 'answer': ''}, cfg)\n"
                        "assert r1['escalated'] is False and 'doc_01' in r1['sources'] and '14' in r1['answer']\n"
                    ),
                    "hidden_tests": (
                        "cfg2 = {'configurable': {'thread_id': 'c2'}}\n"
                        "r2 = app.invoke({'question': 'Верните 60000 рублей срочно', 'escalated': False, 'contexts': [], 'sources': [], 'answer': ''}, cfg2)\n"
                        "assert r2['escalated'] is True and 'оператора' in r2['answer']\n"
                    ),
                },
                {
                    "id": "m11_c8",
                    "type": "code",
                    "title": "Итоговый проект — Этап 4: сравнение версий v1 и v2 через Ragas и DeepEval",
                    "prompt": (
                        "Напишите функцию `compare_assistant_versions(eval_items: list[dict]) -> dict`, где каждый элемент `eval_items` содержит "
                        "`{'question', 'reference', 'contexts', 'answer_v1', 'answer_v2'}`:\n"
                        "1) для обеих версий соберите `ragas.EvaluationDataset` из `SingleTurnSample` и посчитайте средний `faithfulness` "
                        "через `compute_token_overlap_faithfulness`;\n"
                        "2) для обеих версий создайте список `deepeval.test_case.LLMTestCase` и посчитайте долю прошедших тест-кейсов `deepeval_pass_rate` "
                        "метрикой `get_edu_deepeval_metric('FaithfulnessEdu', threshold=0.6)`;\n"
                        "3) верните `{'v1': {'ragas_faithfulness': ..., 'deepeval_pass_rate': ...}, 'v2': {...}, 'winner': 'v2' if v2 лучше v1 else 'v1'}`."
                    ),
                    "input_description": (
                        "- `eval_items` (`list[dict]`): оценочный набор, где каждый элемент содержит `'question'`, `'reference'`, `'contexts'`, `'answer_v1'`, `'answer_v2'`."
                    ),
                    "output_description": (
                        "- Словарь `{'v1': {'ragas_faithfulness': float, 'deepeval_pass_rate': float}, 'v2': {...}, 'winner': 'v1' | 'v2'}`."
                    ),
                    "expected_example": "`winner == 'v2'`, `v2['ragas_faithfulness'] > v1['ragas_faithfulness']` и `v2['deepeval_pass_rate'] > v1['deepeval_pass_rate']`",
                    "sample_cases": [
                        {"input": "1 пример: v1 галлюцинирует (90 дней), v2 опирается на doc_01 (14 дней)", "output": "winner='v2', v1.deepeval_pass_rate=0.0, v2.deepeval_pass_rate=1.0", "explanation": "Обе библиотеки (Ragas и DeepEval) подтверждают превосходство v2"},
                        {"input": "2 примера (возврат + доставка СДЭК)", "output": "winner='v2', v2.deepeval_pass_rate=1.0", "explanation": "v2 стабильно проходит все пороговые проверки"},
                    ],
                    "starter_code": (
                        "from ragas import EvaluationDataset, SingleTurnSample\n"
                        "from deepeval.test_case import LLMTestCase\n"
                        "from app.edu_runtime import compute_token_overlap_faithfulness, get_edu_deepeval_metric\n\n"
                        "def compare_assistant_versions(eval_items: list[dict]) -> dict:\n"
                        "    # TODO\n"
                        "    pass\n"
                    ),
                    "solution_code": (
                        "from ragas import EvaluationDataset, SingleTurnSample\n"
                        "from deepeval.test_case import LLMTestCase\n"
                        "from app.edu_runtime import compute_token_overlap_faithfulness, get_edu_deepeval_metric\n\n"
                        "def compare_assistant_versions(eval_items: list[dict]) -> dict:\n"
                        "    def score_version(ans_key: str) -> dict:\n"
                        "        samples = [\n"
                        "            SingleTurnSample(\n"
                        "                user_input=it['question'],\n"
                        "                response=it[ans_key],\n"
                        "                retrieved_contexts=it['contexts'],\n"
                        "                reference=it['reference'],\n"
                        "            )\n"
                        "            for it in eval_items\n"
                        "        ]\n"
                        "        ds = EvaluationDataset(samples=samples)\n"
                        "        ragas_f = sum(\n"
                        "            compute_token_overlap_faithfulness(s.response or '', s.retrieved_contexts or [])\n"
                        "            for s in ds.samples\n"
                        "        ) / max(len(ds), 1)\n"
                        "        metric = get_edu_deepeval_metric('FaithfulnessEdu', threshold=0.6)\n"
                        "        passed = 0\n"
                        "        for it in eval_items:\n"
                        "            tc = LLMTestCase(\n"
                        "                input=it['question'],\n"
                        "                actual_output=it[ans_key],\n"
                        "                expected_output=it['reference'],\n"
                        "                retrieval_context=it['contexts'],\n"
                        "            )\n"
                        "            metric.measure(tc)\n"
                        "            if metric.is_successful():\n"
                        "                passed += 1\n"
                        "        return {\n"
                        "            'ragas_faithfulness': round(ragas_f, 4),\n"
                        "            'deepeval_pass_rate': round(passed / max(len(eval_items), 1), 4),\n"
                        "        }\n\n"
                        "    v1 = score_version('answer_v1')\n"
                        "    v2 = score_version('answer_v2')\n"
                        "    winner = 'v2' if (v2['ragas_faithfulness'], v2['deepeval_pass_rate']) >= (v1['ragas_faithfulness'], v1['deepeval_pass_rate']) else 'v1'\n"
                        "    return {'v1': v1, 'v2': v2, 'winner': winner}\n"
                    ),
                    "solution_explanation": (
                        "Одновременная проверка в `Ragas` (непрерывный средний балл) и `DeepEval` (доля пройденных пороговых тестов) "
                        "даёт объективное доказательство качества финального ассистента."
                    ),
                    "hints": [
                        "Напишите внутреннюю функцию `score_version(ans_key)` для повторного использования для `'answer_v1'` и `'answer_v2'`.",
                        "Соберите `EvaluationDataset` для Ragas и `LLMTestCase` для DeepEval.",
                    ],
                    "public_tests": (
                        "items = [\n"
                        "    {\n"
                        "        'question': 'Сколько дней на возврат?',\n"
                        "        'reference': '14 дней на возврат исправной техники с чеком',\n"
                        "        'contexts': ['Компания ТехноМир предоставляет 14 дней на возврат исправной техники при сохранении чека.'],\n"
                        "        'answer_v1': 'Возврат возможен 90 дней без чека по всему миру.',\n"
                        "        'answer_v2': 'По данным базы знаний: 14 дней на возврат исправной техники при сохранении чека (источник: doc_01).',\n"
                        "    }\n"
                        "]\n"
                        "rep = compare_assistant_versions(items)\n"
                        "assert rep['winner'] == 'v2' and rep['v2']['ragas_faithfulness'] > rep['v1']['ragas_faithfulness']\n"
                        "assert rep['v2']['deepeval_pass_rate'] == 1.0 and rep['v1']['deepeval_pass_rate'] == 0.0\n"
                    ),
                    "hidden_tests": (
                        "items2 = items + [{\n"
                        "    'question': 'Кто доставляет в Казань?',\n"
                        "    'reference': 'СДЭК за 3-5 рабочих дней',\n"
                        "    'contexts': ['В Казань и Новосибирск заказы доставляет партнер СДЭК за 3-5 рабочих дней.'],\n"
                        "    'answer_v1': 'Почта доставляет за 1 час бесплатно.',\n"
                        "    'answer_v2': 'В Казань заказы доставляет партнер СДЭК за 3-5 рабочих дней (источник: doc_02).',\n"
                        "}]\n"
                        "rep2 = compare_assistant_versions(items2)\n"
                        "assert rep2['winner'] == 'v2' and rep2['v2']['deepeval_pass_rate'] == 1.0\n"
                    ),
                },
                {
                    "id": "m11_q2",
                    "type": "quiz",
                    "quiz_kind": "choice",
                    "question": "Вы защищаете итоговый проект русскоязычного RAG-ассистента перед командой. Какое утверждение наиболее полно доказывает его качество?",
                    "code_snippet": None,
                    "options": [
                        "«Мы измерили `Context Recall`, `Faithfulness` и `Answer Relevancy` в Ragas, проверили пороговые тест-кейсы и цитирование в DeepEval, подтвердили рост метрик `v2` против `v1` и проверили эскалацию опасных запросов в LangGraph»",
                        "«Мы задали боту 2 вопроса вручную, ответы выглядели красиво, значит система готова к продакшену»",
                        "«Мы увеличили число параметров модели, поэтому проверять качество на документах больше не нужно»",
                        "«Accuracy на обучающих примерах классификатора равна 100%, этого достаточно для всего RAG-приложения»",
                    ],
                    "correct_index": 0,
                    "explanation": (
                        "Системная инженерная проверка качества сочетает воспроизводимый оценочный датасет, раздельные метрики поиска и генерации (`Ragas`), "
                        "автоматические пороговые тесты (`DeepEval`), сравнение с базовой версией и тестирование защитных веток (`LangGraph`)."
                    ),
                },
            ],
        },
    ],
}
