# Phase 4：查询改写与 Agent RAG

> **状态：🚧 待实现** — 配置项已在 `.env.example` 预留；本文档描述规划中的操作方式。

## 目标

处理 Phase 1–3 仍无法很好回答的场景：

1. **Multi-Query**：用户口语化提问 → LLM 生成多个检索 query → 合并召回
2. **HyDE**：LLM 生成「假答案」→ 用假答案做向量检索
3. **Agent RAG**：LLM 自主决定检索次数与 query，适合多跳问题

## 前置条件

- [ ] 已完成 Phase 0–1（建议完成 Phase 2 评估基线）
- [ ] DeepSeek API 可用（Multi-Query / Agent 会增加 LLM 调用次数）

## 检索链路（完整版）

```
用户问题
  → [Phase 4] Multi-Query / HyDE 查询扩展
  → [Phase 1] 向量粗召回 + BM25 混合
  → [Phase 1] Reranker 精排
  → Top-K → LLM 生成答案

Agent 模式：LLM 可多次调用 retriever tool，再综合生成
```

## 操作步骤（实现后）

### 1. Multi-Query 查询改写

在 `.env` 中开启：

```bash
USE_MULTI_QUERY=true
USE_HYDE=false
```

运行问答：

```bash
python -m src.main
```

**原理：**

```
「咋配环境」
  → DeepSeek 生成 3 个检索 query：
      - "环境配置步骤"
      - "如何安装依赖"
      - "DeepSeek API 配置方法"
  → 分别检索 → 去重合并 → Reranker → 生成
```

**注意：** 每次问答多 1 次 LLM 调用（生成 variant queries）。

### 2. HyDE 模式

```bash
USE_MULTI_QUERY=false
USE_HYDE=true
```

**原理：**

```
用户问题
  → LLM 生成一段「假设性答案」
  → 用假设性答案做 Embedding 检索
  → 检索结果 → 生成真实答案
```

适合问法与文档表述差异大的场景；可与 Multi-Query 二选一。

### 3. Agent RAG 模式

```bash
python -m src.main --agent
```

或运行 demo：

```bash
python steps/step10_agent_rag.py
```

**适用场景：**

- 多跳问题：「A 产品的配置依赖 B 的哪个版本？」
- 需要先查 A 再查 B

**限制（规划）：**

- 最多 3 轮 retriever 调用（`max_iterations=3`）
- 仍显示检索到的来源文档

### 4. 标准模式 vs Agent 模式

| | 标准 RAG | Agent RAG |
|---|----------|-----------|
| 入口 | `python -m src.main` | `python -m src.main --agent` |
| 检索次数 | 固定 1 次 | LLM 决定，最多 3 次 |
| LLM 调用 | 1 次（生成） | 多次（思考 + tool call + 生成） |
| 适用 | 单跳 factual 问答 | 多跳、需推理的问题 |
| 成本 | 低 | 较高 |

## 规划中的配置

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `USE_MULTI_QUERY` | 启用 Multi-Query | `false` |
| `USE_HYDE` | 启用 HyDE | `false` |

Multi-Query 与 HyDE 建议互斥使用，避免过多 LLM 开销。

## 规划中的模块

| 模块 | 职责 |
|------|------|
| `src/query_rewrite.py` | Multi-Query / HyDE 生成 |
| `src/agent_rag.py` | ReAct Agent + retriever tool |
| `src/main.py` | `--agent` 入口切换 |

## 实验建议

### Multi-Query 对比实验

1. 准备 3 个「口语化提问、文档书面语」的问题
2. 分别用 `USE_MULTI_QUERY=false` 和 `true` 提问
3. 对比 `step4` 或 `step8` 的 Recall@K

### Agent 对比实验

1. 准备 1 个多跳问题（需查两次才能回答）
2. 标准 RAG：`python -m src.main`
3. Agent RAG：`python -m src.main --agent`
4. 对比答案完整性与来源引用

## 验证清单（实现后）

- [ ] `USE_MULTI_QUERY=true` 时检索 query 被扩展
- [ ] `USE_HYDE=true` 时使用假设性答案检索
- [ ] `--agent` 模式能处理多跳 demo 问题
- [ ] Agent 模式显示 tool 检索到的来源
- [ ] 关闭所有 Phase 4 开关后行为与 Phase 1 一致

## 不在本阶段范围

- Graph RAG / 知识图谱
- Web UI / REST API
- LangSmith / RAGAS 深度集成

## 完成后的能力全景

```
Phase 0  Naive RAG          ─ 会用
Phase 1  Reranker + Hybrid  ─ 检索更准
Phase 2  Evaluation         ─ 能量化对比
Phase 3  Incremental + MD   ─ 能维护知识库
Phase 4  Query + Agent      ─ 能处理复杂问题
```

回到 [文档索引](./README.md)。
