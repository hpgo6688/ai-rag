# Phase 1：进阶检索（Reranker + 混合检索）

## 目标

在 Naive RAG 基础上提升检索质量：

1. **Reranker 精排**：粗召回 Top-N → CrossEncoder 重排序 → 取 Top-K
2. **混合检索**：BM25 关键词 + 向量语义，RRF 融合结果

---

## 实际检索流水线

Hybrid 与 Reranker **可以同时开启**，在代码中是**串联**关系，而非二选一。入口函数：`src/vector_store.py` → `retrieve_documents()`。

### 流程图

```mermaid
flowchart TD
    Q[用户问题 query] --> V[① 向量相似度检索<br/>similarity_search Top-N]
    V --> H{USE_HYBRID?}
    H -->|false| C[候选列表 Top-N]
    H -->|true| B[BM25 关键词检索 Top-N]
    B --> RRF[② RRF 融合去重<br/>向量结果 + BM25 结果]
    RRF --> C
    C --> R{USE_RERANKER?}
    R -->|false| SL[直接截取 Top-K]
    R -->|true| RE[③ CrossEncoder 精排<br/>对 Top-N 候选逐对打分]
    RE --> OUT[最终 Top-K chunks]
    SL --> OUT
    OUT --> LLM[④ RAG 链 → DeepSeek 生成答案]
```

### 逐步说明

| 步骤 | 条件 | 做什么 | 代码位置 |
|------|------|--------|----------|
| ① 向量粗召回 | 始终执行 | ChromaDB 按 cosine 相似度取 Top-N | `vector_store.similarity_search` |
| ② Hybrid 融合 | `USE_HYBRID=true` | BM25 独立检索 Top-N，与向量结果做 RRF 合并、去重 | `hybrid_retriever.hybrid_search` |
| ③ Reranker 精排 | `USE_RERANKER=true` | CrossEncoder 对每条 (query, chunk) 打分，重排后取 Top-K | `reranker.rerank` |
| ④ 截断 | `USE_RERANKER=false` | 跳过精排，直接取候选列表前 K 条 | `vector_results[:k]` |

### 关键参数与数量关系

| 变量 | 含义 | 默认值 | 何时生效 |
|------|------|--------|----------|
| `RERANK_TOP_N` | 粗召回候选数 N | `20` | `USE_RERANKER=true` 时，N = max(RERANK_TOP_N, K) |
| `RETRIEVAL_K` | 最终送入 LLM 的条数 K | `3` | 始终 |
| `USE_HYBRID` | 是否 BM25 + 向量融合 | 见 `config.py` | 步骤 ② |
| `USE_RERANKER` | 是否 CrossEncoder 精排 | `true` | 步骤 ③ |

**数量示意**（两开关均开启时）：

```
向量 Top-20 ──┐
              ├── RRF 融合去重 → 最多 20 条不重复候选
BM25  Top-20 ──┘
                    ↓
              Reranker 精排
                    ↓
              最终 Top-3 → LLM
```

仅开 Hybrid、不开 Reranker 时：`N = K = 3`，粗召回与最终条数相同，RRF 在 3 条内融合。

### 重复 chunk 怎么处理？

**Hybrid 阶段（向量 vs BM25）**

两路检索可能返回同一个 chunk。项目使用 **RRF（Reciprocal Rank Fusion）** 合并，去重键为 `source + page_content`：

```python
# src/hybrid_retriever.py
def _doc_key(doc: Document) -> str:
    return f"{doc.metadata['source']}::{doc.page_content}"
```

- 同一 chunk **只保留一条**，不会重复出现在候选列表
- 若该 chunk 在向量路与 BM25 路**都出现**，RRF 会将两路分数**累加**，排名往往更靠前（双路共识）

**Reranker 阶段**

输入已是去重后的 Top-N 列表；精排只做**重排序 + 截取 Top-K**，不会产生重复。

### 四种开关组合

| USE_HYBRID | USE_RERANKER | 实际行为 |
|:----------:|:------------:|----------|
| false | false | **Naive RAG**：纯向量 Top-K |
| true | false | 向量 + BM25 RRF 融合 → Top-K（step7 对比常用） |
| false | true | 向量 Top-N → Reranker → Top-K |
| true | true | 向量 + BM25 RRF Top-N → Reranker → Top-K（**推荐生产组合**） |

### 代码入口（摘录）

```python
# src/vector_store.py — retrieve_documents()

recall_k = max(RERANK_TOP_N, k) if reranker_enabled else k
vector_results = store.similarity_search(query, k=recall_k)

if hybrid_enabled:
    vector_results = hybrid_search(query, vector_results, bm25_retriever, top_k=recall_k)

if reranker_enabled and vector_results:
    return rerank(query, vector_results, top_n=k)
return vector_results[:k]
```

测试脚本可通过参数临时覆盖开关，无需改 `.env`：

```python
retrieve_documents("rank_bm25", k=3, use_hybrid=True, use_reranker=False)
```

---

- [ ] 已完成 [Phase 0](./phase0-naive-rag.md)
- [ ] 已安装 `rank_bm25`（包含在 `requirements.txt`）
- [ ] 已运行过 `step3` 入库（会同时生成 BM25 索引）

