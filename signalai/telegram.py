"""Send an aggregate digest to Telegram via the Bot API."""

import httpx

from signalai.config import get_settings

settings = get_settings()


def _format(summary: dict) -> str:
    lines = [
        "📊 SignalAI triage digest",
        f"Total: {summary['total']} | OK: {summary['ok']} | Fallback: {summary['fallback']}",
        "",
        "Categories:",
    ]
    for category, count in summary["by_category"].most_common():
        lines.append(f"- {category}: {count}")
    lines.append("")
    lines.append(f"Needs clarification: {len(summary['needs_clarification'])}")
    return "\n".join(lines)


async def send_digest(summary: dict) -> None:
    if not settings.TELEGRAM_BOT_TOKEN or not settings.TELEGRAM_CHAT_ID:
        print("Telegram not configured — skipping digest")
        return

    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": settings.TELEGRAM_CHAT_ID, "text": _format(summary)}

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload)
        response.raise_for_status()
    print("Telegram digest sent")
