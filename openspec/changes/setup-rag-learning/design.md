## Context

项目当前仅有 `tech.md` 技术栈文档，无实际代码。用户目标是学习 RAG，且仅有 DeepSeek API Key，无 OpenAI、Anthropic 等其他云端 AI 服务。需要在零额外 API 成本的前提下，搭建「DeepSeek 生成 + 本地 Embedding + 本地向量库」的完整 RAG 学习项目。

约束条件：
- Python >= 3.10
- 唯一云端依赖：DeepSeek API（OpenAI 兼容格式）
- Embedding 与向量检索完全本地运行
- 面向初学者，支持分步验证

## Goals / Non-Goals

**Goals:**

- 提供模块化、可读的 RAG 项目结构，便于逐步理解每个环节
- 实现文档加载 → 分块 → 向量化 → 存储 → 检索 → 生成的完整链路
- 提供 5 个分步学习脚本，每步可独立运行验证
- 使用 LangChain LCEL 构建 RAG 链（现代写法）
- 交互式 CLI 入口，支持基于 `data/` 目录文档问答并显示引用来源

**Non-Goals:**

- Agent / Tool Calling / LangGraph（后续学习阶段）
- Reranker 精排、混合检索、LangSmith 调试（进阶内容）
- Web UI、REST API 服务化
- 复杂 PDF 版面解析（unstructured 重型依赖，初期仅用 PyPDF）
- Docker 部署、生产级监控

## Decisions

### 1. LLM：DeepSeek API via langchain-openai

**选择**: `ChatOpenAI` + DeepSeek base URL  
**理由**: DeepSeek 兼容 OpenAI API 格式，langchain-openai 开箱即用，用户已有 Key  
**备选**: 直接 httpx 调 API — 学习价值低，LangChain 抽象更有助于理解 RAG 组件  
**模型名**: 默认 `deepseek-chat`（官方稳定模型），通过 `.env` 可覆盖

### 2. Embedding：Qwen3-Embedding-0.6B 本地加载

**选择**: `sentence-transformers` 加载 `Qwen/Qwen3-Embedding-0.6B`  
**理由**: 轻量（~1.2GB 内存）、中文友好、无需 API Key  
**备选**: OpenAI Embedding — 需额外 API，不符合约束  
**备选**: BGE-M3 — 效果更好但更重，学习阶段 0.6B 足够  
**封装**: 通过 LangChain `HuggingFaceEmbeddings` 统一接口

### 3. 向量库：ChromaDB 持久化

**选择**: ChromaDB + SQLite 持久化到 `./chroma_db`  
**理由**: 零运维、LangChain 原生集成、适合本地开发  
**备选**: FAISS — 无内置持久化，学习体验略差

### 4. 文档加载：LangChain Document Loaders

**选择**: 
- TXT / Markdown: `TextLoader` / `UnstructuredMarkdownLoader`
- PDF: `PyPDFLoader`
- DOCX: `Docx2txtLoader`

**理由**: 覆盖常见格式，PyPDF 依赖轻；unstructured 留到后续  
**分块**: `RecursiveCharacterTextSplitter`，`chunk_size=500`，`chunk_overlap=50`

### 5. RAG 链：LangChain LCEL

**选择**: LCEL Runnable 链（prompt | llm | parser），不用 `RetrievalQA`  
**理由**: LangChain 0.3+ 推荐写法，tech.md 中也要求避免旧 API  
**Prompt**: 中文 system prompt，要求基于上下文回答、不知道则明确说明

### 6. 项目结构：src/ 模块化 + steps/ 分步脚本

```
ai-agent-demo2/
├── .env.example
├── .gitignore
├── .cursorrules
├── requirements.txt
├── README.md
├── data/                          # 示例文档
│   └── sample.txt
├── chroma_db/                     # 自动生成
├── src/
│   ├── config.py
│   ├── embeddings.py
│   ├── loader.py
│   ├── splitter.py
│   ├── vector_store.py
│   ├── rag_chain.py
│   └── main.py                    # 交互式问答入口
└── steps/                         # 分步学习脚本
    ├── step1_test_deepseek.py
    ├── step2_test_embedding.py
    ├── step3_ingest_docs.py
    ├── step4_test_retrieval.py
    └── step5_rag_qa.py
```

**理由**: `src/` 是最终系统，`steps/` 按学习路径渐进，每步独立可跑

### 7. 配置管理：python-dotenv

**选择**: `.env` 存 API Key，`config.py` 统一加载  
**安全**: `.env` 加入 `.gitignore`，提供 `.env.example` 模板

## Risks / Trade-offs

| 风险 | 缓解 |
|------|------|
| 首次下载 Embedding 模型较慢（国内网络） | `.env` 支持 `HF_ENDPOINT=https://hf-mirror.com` 镜像 |
| LangChain 版本 API 变动 | requirements.txt 锁定主版本，README 注明版本 |
| DeepSeek API 额度/限流 | step1 先验证 API 连通；README 说明免费额度 |
| 纯向量检索精度有限 | 学习阶段足够；文档说明后续可加 Reranker |
| PyPDF 对复杂 PDF 效果差 | 初期用 TXT 示例文档；README 说明局限 |
| Qwen3-Embedding CPU 推理较慢 | 入库是一次性操作；检索延迟可接受 |

## Migration Plan

不适用 — 全新项目，无迁移需求。部署步骤：

1. `python -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. 复制 `.env.example` → `.env`，填入 DeepSeek API Key
4. 按 `steps/step1` → `step5` 顺序运行验证
5. `python -m src.main` 进入交互式问答

## Open Questions

- 无阻塞性问题。DeepSeek 模型名以用户 `.env` 配置为准，默认 `deepseek-chat`。
