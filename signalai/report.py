"""Aggregate a batch into a summary dict and render the markdown report."""

from collections import Counter

from signalai.schema import ClassifiedRequest


def _table(header: str, counter: Counter) -> str:
    lines = [f"| {header} | Count |", "|---|---|"]
    for key, count in counter.most_common():
        label = key if key is not None else "(не вказано)"
        lines.append(f"| {label} | {count} |")
    return "\n".join(lines)


def summarize(results: list[ClassifiedRequest]) -> dict:
    ok_rows = [r for r in results if r.status == "ok"]
    total = len(results)
    ok = len(ok_rows)
    fallback = total - ok
    by_category = Counter(r.extraction.category for r in ok_rows)
    by_priority = Counter(r.extraction.priority for r in ok_rows)
    by_department = Counter(r.extraction.target_department for r in ok_rows)
    needs_clarification = [
        {
            "id": r.request.id,
            "summary": r.extraction.short_summary,
            "question": r.extraction.clarifying_question,
        }
        for r in ok_rows
        if r.extraction.needs_clarification
    ]

    return {
        "total": total,
        "ok": ok,
        "fallback": fallback,
        "by_category": by_category,
        "by_priority": by_priority,
        "by_department": by_department,
        "needs_clarification": needs_clarification,
    }


def render_markdown(summary: dict) -> str:
    sections = [
        "# Request Triage Report",
        f"**Total:** {summary['total']} | "
        f"**OK:** {summary['ok']} | "
        f"**Fallback:** {summary['fallback']}",
        "## By category\n" + _table("Category", summary["by_category"]),
        "## By priority\n" + _table("Priority", summary["by_priority"]),
        "## By department\n" + _table("Department", summary["by_department"]),
    ]

    clarifications = summary["needs_clarification"]
    if clarifications:
        lines = [
            "## Needs clarification",
            "| ID | Summary | Question |",
            "|---|---|---|",
        ]
        for item in clarifications:
            lines.append(f"| {item['id']} | {item['summary']} | {item['question']} |")
        sections.append("\n".join(lines))
    else:
        sections.append("## Needs clarification\n_Уточнень не потрібно._")

    return "\n\n".join(sections)
