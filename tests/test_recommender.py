import numpy as np

from src.embedding_generator import EmbeddingGenerator, compute_similarity
from src.recommender import NewsRecommender


class FakeEmbeddingGenerator:
    def generate_embedding(self, text: str) -> np.ndarray:
        if "人工智能" in text or "AI" in text:
            return np.array([1.0, 0.0, 0.0], dtype=np.float32)
        if "足球" in text:
            return np.array([0.0, 1.0, 0.0], dtype=np.float32)
        return np.array([0.0, 0.0, 1.0], dtype=np.float32)


def test_recommender_uses_semantic_vector_order():
    news = [
        {"title": "AI 模型发布", "content": "人工智能技术发展", "category": "科技"},
        {"title": "足球比赛", "content": "球队赢得比赛", "category": "体育"},
    ]
    embeddings = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
        ],
        dtype=np.float32,
    )

    recommender = NewsRecommender(news, embeddings, FakeEmbeddingGenerator())
    results = recommender.recommend("人工智能", top_k=2)

    assert results[0]["category"] == "科技"


def test_category_filter_limits_results():
    news = [
        {"title": "AI 模型发布", "content": "人工智能技术发展", "category": "科技"},
        {"title": "AI 芯片行情", "content": "人工智能概念股活跃", "category": "财经"},
    ]
    embeddings = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.9, 0.1, 0.0],
        ],
        dtype=np.float32,
    )

    recommender = NewsRecommender(news, embeddings, FakeEmbeddingGenerator())
    results = recommender.recommend("人工智能", top_k=2, category_filter="财经")

    assert len(results) == 1
    assert results[0]["category"] == "财经"


def test_hash_embedding_fallback_produces_normalized_vector(monkeypatch):
    monkeypatch.setattr("src.config.ALLOW_HASH_EMBEDDING_FALLBACK", True)
    generator = EmbeddingGenerator.__new__(EmbeddingGenerator)
    generator.using_hash_fallback = True

    vector = generator._generate_with_hash("人工智能推荐")

    assert vector.shape[0] == 768
    assert compute_similarity(vector, vector) > 0.99
