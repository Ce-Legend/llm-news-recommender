"""
推荐引擎模块 - 基于向量相似度的新闻推荐

主要功能：
1. 构建FAISS向量索引
2. 基于用户兴趣进行相似度检索
3. 返回Top-K推荐结果
"""

import os
import json
import numpy as np
from typing import List, Dict, Tuple, Optional

try:
    import faiss  # type: ignore
except ImportError:  # pragma: no cover - exercised through runtime behavior
    faiss = None

from . import config
from .embedding_generator import EmbeddingGenerator


class NewsRecommender:
    """
    新闻推荐引擎
    
    基于语义向量相似度的推荐系统，使用FAISS进行高效的向量检索。
    """
    
    def __init__(self, news_data: List[Dict], embeddings: np.ndarray,
                 embedding_generator: Optional[EmbeddingGenerator] = None):
        """
        初始化推荐器
        
        Args:
            news_data: 新闻数据列表
            embeddings: 新闻向量矩阵
            embedding_generator: 向量生成器（用于生成用户输入的向量）
        """
        self.news_data = news_data
        self.embeddings = embeddings
        self.embedding_generator = embedding_generator or EmbeddingGenerator()
        
        # 构建FAISS索引
        self.index = self._build_index(embeddings)
        print(f"✅ 推荐引擎初始化完成，共 {len(news_data)} 条新闻")
    
    def _build_index(self, embeddings: np.ndarray):
        """
        构建FAISS向量索引
        
        使用内积（Inner Product）索引，配合归一化向量相当于余弦相似度
        
        Args:
            embeddings: 向量矩阵
            
        Returns:
            FAISS索引对象
        """
        print("🔄 正在构建向量索引...")
        
        embeddings = self._normalize(embeddings.astype(np.float32))
        self.embeddings = embeddings

        if faiss is None:
            print(f"✅ 使用 numpy 相似度检索，向量数量: {len(embeddings)}")
            return None

        dim = embeddings.shape[1]
        index = faiss.IndexFlatIP(dim)
        index.add(embeddings)

        print(f"✅ FAISS 索引构建完成，向量数量: {index.ntotal}")
        return index

    def _normalize(self, vectors: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-8
        return vectors / norms

    def _search(self, query: np.ndarray, top_k: int) -> Tuple[np.ndarray, np.ndarray]:
        query = self._normalize(query.astype(np.float32))
        if self.index is not None:
            return self.index.search(query, top_k)
        scores = np.dot(query, self.embeddings.T)
        order = np.argsort(-scores, axis=1)[:, :top_k]
        sorted_scores = np.take_along_axis(scores, order, axis=1)
        return sorted_scores, order
    
    def recommend(self, user_interest: str, top_k: int = 10,
                  category_filter: Optional[str] = None) -> List[Dict]:
        """
        根据用户兴趣推荐新闻
        
        Args:
            user_interest: 用户兴趣描述（关键词或句子）
            top_k: 返回的推荐数量
            category_filter: 类别过滤（可选）
            
        Returns:
            推荐结果列表，每项包含新闻信息和相似度分数
        """
        # 1. 生成用户兴趣的向量
        user_embedding = self.embedding_generator.generate_embedding(user_interest)
        user_embedding = user_embedding.astype(np.float32).reshape(1, -1)
        
        # 2. 在索引中检索最相似的向量
        # 如果需要过滤类别，多检索一些结果
        search_k = top_k * 3 if category_filter else top_k

        scores, indices = self._search(user_embedding, search_k)
        
        # 3. 构建推荐结果
        recommendations = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.news_data):
                continue
                
            news_item = self.news_data[idx]
            
            # 类别过滤
            if category_filter and news_item.get('category') != category_filter:
                continue
            
            # 将原始相似度分数转换为更符合用户直觉的分数
            # 原始余弦相似度范围约 0.2-0.7，映射到 60%-98% 更符合用户预期
            raw_score = float(score)
            # 使用线性映射: 将 [0.2, 0.7] 映射到 [60, 98]
            display_score = min(98, max(60, 60 + (raw_score - 0.2) * (98 - 60) / (0.7 - 0.2)))
            
            recommendations.append({
                'title': news_item.get('title', ''),
                'content': news_item.get('content', '')[:200] + '...',
                'category': news_item.get('category', '未知'),
                'similarity': raw_score,  # 保留原始分数供调试
                'similarity_percent': f"{display_score:.1f}%"  # 显示转换后的分数
            })
            
            if len(recommendations) >= top_k:
                break
        
        return recommendations
    
    def recommend_by_category(self, category: str, top_k: int = 10) -> List[Dict]:
        """
        按类别推荐热门新闻
        
        Args:
            category: 新闻类别
            top_k: 返回数量
            
        Returns:
            该类别的新闻列表
        """
        category_news = [
            news for news in self.news_data 
            if news.get('category') == category
        ][:top_k]
        
        return [{
            'title': news.get('title', ''),
            'content': news.get('content', '')[:200] + '...',
            'category': news.get('category', ''),
            'similarity': 1.0,
            'similarity_percent': "100%"
        } for news in category_news]
    
    def get_similar_news(self, news_index: int, top_k: int = 5) -> List[Dict]:
        """
        获取与指定新闻相似的其他新闻
        
        Args:
            news_index: 新闻在数据集中的索引
            top_k: 返回数量
            
        Returns:
            相似新闻列表
        """
        if news_index < 0 or news_index >= len(self.news_data):
            return []
        
        # 获取该新闻的向量
        news_embedding = self.embeddings[news_index:news_index+1].astype(np.float32)
        # 检索相似新闻（+1是因为会包含自己）
        scores, indices = self._search(news_embedding, top_k + 1)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == news_index or idx < 0:  # 跳过自己
                continue
            
            news_item = self.news_data[idx]
            results.append({
                'title': news_item.get('title', ''),
                'category': news_item.get('category', ''),
                'similarity': float(score),
                'similarity_percent': f"{float(score) * 100:.1f}%"
            })
            
            if len(results) >= top_k:
                break
                
        return results


