"""Evaluate a saved Benchmark Report without invoking a provider."""

import argparse
import json
from pathlib import Path

from . import evaluate


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--policy", type=Path, default=Path("policies/promotion.yaml"))
    parser.add_argument("--simulation", action="store_true")
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--trusted-policy-sha256")
    parser.add_argument("--trusted-report-sha256")
    args = parser.parse_args()
    result = evaluate(
        Path.cwd(),
        args.policy,
        args.report,
        simulation=args.simulation,
        replay_path=args.replay,
        trusted_policy_sha256=args.trusted_policy_sha256,
        trusted_report_sha256=args.trusted_report_sha256,
    )
    print(json.dumps(result, indent=2, allow_nan=False))
    if result["decision"] == "ERROR":
        return 2
    return 0 if result["promotion_allowed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
