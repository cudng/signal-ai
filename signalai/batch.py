"""Async batch runner: concurrency-bounded fan-out over all records."""

import asyncio

from signalai.classifier import classify
from signalai.config import get_settings
from signalai.schema import ClassifiedRequest, RequestRecord

settings = get_settings()


async def run(records: list[RequestRecord]) -> list[ClassifiedRequest]:

    done = 0
    total = len(records)
    sem = asyncio.Semaphore(settings.MAX_CONCURRENCY)

    async def worker(record):
        nonlocal done
        async with sem:
            result = await classify(record)
        done += 1
        print(f"\r{done}/{total} processed", end="", flush=True)
        return result

    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(worker(record)) for record in records]

    return [task.result() for task in tasks]
