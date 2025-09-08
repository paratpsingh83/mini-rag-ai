from openai import OpenAI
from ..utils.logger import log_info, log_error
from ..utils.config import Config

SYSTEM_PROMPT = (
    "You are a retrieval-augmented assistant. "
    "Answer using only the provided context if relevant. "
    "If no useful context is available, still try to answer helpfully. "
    "Always be clear and concise."
)

class Generator:
    """
    Wrapper for OpenAI ChatCompletion.
    Takes query + context and generates a natural language answer.
    """

    def __init__(self, model: str = None, temperature: float = 0.0, max_tokens: int = 512):
        api_key = Config.OPENAI_API_KEY
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY not set in .env")

        self.client = OpenAI(api_key=api_key)
        self.model = model or Config.LLM_MODEL
        self.temperature = temperature
        self.max_tokens = max_tokens

        log_info("generator_init", model=self.model, temperature=temperature, max_tokens=max_tokens)

    def generate(self, query: str, context: str = "") -> str:
        """
        Generate an answer using LLM with given query + context.
        If context is empty, still attempt an answer.
        """
        try:
            if context:
                prompt = f"Context:\n{context}\n\nQuestion:\n{query}\n\nAnswer:"
            else:
                prompt = f"Question:\n{query}\n\nAnswer helpfully:"

            resp = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
            answer = resp.choices[0].message.content.strip()
            log_info("generator_response", query=query, snippet=answer[:100])
            return answer if answer else "⚠️ No answer generated."
        except Exception as e:
            log_error("generator_error", error=str(e))
            return f"⚠️ Error generating answer: {e}"
