from __future__ import annotations

import hashlib
import os
import re
from typing import List, Protocol

from app.services.errors import ProviderConfigurationError


class EmbeddingProvider(Protocol):
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        ...


class DeterministicFakeEmbeddingProvider:
    """Local deterministic embedding provider used for no-key development and tests."""

    def __init__(self, dimensions: int = 64) -> None:
        self.dimensions = dimensions

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        return [self._embed(text) for text in texts]

    def _embed(self, text: str) -> List[float]:
        vector = [0.0] * self.dimensions
        for token in re.findall(r"[a-zA-Z0-9+#./-]+", text.lower()):
            digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
            index = int(digest[:8], 16) % self.dimensions
            vector[index] += 1.0
        return vector


class OpenAIEmbeddingProvider:
    def __init__(self, api_key: str, model: str) -> None:
        if not api_key:
            raise ProviderConfigurationError("OPENAI_API_KEY is required when EMBEDDING_PROVIDER=openai.")
        self.api_key = api_key
        self.model = model

    @classmethod
    def from_env(cls) -> "OpenAIEmbeddingProvider":
        return cls(
            api_key=os.getenv("OPENAI_API_KEY", ""),
            model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
        )

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ProviderConfigurationError("Install the openai package to use EMBEDDING_PROVIDER=openai.") from exc

        client = OpenAI(api_key=self.api_key)
        response = client.embeddings.create(
            model=self.model,
            input=texts,
            encoding_format="float",
        )
        return [item.embedding for item in sorted(response.data, key=lambda item: item.index)]


def build_embedding_provider(provider_name: str) -> EmbeddingProvider:
    if provider_name == "openai":
        return OpenAIEmbeddingProvider.from_env()
    return DeterministicFakeEmbeddingProvider()

