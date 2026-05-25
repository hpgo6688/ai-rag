import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY") or os.getenv("DEEPSEEK_AUTH_TOKEN")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", str(PROJECT_ROOT / "chroma_db"))
HF_ENDPOINT = os.getenv("HF_ENDPOINT")

EMBEDDING_MODEL = "Qwen/Qwen3-Embedding-0.6B"
RERANKER_MODEL = os.getenv("RERANKER_MODEL", "Qwen/Qwen3-Reranker-0.6B")
COLLECTION_NAME = "rag_docs"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
RETRIEVAL_K = int(os.getenv("RETRIEVAL_K", "3"))
RERANK_TOP_N = int(os.getenv("RERANK_TOP_N", "20"))

BM25_INDEX_PATH = Path(CHROMA_PERSIST_DIR) / "bm25_index.json"


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.lower() in {"1", "true", "yes", "on"}


USE_RERANKER = _env_bool("USE_RERANKER", True)
USE_HYBRID = _env_bool("USE_HYBRID", True)
USE_MULTI_QUERY = _env_bool("USE_MULTI_QUERY", False)
USE_HYDE = _env_bool("USE_HYDE", False)
INCREMENTAL_INGEST = _env_bool("INCREMENTAL_INGEST", False)


class ConfigError(Exception):
    pass


def require_deepseek_key() -> str:
    if not DEEPSEEK_API_KEY:
        raise ConfigError(
            "未找到 DeepSeek API Key。请在 .env 或 ~/.zshrc 中设置 "
            "DEEPSEEK_API_KEY 或 DEEPSEEK_AUTH_TOKEN。"
        )
    return DEEPSEEK_API_KEY


def setup_hf_mirror() -> None:
    if HF_ENDPOINT:
        os.environ["HF_ENDPOINT"] = HF_ENDPOINT
        os.environ["HUGGINGFACE_HUB_ENDPOINT"] = HF_ENDPOINT
