import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import USE_HYBRID
from src.hybrid_retriever import load_bm25_retriever
from src.vector_store import get_collection_count, retrieve_documents

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

TEST_QUERY = "rank_bm25"


def _print_results(label: str, docs) -> None:
    print(f"\n--- {label} ---")
    if not docs:
        print("（无结果）")
        return
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get("source", "unknown")
        preview = doc.page_content[:120].replace("\n", " ")
        print(f"[{i}] 来源: {source}")
        print(f"    内容: {preview}...")


def main() -> None:
    logger.info("Step 7: 测试混合检索（BM25 + 向量）")
    if get_collection_count() == 0:
        print("向量库为空，请先运行: python steps/step3_ingest_docs.py")
        sys.exit(1)

    if load_bm25_retriever() is None:
        print("BM25 索引不存在，请重新运行: python steps/step3_ingest_docs.py")
        sys.exit(1)

    print(f"查询: {TEST_QUERY}（精确关键词）")
    print(f"当前 USE_HYBRID={USE_HYBRID}")

    vector_only = retrieve_documents(
        TEST_QUERY, k=3, use_hybrid=False, use_reranker=False
    )
    _print_results("纯向量 Top-3", vector_only)

    hybrid_results = retrieve_documents(
        TEST_QUERY, k=3, use_hybrid=True, use_reranker=False
    )
    _print_results("混合检索 Top-3（BM25 + 向量 RRF）", hybrid_results)

    print("\n✓ Step 7 完成：对比纯向量与混合检索结果")
    print("  提示: 在 .env 中设置 USE_HYBRID=true 永久启用混合检索")


if __name__ == "__main__":
    main()
