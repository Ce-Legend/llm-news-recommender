"""
配置文件 - 系统参数配置
"""

import os

# ==================== 路径配置 ====================
# 项目根目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 数据目录
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
RAW_DATA_DIR = os.path.join(DATA_DIR, "raw")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")
EMBEDDINGS_DIR = os.path.join(DATA_DIR, "embeddings")

# ==================== 模型配置 ====================
# 使用的向量化模型
# 方案1: 本地Sentence-BERT模型（推荐，免费）
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "shibing624/text2vec-base-chinese")

# 没有安装/下载模型时，是否允许使用轻量哈希向量跑通 demo。
# 这个模式只用于演示数据流，不替代真正的语义 embedding。
ALLOW_HASH_EMBEDDING_FALLBACK = os.environ.get("ALLOW_HASH_EMBEDDING_FALLBACK", "1") == "1"

# 方案2: 通义千问API（需要API Key）
USE_DASHSCOPE_API = os.environ.get("USE_DASHSCOPE_API", "0") == "1"
DASHSCOPE_API_KEY = os.environ.get("DASHSCOPE_API_KEY", "")

# 向量维度
EMBEDDING_DIM = 768

# ==================== 推荐配置 ====================
# 默认推荐数量
DEFAULT_TOP_K = 10

# 新闻数据集类别
NEWS_CATEGORIES = [
    "财经", "房产", "股票", "教育", "科技",
    "社会", "时尚", "时政", "体育", "游戏", "娱乐"
]

# ==================== Web界面配置 ====================
# Gradio服务配置
WEB_HOST = os.environ.get("WEB_HOST", "0.0.0.0")
WEB_PORT = int(os.environ.get("WEB_PORT", "7860"))
SHARE_LINK = os.environ.get("SHARE_LINK", "0") == "1"

# ==================== 其他配置 ====================
# 随机种子（保证结果可复现）
RANDOM_SEED = 42

# 批处理大小
BATCH_SIZE = 32

