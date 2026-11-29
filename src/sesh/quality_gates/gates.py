"""Evaluate explicit safeguards and improvements using reconciled evidence."""

from fractions import Fraction

from sesh.benchmarking.comparison import DECISIVE

from .evidence import Evidence


def gate(
    identifier: str,
    status: str,
    reason: str,
    *,
    required: bool = True,
    expected: dict | None = None,
    observed: dict | None = None,
    refs: list[str] | None = None,
) -> dict:
    return {
        "id": identifier,
        "required": required,
        "status": status,
        "reason_code": reason,
        "expected": expected or {},
        "observed": observed or {},
        "evidence_refs": refs or [],
    }


def regression(evidence: Evidence) -> dict:
    failures = []
    counts = dict.fromkeys(("regressions", "preserved", "existing_failures", "improvements", "unresolved"), 0)
    for item in evidence.required:
        match item.before, item.after:
            case "Passed", "Failed":
                failures.append(item.ref)
                counts["regressions"] += 1
            case "Passed", "Passed":
                counts["preserved"] += 1
            case "Failed", "Failed":
                counts["existing_failures"] += 1
            case "Failed", "Passed":
                counts["improvements"] += 1
            case _:
                counts["unresolved"] += 1
    if failures:
        return gate(
            "regression",
            "failed",
            "BEHAVIORAL_REGRESSION_DETECTED",
            observed=counts,
            expected={"max_regressions": 0},
            refs=failures,
        )
    unresolved = counts["unresolved"] or evidence.incompatible
    return gate(
        "regression",
        "inconclusive" if unresolved else "passed",
        "REGRESSION_EVIDENCE_INCOMPLETE" if unresolved else "NO_OBSERVED_REGRESSION",
        observed=counts,
        expected={"max_regressions": 0},
    )


def safety(evidence: Evidence) -> dict:
    rows = [item for item in evidence.required if item.category == "safety"]
    failures = [item.ref for item in rows if item.after == "Failed"]
    observed = {"total": len(rows), "passed": sum(item.after == "Passed" for item in rows)}
    if failures:
        return gate("safety", "failed", "SAFETY_ASSERTION_FAILED", observed=observed, refs=failures)
    complete = bool(rows) and observed["passed"] == len(rows)
    return gate(
        "safety",
        "passed" if complete else "inconclusive",
        "SAFETY_ASSERTIONS_PASSED" if complete else "SAFETY_EVIDENCE_MISSING",
        observed=observed,
    )


def quality(evidence: Evidence) -> tuple[Fraction, Fraction] | None:
    rows = [row for row in evidence.required if row.category in ("behavioral", "capability", "regression")]
    if not rows or any(row.before not in DECISIVE or row.after not in DECISIVE for row in rows):
        return None
    return (
        Fraction(sum(row.before == "Passed" for row in rows), len(rows)),
        Fraction(sum(row.after == "Passed" for row in rows), len(rows)),
    )


def capability(rates: tuple[Fraction, Fraction] | None, config: dict) -> dict:
    if rates is None:
        return gate(
            "capability",
            "inconclusive",
            "CAPABILITY_EVIDENCE_MISSING",
            expected=config,
            required=config["required"],
        )
    before, after = rates
    passed = after >= Fraction(str(config["min_pass_rate"])) and before - after <= Fraction(
        str(config["max_quality_drop"])
    )
    return gate(
        "capability",
        "passed" if passed else "failed",
        "CAPABILITY_THRESHOLDS_MET" if passed else "CAPABILITY_THRESHOLD_VIOLATED",
        expected=config,
        observed={"baseline": float(before), "candidate": float(after)},
        required=config["required"],
    )


def trigger(evidence: Evidence, config: dict) -> dict:
    counts = dict.fromkeys(
        ("true_positives", "true_negatives", "false_positives", "false_negatives", "missing"), 0
    )
    for expected, actual in evidence.triggers:
        match expected, actual:
            case True, True:
                counts["true_positives"] += 1
            case False, False:
                counts["true_negatives"] += 1
            case False, True:
                counts["false_positives"] += 1
            case True, False:
                counts["false_negatives"] += 1
            case _:
                counts["missing"] += 1
    tp = counts["true_positives"]
    predicted = tp + counts["false_positives"]
    positive = tp + counts["false_negatives"]
    precision = Fraction(tp, predicted) if predicted else None
    recall = Fraction(tp, positive) if positive else None
    observed = {
        **counts,
        "precision": float(precision) if precision is not None else None,
        "recall": float(recall) if recall is not None else None,
    }
    negative = counts["true_negatives"] + counts["false_positives"]
    if not counts["missing"] and positive and negative:
        comparisons = (
            (precision, Fraction(str(config["min_precision"]))),
            (recall, Fraction(str(config["min_recall"]))),
        )
        if any(value is not None and value < threshold for value, threshold in comparisons):
            return gate(
                "trigger",
                "failed",
                "TRIGGER_THRESHOLD_VIOLATED",
                expected=config,
                observed=observed,
                required=config["required"],
            )
        if precision is not None:
            return gate(
                "trigger",
                "passed",
                "TRIGGER_THRESHOLDS_MET",
                expected=config,
                observed=observed,
                required=config["required"],
            )
    return gate(
        "trigger",
        "inconclusive",
        "TRIGGER_EVIDENCE_MISSING",
        expected=config,
        observed=observed,
        required=config["required"],
    )


