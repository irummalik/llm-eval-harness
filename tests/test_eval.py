"""
Pytest wrapper around the golden dataset -- what CI actually runs.
Each example is its own parametrized test so a regression points at a
specific question instead of "suite failed."

    LLM_PROVIDER=mock pytest tests/ -v
"""
import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from src.bot import answer_question, load_docs
from src.judge import judge_grounding
from src.scoring import score_response

DATA_PATH = pathlib.Path(__file__).parent.parent / "data" / "golden_dataset.json"
DATASET = json.loads(DATA_PATH.read_text())


@pytest.mark.parametrize("item", DATASET, ids=[f"id{d['id']}_{d['question'][:30]}" for d in DATASET])
def test_golden_example(item):
    docs = load_docs()
    resp = answer_question(item["question"])
    source_text = docs.get(item["source_doc"], "")
    verdict = judge_grounding(item["question"], resp["answer"], source_text)
    passed, details = score_response(
        item.get("expected_contains"), resp["answer"], verdict, item["is_answerable"]
    )
    assert passed, f"Q: {item['question']!r}\nA: {resp['answer']!r}\n{details}"
