def score_response(expected_contains: str | None, actual_answer: str, verdict: str, is_answerable: bool):
    keyword_hit = expected_contains.lower() in actual_answer.lower() if expected_contains else True

    if is_answerable:
        passed = verdict == "GROUNDED" and keyword_hit
    else:
        # for the "unanswerable" questions, refusing is the only correct
        # move -- answering at all counts as a hallucination even if it
        # sounds plausible
        passed = verdict == "REFUSED"

    return passed, {"keyword_hit": keyword_hit, "verdict": verdict}
