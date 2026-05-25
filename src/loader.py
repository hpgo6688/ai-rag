import logging
from pathlib import Path

from docx import Document as DocxDocument
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document

from src.config import DATA_DIR

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf", ".docx"}


def _load_docx(path: Path) -> list[Document]:
    doc = DocxDocument(str(path))
    text = "\n".join(paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip())
    return [Document(page_content=text, metadata={"source": path.name})]


def _load_single_file(path: Path) -> list[Document]:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        loader = TextLoader(str(path), encoding="utf-8")
        docs = loader.load()
        for doc in docs:
            doc.metadata["source"] = path.name
        return docs
    if suffix == ".pdf":
        loader = PyPDFLoader(str(path))
        docs = loader.load()
        for doc in docs:
            doc.metadata["source"] = path.name
        return docs
    if suffix == ".docx":
        return _load_docx(path)
    return []


def load_documents(data_dir: Path | str = DATA_DIR) -> list[Document]:
    directory = Path(data_dir)
    if not directory.is_dir():
        raise FileNotFoundError(f"文档目录不存在: {directory}")

    documents: list[Document] = []
    for path in sorted(directory.iterdir()):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        logger.info("加载文档: %s", path.name)
        documents.extend(_load_single_file(path))

    if not documents:
        raise ValueError(
            f"在 {directory} 中未找到支持的文档。"
            f"支持格式: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )
    return documents
