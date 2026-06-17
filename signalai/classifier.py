"""Per-request orchestration: extract, validate, repair-retry, fallback."""

import asyncio
import re
from datetime import UTC, datetime

from google.genai.errors import APIError  # noqa
from pydantic import ValidationError

from signalai.config import get_settings
from signalai.llm import extract
from signalai.prompts import FALLBACK_QUESTION, REPAIR_PROMPT
from signalai.schema import ClassifiedRequest, Extraction, RequestRecord

settings = get_settings()


def parse_retry_delay(error, default: float = 60.0) -> float:
    match = re.search(r"retry in ([\d.]+)s", str(error))
    return float(match.group(1)) if match else default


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
            if attempt == settings.MAX_RETRIES - 1:
                break
            if e.code == 429:
                delay = parse_retry_delay(e)
                print(
                    f"\nRate limit hit — waiting {delay:.0f}s... (request {record.id})",
                    flush=True,
                )
                await asyncio.sleep(delay + 1)
            else:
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
