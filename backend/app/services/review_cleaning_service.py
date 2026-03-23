from dataclasses import dataclass

from app.utils.text import normalize_text, split_sentences


STOP_PHRASES = {
    "good",
    "nice",
    "ok",
    "挺好",
    "不错",
    "好评",
    "可以",
}


@dataclass
class CleanedChunk:
    review_id: str
    product_id: str
    chunk_index: int
    raw_text: str
    cleaned_text: str


class ReviewCleaningService:
    def clean(self, text: str) -> str:
        return normalize_text(text)

    def is_meaningful(self, text: str) -> bool:
        stripped = text.strip().lower()
        if len(stripped) < 8:
            return False
        return stripped not in STOP_PHRASES

    def split_review(self, review_id: str, product_id: str, text: str) -> list[CleanedChunk]:
        cleaned = self.clean(text)
        if not self.is_meaningful(cleaned):
            return []
        chunks = split_sentences(cleaned)
        cleaned_chunks: list[CleanedChunk] = []
        for idx, chunk in enumerate(chunks):
            if self.is_meaningful(chunk):
                cleaned_chunks.append(
                    CleanedChunk(
                        review_id=review_id,
                        product_id=product_id,
                        chunk_index=idx,
                        raw_text=chunk,
                        cleaned_text=chunk,
                    )
                )
        return cleaned_chunks
