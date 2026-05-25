import logging
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.embeddings import get_embedding_model

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def cosine_similarity(a: list[float], b: list[float]) -> float:
    vec_a = np.array(a)
    vec_b = np.array(b)
    return float(np.dot(vec_a, vec_b) / (np.linalg.norm(vec_a) * np.linalg.norm(vec_b)))


def main() -> None:
    logger.info("Step 2: 测试本地 Embedding 模型（首次运行会下载 Qwen3-Embedding）")
    embeddings = get_embedding_model()

    sentence_a = "RAG 是检索增强生成技术"
    sentence_b = "检索增强生成可以将知识库与 LLM 结合"
    sentence_c = "今天天气很好，适合出去散步"

    vec_a = embeddings.embed_query(sentence_a)
    vec_b = embeddings.embed_query(sentence_b)
    vec_c = embeddings.embed_query(sentence_c)

    sim_ab = cosine_similarity(vec_a, vec_b)
    sim_ac = cosine_similarity(vec_a, vec_c)

    print(f"\n向量维度: {len(vec_a)}")
    print(f"相似句相似度 ({sentence_a!r} vs {sentence_b!r}): {sim_ab:.4f}")
    print(f"无关句相似度 ({sentence_a!r} vs {sentence_c!r}): {sim_ac:.4f}")
    print("\n✓ Step 2 完成：Embedding 模型工作正常")
    print("  预期：相关句相似度 > 无关句相似度")


if __name__ == "__main__":
    main()
