"""Declarative data-quality expectation runner."""

from __future__ import annotations

import re


def _values(records, column):
    return [r.get(column) for r in records or []]


def _check_rule(records, rule):
    kind = rule.get("type")
    column = rule.get("column", "")
    values = _values(records, column)
    failures = 0
    examples = []
    if kind == "not_null":
        bad = [i for i, v in enumerate(values) if v is None or v == ""]
    elif kind == "range":
        low, high = rule.get("min"), rule.get("max")
        bad = [
            i
            for i, v in enumerate(values)
            if v is not None
            and (
                not isinstance(v, (int, float))
                or (low is not None and v < low)
                or (high is not None and v > high)
            )
        ]
    elif kind == "unique":
        seen, bad = set(), []
        for i, v in enumerate(values):
            key = repr(v)
            if key in seen:
                bad.append(i)
            seen.add(key)
    elif kind == "regex":
        pattern = re.compile(str(rule.get("pattern", "")))
        bad = [i for i, v in enumerate(values) if v is not None and not pattern.search(str(v))]
    elif kind == "in_set":
        allowed = {repr(x) for x in rule.get("values", [])}
        bad = [i for i, v in enumerate(values) if v is not None and repr(v) not in allowed]
    elif kind == "row_count":
        bad = [] if len(records or []) >= int(rule.get("min", 0)) else [0]
    else:
        raise ValueError(f"unknown rule type: {kind}")
    failures = len(bad)
    examples = [values[i] for i in bad[:3]]
    return {
        "type": kind,
        "column": column,
        "passed": failures == 0,
        "failures": failures,
        "checked": len(values),
        "examples": examples,
    }


def run_gates(records, rules):
    results = [_check_rule(records, rule) for rule in rules or []]
    return {
        "ok": all(r["passed"] for r in results),
        "results": results,
        "failed_rules": [r for r in results if not r["passed"]],
    }