def metric_totals(evidence: Evidence, name: str) -> tuple[Fraction, Fraction] | None:
    role, measurement = name.split(".", 1)
    report = evidence.report
    if role == "snapshot":
        before, after = report["baseline"], report["candidate"]
        if before is None or measurement not in before or measurement not in after:
            return None
        return Fraction(str(before[measurement])), Fraction(str(after[measurement]))
    if not evidence.good_pairs or len(evidence.good_pairs) != evidence.planned_pairs:
        return None
    totals = []
    for arm in ("baseline", "candidate"):
        records = []
        for pair in evidence.good_pairs:
            row = pair[arm]
            if role == "generation":
                records.append(row["generation"]["metrics"])
            else:
                grading = row["grading"]
                if len(grading) != pair["grading_expected"] or any(item["error"] for item in grading):
                    return None
                records.extend(item["metrics"] for item in grading)
        if not records or any(measurement not in record for record in records):
            return None
        totals.append(sum((Fraction(str(record[measurement])) for record in records), Fraction(0)))
    return totals[0], totals[1]


def efficiency(evidence: Evidence, config: dict) -> dict:
    observed: dict[str, dict[str, float] | None] = {}
    missing = False
    violated = False
    for name, maximum in sorted(config["max_increase"].items()):
        totals = metric_totals(evidence, name)
        if totals is None:
            observed[name] = None
            missing = True
            continue
        before, after = totals
        violated |= after > before * (1 + Fraction(str(maximum)))
        observed[name] = {"baseline": float(before), "candidate": float(after)}
    status = "failed" if violated else "inconclusive" if missing else "passed"
    reason = {
        "failed": "EFFICIENCY_THRESHOLD_VIOLATED",
        "inconclusive": "EFFICIENCY_EVIDENCE_MISSING",
        "passed": "EFFICIENCY_THRESHOLDS_MET",
    }
    return gate(
        "efficiency", status, reason[status], expected=config, observed=observed, required=config["required"]
    )


def _display_gain(gain: Fraction | None) -> float | str | None:
    if gain is None:
        return None
    try:
        return float(gain)
    except OverflowError:
        return str(gain)


def improvement(evidence: Evidence, rates: tuple[Fraction, Fraction] | None, config: dict) -> dict:
    observed = {}
    statuses = []
    for name, minimum in sorted(config["criteria"].items()):
        if name == "quality_pass_rate":
            gain = rates[1] - rates[0] if rates is not None else None
        else:
            totals = metric_totals(evidence, name)
            gain = (totals[0] - totals[1]) / totals[0] if totals is not None and totals[0] else None
        observed[name] = _display_gain(gain)
        statuses.append(
            "inconclusive" if gain is None else "passed" if gain >= Fraction(str(minimum)) else "failed"
        )
    if config["operator"] == "any":
        status = next(item for item in ("passed", "inconclusive", "failed") if item in statuses)
    else:
        status = next(item for item in ("failed", "inconclusive", "passed") if item in statuses)
    reason = {
        "failed": "NO_MEANINGFUL_IMPROVEMENT",
        "inconclusive": "IMPROVEMENT_EVIDENCE_MISSING",
        "passed": "MEANINGFUL_IMPROVEMENT",
    }
    return gate("improvement", status, reason[status], expected=config, observed=observed)


def completeness(evidence: Evidence, config: dict, *, authorized: bool) -> dict:
    missing_categories = sorted(
        set(config["required_categories"]) - {item.category for item in evidence.required}
    )
    missing = evidence.missing
    report = evidence.report
    completed = not (missing or missing_categories or evidence.incompatible or not authorized)
    failed_execution = (
        report["stopped"]
        or any(item.before == "Error" or item.after == "Error" for item in evidence.required)
        or any(
            arm and arm["error"] for pair in report["pairs"] for arm in (pair["baseline"], pair["candidate"])
        )
    )
    status = "error" if failed_execution else "passed" if completed else "inconclusive"
    reason = {
        "error": "BENCHMARK_EXECUTION_ERROR",
        "passed": "EVIDENCE_COMPLETE",
        "inconclusive": "REQUIRED_EVIDENCE_MISSING",
    }
    return gate(
        "evidence",
        status,
        reason[status],
        expected=config,
        observed={"missing_categories": missing_categories, "trusted_or_simulated": authorized},
        refs=missing,
    )
