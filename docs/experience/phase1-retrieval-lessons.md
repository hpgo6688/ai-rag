# Phase 1 检索优化：实测结论与经验

记录在本项目中实践 Reranker 精排、BM25 混合检索时的观察结论，避免「上了进阶能力但看不出效果」的困惑。

## 1. Reranker：粗排与精排结果一样，不一定是坏了

### 现象

运行 `step6_test_reranker.py` 时，粗召回 Top-N 与精排后 Top-K 的文档列表、顺序完全相同。

### 原因

| 因素 | 说明 |
|------|------|
| chunk 总数太少 | 最初 `sample.txt` 仅 2 个 chunk，粗召回 `min(20, 2)=2`，精排后 Top-3 仍是这 2 条，**候选集合不可能变化** |
| 向量已经排对 | 问「ChromaDB 是什么」时，含 ChromaDB 的 chunk 本就在第一位，Reranker 认同该顺序是正常行为 |
| 精排的设计场景 | Reranker 价值在于「从 Top-20 粗候选里重新挑出 Top-3」，候选够多、粗排有错序时才明显 |

### 经验

- 知识库建议 **≥10 个 chunk**，`RERANK_TOP_N=20` 才有意义
- 判断 Reranker 是否生效：看日志是否有「Reranker 模型加载完成」，以及 step6 是否跑通；不要仅凭顺序是否变化
- 扩展 `data/` 文档后重新 `step3` 入库，再用 step6 对比

---

## 2. 混合检索：并不总是优于纯向量

### 实测案例 A：语义 + 配置名（差异小）

**查询**：`USE_RERANKER 默认值是多少`  
**脚本**：`step7_test_hybrid.py`（`USE_HYBRID=true`）

| 排名 | 纯向量 Top-3 | 混合检索 Top-3 |
|------|-------------|----------------|
| 1 | faq-troubleshooting.txt（Q10） | 相同 |
| 2 | retrieval-advanced「Naive RAG 局限」 | retrieval-advanced「混合检索配置」 |
| 3 | retrieval-advanced「混合检索配置」 | retrieval-advanced「Naive RAG 局限」 |

**结论**：Top-1 相同，仅第 2、3 名两个 chunk 互换，**混合检索没有明显更优**。

### 实测案例 B：包名关键词（混合略优）

**查询**：`rank_bm25`  
**脚本**：`step7_test_hybrid.py`（`USE_HYBRID=true`，知识库 14 chunks）

| 排名 | 纯向量 Top-3 | 混合检索 Top-3 |
|------|-------------|----------------|
| 1 | retrieval-advanced「混合检索 BM25+向量」 | 相同 |
| 2 | retrieval-advanced「Naive RAG 局限」 | 相同 |
| 3 | faq **Q10**（RETRIEVAL_K / RERANK_TOP_N） | faq **Q5**（BM25 索引不存在） |

**结论**：Top-1、Top-2 相同；**第 3 名**混合检索把弱相关的 Q10 换成了更贴近 BM25 主题的 Q5，**略优于纯向量**，但仍非碾压式差距。

**补充观察**：

- 知识库中 exact token `rank_bm25` 仅出现在 `retrieval-advanced.md` 推荐实验表格的一行，**未进入 Top-3**
- Top-1 是 BM25 原理段（语义相关但不精确），说明关键词查询也需要 **文档里有足够明确的描述 + 合适分块**，单靠混合检索不能保证 exact match 进 Top-3

### 两次实测对比

| 查询 | 类型 | Top-1 变化 | Top-3 变化 | 混合是否更优 |
|------|------|-----------|-----------|-------------|
| USE_RERANKER 默认值 | 配置名 + 语义 | 无 | #2/#3 互换 | 几乎打平 |
| rank_bm25 | 包名关键词 | 无 | #3 换成更相关 FAQ | **略好** |

### 为什么有时差异小

