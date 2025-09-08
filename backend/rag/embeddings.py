import os
from openai import OpenAI
from dotenv import load_dotenv
from ..utils.logger import log_info

# load environment variables
load_dotenv()

class Embeddings:
    """
    Wrapper for OpenAI embeddings.
    Converts text into vector embeddings for similarity search.
    """

    def __init__(self, model: str = "text-embedding-3-small"):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY not set in .env")

        self.client = OpenAI(api_key=api_key)
        self.model = model
        log_info("embeddings_init", model=model)

    def embed(self, text: str) -> list[float]:
        """Convert text into an embedding vector."""
        if not text or not text.strip():
            raise ValueError("Text must not be empty for embedding")

        try:
            resp = self.client.embeddings.create(
                model=self.model,
                input=text
            )
            vector = resp.data[0].embedding
            return vector
        except Exception as e:
            raise RuntimeError(f"Embedding failed: {e}")
