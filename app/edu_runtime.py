"""Учебная среда запуска для NLP, Transformers, LangChain, LangGraph, Ragas и DeepEval.

Обеспечивает:
1. Совместимость pymorphy2/Natasha с Python 3.12 (`inspect.getargspec`).
2. Детерминированную учебную LLM (`EduChatModel`, совместимую с `langchain_core.language_models.BaseChatModel`),
   не требующую платных API-ключей и интернета.
3. Локальные детерминированные эмбеддинги (`EduEmbeddings`) на базе символьно-словных n-грамм.
4. Учебный офлайн-адаптер для DeepEval (`EduDeepEvalLLM`) и метрики Ragas/DeepEval.
5. Компактную локальную модель `transformers` (`BertConfig` + `PreTrainedTokenizerFast`)
   для обучения и инференса за <1 секунду на CPU без загрузки гигабайтных весов.
"""

from __future__ import annotations

import collections
import inspect
import json
import math
import re
from pathlib import Path
from typing import Any, List, Optional

# --- 1. Совместимость pymorphy2 / Natasha с Python 3.12 ---
if not hasattr(inspect, "getargspec"):
    _ArgSpec = collections.namedtuple("ArgSpec", "args varargs keywords defaults")

    def _compat_getargspec(func: Any) -> Any:
        fs = inspect.getfullargspec(func)
        return _ArgSpec(fs.args, fs.varargs, fs.varkw, fs.defaults)

    inspect.getargspec = _compat_getargspec  # type: ignore[attr-defined]


def normalize_tokens(text: str) -> list[str]:
    """Простая русско-английская токенизация для детерминированных учебных эмбеддингов."""
    return re.findall(r"[а-яёa-z0-9]+", text.lower())


