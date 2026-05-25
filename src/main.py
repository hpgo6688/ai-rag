import logging
import sys

from src.config import ConfigError
from src.rag_chain import query
from src.vector_store import get_collection_count

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def print_sources(sources) -> None:
    print("\n引用来源:")
    for i, doc in enumerate(sources, 1):
        source = doc.metadata.get("source", "unknown")
        preview = doc.page_content[:120].replace("\n", " ")
        print(f"  [{i}] {source}: {preview}...")


def main() -> None:
    if get_collection_count() == 0:
        print("向量库为空，请先运行文档入库:")
        print("  python steps/step3_ingest_docs.py")
        sys.exit(1)

    print("RAG 交互式问答（输入 quit 或 exit 退出）")
    print("-" * 40)

    while True:
        try:
            question = input("\n你的问题: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！")
            break

        if not question:
            continue
        if question.lower() in {"quit", "exit", "q"}:
            print("再见！")
            break

        try:
            result = query(question)
        except ConfigError as exc:
            print(f"配置错误: {exc}")
            sys.exit(1)
        except Exception as exc:
            logger.exception("问答失败")
            print(f"错误: {exc}")
            continue

        print("\n回答:")
        print(result.answer)
        print_sources(result.sources)


if __name__ == "__main__":
    main()
