"""Enforce independent unit line and branch coverage floors."""

import argparse
import json
from pathlib import Path

MINIMUM_PERCENT = 95


def check_coverage(report: dict) -> bool:
    if report["meta"]["branch_coverage"] is not True:
        raise ValueError("The report must measure branch coverage.")

    totals = report["totals"]
    metrics = (
        ("Line", totals["covered_lines"], totals["num_statements"]),
        ("Branch", totals["covered_branches"], totals["num_branches"]),
    )
    passed = True
    for label, covered, total in metrics:
        if type(covered) is not int or type(total) is not int or total <= 0 or not 0 <= covered <= total:
            raise ValueError(f"Invalid {label.lower()} coverage counts.")
        meets_floor = covered * 100 >= MINIMUM_PERCENT * total
        verdict = "PASS" if meets_floor else "FAIL"
        print(f"{label} coverage: {covered}/{total} ({100 * covered / total:.2f}%) — {verdict}")
        passed &= meets_floor
    return passed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        report = json.loads(args.report.read_text(encoding="utf-8"))
        return 0 if check_coverage(report) else 1
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Coverage evidence is missing or invalid: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
