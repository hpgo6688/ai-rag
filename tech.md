这套技术栈完全基于你之前的思路（云端 DeepSeek LLM + 本地 Qwen3-Embedding），在此基础上为你整理了一份 Cursor 专属的技术栈清单：

---

### 🧱 技术栈总览

| 层级 | 组件 | 技术选型 | 选型理由 |
| :--- | :--- | :--- | :--- |
| **IDE** | 开发环境 | **Cursor IDE** | AI 原生编辑器，深度上下文感知，支持 Agent 模式和多文件协同 |
| **核心框架** | 应用编排 | **LangChain (v0.3+)** | 标准化 RAG 组件，提供文档加载、文本分割、链式调用，降低集成复杂度 |
| **云端 LLM** | 大语言模型 | **DeepSeek API** | 高性价比，API 兼容 OpenAI 格式，支持大上下文，新用户有免费额度 |
| **本地嵌入** | 向量化模型 | **Qwen3-Embedding 0.6B** | 轻量中文嵌入，512 维向量，适合 CPU 运行，内存占用仅 1.2GB |
| **向量数据库** | 向量存储与检索 | **ChromaDB** | 轻量级本地库，SQLite 持久化，LangChain 原生集成，开箱即用 |
| **文档加载** | 多格式解析 | **Unstructured / PyPDF2 / python-docx** | 支持 PDF、DOCX、TXT、Markdown 等多格式，配合 LangChain 统一接口 |
| **环境管理** | Python 包与虚拟环境 | **conda / venv + pip** | 隔离项目依赖，避免版本冲突 |
| **配置管理** | 密钥与配置 | **python-dotenv (.env)** | 统一管理 API Key、模型参数等环境变量 |
| **高级检索** | 重排序（可选） | **Qwen3-Reranker 0.6B** | 轻量交叉编码模型，提升检索精排质量 |
| **调试工具** | 可视化日志 | **LangSmith / Weave** | 追踪 RAG 链路，调试检索效果 |


### 📦 依赖安装清单

创建虚拟环境后，一次性安装以下依赖：

```bash
pip install langchain langchain-community langchain-openai chromadb sentence-transformers \
            pypdf python-docx unstructured markdown tiktoken python-dotenv
```

**版本锁定（推荐）**：
```text
langchain==0.3.0
langchain-community==0.3.0
langchain-openai==0.2.0
chromadb==0.5.0
sentence-transformers==3.0.0
pypdf==4.0.0
python-docx==1.1.0
unstructured==0.15.0
tiktoken==0.7.0
python-dotenv==1.0.0
```


### 🔧 环境配置 (.env)

```env
# DeepSeek API 配置
DEEPSEEK_API_KEY=sk-xxx
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-pro

# 向量数据库路径
CHROMA_PERSIST_DIR=./chroma_db

# 可选：Hugging Face 镜像（国内用）
HF_ENDPOINT=https://hf-mirror.com
```


### 📁 Cursor 项目推荐结构

```
your_rag_project/
├── .env                      # 环境变量（不提交到 Git）
├── .cursorrules              # Cursor AI 专属规则（见下方）
├── requirements.txt          # 依赖清单
│
├── src/
│   ├── __init__.py
│   ├── config.py             # 加载环境变量和全局配置
│   ├── embeddings.py         # 初始化 Qwen3-Embedding
│   ├── loader.py             # 文档加载（PDF/DOCX/TXT）
│   ├── splitter.py           # 文本分割（chunk_size/chunk_overlap）
│   ├── vector_store.py       # ChromaDB 构建与持久化
│   ├── rag_chain.py          # RAG 问答链（DeepSeek + 检索）
│   └── main.py               # 主入口（交互式问答）
│
├── data/                     # 待索引的文档目录
│   └── *.pdf / *.docx / *.txt
│
├── chroma_db/                # ChromaDB 持久化目录（自动生成）
└── README.md
```


### ⚙️ Cursor 专属配置：.cursorrules

在项目根目录创建 `.cursorrules`，让 Cursor 更好地理解并辅助开发：

```yaml
# 项目概述
这是一个基于 LangChain 的 RAG 问答系统。
架构说明：
- 使用 DeepSeek API 作为云端 LLM（输出答案）
- 使用 Qwen3-Embedding-0.6B 作为本地嵌入模型（向量化文本）
- 使用 ChromaDB 作为本地向量数据库（持久化知识库）
- 核心流程：文档加载 → 文本分割 → 嵌入向量化 → ChromaDB 存储 → 用户查询 → 检索 → DeepSeek 生成

# 技术约束
- Python 版本 >= 3.10
- LangChain 版本 >= 0.3.0（使用 LCEL 新语法，避免旧版 LLMChain）
- 嵌入模型使用 sentence-transformers 加载
- 所有 API Key 必须通过 .env 管理，代码中严禁硬编码

# 编码规范
- 使用 type hints 标注函数参数和返回值
- 异常处理必须捕获具体的错误类型
- 日志使用 logging 模块，支持 DEBUG 级别输出检索详情
```


### 💻 LangChain 初始化示例

```python
# src/config.py
import os
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL")
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
```

```python
# src/rag_chain.py
from langchain_openai import ChatOpenAI
from langchain.chains import RetrievalQA
from src.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL

# DeepSeek 通过 OpenAI 兼容接口调用
llm = ChatOpenAI(
    model=DEEPSEEK_MODEL,
    openai_api_key=DEEPSEEK_API_KEY,
    openai_api_base=DEEPSEEK_BASE_URL,
    temperature=0.1
)

# 构建 RAG 链
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
    return_source_documents=True
)
```


### 🚀 Cursor 开发工作流建议

1. **项目创建**：在 Cursor 中打开空文件夹 → `Cmd/Ctrl + I` 打开 Composer → 输入“基于 LangChain 和 DeepSeek API 搭建 RAG 问答系统，嵌入模型用 Qwen3-Embedding-0.6B，向量库用 ChromaDB”，让 AI 生成初始框架。

2. **逐步精化**：用 `@` 引用特定文件（如 `@loader.py`），要求 AI“增加 PDF 加载能力”或“优化 text_splitter 参数”。

3. **代码审查**：在 Cursor 中选中代码 → 右键 → `Explain` 让 AI 解释逻辑；用 `Cmd/Ctrl + K` 提出重构建议。

4. **上下文管理**：将 `.cursorrules` 写好，Cursor 会遵循规则生成代码；关键报错直接粘贴，AI 会结合项目上下文给出针对性修复。


### 📌 技术栈关键决策点

| 决策点 | 选项 | 推荐 |
| :--- | :--- | :--- |
| 嵌入模型 | Qwen3-Embedding vs BGE-M3 vs text2vec | **Qwen3-Embedding 0.6B**（轻量，中文优化） |
| 向量数据库 | Chroma vs FAISS vs Milvus | **Chroma**（开发阶段最友好，免运维） |
| 文本分块 | chunk_size=500 / 1000 / 自适应 | 建议 **500**，重叠 50 token，适合中文场景 |
| 检索策略 | 纯向量 vs 混合检索 vs 重排序 | 起步用**纯向量**，后期接 **Reranker** 做精排 |

---

这套技术栈的核心理念是 **“云端 LLM 做大脑，本地嵌入做记忆”** ，用 Cursor 开发时可以极大降低细节成本。当你开始编码时，如果遇到具体的技术细节问题（比如 LangChain 版本兼容、嵌入模型加载报错），随时回来继续深挖！