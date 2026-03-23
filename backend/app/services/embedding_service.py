from __future__ import annotations

import logging
import os

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from app.core.config import Settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._st_model = None
        self._openai_client = None
        self._vectorizer: TfidfVectorizer | None = None
        self.mode = "tfidf"

        if settings.llm_provider == "openai" and settings.openai_api_key:
            try:
                from openai import OpenAI

                self._openai_client = OpenAI(api_key=settings.openai_api_key)
                self.mode = "openai"
                return
            except Exception as exc:  # pragma: no cover
                logger.warning("Falling back from OpenAI embeddings: %s", exc)

        if settings.enable_sentence_transformers:
            try:
                from sentence_transformers import SentenceTransformer

                os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
                self._st_model = SentenceTransformer(
                    settings.sentence_transformer_model,
                    local_files_only=True,
                )
                self.mode = "sentence-transformers"
                return
            except Exception as exc:
                logger.warning("Falling back to TF-IDF embeddings: %s", exc)

        self._vectorizer = TfidfVectorizer(max_features=512, ngram_range=(1, 2))

    def embed(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, 8))
        if self.mode == "openai" and self._openai_client:
            response = self._openai_client.embeddings.create(
                model=self.settings.openai_embedding_model,
                input=texts,
            )
            return np.array([item.embedding for item in response.data], dtype=float)
        if self.mode == "sentence-transformers" and self._st_model:
            return np.array(self._st_model.encode(texts, normalize_embeddings=True), dtype=float)
        if self._vectorizer is None:
            self._vectorizer = TfidfVectorizer(max_features=512, ngram_range=(1, 2))
        matrix = self._vectorizer.fit_transform(texts)
        return matrix.toarray().astype(float)
