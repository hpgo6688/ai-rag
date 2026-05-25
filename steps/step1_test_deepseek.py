import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_openai import ChatOpenAI

from src.config import DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, require_deepseek_key

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def main() -> None:
    logger.info("Step 1: 测试 DeepSeek API 连通性")
    llm = ChatOpenAI(
        model=DEEPSEEK_MODEL,
        api_key=require_deepseek_key(),
        base_url=DEEPSEEK_BASE_URL,
        temperature=0.1,
    )
    response = llm.invoke("用一句话介绍什么是 RAG")
    print("\nDeepSeek 回复:")
    print(response.content)
    print("\n✓ Step 1 完成：DeepSeek API 连接正常")


if __name__ == "__main__":
    main()
