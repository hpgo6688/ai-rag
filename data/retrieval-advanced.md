# 进阶检索：Reranker 与混合检索

## Naive RAG 的局限

纯向量 Top-K 检索有两个常见问题：

1. **语义相近但不够精确**：用户问「ERROR 403」，向量可能召回泛化的「权限」段落，而非含错误码的 chunk
2. **Bi-Encoder 粗排精度有限**：Embedding 分别编码 query 和 document，相似度是近似值

## Reranker 精排

**流程**：向量粗召回 Top-20 → CrossEncoder 逐对打分 → 取 Top-3

**模型**：Qwen3-Reranker-0.6B，与 Qwen3-Embedding 同生态，本地 CPU 运行。

**配置**：

```bash
USE_RERANKER=true
RERANK_TOP_N=20
RETRIEVAL_K=3
```

**何时效果明显**：候选 chunk 数量多（建议 10+），且粗排顺序与真实相关性不一致时。

## 混合检索（BM25 + 向量）

**流程**：BM25 关键词检索 + 向量语义检索 → RRF 融合 → 可选 Reranker

**适用**：专有名词、产品名、错误码、版本号等精确 token 匹配。

**配置**：

```bash
USE_HYBRID=true
```

BM25 索引保存在 `chroma_db/bm25_index.json`，入库时自动生成。

## 推荐实验问题

| 问题 | 考察能力 |
|------|----------|
| ChromaDB 有什么特点 | 语义 + 专有名词 |
| LangChain LCEL | 精确英文关键词 |
| USE_RERANKER 默认值 | 配置项精确匹配 |
| rank_bm25 依赖 | 包名关键词 |

## 回退 Naive 模式

```bash
USE_RERANKER=false
USE_HYBRID=false
```

行为与 Phase 0 纯向量检索一致。
