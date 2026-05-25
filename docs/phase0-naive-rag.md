# Phase 0：Naive RAG 基础

## 目标

跑通完整的 RAG 链路，理解每个环节的作用：

```
文档加载 → 文本分块 → Embedding → ChromaDB → 向量检索 → DeepSeek 生成
```

本阶段是 **纯向量 Top-K 检索**，无 Reranker、无混合检索、无评估脚本。

## 前置条件

- [ ] 虚拟环境已创建并激活
- [ ] `pip install -r requirements.txt` 已完成
- [ ] DeepSeek API Key 已配置

## 操作步骤

### 1. 配置环境

```bash
cp .env.example .env
# 编辑 .env，填入 DEEPSEEK_API_KEY 或 DEEPSEEK_AUTH_TOKEN
```

国内网络额外设置：

```bash
HF_ENDPOINT=https://hf-mirror.com
```

### 2. 按顺序运行 Step 1–5

```bash
# Step 1: 验证 DeepSeek API 连通
python steps/step1_test_deepseek.py

# Step 2: 验证本地 Embedding（首次下载 Qwen3-Embedding）
python steps/step2_test_embedding.py

# Step 3: 文档入库（data/ → ChromaDB）
python steps/step3_ingest_docs.py

# Step 4: 测试向量检索
python steps/step4_test_retrieval.py

# Step 5: 完整 RAG 问答
python steps/step5_rag_qa.py
```

### 3. 交互式问答

```bash
python -m src.main
```

输入问题后查看答案与引用来源，输入 `quit` 或 `exit` 退出。

### 4. 添加自己的文档

1. 将 PDF / TXT / Markdown / DOCX 放入 `data/` 目录
2. 重新入库：

```bash
python steps/step3_ingest_docs.py
```

## 关键配置

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DEEPSEEK_API_KEY` / `DEEPSEEK_AUTH_TOKEN` | API 密钥 | 必填其一 |
| `DEEPSEEK_MODEL` | 模型名 | `deepseek-chat` |
| `CHROMA_PERSIST_DIR` | 向量库目录 | `./chroma_db` |
| `HF_ENDPOINT` | Hugging Face 镜像 | 无 |
| `CHUNK_SIZE` | 分块大小（代码内） | 500 |
| `RETRIEVAL_K` | 检索返回条数 | 3 |

## 涉及模块

| 模块 | 职责 |
|------|------|
| `src/loader.py` | 加载 TXT / MD / PDF / DOCX |
| `src/splitter.py` | `RecursiveCharacterTextSplitter` 分块 |
| `src/embeddings.py` | Qwen3-Embedding-0.6B |
| `src/vector_store.py` | ChromaDB 入库与检索 |
| `src/rag_chain.py` | LCEL RAG 链 |

## 验证清单

- [ ] Step 1 能收到 DeepSeek 回复
- [ ] Step 2 能输出两句文本的相似度分数
- [ ] Step 3 打印 chunk 数量 > 0
- [ ] Step 4 能检索到与问题相关的 chunk
- [ ] Step 5 能生成带引用来源的答案
- [ ] `python -m src.main` 交互问答正常

## 常见问题

**Q: Step 2 下载模型很慢？**  
设置 `HF_ENDPOINT=https://hf-mirror.com` 后重试。

**Q: Step 3 报「未找到支持的文档」？**  
确认 `data/` 目录下有 `.txt`、`.md`、`.pdf` 或 `.docx` 文件。

**Q: 向量库在哪里？**  
默认 `./chroma_db/`，已在 `.gitignore` 中排除。

## 下一步

完成 Phase 0 后，进入 [Phase 1：进阶检索](./phase1-advanced-retrieval.md)。
