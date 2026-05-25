# 项目经验

实践过程中沉淀的结论、踩坑记录与判断标准，与 [分阶段操作文档](../README.md) 互补：操作文档讲「怎么做」，本目录讲「做完后怎么理解结果」。

## 文档索引

| 文档 | 主题 |
|------|------|
| [Phase 1 检索优化实测结论](./phase1-retrieval-lessons.md) | Reranker / 混合检索实测、踩坑 |
| [Phase 1 操作文档 · 实际检索流水线](../phase1-advanced-retrieval.md#实际检索流水线) | Hybrid + Reranker 串联、RRF 去重、开关组合 |

## 何时查阅

- step6 / step7 结果与预期不符
- 不确定是否开启 `USE_HYBRID` / `USE_RERANKER`
- 向他人解释「为什么上了 Reranker 感觉没变化」
