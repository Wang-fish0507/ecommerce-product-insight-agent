from sklearn.feature_extraction.text import TfidfVectorizer


def extract_keywords(texts: list[str], top_k: int = 6) -> list[str]:
    if not texts:
        return []
    vectorizer = TfidfVectorizer(max_features=200, stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(texts)
    scores = matrix.sum(axis=0).A1
    features = vectorizer.get_feature_names_out()
    ranked = sorted(zip(features, scores), key=lambda item: item[1], reverse=True)
    return [feature for feature, _ in ranked[:top_k]]
