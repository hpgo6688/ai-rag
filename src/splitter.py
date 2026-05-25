from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter # 这个是用于将文档分割成多个文本块

from src.config import CHUNK_OVERLAP, CHUNK_SIZE


def get_text_splitter() -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter( # 相当于：创建一个文本分割器，用于将文档分割成多个文本块
        chunk_size=CHUNK_SIZE, # 相当于：每个文本块的大小
        chunk_overlap=CHUNK_OVERLAP, # 相当于：每个文本块的 overlap 大小
        length_function=len, # 相当于：用于计算文本块的长度
    )


def split_documents(documents: list[Document]) -> list[Document]:
    splitter = get_text_splitter()
    return splitter.split_documents(documents)
