"""
Compares latest run against the committed baseline, fails if pass rate
drops more than REGRESSION_THRESHOLD. CI runs this after run_eval.py.
"""
import json
import pathlib
import sys

RESULTS_DIR = pathlib.Path(__file__).parent.parent / "results"
REGRESSION_THRESHOLD = 0.05


def main() -> int:
    baseline_path = RESULTS_DIR / "baseline_scores.json"
    latest_path = RESULTS_DIR / "latest_scores.json"

    if not latest_path.exists():
        print("No results/latest_scores.json found -- run eval/run_eval.py first.")
        return 1

    latest = json.loads(latest_path.read_text())

    if not baseline_path.exists():
        print("No baseline found -- writing latest run as the new baseline.")
        baseline_path.write_text(json.dumps(latest, indent=2))
        return 0

    baseline = json.loads(baseline_path.read_text())
    drift = latest["pass_rate"] - baseline["pass_rate"]

    print(f"Baseline: {baseline['pass_rate']:.0%} | Latest: {latest['pass_rate']:.0%} | Drift: {drift:+.0%}")

    if drift < -REGRESSION_THRESHOLD:
        print(f"REGRESSION: pass rate dropped more than {REGRESSION_THRESHOLD:.0%}")
        return 1

    if drift > 0:
        print("Latest run beat baseline -- update baseline_scores.json if this should stick.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
