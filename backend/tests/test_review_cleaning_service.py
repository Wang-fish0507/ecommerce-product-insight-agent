from app.services.review_cleaning_service import ReviewCleaningService


def test_review_cleaning_splits_meaningful_sentences():
    service = ReviewCleaningService()
    chunks = service.split_review(
        review_id="r1",
        product_id="p1",
        text="Battery life is great. The fan noise is annoying at night. nice",
    )
    assert len(chunks) == 2
    assert chunks[0].cleaned_text.startswith("Battery life")


def test_review_cleaning_filters_short_noise():
    service = ReviewCleaningService()
    assert service.split_review("r1", "p1", "ok") == []
