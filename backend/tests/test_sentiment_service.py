from app.services.sentiment_service import SentimentService


def test_sentiment_service_detects_positive_chinese_phrase():
    service = SentimentService()
    label, score = service.analyze("非常适合去教堂或去其他特别的地方。")
    assert label == "positive"
    assert score > 0


def test_sentiment_service_detects_negative_sizing_issue():
    service = SentimentService()
    label, score = service.analyze("尺码错了，应该是14码、16码，而不是小号。")
    assert label == "negative"
    assert score < 0


def test_sentiment_service_detects_risk_phrase():
    service = SentimentService()
    assert service.risk_score("用了两天就漏液，只能退款。") > 0
