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

EMBEDDING_MODEL = "Qwen/Qwen3-Embedding-0.6B" # 相当于：嵌入模型
COLLECTION_NAME = "rag_docs" # 相当于：向量库的名称

CHUNK_SIZE = 500 # 相当于：每个文本块的大小
CHUNK_OVERLAP = 50 # 相当于：每个文本块的 overlap 大小
RETRIEVAL_K = 3 # 相当于：返回的文档个数


class ConfigError(Exception):
    pass


def require_deepseek_key() -> str:
    if not DEEPSEEK_API_KEY:
        raise ConfigError(
            "未找到 DeepSeek API Key。请在 .env 或 ~/.zshrc 中设置 "
            "DEEPSEEK_API_KEY 或 DEEPSEEK_AUTH_TOKEN。"
        )
    return DEEPSEEK_API_KEY # 相当于：返回 DeepSeek API Key


def setup_hf_mirror() -> None:
    if HF_ENDPOINT: # 相当于：如果 HF_ENDPOINT 不为空，则设置环境变量
        os.environ["HF_ENDPOINT"] = HF_ENDPOINT
