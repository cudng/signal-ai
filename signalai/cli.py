import argparse
import asyncio

from signalai.batch import run as run_batch
from signalai.io_files import get_data, write_json, write_text
from signalai.report import render_markdown, summarize


def main():
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--input", required=True)
    run_parser.add_argument("--out", default="output.json")
    run_parser.add_argument("--report", default="report.md")
    args = parser.parse_args()
    records = get_data(args.input)
    print(f"Loaded {len(records)} requests from {args.input}")
    results = asyncio.run(run_batch(records))
    write_json(results, args.out)
    print(f"Wrote {len(results)} records → {args.out}")
    write_text(render_markdown(summarize(results)), args.report)
    print(f"Wrote report → {args.report}")


if __name__ == "__main__":
    main()
