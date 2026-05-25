import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.vector_store import ingest_documents

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def main() -> None:
    logger.info("Step 3: 将 data/ 目录文档入库到 ChromaDB")
    chunk_count = ingest_documents()
    print(f"\n入库完成，共 {chunk_count} 个文本块")
    print("向量库路径: ./chroma_db/")
    print("\n✓ Step 3 完成：文档已写入 ChromaDB")


if __name__ == "__main__":
    main()
