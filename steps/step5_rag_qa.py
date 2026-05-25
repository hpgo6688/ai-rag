import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import ConfigError
from src.rag_chain import query
from src.vector_store import get_collection_count

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

TEST_QUESTION = "RAG 的主要步骤有哪些？"


def main() -> None:
    logger.info("Step 5: 完整 RAG 问答")
    if get_collection_count() == 0:
        print("向量库为空，请先运行: python steps/step3_ingest_docs.py")
        sys.exit(1)

    try:
        result = query(TEST_QUESTION)
    except ConfigError as exc:
        print(f"配置错误: {exc}")
        sys.exit(1)

    print(f"\n问题: {TEST_QUESTION}\n")
    print("回答:")
    print(result.answer)
    print("\n引用来源:")
    for i, doc in enumerate(result.sources, 1):
        source = doc.metadata.get("source", "unknown")
        preview = doc.page_content[:150].replace("\n", " ")
        print(f"  [{i}] {source}: {preview}...")

    print("\n✓ Step 5 完成：RAG 问答链路正常")


if __name__ == "__main__":
    main()