def cosine_sim(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


class EduEmbeddings:
    """Детерминированные учебные эмбеддинги фиксированной размерности (hashing trick по словам и триграммам).

    Совместимы по интерфейсу с LangChain Embeddings (`embed_documents`, `embed_query`).
    """

    def __init__(self, dim: int = 128) -> None:
        self.dim = dim

    def _embed_one(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        words = normalize_tokens(text)
        features: list[tuple[str, float]] = []
        for w in words:
            features.append((f"w:{w}", 2.0))
            if len(w) >= 4:
                features.append((f"p:{w[:4]}", 1.5))
            if len(w) >= 3:
                for i in range(len(w) - 2):
                    features.append((f"g:{w[i:i+3]}", 0.7))
        for feat, weight in features:
            h = 0
            for ch in feat:
                h = (h * 31 + ord(ch)) & 0xFFFFFFFF
            idx = h % self.dim
            sign = 1.0 if ((h >> 16) & 1) == 0 else -1.0
            vec[idx] += sign * weight
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_one(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed_one(text)


def _extract_relevant_sentence(question: str, context: str) -> str:
    q_words = {w[:4] for w in normalize_tokens(question) if len(w) >= 3}
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", context.strip()) if s.strip()]
    if not sentences:
        return context.strip()
    best = sentences[0]
    best_score = -1
    for s in sentences:
        s_words = {w[:4] for w in normalize_tokens(s) if len(w) >= 3}
        score = len(q_words & s_words)
        if score > best_score:
            best_score = score
            best = s
    return best


def _edu_generate_text(prompt_text: str, mode: str = "grounded") -> str:
    """Генерирует воспроизводимый ответ в учебном режиме по тексту промта."""
    low = prompt_text.lower()

    # Структурированный JSON-режим, если в промте явно просят JSON
    if "верни json" in low or "формат json" in low or "json_schema" in low:
        topic = "общий"
        if "доставк" in low or "сдэк" in low or "курьер" in low:
            topic = "доставка"
        elif "возврат" in low or "гарант" in low:
            topic = "возврат"
        elif "vpn" in low or "wireguard" in low:
            topic = "ит"
        elif "персональн" in low or "паспорт" in low or "утечк" in low:
            topic = "безопасность"
        elif "бонус" in low or "кэшбэк" in low or "лояльн" in low:
            topic = "лояльность"

        needs_human = any(
            kw in low for kw in ("50000", "60000", "75000", "100000", "утечк", "паспорт", "эскалац")
        )
        return json.dumps(
            {
                "topic": topic,
                "needs_human": needs_human,
                "confidence": 0.92 if not needs_human else 0.88,
            },
            ensure_ascii=False,
        )

    # RAG-режим: выделяем контекст и вопрос
    ctx_match = re.search(r"контекст\s*:\s*(.*?)(?:вопрос\s*:|$)", prompt_text, flags=re.S | re.I)
    q_match = re.search(r"вопрос\s*:\s*(.*)", prompt_text, flags=re.S | re.I)
    if ctx_match and q_match:
        context = ctx_match.group(1).strip()
        question = q_match.group(1).strip()
        if not context or len(context) < 10:
            return "В предоставленных документах нет достаточной информации для ответа."
        if mode == "hallucinating":
            return (
                "По общим правилам возврат возможен в течение 90 дней, "
                "а доставка всегда бесплатна по всему миру за 1 час."
            )
        # Находим ID источников в контексте, если они есть
        doc_ids = re.findall(r"\[?(doc_\d+)\]?", context)
        src_suffix = f" (источник: {', '.join(dict.fromkeys(doc_ids))})" if doc_ids else ""
        best = _extract_relevant_sentence(question, context)
        return f"По данным базы знаний: {best}{src_suffix}"

    # Простой учебный диалог
    return f"[Учебный режим LLM] Получен запрос ({len(prompt_text)} симв.): {prompt_text[:120]}"


def get_edu_chat_model(mode: str = "grounded") -> Any:
    """Возвращает `EduChatModel` — наследник `langchain_core.language_models.chat_models.BaseChatModel`."""
    from langchain_core.language_models.chat_models import BaseChatModel
    from langchain_core.messages import AIMessage, BaseMessage
    from langchain_core.outputs import ChatGeneration, ChatResult

    class EduChatModel(BaseChatModel):
        edu_mode: str = mode

        @property
        def _llm_type(self) -> str:
            return f"pyai-edu-chat-{self.edu_mode}"

        def _generate(
            self,
            messages: List[BaseMessage],
            stop: Optional[List[str]] = None,
            run_manager: Any = None,
            **kwargs: Any,
        ) -> ChatResult:
            joined = "\n".join(str(m.content) for m in messages)
            text = _edu_generate_text(joined, mode=self.edu_mode)
            return ChatResult(generations=[ChatGeneration(message=AIMessage(content=text))])

    return EduChatModel(edu_mode=mode)


def build_local_tiny_bert(vocab_texts: list[str], num_labels: int = 2) -> tuple[Any, Any]:
    """Создаёт локальный токенизатор `PreTrainedTokenizerFast` (WordPiece) и мини-модель `BertForSequenceClassification`.

    Работает полностью офлайн и воспроизводимо для `transformers==5.17.0`.
    """
    import torch
    from tokenizers import Tokenizer, models, pre_tokenizers, trainers
    from transformers import BertConfig, BertForSequenceClassification, PreTrainedTokenizerFast

    torch.manual_seed(42)
    tok = Tokenizer(models.WordPiece(unk_token="[UNK]"))
    tok.pre_tokenizer = pre_tokenizers.Whitespace()
    trainer = trainers.WordPieceTrainer(
        vocab_size=256,
        min_frequency=1,
        special_tokens=["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]"],
    )
    tok.train_from_iterator(vocab_texts, trainer=trainer)
    hf_tokenizer = PreTrainedTokenizerFast(
        tokenizer_object=tok,
        pad_token="[PAD]",
        unk_token="[UNK]",
        cls_token="[CLS]",
        sep_token="[SEP]",
        mask_token="[MASK]",
    )
    cfg = BertConfig(
        vocab_size=hf_tokenizer.vocab_size,
        hidden_size=32,
        num_hidden_layers=2,
        num_attention_heads=2,
        intermediate_size=64,
        max_position_embeddings=64,
        num_labels=num_labels,
    )
    model = BertForSequenceClassification(cfg)
    return hf_tokenizer, model


def compute_token_overlap_faithfulness(answer: str, contexts: list[str]) -> float:
    """Учебная детерминированная оценка опоры ответа на контекст (доля значимых основ из ответа в контексте)."""
    stop = {"данных", "базы", "знаний", "источник", "есть", "это", "для", "при", "или", "что", "как"}
    ans_stems = {w[:5] for w in normalize_tokens(answer) if len(w) >= 4 and w not in stop}
    if not ans_stems:
        return 0.0
    ctx_stems = {w[:5] for c in contexts for w in normalize_tokens(c) if len(w) >= 4}
    supported = len(ans_stems & ctx_stems)
    return round(supported / len(ans_stems), 4)


def compute_context_recall(reference: str, contexts: list[str]) -> float:
    """Доля ключевых терминов эталонного ответа, найденных в извлечённых фрагментах."""
    ref_stems = {w[:5] for w in normalize_tokens(reference) if len(w) >= 4}
    if not ref_stems:
        return 1.0
    ctx_stems = {w[:5] for c in contexts for w in normalize_tokens(c) if len(w) >= 4}
    return round(len(ref_stems & ctx_stems) / len(ref_stems), 4)


def compute_answer_relevancy(question: str, answer: str) -> float:
    """Косинусное сходство учебных эмбеддингов вопроса и ответа (ограничено [0, 1])."""
    emb = EduEmbeddings(dim=128)
    sim = cosine_sim(emb.embed_query(question), emb.embed_query(answer))
    return round(max(0.0, min(1.0, (sim + 0.35) / 1.15)), 4)


def get_edu_deepeval_metric(name: str = "FaithfulnessEdu", threshold: float = 0.6) -> Any:
    """Создаёт воспроизводимую учебную метрику на базе реального `deepeval.metrics.BaseMetric`."""
    from deepeval.metrics import BaseMetric
    from deepeval.test_case import LLMTestCase

    class EduGroundedMetric(BaseMetric):
        def __init__(self, metric_name: str, threshold_val: float) -> None:
            self.threshold = threshold_val
            self._name = metric_name
            self.score = 0.0
            self.success = False
            self.reason = ""

        @property
        def __name__(self) -> str:  # type: ignore[override]
            return self._name

        def measure(self, test_case: LLMTestCase) -> float:
            contexts = test_case.retrieval_context or []
            answer = test_case.actual_output or ""
            if "relevan" in self._name.lower():
                self.score = compute_answer_relevancy(test_case.input, answer)
                self.reason = f"Релевантность ответа вопросу: {self.score:.2f} (порог {self.threshold:.2f})"
            elif "recall" in self._name.lower():
                ref = test_case.expected_output or ""
                self.score = compute_context_recall(ref, contexts)
                self.reason = f"Полнота контекста относительно эталона: {self.score:.2f} (порог {self.threshold:.2f})"
            else:
                self.score = compute_token_overlap_faithfulness(answer, contexts)
                self.reason = f"Опора ответа на найденные фрагменты: {self.score:.2f} (порог {self.threshold:.2f})"
            self.success = self.score >= self.threshold
            return self.score

        async def a_measure(self, test_case: LLMTestCase) -> float:
            return self.measure(test_case)

        def is_successful(self) -> bool:
            return self.success

    return EduGroundedMetric(name, threshold)
