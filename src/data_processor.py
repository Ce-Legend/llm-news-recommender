"""
数据处理模块 - 负责新闻数据的加载、清洗和预处理

主要功能：
1. 加载THUCNews数据集
2. 文本清洗（去除特殊字符、规范化等）
3. 数据格式化和采样
"""

import os
import json
import re
import random
from typing import List, Dict, Optional
from tqdm import tqdm

from . import config


class NewsDataProcessor:
    """新闻数据处理器"""
    
    def __init__(self):
        """初始化数据处理器"""
        self.news_data: List[Dict] = []
        self.categories = config.NEWS_CATEGORIES
        
    def load_thucnews_data(self, data_path: str, max_samples_per_category: int = 500) -> List[Dict]:
        """
        加载THUCNews数据集
        
        Args:
            data_path: 数据集路径
            max_samples_per_category: 每个类别最多加载的样本数
            
        Returns:
            加载的新闻数据列表
        """
        print(f"📂 正在加载数据集: {data_path}")
        news_list = []
        
        # THUCNews按类别分文件夹存储
        for category in tqdm(self.categories, desc="加载各类别数据"):
            category_path = os.path.join(data_path, category)
            if not os.path.exists(category_path):
                print(f"⚠️ 类别文件夹不存在: {category}")
                continue
                
            files = os.listdir(category_path)
            # 随机采样
            sample_files = random.sample(files, min(len(files), max_samples_per_category))
            
            for filename in sample_files:
                file_path = os.path.join(category_path, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read().strip()
                        if content:
                            # 第一行通常是标题
                            lines = content.split('\n')
                            title = lines[0].strip() if lines else ""
                            body = '\n'.join(lines[1:]).strip() if len(lines) > 1 else ""
                            
                            news_list.append({
                                'title': title,
                                'content': body[:500],  # 限制内容长度
                                'category': category,
                                'full_text': f"{title} {body[:200]}"  # 用于向量化的文本
                            })
                except Exception as e:
                    continue
                    
        self.news_data = news_list
        print(f"✅ 数据加载完成，共 {len(news_list)} 条新闻")
        return news_list
    
    def load_json_data(self, json_path: str) -> List[Dict]:
        """
        从JSON文件加载数据
        
        Args:
            json_path: JSON文件路径
            
        Returns:
            新闻数据列表
        """
        print(f"📂 正在加载JSON数据: {json_path}")
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.news_data = data
        print(f"✅ 数据加载完成，共 {len(data)} 条新闻")
        return data
    
    def clean_text(self, text: str) -> str:
        """
        清洗文本内容
        
        Args:
            text: 原始文本
            
        Returns:
            清洗后的文本
        """
        if not text:
            return ""
            
        # 移除HTML标签
        text = re.sub(r'<[^>]+>', '', text)
        
        # 移除URL
        text = re.sub(r'http[s]?://\S+', '', text)
        
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text)
        
        # 移除特殊字符（保留中文、英文、数字和常用标点）
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9，。！？、；：""''（）【】]', ' ', text)
        
        return text.strip()
    
    def prepare_dataset(self, output_path: Optional[str] = None) -> List[Dict]:
        """
        准备处理后的数据集
        
        Args:
            output_path: 输出文件路径（可选）
            
        Returns:
            处理后的数据集
        """
        print("🔄 正在处理数据...")
        
        processed_data = []
        for item in tqdm(self.news_data, desc="处理数据"):
            processed_item = {
                'title': self.clean_text(item.get('title', '')),
                'content': self.clean_text(item.get('content', '')),
                'category': item.get('category', '未知'),
                'full_text': self.clean_text(item.get('full_text', item.get('title', '')))
            }
            
            # 过滤空数据
            if processed_item['title'] or processed_item['content']:
                processed_data.append(processed_item)
        
        # 保存处理后的数据
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(processed_data, f, ensure_ascii=False, indent=2)
            print(f"💾 数据已保存至: {output_path}")
            
        print(f"✅ 数据处理完成，共 {len(processed_data)} 条有效新闻")
        return processed_data
    
    def get_category_stats(self) -> Dict[str, int]:
        """
        获取各类别的数据统计
        
        Returns:
            类别统计字典
        """
        stats = {}
        for item in self.news_data:
            category = item.get('category', '未知')
            stats[category] = stats.get(category, 0) + 1
        return stats


def create_sample_dataset(output_path: str, num_samples: int = 1000):
    """
    创建示例数据集（用于测试）
    
    Args:
        output_path: 输出文件路径
        num_samples: 样本数量
    """
    sample_news = [
        {"title": "人工智能大模型引领科技革命", "content": "近年来，以ChatGPT为代表的大语言模型快速发展，正在改变各行各业的工作方式。", "category": "科技"},
        {"title": "A股市场今日震荡上行", "content": "受利好消息影响，今日A股三大指数集体高开，其中科技股表现亮眼。", "category": "财经"},
        {"title": "世界杯预选赛国足迎战强敌", "content": "中国男足将在世界杯预选赛中迎来关键战役，全队上下备战充分。", "category": "体育"},
        {"title": "新能源汽车销量再创新高", "content": "据统计，本月新能源汽车销量突破百万大关，电动车渗透率持续提升。", "category": "财经"},
        {"title": "教育部发布新高考改革方案", "content": "教育部近日发布高考改革新政策，将更加注重学生综合素质的培养。", "category": "教育"},
        {"title": "热门游戏《原神》4.0版本上线", "content": "米哈游旗下热门游戏《原神》今日更新4.0版本，新地图枫丹正式开放。", "category": "游戏"},
        {"title": "房地产市场政策持续优化", "content": "多地出台房地产支持政策，进一步优化限购限贷措施，促进市场平稳发展。", "category": "房产"},
        {"title": "时装周展示2024春夏新款", "content": "国际时装周如火如荼，各大品牌纷纷展示2024春夏系列新品。", "category": "时尚"},
        {"title": "社会热点：共享经济新发展", "content": "共享单车、共享充电宝等共享经济模式不断创新，深入市民生活。", "category": "社会"},
        {"title": "两会政府工作报告发布", "content": "全国两会召开，政府工作报告提出今年经济社会发展主要目标。", "category": "时政"},
    ]
    
    # 扩充数据集
    extended_news = []
    for i in range(num_samples):
        base_news = sample_news[i % len(sample_news)].copy()
        base_news['title'] = f"{base_news['title']}（{i+1}）"
        base_news['full_text'] = f"{base_news['title']} {base_news['content']}"
        extended_news.append(base_news)
    
    # 保存
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(extended_news, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 示例数据集已创建: {output_path}，共 {len(extended_news)} 条新闻")


if __name__ == "__main__":
    # 测试代码
    processor = NewsDataProcessor()
    
    # 创建示例数据集
    sample_path = os.path.join(config.PROCESSED_DATA_DIR, "sample_news.json")
    create_sample_dataset(sample_path, num_samples=100)
    
    # 加载并处理
    processor.load_json_data(sample_path)
    stats = processor.get_category_stats()
    print("\n📊 数据集统计:")
    for category, count in stats.items():
        print(f"  {category}: {count} 条")

