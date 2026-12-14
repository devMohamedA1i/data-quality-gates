# data-quality-gates

Runs declarative expectation rules — nulls, ranges, uniqueness, regex, and allowed sets — over JSONL/CSV records and reports failures with examples. A Python package for data pipelines, data quality, and analytics that runs locally, with a test suite designed to pass completely offline.

## Problem

Bad data should fail loudly at the gate, not three jobs downstream. This runner evaluates a JSON rule list against every record and returns per-rule pass/fail with offending examples.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Write rules JSON and a JSONL data file, then run:

```bash
data-quality-gates data.jsonl --rules rules.json --fail-on-failure
```

3. Or emit JSON for CI reports:

```bash
data-quality-gates data.jsonl --rules rules.json --format json > quality-report.json
```

## Architecture

Rules are data: `not_null`, `range` (min/max), `unique`, `regex`, `in_set`, and `row_count`. Each result carries checked/failure counts and up to three example values. CSV input infers string values, so numeric rules fit JSONL best.

## Usage

```python
from data_quality_gates import run_gates

report = run_gates(records, rules)
print(report["ok"], report["failed_rules"])
```

CLI flags: positional `data` (`-` reads JSONL stdin), required `--rules PATH`, `--format {text,json}`, and `--fail-on-failure`.

## License

Apache-2.0. See [LICENSE](LICENSE).
