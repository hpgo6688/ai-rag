import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import USE_RERANKER
from src.vector_store import get_collection_count, get_vectorstore, retrieve_documents

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# TEST_QUERY = "ChromaDB 是什么？有什么特点？"
# TEST_QUERY = "LangChain LCEL"
TEST_QUERY = "向量库无需独立服务"



def _print_results(label: str, docs) -> None:
    print(f"\n--- {label} ---")
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get("source", "unknown")
        preview = doc.page_content[:120].replace("\n", " ")
        print(f"[{i}] 来源: {source}")
        print(f"    内容: {preview}...")


def main() -> None:
    logger.info("Step 6: 测试 Reranker 精排")
    if get_collection_count() == 0:
        print("向量库为空，请先运行: python steps/step3_ingest_docs.py")
        sys.exit(1)

    print(f"查询: {TEST_QUERY}")
    print(f"当前 USE_RERANKER={USE_RERANKER}")

    store = get_vectorstore()
    from src.config import RERANK_TOP_N, RETRIEVAL_K

    coarse = store.similarity_search(TEST_QUERY, k=min(RERANK_TOP_N, get_collection_count()))
    _print_results(f"粗召回 Top-{len(coarse)}（纯向量）", coarse)

    try:
        reranked = retrieve_documents(TEST_QUERY, k=RETRIEVAL_K, use_reranker=True)
    except Exception as exc:
        print(f"\nReranker 精排失败: {exc}")
        print("可设置 USE_RERANKER=false，或确认能直连 huggingface.co 后重试。")
        sys.exit(1)
    _print_results(f"精排后 Top-{RETRIEVAL_K}（Reranker 开启）", reranked)

    print("\n✓ Step 6 完成：对比粗召回与精排结果")
    print("  提示: 设置 USE_RERANKER=false 可回退到 Naive RAG 行为")


if __name__ == "__main__":
    main()
