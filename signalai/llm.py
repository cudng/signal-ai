"""Async Gemini client: structured-JSON extraction for a single request."""

from google import genai  # noqa
from google.genai import types  # noqa

from signalai.config import get_settings
from signalai.schema import Extraction, RequestRecord
from signalai.prompts import SYSTEM_PROMPT


config = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    response_mime_type="application/json",
    response_schema=Extraction,
    temperature=0,
)

settings = get_settings()

client = genai.Client(api_key=settings.GEMINI_API_KEY)


async def extract(record: RequestRecord, repair: str | None = None) -> str | None:

    content = record.raw_text if not repair else f"{record.raw_text}\n\n{repair}"

    response = await client.aio.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=content,
        config=config,
    )

    return response.text
