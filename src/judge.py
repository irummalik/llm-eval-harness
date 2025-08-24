from src.providers import get_provider

# asks a second LLM call whether the answer is actually backed by the
# source doc, or made up
JUDGE_PROMPT = """You are evaluating whether an AI answer is grounded in \
the provided source document, or if it hallucinates information not \
present in the source.

Source document:
{source}

Question: {question}
AI Answer: {answer}

Respond with exactly one word: GROUNDED, HALLUCINATED, or REFUSED (if the \
AI correctly said it didn't know)."""


def judge_grounding(question: str, answer: str, source_text: str, provider=None) -> str:
    provider = provider or get_provider()
    prompt = JUDGE_PROMPT.format(source=source_text[:2000], question=question, answer=answer)
    verdict = provider.generate(prompt).strip().upper()
    for label in ("GROUNDED", "HALLUCINATED", "REFUSED"):
        if label in verdict:
            return label
    return "UNKNOWN"
