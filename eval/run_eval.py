"""
Run the golden dataset end to end and dump a scored summary to
results/latest_scores.json.

    LLM_PROVIDER=mock python -m eval.run_eval
"""
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from src.bot import answer_question, load_docs
from src.judge import judge_grounding
from src.scoring import score_response

DATA_PATH = pathlib.Path(__file__).parent.parent / "data" / "golden_dataset.json"
RESULTS_DIR = pathlib.Path(__file__).parent.parent / "results"


def run() -> dict:
    dataset = json.loads(DATA_PATH.read_text())
    docs = load_docs()
    results = []
    passed_count = 0

    for item in dataset:
        resp = answer_question(item["question"])
        source_text = docs.get(item["source_doc"], "")
        verdict = judge_grounding(item["question"], resp["answer"], source_text)
        passed, details = score_response(
            item.get("expected_contains"), resp["answer"], verdict, item["is_answerable"]
        )
        passed_count += int(passed)
        results.append(
            {
                **item,
                "actual_answer": resp["answer"],
                "retrieved_doc": resp["source_doc"],
                "passed": passed,
                **details,
            }
        )

    summary = {
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "total": len(dataset),
        "passed": passed_count,
        "pass_rate": round(passed_count / len(dataset), 4),
        "results": results,
    }

    RESULTS_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / "latest_scores.json").write_text(json.dumps(summary, indent=2))

    print(f"Passed {passed_count}/{len(dataset)} ({summary['pass_rate']:.0%})")
    for r in results:
        if not r["passed"]:
            print(f"  FAIL id={r['id']}: {r['question']!r} -> verdict={r['verdict']}")

    return summary


if __name__ == "__main__":
    run()
