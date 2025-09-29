# LLM Eval Harness

A from-scratch eval harness for LLM outputs — Pytest, no Ragas/DeepEval/promptfoo. I built the same kind of thing at my last job (production RAG pipeline + eval suite catching hallucinations and prompt regressions), but that code is obviously proprietary, so this is a smaller public version of the same idea.

The bot being evaluated here answers software-testing questions from a handful of local docs (`data/docs/`). It's a stand-in — the harness itself doesn't care what it's evaluating, it just needs `answer_question()` to return an answer and a source doc.

## What it actually checks

- **Grounding** — a second LLM call reads the source doc + the answer and decides if the answer is actually backed by it, or made up (`GROUNDED` / `HALLUCINATED` / `REFUSED`).
- **Refusal correctness** — a few questions in the golden set aren't answerable from the docs at all. The bot should say so instead of guessing.
- **Regression drift** — every run's pass rate gets compared to a committed baseline; if it drops more than 5 points, CI fails.

## Running it

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
LLM_PROVIDER=mock pytest tests/ -v
```

That's offline — no API key, no network calls. `mock` fakes both the embeddings and the LLM responses well enough to exercise the whole pipeline (15/15 passing). To actually test grounding against a real model:

```bash
cp .env.example .env   # set LLM_PROVIDER + the matching API key
export $(grep -v '^#' .env | xargs)
pytest tests/ -v
```

Worth trying `openai`, `anthropic`, and `gemini` back to back on the same golden set — the grounding verdicts aren't identical across models, which is kind of the point of having a harness in the first place.

## Layout

- `src/providers.py` — one interface, four backends (mock + OpenAI + Anthropic + Gemini). Swap with an env var.
- `src/bot.py` — the thing being tested. Naive retrieval + answer generation.
- `src/judge.py` — the grounding check.
- `src/scoring.py` — combines a keyword check with the judge's verdict into pass/fail.
- `data/golden_dataset.json` — 15 questions, 12 answerable / 3 not.
- `eval/run_eval.py`, `eval/check_regression.py` — the CLI pieces CI runs.
- `tests/test_eval.py` — same dataset, wrapped in pytest so failures show up per-question.

## Notes

Built with a mix of hand-written and AI-assisted code (Cursor/Claude) — same workflow I use day to day. The mock provider's retrieval logic in particular went through a few rounds of tuning before all 15 golden examples passed reliably offline; naive bag-of-words matching is a lot fussier than it looks.

Known limitation: Anthropic doesn't have a public embeddings endpoint, so `AnthropicProvider` borrows the mock's hashing-based embedding for retrieval and only uses real Claude for generation/judging.
