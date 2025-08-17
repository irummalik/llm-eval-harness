import math
from pathlib import Path

from src.providers import get_provider

DOCS_DIR = Path(__file__).parent.parent / "data" / "docs"


def load_docs() -> dict[str, str]:
    return {f.stem: f.read_text() for f in sorted(DOCS_DIR.glob("*.md"))}


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    return dot / (na * nb + 1e-8)


def retrieve(question: str, docs: dict[str, str], provider) -> tuple[str, str]:
    q_emb = provider.embed(question)
    best_name, best_score = None, -1.0
    for name, text in docs.items():
        d_emb = provider.embed(text[:2000])
        score = _cosine(q_emb, d_emb)
        if score > best_score:
            best_name, best_score = name, score
    return best_name, docs[best_name]


ANSWER_PROMPT = """Answer the question using ONLY the context below. If the \
context doesn't contain the answer, say "I don't know based on the \
available documentation."

Context ({doc_name}):
{doc_text}

Question: {question}
Answer:"""


def answer_question(question: str, provider=None) -> dict:
    provider = provider or get_provider()
    docs = load_docs()
    doc_name, doc_text = retrieve(question, docs, provider)
    prompt = ANSWER_PROMPT.format(doc_name=doc_name, doc_text=doc_text, question=question)
    answer = provider.generate(prompt)
    return {"answer": answer, "source_doc": doc_name}
