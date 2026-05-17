"""
向量生成模块 - 使用大模型生成新闻文本的语义向量

主要功能：
1. 使用Sentence-BERT生成文本向量（本地模型）
2. 支持通义千问Embedding API（可选）
3. 向量的保存和加载
"""

import os
import hashlib
import numpy as np
from typing import List, Union, Optional
from tqdm import tqdm

from . import config


class EmbeddingGenerator:
    """
    文本向量生成器
    
    使用预训练语言模型将文本转换为语义向量，
    支持本地Sentence-BERT模型和通义千问API两种方式。
    """
    
    def __init__(self, use_api: bool = False):
        """
        初始化向量生成器
        
        Args:
            use_api: 是否使用通义千问API（默认使用本地模型）
        """
        self.use_api = use_api and config.USE_DASHSCOPE_API
        self.model = None
        self.model_name = config.EMBEDDING_MODEL
        self.using_hash_fallback = False
        
        if self.use_api:
            self._init_dashscope()
        else:
            self._init_local_model()
    
    def _init_local_model(self):
        """初始化本地Sentence-BERT模型"""
        print(f"🔄 正在加载本地模型: {self.model_name}")
        
        # 设置离线模式，避免每次启动都检查更新
        import os
        os.environ['HF_HUB_OFFLINE'] = '1'
        os.environ['TRANSFORMERS_OFFLINE'] = '1'
        
        try:
            from sentence_transformers import SentenceTransformer
            # 优先使用本地缓存，不检查网络
            self.model = SentenceTransformer(self.model_name, local_files_only=True)
            print(f"✅ 模型加载成功（离线模式）")
        except Exception as e:
            print(f"⚠️ 离线加载失败，尝试在线加载...")
            # 如果本地没有，才尝试下载
            os.environ.pop('HF_HUB_OFFLINE', None)
            os.environ.pop('TRANSFORMERS_OFFLINE', None)
            try:
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer(self.model_name)
                print(f"✅ 模型加载成功（在线模式）")
            except Exception as e2:
                if config.ALLOW_HASH_EMBEDDING_FALLBACK:
                    print(f"⚠️ 模型加载失败，改用轻量哈希向量 demo 模式: {e2}")
                    self.using_hash_fallback = True
                    self.model = None
                    return
                print(f"❌ 模型加载失败: {e2}")
                raise
    
    def _init_dashscope(self):
        """初始化通义千问API"""
        print("🔄 正在配置通义千问API...")
        try:
            import dashscope
            dashscope.api_key = config.DASHSCOPE_API_KEY
            print("✅ 通义千问API配置成功")
        except Exception as e:
            print(f"❌ API配置失败: {e}")
            print("⚠️ 将回退到本地模型")
            self.use_api = False
            self._init_local_model()
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """
        生成单条文本的语义向量
        
        Args:
            text: 输入文本
            
        Returns:
            768维语义向量
        """
        if self.use_api:
            return self._generate_with_api(text)
        else:
            return self._generate_with_local(text)
    
    def _generate_with_local(self, text: str) -> np.ndarray:
        """使用本地模型生成向量"""
        if self.using_hash_fallback:
            return self._generate_with_hash(text)
        embedding = self.model.encode(text, normalize_embeddings=True)
        return np.array(embedding)

    def _generate_with_hash(self, text: str) -> np.ndarray:
        """轻量 demo 向量：字符 n-gram 哈希，不用于替代语义模型。"""
        dim = config.EMBEDDING_DIM
        vector = np.zeros(dim, dtype=np.float32)
        cleaned = (text or "").strip()
        if not cleaned:
            return vector
        tokens = [cleaned[i : i + 2] for i in range(max(1, len(cleaned) - 1))]
        for token in tokens:
            digest = hashlib.md5(token.encode("utf-8")).hexdigest()
            idx = int(digest[:8], 16) % dim
            sign = 1.0 if int(digest[8:10], 16) % 2 == 0 else -1.0
            vector[idx] += sign
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        return vector
    
    def _generate_with_api(self, text: str) -> np.ndarray:
        """使用通义千问API生成向量"""
        try:
            from dashscope import TextEmbedding
            
            response = TextEmbedding.call(
                model=TextEmbedding.Models.text_embedding_v1,
                input=text
            )
            
            if response.status_code == 200:
                embedding = response.output['embeddings'][0]['embedding']
                return np.array(embedding)
            else:
                print(f"⚠️ API调用失败: {response.message}")
                # 回退到本地模型
                if self.model is None:
                    self._init_local_model()
                return self._generate_with_local(text)
                
        except Exception as e:
            print(f"⚠️ API调用异常: {e}")
            if self.model is None:
                self._init_local_model()
            return self._generate_with_local(text)
    
    def batch_generate(self, texts: List[str], batch_size: int = 32, 
                       show_progress: bool = True) -> np.ndarray:
        """
        批量生成文本向量
        
        Args:
            texts: 文本列表
            batch_size: 批处理大小
            show_progress: 是否显示进度条
            
        Returns:
            向量矩阵 (num_texts, embedding_dim)
        """
        print(f"🔄 正在生成 {len(texts)} 条文本的向量...")
        
        if self.use_api:
            # API方式逐条处理
            embeddings = []
            iterator = tqdm(texts, desc="生成向量") if show_progress else texts
            for text in iterator:
                emb = self.generate_embedding(text)
                embeddings.append(emb)
            return np.array(embeddings)
        else:
            if self.using_hash_fallback:
                iterator = tqdm(texts, desc="生成哈希向量") if show_progress else texts
                return np.array([self._generate_with_hash(text) for text in iterator])
            # 本地模型可以批量处理
            embeddings = self.model.encode(
                texts, 
                batch_size=batch_size,
                normalize_embeddings=True,
                show_progress_bar=show_progress
            )
            return np.array(embeddings)
    
    def save_embeddings(self, embeddings: np.ndarray, save_path: str):
        """
        保存向量到文件
        
        Args:
            embeddings: 向量矩阵
            save_path: 保存路径
        """
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        np.save(save_path, embeddings)
        print(f"💾 向量已保存至: {save_path}")
    
    def load_embeddings(self, load_path: str) -> np.ndarray:
        """
        从文件加载向量
        
        Args:
            load_path: 文件路径
            
        Returns:
            向量矩阵
        """
        embeddings = np.load(load_path)
        print(f"📂 向量已加载: {load_path}，shape: {embeddings.shape}")
        return embeddings


