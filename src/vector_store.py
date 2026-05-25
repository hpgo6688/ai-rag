import logging
import shutil
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.vectorstores import VectorStoreRetriever

from src.config import CHROMA_PERSIST_DIR, COLLECTION_NAME, DATA_DIR
from src.embeddings import get_embedding_model
from src.loader import load_documents
from src.splitter import split_documents # 相当于：将文档分割成多个文本块

logger = logging.getLogger(__name__)


def get_vectorstore() -> Chroma:
    persist_dir = Path(CHROMA_PERSIST_DIR)
    persist_dir.mkdir(parents=True, exist_ok=True)
    return Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=str(persist_dir),
        embedding_function=get_embedding_model(),
    )


def get_retriever(k: int = 3) -> VectorStoreRetriever:
    return get_vectorstore().as_retriever(search_kwargs={"k": k})

# 解释：get_collection_count() 获取向量库中文档的个数
def get_collection_count() -> int:
    persist_dir = Path(CHROMA_PERSIST_DIR) # 相当于：数据目录 ./chroma_db 有没有建过？
    if not persist_dir.exists():
        return 0
    try:
        store = get_vectorstore() # 相当于：连上 Chroma，打开名为 rag_docs 的 collection（表）：
        return store._collection.count() # 相当于：查询 rag_docs 表中有多少条记录   
    except Exception:
        return 0

# 解释：ingest_documents() 将文档入库到 ChromaDB
def ingest_documents(data_dir: Path | str = DATA_DIR) -> int:
    persist_dir = Path(CHROMA_PERSIST_DIR) # 相当于：数据目录 ./chroma_db 有没有建过？
    if persist_dir.exists():
        shutil.rmtree(persist_dir)
    persist_dir.mkdir(parents=True, exist_ok=True)

    documents = load_documents(data_dir) # 相当于：读取 data/ 目录下的所有文档
    chunks = split_documents(documents) # 相当于：将文档分割成多个文本块
    logger.info("共生成 %d 个文本块", len(chunks))
    # 相当于：将文本块写入到 ChromaDB 中
    Chroma.from_documents(
        documents=chunks,
        embedding=get_embedding_model(),
        persist_directory=str(persist_dir),
        collection_name=COLLECTION_NAME,
    )
    return len(chunks)


def search_documents(query: str, k: int = 3) -> list[Document]:
    # 解释：get_collection_count() 获取向量库中文档的个数
    if get_collection_count() == 0:
        logger.warning("向量库为空，请先运行 steps/step3_ingest_docs.py")
        return []
    return get_vectorstore().similarity_search(query, k=k)
