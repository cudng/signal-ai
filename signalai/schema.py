"""Pydantic models: validated input, LLM extraction, and the final record."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class RequestRecord(BaseModel):
    id: str
    channel: str
    timestamp: datetime
    raw_text: str


class Extraction(BaseModel):
    category: Literal[
        "автоматизація",
        "інтеграція",
        "звіт/аналітика",
        "баг/підтримка",
        "питання/консультація",
        "поза скоупом",  # noqa
    ] = Field(
        description=(
            "Тип запиту — обери одну категорію, що найточніше відображає суть. "
            "'поза скоупом' — якщо запит не стосується задач AI-юніту."  # noqa
        )
    )
    target_department: (
        Literal["маркетинг", "продажі", "аналітика", "PM", "HR", "інше"] | None
    ) = Field(
        description=(
            "Відділ-замовник. Обери зі списку; 'інше' — якщо відділ названо, "
            "але його немає в списку; null — якщо відділ не згадано."
        )
    )
    priority: Literal["low", "medium", "high"] = Field(
        description=(
            "Терміновість, виведена з тону й змісту: high — явний блокер/дедлайн; "
            "medium — звичайний робочий запит; low — довідкове, без дедлайну."
        )
    )
    short_summary: str = Field(
        min_length=1,
        description="Суть запиту одним коротким реченням.",
    )
    requested_actions: list[str] = Field(
        description=(
            "Список конкретних дій, які просять виконати. "
            "Порожній список, якщо явних дій немає."
        )
    )
    needs_clarification: bool = Field(
        description=(
            "true, якщо запит надто розмитий, щоб брати в роботу "
            "(немає мети, конкретного прохання або незрозумілий скоуп)."  # noqa
        )
    )
    clarifying_question: str | None = Field(
        description=(
            "Питання до замовника. Заповнюй лише коли needs_clarification=true; "
            "інакше null."
        )
    )


class ClassifiedRequest(BaseModel):
    request: RequestRecord
    extraction: Extraction
    status: Literal["ok", "fallback"]
    attempts: int = 0
    error: str | None = None
    processed_at: datetime | None = None
