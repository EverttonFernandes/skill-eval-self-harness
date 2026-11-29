"""Aggregate and compare only observations paired under the same configuration."""

import statistics

DECISIVE = {"Passed", "Failed"}
METRICS = (
    "input_tokens",
    "output_tokens",
    "cached_input_tokens",
    "total_tokens",
    "duration_ms",
    "tool_calls",
    "cost",
)


def distribution(values: list[int], planned: int) -> dict:
    return {
        "observations": len(values),
        "missing": planned - len(values),
        "mean": statistics.mean(values) if values else None,
        "median": statistics.median(values) if values else None,
        "min": min(values) if values else None,
        "max": max(values) if values else None,
        "stdev": statistics.stdev(values) if len(values) > 1 else None,
    }


def configurations_match(left: dict, right: dict) -> bool:
    return left["configuration"] == right["configuration"]


def compare(pairs: list[dict]) -> dict:
    counts = dict.fromkeys(("improved", "regressed", "preserved", "incomplete", "incompatible"), 0)
    changes = []
    deltas: dict[str, dict[str, list[int]]] = {
        role: {metric: [] for metric in METRICS} for role in ("generation", "grading")
    }
    grading_planned = sum(pair.get("grading_expected", 0) for pair in pairs)
    for pair in pairs:
        left, right = pair["baseline"], pair["candidate"]
        if left is None or right is None:
            counts["incomplete"] += 1
            continue
        if not configurations_match(left, right):
            counts["incompatible"] += 1
            continue
        if left["error"] or right["error"]:
            counts["incomplete"] += 1
            continue
        previous = {row["id"]: row["status"] for row in left["evaluation"]["assertions"]}
        current = {row["id"]: row["status"] for row in right["evaluation"]["assertions"]}
        if previous.keys() != current.keys():
            counts["incompatible"] += 1
            continue
        for assertion, before in previous.items():
            after = current[assertion]
            if before not in DECISIVE or after not in DECISIVE:
                counts["incomplete"] += 1
                continue
            direction = "preserved" if before == after else "improved" if after == "Passed" else "regressed"
            counts[direction] += 1
            if direction != "preserved":
                changes.append(
                    {
                        "contract": pair["contract"],
                        "scenario": pair["scenario"],
                        "run": pair["run"],
                        "assertion": assertion,
                        "before": before,
                        "after": after,
                        "change": direction,
                    }
                )
        generation = (left["generation"]["metrics"], right["generation"]["metrics"])
        grader_left = {
            grade["assertion"]: grade["metrics"] for grade in left["grading"] if not grade["error"]
        }
        grader_right = {
            grade["assertion"]: grade["metrics"] for grade in right["grading"] if not grade["error"]
        }
        for role, matches in (
            ("generation", [generation]),
            (
                "grading",
                [
                    (grader_left[key], grader_right[key])
                    for key in sorted(grader_left.keys() & grader_right.keys())
                ],
            ),
        ):
            for before, after in matches:
                for metric in METRICS:
                    if metric in before and metric in after:
                        deltas[role][metric].append(after[metric] - before[metric])
    return {
        "counts": counts,
        "changes": changes,
        "metric_differences": {
            role: {
                key: distribution(values, len(pairs) if role == "generation" else grading_planned)
                for key, values in metrics.items()
            }
            for role, metrics in deltas.items()
        },
    }


def aggregate(pairs: list[dict], arm: str) -> dict:
    observations = [pair[arm] for pair in pairs if pair[arm] is not None]
    grading_planned = sum(pair.get("grading_expected", 0) for pair in pairs)
    quality = {"Passed": 0, "Failed": 0, "Inconclusive": 0, "Error": 0, "Not Executed": 0, "Skipped": 0}
    planned = sum(pair.get("assertions_expected", 0) for pair in pairs)
    for item in observations:
        if item["evaluation"]:
            for assertion in item["evaluation"]["assertions"]:
                quality[assertion["status"]] += 1
    quality["Not Executed"] += max(0, planned - sum(quality.values()))
    decisive = quality["Passed"] + quality["Failed"]
    return {
        "quality": quality,
        "total_assertions": planned,
        "pass_rate": quality["Passed"] / decisive if decisive else None,
        "coverage": decisive / planned if planned else None,
        "execution_errors": sum(item["error"] is not None for item in observations),
        "generation": {
            key: distribution(
                [
                    row["generation"]["metrics"][key]
                    for row in observations
                    if key in row["generation"]["metrics"]
                ],
                len(pairs),
            )
            for key in METRICS
        },
        "grading": {
            key: distribution(
                [
                    grade["metrics"][key]
                    for row in observations
                    for grade in row["grading"]
                    if key in grade["metrics"]
                ],
                grading_planned,
            )
            for key in METRICS
        },
    }
