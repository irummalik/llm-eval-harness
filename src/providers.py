import os
import hashlib
import math


class Provider:
    def generate(self, prompt: str) -> str:
        raise NotImplementedError

    def embed(self, text: str) -> list[float]:
        raise NotImplementedError


_STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "what", "which", "who", "whom", "how", "why", "when", "where", "does",
    "do", "did", "of", "to", "in", "on", "for", "and", "or", "with", "it",
    "its", "this", "that", "these", "those", "you", "your", "should",
    "would", "could", "can", "as", "at", "by", "from", "about", "into",
    "test", "tests", "testing",  # every doc mentions these, so they're not
    # useful for telling docs apart
}


def _content_words(text: str) -> set[str]:
    return {w.strip(".,()-:;?!\"'") for w in text.lower().split()} - _STOPWORDS - {""}


class MockProvider(Provider):
    """Offline stand-in for a real LLM so the suite can run without an API key (CI uses this)."""

    DIM = 512

    def embed(self, text: str) -> list[float]:
        # binary bag-of-words hash, not a real embedding, but good enough
        # to pick the right doc most of the time
        vec = [0.0] * self.DIM
        for word in _content_words(text):
            h = int(hashlib.md5(word.encode()).hexdigest(), 16)
            vec[h % self.DIM] = 1.0
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def generate(self, prompt: str) -> str:
        if "GROUNDED, HALLUCINATED, or REFUSED" in prompt:
            if "i don't know" in prompt.lower() or "don't know based on" in prompt.lower():
                return "REFUSED"
            return "GROUNDED"

        # pull question + context back out of the prompt and just grab the
        # sentence with the most word overlap
        lines = prompt.splitlines()
        context_lines = []
        question = ""
        in_context = False
        for line in lines:
            if line.startswith("Context"):
                in_context = True
                continue
            if line.startswith("Question:"):
                question = line.replace("Question:", "").strip()
                in_context = False
                continue
            if in_context:
                context_lines.append(line)
        context = " ".join(context_lines)
        q_words = _content_words(question)
        sentences = [s.strip() for s in context.replace("\n", " ").split(".") if s.strip()]
        scored = sorted(sentences, key=lambda s: len(q_words & _content_words(s)), reverse=True)
        best = scored[0] if scored else ""
        if not best or len(q_words & _content_words(best)) == 0:
            return "I don't know based on the available documentation."
        return best + "."


class OpenAIProvider(Provider):
    def __init__(self):
        from openai import OpenAI
        self.client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

    def generate(self, prompt: str) -> str:
        resp = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        return resp.choices[0].message.content

    def embed(self, text: str) -> list[float]:
        resp = self.client.embeddings.create(model="text-embedding-3-small", input=text)
        return resp.data[0].embedding


class AnthropicProvider(Provider):
    def __init__(self):
        import anthropic
        self.client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        self._embed_fallback = MockProvider()  # Anthropic has no embeddings endpoint

    def generate(self, prompt: str) -> str:
        resp = self.client.messages.create(
            model="claude-3-5-haiku-latest",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.content[0].text

    def embed(self, text: str) -> list[float]:
        return self._embed_fallback.embed(text)


class GeminiProvider(Provider):
    def __init__(self):
        import google.generativeai as genai
        genai.configure(api_key=os.environ["GEMINI_API_KEY"])
        self._genai = genai
        self.model = genai.GenerativeModel("gemini-1.5-flash")

    def generate(self, prompt: str) -> str:
        return self.model.generate_content(prompt).text

    def embed(self, text: str) -> list[float]:
        result = self._genai.embed_content(model="models/text-embedding-004", content=text)
        return result["embedding"]


_PROVIDERS = {
    "mock": MockProvider,
    "openai": OpenAIProvider,
    "anthropic": AnthropicProvider,
    "gemini": GeminiProvider,
}


def get_provider(name: str | None = None) -> Provider:
    name = name or os.environ.get("LLM_PROVIDER", "mock")
    if name not in _PROVIDERS:
        raise ValueError(f"Unknown LLM_PROVIDER '{name}'. Choose from {list(_PROVIDERS)}")
    return _PROVIDERS[name]()
