import re
from collections.abc import Iterable


POSITIVE_WORDS = {
    "great",
    "good",
    "love",
    "excellent",
    "smooth",
    "value",
    "comfortable",
    "喜欢",
    "好用",
    "满意",
    "推荐",
    "惊喜",
}
NEGATIVE_WORDS = {
    "bad",
    "poor",
    "disappointed",
    "noise",
    "slow",
    "broken",
    "problem",
    "bug",
    "差",
    "失望",
    "发热",
    "卡顿",
    "退货",
}
HIGH_RISK_WORDS = {
    "safety",
    "overheat",
    "burn",
    "leak",
    "broken",
    "refund",
    "hazard",
    "过热",
    "漏液",
    "起火",
    "故障",
    "退货",
}


class SentimentService:
    def analyze(self, text: str, rating: float | None = None) -> tuple[str, float]:
        tokens = {token.lower() for token in text.split()}
        positive_hits = len(tokens & POSITIVE_WORDS)
        negative_hits = len(tokens & NEGATIVE_WORDS)
        score = 0.0
        if rating is not None:
            score += (rating - 3.0) / 2.0
        score += positive_hits * 0.25
        score -= negative_hits * 0.35
        score = max(-1.0, min(1.0, score))
        if score > 0.2:
            return "positive", score
        if score < -0.2:
            return "negative", score
        return "neutral", score

    def risk_score(self, text: str) -> float:
        tokens = {token.lower() for token in text.split()}
        hits = len(tokens & HIGH_RISK_WORDS)
        return min(1.0, hits * 0.35)

    def aggregate(self, scores: Iterable[float]) -> float:
        scores = list(scores)
        if not scores:
            return 0.0
        return sum(scores) / len(scores)


POSITIVE_WORDS_V2 = {
    "great",
    "good",
    "love",
    "excellent",
    "smooth",
    "value",
    "comfortable",
    "perfect",
    "amazing",
    "recommend",
    "worth",
    "soft",
    "fit",
}
NEGATIVE_WORDS_V2 = {
    "bad",
    "poor",
    "disappointed",
    "noise",
    "slow",
    "broken",
    "problem",
    "bug",
    "wrong",
    "refund",
    "cheap",
    "small",
    "large",
}
POSITIVE_PHRASES_V2 = {
    "喜欢",
    "满意",
    "推荐",
    "值得",
    "很值",
    "很好",
    "好看",
    "舒服",
    "舒适",
    "柔软",
    "方便",
    "合适",
    "适合",
    "非常适合",
    "完美",
    "惊喜",
    "划算",
    "质量好",
    "做工好",
    "超出预期",
    "符合预期",
    "稳定",
    "安静",
    "轻便",
    "显瘦",
    "百搭",
    "很喜欢",
    "不错",
}
NEGATIVE_PHRASES_V2 = {
    "失望",
    "很差",
    "不好",
    "不值",
    "问题",
    "瑕疵",
    "退货",
    "退款",
    "坏了",
    "破损",
    "噪音",
    "太吵",
    "偏小",
    "偏大",
    "尺码错",
    "尺码不准",
    "尺寸错",
    "尺寸不对",
    "不合适",
    "磨脚",
    "掉色",
    "起球",
    "卡顿",
    "发热",
    "漏液",
    "异味",
    "色差",
    "和预期有出入",
    "与预期有出入",
    "预期有出入",
    "不推荐",
}
HIGH_RISK_WORDS_V2 = {
    "safety",
    "overheat",
    "burn",
    "leak",
    "broken",
    "refund",
    "hazard",
    "fire",
}
HIGH_RISK_PHRASES_V2 = {
    "过热",
    "发热严重",
    "漏液",
    "漏水",
    "起火",
    "冒烟",
    "烫伤",
    "故障",
    "安全隐患",
    "退款",
    "退货",
}


class SentimentService:
    def analyze(self, text: str, rating: float | None = None) -> tuple[str, float]:
        normalized = self._normalize_text(text)
        if not normalized:
            return "neutral", 0.0

        latin_tokens = set(re.findall(r"[a-z]+", normalized))
        negative_hits = len(latin_tokens & NEGATIVE_WORDS_V2) + self._count_phrase_hits(normalized, NEGATIVE_PHRASES_V2)
        positive_source = self._mask_phrases(normalized, NEGATIVE_PHRASES_V2)
        positive_hits = len(latin_tokens & POSITIVE_WORDS_V2) + self._count_phrase_hits(positive_source, POSITIVE_PHRASES_V2)

        score = 0.0
        if rating is not None:
            score += (rating - 3.0) / 2.0
        score += min(positive_hits, 4) * 0.22
        score -= min(negative_hits, 4) * 0.30
        score = max(-1.0, min(1.0, score))
        return self.label_for_score(score), score

    def risk_score(self, text: str) -> float:
        normalized = self._normalize_text(text)
        latin_tokens = set(re.findall(r"[a-z]+", normalized))
        hits = len(latin_tokens & HIGH_RISK_WORDS_V2) + self._count_phrase_hits(normalized, HIGH_RISK_PHRASES_V2)
        return min(1.0, hits * 0.35)

    def aggregate(self, scores: Iterable[float]) -> float:
        scores = list(scores)
        if not scores:
            return 0.0
        return sum(scores) / len(scores)

    def label_for_score(self, score: float) -> str:
        if score > 0.18:
            return "positive"
        if score < -0.18:
            return "negative"
        return "neutral"

    def _normalize_text(self, text: str) -> str:
        normalized = (text or "").strip().lower()
        normalized = normalized.replace("\u3000", " ")
        normalized = re.sub(r"\s+", " ", normalized)
        return normalized

    def _count_phrase_hits(self, text: str, phrases: set[str]) -> int:
        masked = text
        hits = 0
        for phrase in sorted(phrases, key=len, reverse=True):
            pattern = re.escape(phrase)
            matches = re.findall(pattern, masked)
            if not matches:
                continue
            hits += len(matches)
            masked = re.sub(pattern, " ", masked)
        return hits

    def _mask_phrases(self, text: str, phrases: set[str]) -> str:
        masked = text
        for phrase in phrases:
            masked = masked.replace(phrase, " ")
        return masked
