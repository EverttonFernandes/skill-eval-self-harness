"""Regression acceptance cases for evaluation evidence and operational failures."""

import pytest

from .test_vertical_slice import decide, default_policy, gate_by_id, token_savings
from .test_vertical_slice import fixture as fixture


def test_omitted_informational_pair_cannot_support_efficiency_gain(fixture):
    root, report = fixture
    source = root / "contexts/java/skills/java-unit-testing/evals/test-planning.contract.json"
    import json

    from .test_vertical_slice import report_for, sha

    document = json.loads(source.read_bytes())
    case = document["scenarios"][0] | {"id": "informational", "criticality": "informational"}
    case["assertions"] = [case["assertions"][0] | {"id": "informational-check"}]
    document["scenarios"].append(case)
    source.write_text(json.dumps(document))
    report = report_for(document, sha(source.read_bytes()))
    token_savings(report)
    report["pairs"].pop()
    result = decide(fixture, report=report, simulation=True)
    assert result["decision"] == "INCONCLUSIVE"
    assert gate_by_id(result, "efficiency")["observed"]["generation.total_tokens"] is None


def test_missing_output_schema_is_a_structured_operational_error(fixture):
    root, _ = fixture
    (root / "schemas/quality-gate-result.schema.json").unlink()
    result = decide(fixture, simulation=True)
    assert result["decision"] == "ERROR"
    assert result["promotion_allowed"] is False


@pytest.mark.parametrize("missing", [True, False])
def test_decisive_deterministic_results_require_observation(fixture, missing):
    _, report = fixture
    token_savings(report)
    entry = report["pairs"][0]["candidate"]["evaluation"]["assertions"][0]
    if missing:
        entry.pop("observation", None)
    else:
        entry["observation"] = {"path": ["framework"], "present": False, "matched": False}
    assert decide(fixture, simulation=True)["decision"] == "INVALID"


def test_extreme_finite_metrics_do_not_crash_decision(fixture):
    _, report = fixture
    for pair in report["pairs"]:
        pair["baseline"]["generation"]["metrics"]["cost"] = 1e-300
        pair["candidate"]["generation"]["metrics"]["cost"] = 1e14
    policy = default_policy()
    policy["improvement"]["criteria"] = {"generation.cost": 0.1}
    result = decide(fixture, policy=policy, simulation=True)
    assert result["decision"] == "REJECTED"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("observed_type", "boolean"),
        ("value_sha256", None),
        ("path", ["other"]),
    ],
)
def test_exact_observation_shape_and_value_type_are_checked(fixture, field, value):
    _, report = fixture
    row = report["pairs"][0]["candidate"]["evaluation"]["assertions"][0]
    row["observation"][field] = value
    assert decide(fixture, simulation=True)["decision"] == "INVALID"


def test_unavailable_schema_cli_reports_operational_exit(fixture, monkeypatch, capsys):
    import json
    import sys

    from sesh.quality_gates import __main__ as cli

    root, _ = fixture
    (root / "schemas/quality-gate-result.schema.json").unlink()
    monkeypatch.chdir(root)
    monkeypatch.setattr(sys, "argv", ["quality_gates", "report.json"])
    assert cli.main() == 2
    result = json.loads(capsys.readouterr().out)
    assert result["gates"][0]["reason_code"] == "SCHEMA_UNAVAILABLE"
