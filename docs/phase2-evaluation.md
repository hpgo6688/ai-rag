# Phase 2：RAG 评估体系

> **状态：✅ 已完成** — 评估集与 `eval/run_eval.py` 已落地，可按下列步骤运行。

## 目标

建立可重复的评估基线，回答「改了参数 / 加了 Reranker，到底有没有变好？」

核心指标：**Recall@K**（期望来源的文档是否出现在 Top-K 检索结果中）。

## 前置条件

- [x] 已完成 [Phase 0](./phase0-naive-rag.md)
- [x] 建议已完成 [Phase 1](./phase1-advanced-retrieval.md)（用于对比优化前后）
- [x] 已入库文档（`step3`）

## 目录结构

```
eval/
├── questions.json      # 评估问题集（12 正样本 + 1 负样本）
└── run_eval.py         # 评估脚本，输出 Recall@K

steps/
└── step8_run_eval.py   # 学习用 wrapper（默认 --compare）
```

## 操作步骤

### 1. 准备评估集

编辑 `eval/questions.json`，每条包含：

```json
{
  "question": "如何配置 DeepSeek API Key？",
  "expected_sources": ["README.md"],
  "expected_answer_contains": ["DEEPSEEK_API_KEY", ".env"]
}
```

| 字段 | 必填 | 说明 |
|------|------|------|
| `question` | 是 | 测试问题 |
| `expected_sources` | 是 | 期望出现在 Top-K 中的来源文件名 |
| `expected_answer_contains` | 否 | 生成答案应包含的关键词（后续扩展） |

建议基于 `data/` 中实际文档手写 10 条，覆盖：
- 语义相近但问法不同
- 含专有名词 / 英文关键词
- 知识库中不存在的问题（负样本）

### 2. 运行 baseline 评估

关闭进阶检索，建立基线：

```bash
USE_RERANKER=false USE_HYBRID=false python steps/step8_run_eval.py
```

或直接：

```bash
python eval/run_eval.py
```

### 3. A/B 对比

**开启 Reranker：**

```bash
USE_RERANKER=true USE_HYBRID=false python steps/step8_run_eval.py
```

**开启 Reranker + 混合检索：**

```bash
USE_RERANKER=true USE_HYBRID=true python steps/step8_run_eval.py
```

### 4. 解读输出

预期输出示例：

```
问题 1/10: 如何配置 DeepSeek API Key？
  Recall@3: ✓ (命中 sample.txt)
...
汇总 Recall@3: 8/10 (80%)
```

对比不同配置下的汇总分数，判断优化是否有效。

## 评估指标说明

| 指标 | 含义 | 适用场景 |
|------|------|----------|
| **Recall@K** | 期望来源是否在 Top-K 中 | 检索质量（Phase 1 主要优化点） |
| **MRR** | 第一个正确结果的平均倒数排名 | 关注「第一个命中」的位置 |
| **Answer Contains** | 答案是否含期望关键词 | 端到端质量（需 LLM 调用） |

Phase 2 优先实现 **Recall@K**，成本低、可快速迭代。

## 调参实验建议

固定评估集，依次尝试：

1. `RETRIEVAL_K=3` vs `5`
2. `USE_RERANKER=false` vs `true`
3. `RERANK_TOP_N=10` vs `20` vs `50`
4. `USE_HYBRID=false` vs `true`

每次改一个变量，记录 Recall@K 变化。

## 验证清单

- [x] `eval/questions.json` 至少 10 条
- [x] `step8` 能输出逐题 Recall@K
- [x] 能对比 Naive vs Reranker vs Hybrid 三种配置
- [x] 向量库为空时有明确错误提示

## 下一步

进入 [Phase 3：增量入库与结构化分块](./phase3-ingestion-chunking.md)。
