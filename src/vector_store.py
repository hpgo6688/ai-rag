import logging
import shutil
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from pydantic import Field

from src.config import (
    CHROMA_PERSIST_DIR,
    COLLECTION_NAME,
    DATA_DIR,
    RETRIEVAL_K,
    RERANK_TOP_N,
    USE_HYBRID,
    USE_RERANKER,
)
from src.embeddings import get_embedding_model
from src.hybrid_retriever import (
    clear_bm25_cache,
    hybrid_search,
    load_bm25_retriever,
    save_bm25_index,
)
from src.loader import load_documents
from src.reranker import rerank
from src.splitter import split_documents

logger = logging.getLogger(__name__)

_vectorstore: Chroma | None = None


def get_vectorstore() -> Chroma:
    global _vectorstore
    if _vectorstore is None:
        persist_dir = Path(CHROMA_PERSIST_DIR)
        persist_dir.mkdir(parents=True, exist_ok=True)
        _vectorstore = Chroma(
            collection_name=COLLECTION_NAME,
            persist_directory=str(persist_dir),
            embedding_function=get_embedding_model(),
        )
    return _vectorstore


def clear_vectorstore_cache() -> None:
    global _vectorstore
    _vectorstore = None


class PipelineRetriever(BaseRetriever):
    k: int = Field(default=RETRIEVAL_K)

    def _get_relevant_documents(self, query: str, *, run_manager=None) -> list[Document]:
        return retrieve_documents(query, k=self.k)


def get_retriever(k: int = RETRIEVAL_K) -> PipelineRetriever:
    return PipelineRetriever(k=k)


def get_collection_count() -> int:
    persist_dir = Path(CHROMA_PERSIST_DIR)
    if not persist_dir.exists():
        return 0
    try:
        store = get_vectorstore()
        return store._collection.count()
    except Exception:
        return 0


def retrieve_documents(
    query: str,
    k: int = RETRIEVAL_K,
    *,
    use_hybrid: bool | None = None,
    use_reranker: bool | None = None,
) -> list[Document]:
    if get_collection_count() == 0:
        logger.warning("向量库为空，请先运行 steps/step3_ingest_docs.py")
        return []

    hybrid_enabled = USE_HYBRID if use_hybrid is None else use_hybrid
    reranker_enabled = USE_RERANKER if use_reranker is None else use_reranker

    chunk_count = get_collection_count()
    recall_k = k
    if reranker_enabled:
        recall_k = min(max(RERANK_TOP_N, k), chunk_count)
    else:
        recall_k = min(k, chunk_count)
    store = get_vectorstore()
    vector_results = store.similarity_search(query, k=recall_k)

    if hybrid_enabled:
        bm25_retriever = load_bm25_retriever()
        if bm25_retriever is None:
            logger.warning("BM25 索引不存在，回退到纯向量检索。请重新运行 step3 入库。")
        else:
            vector_results = hybrid_search(query, vector_results, bm25_retriever, top_k=recall_k)

    if reranker_enabled and vector_results:
        return rerank(query, vector_results, top_n=k)
    return vector_results[:k]


def ingest_documents(data_dir: Path | str = DATA_DIR) -> int:
    global _vectorstore
    persist_dir = Path(CHROMA_PERSIST_DIR)
    if persist_dir.exists():
        shutil.rmtree(persist_dir)
    persist_dir.mkdir(parents=True, exist_ok=True)
    _vectorstore = None
    clear_bm25_cache()

    documents = load_documents(data_dir)
    chunks = split_documents(documents)
    logger.info("共生成 %d 个文本块", len(chunks))

    Chroma.from_documents(
        documents=chunks,
        embedding=get_embedding_model(),
        persist_directory=str(persist_dir),
        collection_name=COLLECTION_NAME,
    )
    save_bm25_index(chunks)
    return len(chunks)


def search_documents(query: str, k: int = 3) -> list[Document]:
    return retrieve_documents(query, k=k)
