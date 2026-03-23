import hashlib
import re
from collections.abc import Iterable


SENTENCE_PATTERN = re.compile(r"[。！？!?；;]+|\.(?=\s)|\n+")
NOISE_PATTERN = re.compile(r"\s+|[^\w\u4e00-\u9fff#@%.,!?-]+", re.UNICODE)


def normalize_text(text: str) -> str:
    cleaned = NOISE_PATTERN.sub(" ", text or "").strip()
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    return cleaned


def split_sentences(text: str, min_length: int = 8) -> list[str]:
    sentences = [segment.strip() for segment in SENTENCE_PATTERN.split(text) if segment.strip()]
    return [sentence for sentence in sentences if len(sentence) >= min_length] or ([text.strip()] if text.strip() else [])


def text_hash(parts: Iterable[str]) -> str:
    joined = "||".join(parts)
    return hashlib.md5(joined.encode("utf-8")).hexdigest()
