import json

from data_quality_gates import run_gates
from data_quality_gates.cli import main

RECORDS = [
    {"id": 1, "email": "a@example.com", "age": 30, "status": "active"},
    {"id": 1, "email": "not-an-email", "age": 200, "status": "banned"},
    {"id": 3, "email": None, "age": 25, "status": "active"},
]
RULES = [
    {"type": "not_null", "column": "email"},
    {"type": "unique", "column": "id"},
    {"type": "range", "column": "age", "min": 0, "max": 130},
    {"type": "regex", "column": "email", "pattern": r"@example\.com$"},
    {"type": "in_set", "column": "status", "values": ["active", "paused"]},
]


def test_gates_fail_with_counts():
    report = run_gates(RECORDS, RULES)
    assert report["ok"] is False
    failed = {r["type"] for r in report["failed_rules"]}
    assert failed == {"not_null", "unique", "range", "regex", "in_set"}


def test_gates_pass_clean():
    clean = [dict(r) for r in RECORDS]
    clean[1].update(id=2, email="b@example.com", age=40, status="paused")
    clean[2]["email"] = "c@example.com"
    assert run_gates(clean, RULES)["ok"] is True


def test_cli(tmp_path, capsys):
    data = tmp_path / "data.jsonl"
    data.write_text("\n".join(json.dumps(r) for r in RECORDS))
    rules = tmp_path / "rules.json"
    rules.write_text(json.dumps(RULES))
    assert main([str(data), "--rules", str(rules), "--format", "json", "--fail-on-failure"]) == 1
    assert '"ok": false' in capsys.readouterr().out
