# CSV HTML Report

> **Self-made demo / sample project** — built by me to demonstrate data
> reporting skills. It is not client work, and the sample data is
> invented.

Turns a CSV file into one clean, standalone HTML report page (inline
CSS, no external assets — easy to email or archive). Pure Python 3
standard library, no dependencies.

## What it does

- Detects numeric columns (every non-empty cell must parse as a number)
- Summary table per numeric column: count, sum, average, min, max
- Full data table below the summary
- All values are HTML-escaped, so cell content cannot break the page

## Usage

```bash
python3 csv_html_report.py sample_sales.csv -o sample_report.html --title "Sample Sales Report"
```

Without `-o`, the HTML is printed to stdout.

See `sample_sales.csv` and the generated `sample_report.html`.

## Tests

```bash
python3 -m unittest test_csv_html_report -v
```

## Limitations

First CSV row is treated as the header. Thousands separators inside
numbers (`1,250`) are accepted when computing stats.
