# RAG 学习项目

基于 **DeepSeek API + 本地 Qwen3-Embedding + ChromaDB** 的 RAG（检索增强生成）学习项目。

## 架构

```
文档 → 分块 → Embedding → ChromaDB → 检索 → DeepSeek 生成答案
         ↑ 本地                    ↑ 本地        ↑ 云端 API
```

- **LLM**：DeepSeek API（唯一云端依赖）
- **Embedding**：Qwen3-Embedding-0.6B（本地，首次运行自动下载）
- **向量库**：ChromaDB（本地持久化，无需独立服务）
- **框架**：LangChain LCEL

## 环境要求

- Python >= 3.10
- 约 2GB 磁盘空间（Embedding 模型）
- 约 1.2GB 内存（Embedding 推理）

## 快速开始

### 1. 创建虚拟环境并安装依赖

```bash
cd ai-agent-demo2
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 配置 DeepSeek

**方式 A：已在 ~/.zshrc 配置（推荐）**

若已设置 `DEEPSEEK_AUTH_TOKEN` 和 `DEEPSEEK_MODEL`，无需额外配置，新开终端即可使用。

**方式 B：使用 .env 文件**

```bash
cp .env.example .env
# 编辑 .env，填入 API Key
```

支持的变量名：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DEEPSEEK_API_KEY` 或 `DEEPSEEK_AUTH_TOKEN` | API 密钥 | 必填其一 |
| `DEEPSEEK_MODEL` | 模型名 | `deepseek-chat` |
| `DEEPSEEK_BASE_URL` | API 地址 | `https://api.deepseek.com` |
| `CHROMA_PERSIST_DIR` | 向量库目录 | `./chroma_db` |
| `HF_ENDPOINT` | Hugging Face 镜像 | 无（国内建议设置） |

> `python-dotenv` 不会覆盖 shell 已有环境变量，zshrc 中的配置优先级更高。

### 3. 国内网络：Hugging Face 镜像

Embedding 模型首次下载较慢，建议在 `.env` 或 zshrc 中设置：

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

## 学习路径（按顺序运行）

```bash
# Step 1: 测试 DeepSeek API
python steps/step1_test_deepseek.py

# Step 2: 测试本地 Embedding（首次会下载 Qwen3 模型）
python steps/step2_test_embedding.py

# Step 3: 文档入库到 ChromaDB
python steps/step3_ingest_docs.py

# Step 4: 测试向量检索
python steps/step4_test_retrieval.py

# Step 5: 完整 RAG 问答
python steps/step5_rag_qa.py

# Step 6: Reranker 精排对比
python steps/step6_test_reranker.py

# Step 7: 混合检索对比
python steps/step7_test_hybrid.py

# Step 8: 检索评估（Recall@K）
python steps/step8_run_eval.py
```

## 检索评估（Phase 2）

完成 Step 3 入库后，用评估集量化检索质量：

```bash
# 对比 Naive / Reranker / Hybrid 三种配置
python steps/step8_run_eval.py

# 或直接运行评估脚本
python eval/run_eval.py --compare

# 建立 baseline（纯向量）
python eval/run_eval.py --no-reranker --no-hybrid --label "Naive"
```

评估集位于 `eval/questions.json`（12 条正样本 + 1 条负样本）。修改 Reranker、混合检索或 `RETRIEVAL_K` 后重新运行，对比 Recall@K 是否提升。

## 交互式问答

完成 Step 3 入库后：

```bash
python -m src.main
```

## 添加自己的文档

将 PDF、TXT、Markdown、DOCX 文件放入 `data/` 目录，然后重新入库：

```bash
python steps/step3_ingest_docs.py
```

## 项目结构

```
├── data/                  # 待索引文档
├── src/
│   ├── config.py          # 环境变量与配置
│   ├── embeddings.py      # Qwen3-Embedding
│   ├── loader.py          # 文档加载
│   ├── splitter.py        # 文本分块
│   ├── vector_store.py    # ChromaDB
│   ├── rag_chain.py       # RAG 链（LCEL）
│   └── main.py            # 交互式入口
├── steps/                 # 分步学习脚本
├── eval/                  # Phase 2 评估集与脚本
│   ├── questions.json
│   └── run_eval.py
├── chroma_db/             # 向量库（自动生成）
└── requirements.txt
```

## 常见问题

**Q: 需要单独安装 Qwen3 或 ChromaDB 吗？**  
不需要。Qwen3 在 Step 2 自动下载；ChromaDB 通过 pip 安装，Step 3 自动创建数据库。

**Q: 只有 DeepSeek，没有 OpenAI 可以吗？**  
可以。本项目仅 DeepSeek 走云端，Embedding 和向量库全部本地运行。

**Q: PyPDF 解析复杂 PDF 效果差？**  
学习阶段建议先用 TXT/Markdown；复杂 PDF 可后续引入 unstructured。
