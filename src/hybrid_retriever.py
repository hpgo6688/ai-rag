import json
import logging
import re
from pathlib import Path

from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document

from src.config import BM25_INDEX_PATH

logger = logging.getLogger(__name__)

RRF_K = 60
_bm25_retriever_cache: BM25Retriever | None = None


def clear_bm25_cache() -> None:
    global _bm25_retriever_cache
    _bm25_retriever_cache = None


def chinese_friendly_preprocess(text: str) -> list[str]:
    return re.findall(r"[\u4e00-\u9fff]|[a-zA-Z0-9]+", text)


def _doc_key(doc: Document) -> str:
    source = doc.metadata.get("source", "")
    return f"{source}::{doc.page_content}"


def reciprocal_rank_fusion(
    result_lists: list[list[Document]],
    top_k: int,
) -> list[Document]:
    scores: dict[str, float] = {}
    doc_map: dict[str, Document] = {}

    for results in result_lists:
        for rank, doc in enumerate(results):
            key = _doc_key(doc)
            scores[key] = scores.get(key, 0.0) + 1.0 / (RRF_K + rank + 1)
            doc_map[key] = doc

    ranked_keys = sorted(scores, key=scores.get, reverse=True)
    return [doc_map[key] for key in ranked_keys[:top_k]]


def save_bm25_index(documents: list[Document], path: Path | None = None) -> None:
    clear_bm25_cache()
    index_path = path or BM25_INDEX_PATH
    index_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "documents": [
            {"page_content": doc.page_content, "metadata": doc.metadata}
            for doc in documents
        ]
    }
    index_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("BM25 索引已保存: %s (%d chunks)", index_path, len(documents))


def load_bm25_documents(path: Path | None = None) -> list[Document]:
    index_path = path or BM25_INDEX_PATH
    if not index_path.exists():
        return []

    payload = json.loads(index_path.read_text(encoding="utf-8"))
    return [
        Document(page_content=item["page_content"], metadata=item.get("metadata", {}))
        for item in payload.get("documents", [])
    ]


def build_bm25_retriever(documents: list[Document]) -> BM25Retriever:
    retriever = BM25Retriever.from_documents(
        documents,
        preprocess_func=chinese_friendly_preprocess,
    )
    return retriever


def load_bm25_retriever(path: Path | None = None) -> BM25Retriever | None:
    global _bm25_retriever_cache
    if _bm25_retriever_cache is not None:
        return _bm25_retriever_cache
    documents = load_bm25_documents(path)
    if not documents:
        return None
    _bm25_retriever_cache = build_bm25_retriever(documents)
    return _bm25_retriever_cache


def hybrid_search(
    query: str,
    vector_results: list[Document],
    bm25_retriever: BM25Retriever,
    top_k: int,
) -> list[Document]:
    bm25_retriever.k = top_k
    bm25_results = bm25_retriever.invoke(query)
    return reciprocal_rank_fusion([vector_results, bm25_results], top_k=top_k)