def compute_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """
    计算两个向量的余弦相似度
    
    Args:
        vec1: 向量1
        vec2: 向量2
        
    Returns:
        相似度分数 (0-1)
    """
    # 归一化
    vec1_norm = vec1 / (np.linalg.norm(vec1) + 1e-8)
    vec2_norm = vec2 / (np.linalg.norm(vec2) + 1e-8)
    
    # 余弦相似度
    similarity = np.dot(vec1_norm, vec2_norm)
    return float(similarity)


if __name__ == "__main__":
    # 测试代码
    generator = EmbeddingGenerator(use_api=False)
    
    # 测试单条文本
    test_text = "人工智能正在改变我们的生活"
    embedding = generator.generate_embedding(test_text)
    print(f"\n📝 测试文本: {test_text}")
    print(f"📊 向量维度: {embedding.shape}")
    print(f"📊 向量示例: {embedding[:5]}...")
    
    # 测试批量生成
    test_texts = [
        "人工智能发展迅速",
        "股票市场今日大涨",
        "世界杯足球赛精彩纷呈"
    ]
    embeddings = generator.batch_generate(test_texts)
    print(f"\n📊 批量向量shape: {embeddings.shape}")
    
    # 测试相似度
    print("\n📊 相似度测试:")
    for i, text in enumerate(test_texts):
        sim = compute_similarity(embedding, embeddings[i])
        print(f"  '{test_text}' vs '{text}': {sim:.4f}")
