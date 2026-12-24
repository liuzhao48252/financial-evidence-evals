"""Offline checks for direct lookups in an invented ledger."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def unique(pairs):
    row = dict(pairs)
    if len(row) != len(pairs):
        raise ValueError("Repeated key")
    return row


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def check(cells, question, prediction):
    if set(prediction) != {"amount", "unit", "sources"}:
        raise ValueError("Expected amount, unit and sources")
    amount, unit, refs = (prediction[k] for k in ("amount", "unit", "sources"))
    if (
        type(amount) != int
        or type(unit) != str
        or not isinstance(refs, list)
        or not all(type(s) == str for s in refs)
    ):
        raise ValueError("Invalid prediction format")
    if len(refs) != len(set(refs)):
        raise ValueError("Duplicate citation")
    targets = [
        key
        for key, c in cells.items()
        if (c["item"], c["year"]) == (question["item"], question["year"])
    ]
    if len(targets) != 1:
        raise ValueError("Ambiguous or missing lookup")
    key = targets[0]
    expected = cells[key]
    if not refs:
        label = "missing"
    elif any(k not in cells for k in refs):
        label = "unknown"
    elif key not in refs:
        label = "wrong"
    elif len(refs) > 1:
        label = "extra"
    else:
        label = "exact"
    value_ok = amount == expected["amount"]
    unit_ok = unit == expected["unit"]
    return {
        "value": value_ok,
        "unit": unit_ok,
        "citation": label,
        "pass": value_ok and unit_ok and label == "exact",
    }


def audit(data, answers):
    prompts = data["questions"]
    if not isinstance(answers, dict) or set(answers) != set(prompts):
        raise ValueError("Question IDs differ")
    rows = {k: check(data["cells"], q, answers[k]) for k, q in prompts.items()}
    return {
        "checks": rows,
        "amounts_correct": sum(r["value"] for r in rows.values()),
        "fully_supported": sum(r["pass"] for r in rows.values()),
        "n": len(rows),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("answers", nargs="?", type=Path, default=ROOT / "examples.json")
    print(
        json.dumps(
            audit(load(ROOT / "ledger.json"), load(p.parse_args().answers)), indent=2
        )
    )
