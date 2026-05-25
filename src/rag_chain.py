from dataclasses import dataclass

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI

from src.config import (
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL,
    RETRIEVAL_K,
    require_deepseek_key,
)
from src.vector_store import get_retriever

RAG_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "你是一个基于知识库回答问题的助手。"
            "请严格根据提供的上下文回答，不要编造信息。"
            "如果上下文中没有足够信息，请明确说明「知识库中未找到相关信息」。"
            "回答使用中文。",
        ),
        (
            "human",
            "上下文：\n{context}\n\n问题：{question}",
        ),
    ]
)


@dataclass
class RAGResult:
    answer: str
    sources: list[Document]


def _format_docs(docs: list[Document]) -> str:
    if not docs:
        return "（无相关上下文）"
    return "\n\n---\n\n".join(
        f"[来源: {doc.metadata.get('source', 'unknown')}]\n{doc.page_content}"
        for doc in docs
    )


def _get_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=DEEPSEEK_MODEL,
        api_key=require_deepseek_key(),
        base_url=DEEPSEEK_BASE_URL,
        temperature=0.1,
    )


def build_rag_chain():
    retriever = get_retriever(k=RETRIEVAL_K)
    llm = _get_llm()
    return (
        {
            "context": retriever | _format_docs,
            "question": RunnablePassthrough(),
        }
        | RAG_PROMPT
        | llm
        | StrOutputParser()
    )


def query(question: str) -> RAGResult:
    retriever = get_retriever(k=RETRIEVAL_K)
    sources = retriever.invoke(question)
    chain = build_rag_chain()
    answer = chain.invoke(question)
    return RAGResult(answer=answer, sources=sources)
