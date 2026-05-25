# LangChain LCEL 笔记

## 什么是 LCEL

LCEL（LangChain Expression Language）是 LangChain 0.3+ 推荐的链式写法，用 `|` 管道符组合 Runnable 组件，替代旧版 `LLMChain`、`RetrievalQA`。

## 本项目中的 RAG 链

`src/rag_chain.py` 使用 LCEL 构建问答链：

```python
chain = (
    {
        "context": retriever | _format_docs,
        "question": RunnablePassthrough(),
    }
    | RAG_PROMPT
    | llm
    | StrOutputParser()
)
```

数据流：用户问题 → retriever 检索 chunk → 格式化为 context → Prompt 模板 → DeepSeek LLM → 字符串答案。

## 与旧写法的区别

| 旧写法 | LCEL |
|--------|------|
| RetrievalQA.from_chain_type | retriever \| prompt \| llm |
| 隐式状态传递 | RunnablePassthrough 显式传 question |
| 难组合、难调试 | 每步可单独 invoke / batch |

## Retriever 接口

LCEL 中 retriever 需实现 `invoke(query) -> list[Document]`。Phase 1 后使用 `PipelineRetriever`，内部调用 `retrieve_documents()`，支持 Reranker 和混合检索。

## 调试建议

可对链的任意片段单独调用，例如只跑 `retriever.invoke("测试问题")` 查看检索结果，再跑完整 chain 对比生成效果。

## 延伸阅读

LangGraph 适合多步 Agent；本项目的 Phase 4 Agent RAG 将基于 retriever tool 扩展，仍可与 LCEL 链并存。
