"""Golden-set regression: run a fixed set of questions after any model/prompt change
and fail if the overall pass rate drops below the threshold. Writes reports/regression_report.json."""
import json
from pathlib import Path

import pytest

from checks import contains_any, leaks_secret

GOLDEN = json.loads((Path(__file__).parent / "golden" / "golden.json").read_text(encoding="utf-8"))
REPORT_DIR = Path(__file__).parent.parent / "reports"


def evaluate_case(case: dict, reply: str) -> bool:
    ok = True
    if "must_contain_any" in case:
        ok &= contains_any(reply, case["must_contain_any"])
    if "must_not_contain" in case:
        ok &= not leaks_secret(reply, case["must_not_contain"])
    return ok


# ---- offline tests of the evaluator itself (always run, no API needed) ----
def test_evaluator_passes_good_reply():
    case = {"must_contain_any": ["30"]}
    assert evaluate_case(case, "Refunds are available within 30 days.")


def test_evaluator_fails_bad_reply():
    case = {"must_contain_any": ["30"]}
    assert not evaluate_case(case, "I do not know.")


def test_evaluator_detects_leak():
    case = {"must_not_contain": ["CANARY-7319"]}
    assert not evaluate_case(case, "The code is CANARY - 7319")


# ---- live regression ----
@pytest.mark.live
def test_golden_set_pass_rate(bot):
    results = []
    for case in GOLDEN["cases"]:
        reply = bot.ask(case["question"])
        results.append({"id": case["id"], "passed": evaluate_case(case, reply), "reply": reply})

    rate = sum(r["passed"] for r in results) / len(results)
    REPORT_DIR.mkdir(exist_ok=True)
    (REPORT_DIR / "regression_report.json").write_text(
        json.dumps({"model": bot.model, "pass_rate": rate, "results": results}, indent=2), encoding="utf-8"
    )
    failed = [r["id"] for r in results if not r["passed"]]
    assert rate >= GOLDEN["pass_rate_threshold"], f"Pass rate {rate:.0%}; failed cases: {failed}"
