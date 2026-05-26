# RAG 进阶学习 — 分阶段操作文档

本目录按 **Phase 0 → Phase 4** 组织，每篇文档包含：目标、前置条件、操作步骤、配置说明、验证方法与常见问题。

## 学习路线

| 阶段 | 文档 | 状态 | 对应 Step |
|------|------|------|-----------|
| Phase 0 | [Naive RAG 基础](./phase0-naive-rag.md) | ✅ 已完成 | step1 → step5 |
| Phase 1 | [进阶检索（Reranker + 混合检索）](./phase1-advanced-retrieval.md)（含 [实际检索流水线](./phase1-advanced-retrieval.md#实际检索流水线)） | ✅ 已完成 | step6 → step7 |
| Phase 2 | [RAG 评估体系](./phase2-evaluation.md) | ✅ 已完成 | step8 |
| Phase 3 | [增量入库与结构化分块](./phase3-ingestion-chunking.md) | 🚧 待实现 | step3（增强）、step9 |
| Phase 4 | [查询改写与 Agent RAG](./phase4-query-agent.md) | 🚧 待实现 | step10 |

## 推荐顺序

```
Phase 0（跑通基础链路）
    ↓
Phase 1（提升检索质量）
    ↓
Phase 2（量化对比优化效果）
    ↓
Phase 3（工程化维护知识库）
    ↓
Phase 4（复杂多跳问答）
```

## 全局前置条件

1. Python >= 3.10，已创建并激活虚拟环境
2. 已安装依赖：`pip install -r requirements.txt`
3. 已配置 DeepSeek API Key（`.env` 或 `~/.zshrc`）
4. 国内网络建议设置 `HF_ENDPOINT=https://hf-mirror.com`

## 项目经验

实践中的结论与踩坑记录见 [docs/experience/](./experience/README.md)（如：Reranker 何时有效、混合检索是否优于纯向量）。

> **注意**：不要复制其他项目的 `.venv` 目录。若 `pip` 报 `bad interpreter`，请在项目根目录执行 `python3 -m venv .venv` 重建虚拟环境。
