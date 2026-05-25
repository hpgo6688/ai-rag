# 环境配置指南

## DeepSeek API 配置

本项目使用 DeepSeek 作为唯一云端 LLM。支持两种配置方式：

**方式 A：shell 环境变量（推荐）**

在 `~/.zshrc` 中设置：

```bash
export DEEPSEEK_AUTH_TOKEN=sk-xxx
export DEEPSEEK_MODEL=deepseek-chat
```

**方式 B：.env 文件**

复制 `.env.example` 为 `.env`，填入 `DEEPSEEK_API_KEY` 或 `DEEPSEEK_AUTH_TOKEN`。

注意：`python-dotenv` 不会覆盖 shell 已有变量，zshrc 优先级更高。

## 虚拟环境

在项目根目录创建虚拟环境，**不要复制其他项目的 .venv**：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

若 `pip` 报 `bad interpreter`，说明 venv 从旧路径复制而来，需删除 `.venv` 后重建。

## Hugging Face 镜像

Embedding 和 Reranker 模型从 Hugging Face 下载。国内建议设置：

```bash
HF_ENDPOINT=https://hf-mirror.com
```

Qwen3-Embedding-0.6B 通常可从镜像下载。Qwen3-Reranker-0.6B 可能尚未同步到镜像，程序会自动尝试直连 huggingface.co。

## 磁盘与内存

- Embedding 模型：约 2GB 磁盘，推理约 1.2GB 内存
- Reranker 模型：额外约 1.2GB 内存（USE_RERANKER=true 时）
- ChromaDB：随文档量增长，本地 SQLite 持久化
