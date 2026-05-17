"""
基于大模型的新闻推荐系统 - Web演示应用

使用 Gradio 构建交互式界面，展示新闻推荐功能。

运行方式：
    python app.py
    
然后在浏览器中打开 http://localhost:7860
"""

import os
import json
import gradio as gr
import numpy as np

from src import config
from src.data_processor import NewsDataProcessor, create_sample_dataset
from src.embedding_generator import EmbeddingGenerator
from src.recommender import NewsRecommender, RecommenderBuilder


# ==================== 全局变量 ====================
recommender = None


def initialize_system():
    """初始化推荐系统"""
    global recommender
    
    print("="*60)
    print("🚀 正在初始化新闻推荐系统...")
    print("="*60)
    
    # 确保数据目录存在
    os.makedirs(config.PROCESSED_DATA_DIR, exist_ok=True)
    os.makedirs(config.EMBEDDINGS_DIR, exist_ok=True)
    
    # 数据文件路径
    news_data_path = os.path.join(config.PROCESSED_DATA_DIR, "news_data.json")
    embeddings_path = os.path.join(config.EMBEDDINGS_DIR, "news_embeddings.npy")
    
    # 如果数据不存在，创建示例数据
    if not os.path.exists(news_data_path):
        print("📝 未找到新闻数据，正在创建示例数据集...")
        create_sample_dataset(news_data_path, num_samples=200)
    
    # 构建推荐器
    recommender = RecommenderBuilder.build_from_json(news_data_path, embeddings_path)
    
    print("="*60)
    print("✅ 系统初始化完成！")
    print("="*60)
    
    return recommender


def recommend_news(user_interest: str, top_k: int = 10, category: str = "全部类别"):
    """
    推荐新闻的主函数
    
    Args:
        user_interest: 用户兴趣关键词
        top_k: 推荐数量
        category: 筛选类别
        
    Returns:
        格式化的推荐结果
    """
    global recommender
    
    if recommender is None:
        return "❌ 系统尚未初始化，请稍候..."
    
    if not user_interest or not user_interest.strip():
        return "⚠️ 请输入您感兴趣的主题或关键词"
    
    # 处理类别过滤
    category_filter = None if category == "全部类别" else category
    
    # 获取推荐结果
    results = recommender.recommend(
        user_interest.strip(), 
        top_k=int(top_k),
        category_filter=category_filter
    )
    
    if not results:
        return "😅 未找到相关新闻，请尝试其他关键词"
    
    # 格式化输出
    output_lines = [
        f"🔍 **您的兴趣：{user_interest}**",
        f"📊 **共找到 {len(results)} 条相关新闻**\n",
        "---\n"
    ]
    
    for i, item in enumerate(results, 1):
        output_lines.append(
            f"### {i}. 【{item['category']}】{item['title']}\n"
            f"📈 相似度：**{item['similarity_percent']}**\n"
            f"📝 摘要：{item['content']}\n"
        )
    
    return "\n".join(output_lines)


def get_system_info():
    """获取系统信息"""
    global recommender
    
    if recommender is None:
        return "系统尚未初始化"
    
    info = f"""
### 📊 系统信息

- **新闻数据量**：{len(recommender.news_data)} 条
- **向量维度**：{recommender.embeddings.shape[1]}
- **使用模型**：{config.EMBEDDING_MODEL}
- **API模式**：{'通义千问 API' if config.USE_DASHSCOPE_API else '本地 Sentence-BERT'}

### 📁 数据集类别分布

"""
    # 统计类别分布
    category_counts = {}
    for item in recommender.news_data:
        cat = item.get('category', '未知')
        category_counts[cat] = category_counts.get(cat, 0) + 1
    
    for cat, count in sorted(category_counts.items(), key=lambda x: -x[1]):
        info += f"- **{cat}**：{count} 条\n"
    
    return info


def create_gradio_interface():
    """创建Gradio界面"""
    
    # 类别选项
    categories = ["全部类别"] + config.NEWS_CATEGORIES
    
    # 创建界面（兼容不同版本的Gradio）
    try:
        # Gradio 4.x+
        demo = gr.Blocks(title="新闻推荐系统")
    except TypeError:
        # 旧版本 Gradio
        demo = gr.Blocks()
    
    with demo:
        
        # 标题
        gr.Markdown(
            """
            # 🗞️ 基于大模型的新闻推荐系统
            
            本系统使用预训练语言模型理解您的兴趣，为您推荐相关新闻。
            
            ---
            """
        )
        
        with gr.Row():
            # 左侧：输入区域
            with gr.Column(scale=1):
                gr.Markdown("### 📝 输入您的兴趣")
                
                interest_input = gr.Textbox(
                    label="兴趣关键词",
                    placeholder="请输入您感兴趣的主题，如：人工智能、股票投资、体育赛事...",
                    lines=2
                )
                
                with gr.Row():
                    top_k_slider = gr.Slider(
                        minimum=5,
                        maximum=20,
                        value=10,
                        step=1,
                        label="推荐数量"
                    )
                    
                    category_dropdown = gr.Dropdown(
                        choices=categories,
                        value="全部类别",
                        label="类别筛选"
                    )
                
                recommend_btn = gr.Button(
                    "🔍 开始推荐",
                    variant="primary",
                    size="lg"
                )
                
                # 示例输入
                gr.Examples(
                    examples=[
                        ["人工智能技术发展"],
                        ["股票市场行情分析"],
                        ["足球世界杯比赛"],
                        ["房地产政策调控"],
                        ["新能源汽车"],
                    ],
                    inputs=interest_input,
                    label="💡 示例输入"
                )
            
            # 右侧：结果展示
            with gr.Column(scale=2):
                gr.Markdown("### 📰 推荐结果")
                
                result_output = gr.Markdown(
                    value="👆 请在左侧输入您的兴趣，然后点击「开始推荐」按钮"
                )
        
        # 系统信息
        with gr.Accordion("📊 系统信息", open=False):
            system_info = gr.Markdown()
            refresh_btn = gr.Button("🔄 刷新信息")
            refresh_btn.click(fn=get_system_info, outputs=system_info)
        
        # 绑定事件
        recommend_btn.click(
            fn=recommend_news,
            inputs=[interest_input, top_k_slider, category_dropdown],
            outputs=result_output
        )
        
        # 回车提交
        interest_input.submit(
            fn=recommend_news,
            inputs=[interest_input, top_k_slider, category_dropdown],
            outputs=result_output
        )
        
        # 页脚
        gr.Markdown(
            """
            ---
            
            ### 🔧 技术说明
            
            - **数据集**：THUCNews（清华新闻数据集）
            - **大模型**：Sentence-BERT (text2vec-base-chinese)
            - **推荐算法**：基于语义向量的余弦相似度匹配
            - **向量检索**：FAISS 高效向量索引
            
            ---
            
            💡 **提示**：您可以输入关键词、短语或完整的句子来描述您的兴趣
            """
        )
    
    return demo


def main():
    """主函数"""
    # 初始化系统
    initialize_system()
    
    # 创建并启动界面
    demo = create_gradio_interface()
    
    print("\n" + "="*60)
    print("🌐 正在启动Web服务...")
    print(f"📍 本地访问地址: http://localhost:{config.WEB_PORT}")
    print("="*60 + "\n")
    
    demo.launch(
        server_name=config.WEB_HOST,
        server_port=config.WEB_PORT,
        share=config.SHARE_LINK,
        inbrowser=True  # 自动打开浏览器
    )


if __name__ == "__main__":
    main()

