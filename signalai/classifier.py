import asyncio
from datetime import UTC, datetime

from google.genai.errors import APIError  # noqa
from pydantic import ValidationError

from signalai.config import get_settings
from signalai.llm import extract
from signalai.prompts import FALLBACK_QUESTION, REPAIR_PROMPT
from signalai.schema import ClassifiedRequest, Extraction, RequestRecord

settings = get_settings()


async def classify(record: RequestRecord) -> ClassifiedRequest:
    last_error: str | None = None
    repair = None
    raw = None
    for attempt in range(settings.MAX_RETRIES):
        try:
            raw = await extract(record, repair)
            if raw:
                extraction = Extraction.model_validate_json(raw)

                return ClassifiedRequest(
                    request=record,
                    extraction=extraction,
                    status="ok",
                    processed_at=datetime.now(UTC),
                    attempts=attempt + 1,
                )
            else:
                last_error = f"Attempt {attempt + 1} failed. No response from LLM"
        except ValidationError as e:
            last_error = f"Attempt {attempt + 1} failed. Error: {e}"
            if raw:
                repair = REPAIR_PROMPT.format(error=e, previous=raw)

        except APIError as e:
            last_error = f"Attempt {attempt + 1} failed. API error: {e}"
            if attempt < settings.MAX_RETRIES - 1:
                await asyncio.sleep(2**attempt)

    return ClassifiedRequest(
        request=record,
        extraction=Extraction(
            category="поза скоупом",  # noqa
            short_summary="Не вдалося обробити запит",
            requested_actions=[],
            needs_clarification=True,
            clarifying_question=FALLBACK_QUESTION,
            target_department=None,
            priority="low",
        ),
        status="fallback",
        error=last_error,
        processed_at=datetime.now(UTC),
        attempts=settings.MAX_RETRIES,
    )