## 操作步骤

### 1. 确认依赖

```bash
source .venv/bin/activate
pip install -r requirements.txt
pip show rank_bm25   # 确认已安装
```

### 2. 配置 Phase 1 开关

在 `.env` 中设置（或参考 `.env.example`）：

```bash
# Reranker（默认开启）
USE_RERANKER=true
RERANK_TOP_N=20
RERANKER_MODEL=Qwen/Qwen3-Reranker-0.6B

# 混合检索（默认关闭，按需开启）
USE_HYBRID=false

# 最终返回条数
RETRIEVAL_K=3

# 模型下载镜像
HF_ENDPOINT=https://hf-mirror.com
```

### 3. 重新入库（生成 BM25 索引）

Phase 1 入库时会额外写入 `chroma_db/bm25_index.json`。**若你是在 Phase 1 代码落地前入库的，需要重新执行：**

```bash
python steps/step3_ingest_docs.py
```

成功日志应包含：`BM25 索引已保存: chroma_db/bm25_index.json`

### 4. 测试 Reranker

```bash
python steps/step6_test_reranker.py
```

脚本会对比：
- **粗召回**：纯向量 Top-N
- **精排后**：CrossEncoder 重排后的 Top-K

首次运行会下载 `Qwen/Qwen3-Reranker-0.6B`（约 1.2GB 内存占用）。

### 5. 测试混合检索

```bash
python steps/step7_test_hybrid.py
```

脚本会对比：
- **纯向量 Top-3**
- **BM25 + 向量 RRF 混合 Top-3**

### 6. 在问答中启用

**仅 Reranker（默认）：**

```bash
python -m src.main
```

**同时启用混合检索：**

在 `.env` 中设置 `USE_HYBRID=true`，然后：

```bash
python steps/step3_ingest_docs.py   # 确保 BM25 索引存在
python -m src.main
```

## 配置说明

| 变量 | 说明 | 默认值 | 建议 |
|------|------|--------|------|
| `USE_RERANKER` | 启用 CrossEncoder 精排 | `true` | 学习对比时可设为 `false` |
| `RERANK_TOP_N` | 精排前粗召回数量 | `20` | 文档量大时可调到 30–50 |
| `RERANKER_MODEL` | Reranker  detail | `Qwen/Qwen3-Reranker-0.6B` | 一般无需修改 |
| `USE_HYBRID` | 启用 BM25 + 向量混合 | `false` | 专有名词多时可开启 |
| `RETRIEVAL_K` | 最终送入 LLM 的 chunk 数 | `3` | 上下文长可调到 5 |

## 回退到 Naive RAG

关闭所有 Phase 1 能力即可恢复 Phase 0 行为：

```bash
USE_RERANKER=false
USE_HYBRID=false
```

## 涉及模块

| 模块 | 职责 |
|------|------|
| `src/reranker.py` | Qwen3-Reranker CrossEncoder 精排 |
| `src/hybrid_retriever.py` | BM25 索引、RRF 融合 |
| `src/vector_store.py` | `retrieve_documents()` 统一检索管道 |
| `chroma_db/bm25_index.json` | BM25 索引持久化文件 |

## 检索管道代码入口

核心逻辑在 `src/vector_store.py` 的 `retrieve_documents()`：

```python
# 可在代码中临时覆盖配置做 A/B 对比
retrieve_documents("你的问题", k=3, use_hybrid=True, use_reranker=False)
```

## 验证清单

- [ ] `step6` 能输出粗召回与精排后的结果对比
- [ ] `step7` 能输出纯向量与混合检索的结果对比
- [ ] `chroma_db/bm25_index.json` 文件存在
- [ ] `USE_RERANKER=false` 时行为与 Phase 0 一致
- [ ] `python -m src.main` 问答正常，来源显示正确

## 常见问题

**Q: `pip` 报 `bad interpreter`？**  
`.venv` 是从其他项目复制的。删除后重建：

```bash
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Q: Reranker 模型下载失败？**  
`Qwen3-Reranker-0.6B` 可能尚未同步到 `hf-mirror.com`。程序会自动尝试直连 `huggingface.co`；若仍失败，可设 `USE_RERANKER=false` 临时跳过精排。Embedding 模型可继续用镜像。

**Q: 混合检索报「BM25 索引不存在」？**  
重新运行 `python steps/step3_ingest_docs.py`。

**Q: 精排后顺序没变化？**  
样本文档只有 2 个 chunk 时，粗召回已全部命中，排序差异不明显。添加更多文档后再对比。

**Q: Hybrid 和 Reranker 能同时开吗？重复 chunk 怎么办？**  
可以。Hybrid 先做向量 + BM25 的 RRF 融合（去重，双路都命中则加分）；Reranker 再对融合后的 Top-N 精排取 Top-K。详见上文 [实际检索流水线](#实际检索流水线)。

**Q: 混合检索对中文效果如何？**  
BM25 使用中文友好分词（字符 + 英文词），对 `ChromaDB`、`DeepSeek` 等精确关键词效果更好。

## 下一步

进入 [Phase 2：RAG 评估体系](./phase2-evaluation.md)，用 Recall@K 量化优化效果。
