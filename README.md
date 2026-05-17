# LLM News Recommender

一个语义新闻推荐 demo：把新闻标题和正文变成向量，用用户输入的一句话去检索最接近的内容，再通过 Gradio 做成可交互页面。

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Embedding](https://img.shields.io/badge/embeddings-Sentence--BERT%20%2F%20DashScope-blue)
![Vector Search](https://img.shields.io/badge/vector%20search-FAISS%20or%20NumPy-0F766E)
![License](https://img.shields.io/badge/license-MIT-green)

关键词：大模型新闻推荐、语义检索、向量推荐、Sentence-BERT、FAISS、Gradio、LLM recommendation。

## 为什么这个项目值得留下

新闻推荐很容易被写成两个极端。

一种是只做关键词匹配，结果很机械：用户说“新能源车产业链”，系统只会找字面上重复的标题。另一种是把所有东西都丢给大模型，效果看起来聪明，但成本、延迟、可解释性都不太好。

这个项目选的是中间路线：让 embedding 模型负责理解语义，让向量检索负责稳定、快速、可复查地排序。

我觉得这条路线对很多内容型产品都有参考价值：新闻、知识库、课程、商品、论文、客服问答都可以先按这个结构跑起来。

## 这个系统实际做了什么

```text
新闻标题 + 正文
  -> 文本清洗
  -> embedding 模型生成语义向量
  -> 保存向量缓存
  -> 用户输入兴趣描述
  -> 同样生成查询向量
  -> FAISS / NumPy 相似度检索
  -> 类别过滤和 Top-K 排序
  -> Gradio 页面展示结果
```

它不是一个“让大模型替我决定一切”的推荐系统。更像是一个可以拆开检查的推荐骨架：

- 数据从哪里来。
- 文本怎么清洗。
- 向量怎么生成。
- 缓存什么时候复用。
- 相似度如何计算。
- 分数为什么要做展示层映射。
- 用户怎么通过类别过滤缩小结果。

## 快速运行

最小安装可以先跑测试：

```bash
git clone https://github.com/Ce-Legend/llm-news-recommender.git
cd llm-news-recommender
python -m pip install -e .[dev]
python -m pytest -q
```

完整演示安装：

```bash
python -m pip install -e .[full]
```

生成一份示例新闻数据：

```bash
python scripts/download_data.py --samples 20
```

启动 Gradio：

```bash
python app.py
```

打开：

```text
http://localhost:7860
```

没有本地 Sentence-BERT 模型时，项目会用轻量哈希向量先跑通 demo。这个 fallback 只是为了看流程，不代表最终推荐效果。要认真评估推荐质量，建议安装并缓存中文 embedding 模型，或者配置 DashScope embedding API。

## 代码里比较有复用价值的地方

### 1. 推荐不是直接问 LLM

这个项目没有把用户输入直接发给一个聊天模型，让它凭感觉返回新闻。

它先把新闻语料统一编码成向量，再把查询也编码成同一空间里的向量。这样每个推荐结果都有相似度来源，也能复现和调试。

### 2. 缓存向量比每次重算重要

新闻数据可以变，用户查询会不断变化。

更合理的做法是：新闻向量提前生成并缓存，查询向量实时生成。这样推荐请求只需要一次 embedding 和一次向量检索，页面响应会轻很多。

### 3. 展示分数不等于原始相似度

原始余弦相似度通常不适合直接给用户看。

代码里保留了原始分数，同时把展示分数映射到更符合直觉的百分比。这个细节很小，但产品里很常见：模型分数用于排序，展示分数用于沟通，两者不一定是同一个东西。

### 4. 类别过滤是一个简单但有效的控制杆

用户输入“苹果”时，可能想看科技新闻，也可能想看财经股票。

类别过滤让用户能把语义检索限制在一个领域里。它不复杂，但能明显减少歧义。

### 5. fallback 让项目更容易被别人跑起来

很多 AI demo 最大的问题是第一步就跑不起来：模型没下载、FAISS 装不上、API key 没配好。

所以这里保留了两层降级：没有 FAISS 就用 NumPy 检索，没有 embedding 模型就用哈希向量演示数据流。真正做效果时当然要换回语义模型，但学习和复用时不该被环境挡在门外。

## 项目结构

```text
.
├── app.py                         # Gradio 演示界面
├── scripts/
│   └── download_data.py           # 生成示例数据 / 处理 THUCNews
├── src/
│   ├── config.py                  # 路径、模型和 Web 配置
│   ├── data_processor.py          # 数据读取、清洗、样例生成
│   ├── embedding_generator.py     # Sentence-BERT / DashScope / fallback 向量
│   └── recommender.py             # 向量索引、检索、类别过滤
└── tests/                         # 轻量单元测试
```

## 可替换的部分

这个项目最适合作为骨架，而不是最终答案。

- 想提升效果：换更好的中文 embedding 模型。
- 想提升速度：使用 FAISS、持久化索引，或把服务拆成 API。
- 想做产品：加入用户画像、点击反馈、冷启动策略和多样性重排。
- 想做研究：对比 BM25、TF-IDF、embedding、混合召回和 rerank。

## 测试

```bash
python -m pytest -q
```

测试重点放在不依赖大模型下载的部分：

- 文本清洗。
- 示例数据结构。
- 哈希向量 fallback。
- NumPy 检索 fallback。
- 类别过滤和排序。

## License

MIT