class RecommenderBuilder:
    """推荐器构建器 - 用于从数据构建完整的推荐系统"""
    
    @staticmethod
    def build_from_json(json_path: str, embeddings_path: Optional[str] = None) -> NewsRecommender:
        """
        从JSON数据文件构建推荐器
        
        Args:
            json_path: 新闻数据JSON文件路径
            embeddings_path: 向量文件路径（可选，不存在则重新生成）
            
        Returns:
            初始化好的推荐器
        """
        print("🚀 开始构建推荐系统...")
        
        # 1. 加载新闻数据
        print(f"📂 加载新闻数据: {json_path}")
        with open(json_path, 'r', encoding='utf-8') as f:
            news_data = json.load(f)
        print(f"✅ 加载 {len(news_data)} 条新闻")
        
        # 2. 初始化向量生成器
        generator = EmbeddingGenerator()
        
        # 3. 加载或生成向量
        if embeddings_path and os.path.exists(embeddings_path):
            print(f"📂 加载已有向量: {embeddings_path}")
            embeddings = np.load(embeddings_path)
        else:
            print("🔄 生成新闻向量...")
            texts = [item.get('full_text', item.get('title', '')) for item in news_data]
            embeddings = generator.batch_generate(texts)
            
            # 保存向量
            if embeddings_path:
                generator.save_embeddings(embeddings, embeddings_path)
        
        # 4. 构建推荐器
        recommender = NewsRecommender(news_data, embeddings, generator)
        
        print("🎉 推荐系统构建完成！")
        return recommender


if __name__ == "__main__":
    # 测试代码
    from .data_processor import create_sample_dataset
    
    # 创建示例数据
    sample_path = os.path.join(config.PROCESSED_DATA_DIR, "sample_news.json")
    if not os.path.exists(sample_path):
        create_sample_dataset(sample_path, num_samples=50)
    
    # 构建推荐器
    embeddings_path = os.path.join(config.EMBEDDINGS_DIR, "sample_embeddings.npy")
    recommender = RecommenderBuilder.build_from_json(sample_path, embeddings_path)
    
    # 测试推荐
    print("\n" + "="*50)
    print("🔍 测试推荐功能")
    print("="*50)
    
    test_interests = ["人工智能", "股票投资", "足球比赛"]
    for interest in test_interests:
        print(f"\n📝 用户兴趣: {interest}")
        results = recommender.recommend(interest, top_k=3)
        for i, item in enumerate(results, 1):
            print(f"  {i}. [{item['category']}] {item['title']} ({item['similarity_percent']})")
