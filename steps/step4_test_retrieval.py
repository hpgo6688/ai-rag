import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.vector_store import get_collection_count, search_documents

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

TEST_QUERY = "本项目使用了哪些技术栈？"


def main() -> None:
    logger.info("Step 4: 测试向量检索")
    if get_collection_count() == 0:
        print("向量库为空，请先运行: python steps/step3_ingest_docs.py")
        sys.exit(1)

    print(f"\n查询: {TEST_QUERY}\n")
    # 解释：k=3 表示返回3个最相似的文档， 这里是top-k检索
    results = search_documents(TEST_QUERY, k=3)

    for i, doc in enumerate(results, 1):
        source = doc.metadata.get("source", "unknown")
        preview = doc.page_content[:].replace("\n", " ")
        print(f"[{i}] 来源: {source}")
        print(f"    内容: {preview}")
        print()

    print("✓ Step 4 完成：检索结果已输出")


if __name__ == "__main__":
    main()
