"""CSV to standalone HTML report (self-made demo).

Turns a CSV file into one clean, self-contained HTML page (inline CSS,
no external assets) with:
- summary stats per numeric column (count, sum, average, min, max)
- the full data table

All cell values are HTML-escaped. Stdlib only.
"""

from __future__ import annotations

import argparse
import csv
import html
import sys
from pathlib import Path

_CSS = """
body { font-family: system-ui, Arial, sans-serif; margin: 2rem; color: #1a1a1a; }
h1 { font-size: 1.4rem; }
table { border-collapse: collapse; margin: 1rem 0 2rem; }
th, td { border: 1px solid #ccc; padding: 0.35rem 0.7rem; text-align: left; }
th { background: #f0f0f0; }
td.num { text-align: right; font-variant-numeric: tabular-nums; }
.meta { color: #555; }
"""


def read_csv(path: Path) -> tuple[list[str], list[list[str]]]:
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        rows = [row for row in csv.reader(handle) if row]
    if not rows:
        return [], []
    header, data = rows[0], rows[1:]
    width = len(header)
    data = [(row + [""] * width)[:width] for row in data]
    return header, data


def column_stats(header: list[str], data: list[list[str]]) -> dict[str, dict]:
    """Stats for columns where every non-empty cell parses as a number."""
    stats: dict[str, dict] = {}
    for index, name in enumerate(header):
        values: list[float] = []
        numeric = True
        for row in data:
            cell = row[index].strip()
            if cell == "":
                continue
            try:
                values.append(float(cell.replace(",", "")))
            except ValueError:
                numeric = False
                break
        if numeric and values:
            total = sum(values)
            stats[name] = {
                "count": len(values),
                "sum": total,
                "avg": total / len(values),
                "min": min(values),
                "max": max(values),
            }
    return stats


def _fmt(value: float) -> str:
    if value == int(value):
        return f"{int(value):,}"
    return f"{value:,.2f}"


def build_html(header: list[str], data: list[list[str]], title: str) -> str:
    stats = column_stats(header, data)
    esc = html.escape
    parts = [
        "<!DOCTYPE html>",
        '<html lang="en"><head><meta charset="utf-8">',
        f"<title>{esc(title)}</title><style>{_CSS}</style></head><body>",
        f"<h1>{esc(title)}</h1>",
        f'<p class="meta">{len(data)} rows &middot; {len(header)} columns</p>',
    ]
    if stats:
        parts.append("<h2>Numeric summary</h2><table>")
        parts.append(
            "<tr><th>Column</th><th>Count</th><th>Sum</th>"
            "<th>Average</th><th>Min</th><th>Max</th></tr>"
        )
        for name, s in stats.items():
            parts.append(
                f"<tr><td>{esc(name)}</td>"
                f'<td class="num">{s["count"]}</td>'
                f'<td class="num">{_fmt(s["sum"])}</td>'
                f'<td class="num">{_fmt(s["avg"])}</td>'
                f'<td class="num">{_fmt(s["min"])}</td>'
                f'<td class="num">{_fmt(s["max"])}</td></tr>'
            )
        parts.append("</table>")
    parts.append("<h2>Data</h2><table>")
    parts.append(
        "<tr>" + "".join(f"<th>{esc(name)}</th>" for name in header) + "</tr>"
    )
    numeric_columns = set(stats)
    for row in data:
        cells = []
        for name, cell in zip(header, row):
            cls = ' class="num"' if name in numeric_columns else ""
            cells.append(f"<td{cls}>{esc(cell)}</td>")
        parts.append("<tr>" + "".join(cells) + "</tr>")
    parts.append("</table></body></html>")
    return "\n".join(parts) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build an HTML report from a CSV file.")
    parser.add_argument("input", help="input CSV file")
    parser.add_argument("-o", "--output", help="output HTML file (default: stdout)")
    parser.add_argument("--title", help="report title (default: input file name)")
    args = parser.parse_args(argv)

    header, data = read_csv(Path(args.input))
    if not header:
        print("error: CSV file is empty", file=sys.stderr)
        return 2
    page = build_html(header, data, args.title or Path(args.input).stem)
    if args.output:
        Path(args.output).write_text(page, encoding="utf-8")
        print(f"Wrote {args.output} ({len(data)} rows, {len(header)} columns)")
    else:
        sys.stdout.write(page)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