1. **问题类型**：问配置名 + 语义，纯向量已能把含 `USE_RERANKER` 的 chunk 排到前面，BM25 难以大幅改写结果
2. **理想 chunk 可能未进 Top-3**：直接写 `USE_RERANKER=true` 的配置段若在更后名次，两种方法都未将其顶到最前——属于召回不足，非「混合一定更好」
3. **库规模仍偏小**：14 个 chunk 时，两路检索候选重叠度高，RRF 融合后顺序自然接近

### 何时混合检索更有价值

| 场景 | 纯向量 | 混合检索（BM25 + 向量） |
|------|--------|-------------------------|
| 口语化、语义化提问 | 通常更好 | 提升有限 |
| 精确英文 / 配置名 / 包名 | 易漏召 | **通常更好** |
| 专有名词（ChromaDB、rank_bm25） | 可能排偏 | **通常更好** |
| 错误码、版本号 | 易漏召 | **通常更好** |
| 向量已排对 | 够用 | 提升有限，偶发微调顺序 |

### 经验

- **混合检索 ≠ 永远更好**，而是与向量**互补**：向量抓语义，BM25 抓精确 token
- 应用 step7 验证时，优先选 **关键词型** 问题，例如：
  - `LangChain LCEL`
  - `rank_bm25`
  - `CHROMA_PERSIST_DIR`
- 是否长期开启 `USE_HYBRID`，应用 Phase 2 的 **Recall@K 评估集** 量化，而非单次肉眼对比

---

## 3. Hybrid 与 Reranker 如何串联

> 完整流程图、参数说明与代码摘录见 [Phase 1 操作文档 · 实际检索流水线](../phase1-advanced-retrieval.md#实际检索流水线)。

**要点**：

- 两者**可以同时开启**，顺序为：向量粗召回 → [Hybrid RRF] → [Reranker 精排] → Top-K
- Hybrid 阶段用 RRF 对向量路与 BM25 路**去重**；同一 chunk 双路命中时分数累加，排名更靠前
- Reranker 只对已去重的 Top-N 候选重排，不再产生重复
- 推荐生产组合：`USE_HYBRID=true` + `USE_RERANKER=true`（粗召回 20 → 精排 3）

### 四种开关组合（速查）

| USE_HYBRID | USE_RERANKER | 行为 |
|:----------:|:------------:|------|
| false | false | Naive RAG |
| true | false | 仅混合检索 Top-K |
| false | true | 向量 Top-N → Reranker |
| true | true | 混合 Top-N → Reranker（推荐） |

---

## 4. 环境与模型相关经验

### Qwen3-Reranker 与 HF 镜像

- `Qwen3-Embedding` 通常可从 `hf-mirror.com` 下载
- **`Qwen3-Reranker-0.6B` 可能尚未同步到镜像**，设了 `HF_ENDPOINT` 会加载失败
- 项目已在 `src/reranker.py` 中实现：镜像失败后自动直连 `huggingface.co`
- 若完全无法访问外网：临时 `USE_RERANKER=false`

### 虚拟环境不要复制

- 从其他项目复制 `.venv` 会导致 `pip: bad interpreter`
- 正确做法：在项目根目录 `python3 -m venv .venv` 重建

---

## 5. 推荐自测流程

```bash
# 1. 确保 data/ 有足够文档（当前 6 文件 → 14 chunks）
python steps/step3_ingest_docs.py

# 2. Reranker：观察粗召回 vs 精排（候选应 >3）
python steps/step6_test_reranker.py

# 3. 混合检索：用关键词型问题
#    修改 step7 中 TEST_QUERY 为 "LangChain LCEL" 或 "rank_bm25"
python steps/step7_test_hybrid.py

# 4. 完整问答
python -m src.main
```

---

## 6. 一句话总结

> **进阶检索不是魔法**：Reranker 需要足够候选才有排序空间；混合检索在关键词场景（如 `rank_bm25`）可能略优于纯向量，语义场景（如 `USE_RERANKER 默认值`）常与纯向量打平。用更多文档 + 合适的问题 + Recall@K 评估，才能客观判断每一层是否值得开启。

---

*记录时间：2026-05 · 对应 Phase 1 实现（step6 / step7）*
