import importlib
import logging
import os
from contextlib import contextmanager

from langchain_core.documents import Document
from sentence_transformers import CrossEncoder

from src.config import HF_ENDPOINT, RERANKER_MODEL, setup_hf_mirror, ConfigError

logger = logging.getLogger(__name__)

_HF_MIRROR_KEYS = ("HF_ENDPOINT", "HUGGINGFACE_HUB_ENDPOINT", "HF_HUB_ENDPOINT")
_HF_DEFAULT_ENDPOINT = "https://huggingface.co"

_reranker_model: CrossEncoder | None = None


def _clear_hf_mirror_env() -> dict[str, str | None]:
    saved: dict[str, str | None] = {}
    for key in _HF_MIRROR_KEYS:
        saved[key] = os.environ.pop(key, None)
    return saved


def _restore_hf_mirror_env(saved: dict[str, str | None]) -> None:
    for key, value in saved.items():
        if value is not None:
            os.environ[key] = value


@contextmanager
def _direct_hf_hub():
    """临时切换为直连 HuggingFace Hub（huggingface_hub 会在 import 时缓存 ENDPOINT）。"""
    saved_env = _clear_hf_mirror_env()
    import huggingface_hub.constants as hf_constants

    old_endpoint = hf_constants.ENDPOINT
    old_template = hf_constants.HUGGINGFACE_CO_URL_TEMPLATE
    hf_constants.ENDPOINT = _HF_DEFAULT_ENDPOINT
    hf_constants.HUGGINGFACE_CO_URL_TEMPLATE = (
        _HF_DEFAULT_ENDPOINT + "/{repo_id}/resolve/{revision}/{filename}"
    )
    try:
        yield
    finally:
        hf_constants.ENDPOINT = old_endpoint
        hf_constants.HUGGINGFACE_CO_URL_TEMPLATE = old_template
        _restore_hf_mirror_env(saved_env)
        importlib.reload(hf_constants)


def _load_cross_encoder() -> CrossEncoder:
    try:
        return CrossEncoder(RERANKER_MODEL, device="cpu")
    except OSError as mirror_error:
        if not HF_ENDPOINT:
            raise mirror_error

        logger.warning(
            "通过 HF 镜像 (%s) 加载 Reranker 失败（该模型可能尚未同步到镜像），"
            "尝试直连 HuggingFace Hub...",
            HF_ENDPOINT,
        )
        with _direct_hf_hub():
            return CrossEncoder(RERANKER_MODEL, device="cpu")


def get_reranker_model() -> CrossEncoder:
    global _reranker_model
    if _reranker_model is None:
        setup_hf_mirror()
        logger.info("加载 Reranker 模型: %s", RERANKER_MODEL)
        try:
            _reranker_model = _load_cross_encoder()
        except OSError as exc:
            raise ConfigError(
                f"Reranker 模型加载失败: {RERANKER_MODEL}。"
                "Qwen3-Reranker 可能尚未同步到 HF 镜像；请确保能访问 huggingface.co，"
                "或设置 USE_RERANKER=false 回退到 Naive RAG。"
            ) from exc
        logger.info("Reranker 模型加载完成")
    return _reranker_model


def rerank(query: str, documents: list[Document], top_n: int) -> list[Document]:
    if not documents:
        return []

    top_n = min(top_n, len(documents))
    model = get_reranker_model()
    pairs = [[query, doc.page_content] for doc in documents]
    scores = model.predict(pairs)

    ranked = sorted(
        zip(documents, scores, strict=True),
        key=lambda item: item[1],
        reverse=True,
    )
    return [doc for doc, _ in ranked[:top_n]]
