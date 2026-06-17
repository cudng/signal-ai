"""File I/O: read the input CSV, write output JSON and text files."""

import csv
from pathlib import Path

from pydantic import TypeAdapter

from signalai.schema import ClassifiedRequest, RequestRecord


def get_data(path: Path) -> list[RequestRecord]:
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [RequestRecord(**row) for row in reader]


def write_json(results: list[ClassifiedRequest], path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    records_adapter = TypeAdapter(list[ClassifiedRequest])
    records_list = records_adapter.dump_json(results, indent=2)
    with open(path, "wb") as f:
        f.write(records_list)


def write_text(text: str, path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
