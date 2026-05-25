# Phase 3：增量入库与结构化分块

> **状态：🚧 待实现** — 当前入库仍为全量重建（`rmtree`）；本文档描述规划中的操作方式。

## 目标

1. **增量入库**：只处理新增 / 修改 / 删除的文件，避免每次全量重建
2. **结构化分块**：Markdown 按标题层级切分，保留语义完整性

## 前置条件

- [ ] 已完成 Phase 0–1
- [ ] 了解当前 `step3` 全量入库行为

## 当前行为 vs 目标行为

| | 当前（Phase 0–1） | 目标（Phase 3） |
|---|-------------------|-----------------|
| 入库 | 每次删除 `chroma_db/` 全量重建 | 按文件 hash 增量更新 |
| 分块 | 固定 500 字符切分 | Markdown 按 `#` 标题切分 |
| BM25 | 全量重建时同步更新 | 增量更新时同步更新 |
| 全量重建 | 唯一方式 | `--full` 兜底选项 |

## 操作步骤（实现后）

### 1. 增量入库

```bash
# 默认：增量模式（只处理变更文件）
python steps/step3_ingest_docs.py

# 强制全量重建（调试 / 修复 manifest 损坏）
python steps/step3_ingest_docs.py --full
```

**典型工作流：**

```bash
# 1. 新增文档到 data/
cp my-doc.md data/

# 2. 增量入库（只处理 my-doc.md）
python steps/step3_ingest_docs.py

# 3. 修改文档后再次入库（只更新该文件对应的 chunk）
vim data/my-doc.md
python steps/step3_ingest_docs.py

# 4. 删除文档后入库（清除对应 chunk）
rm data/my-doc.md
python steps/step3_ingest_docs.py
```

### 2. 验证增量行为

```bash
python steps/step9_incremental_ingest.py
```

脚本将演示 add / modify / delete 三种场景，无需全量重建。

### 3. Markdown 结构化分块

将 Markdown 文档放入 `data/`，入库后 chunk metadata 会包含标题信息：

```
Header 1: 章节名
Header 2: 小节名
source: filename.md
```

**验证方法：**

```bash
python steps/step3_ingest_docs.py
python steps/step4_test_retrieval.py
# 检查输出 chunk 是否带有 Header metadata
```

## 规划中的配置

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `INCREMENTAL_INGEST` | 启用增量入库 | `false`（实现后默认 `true`） |
| `CHUNK_SIZE` | 二次切分阈值 | 500 |
| `CHUNK_OVERLAP` | 重叠字符数 | 50 |

## 规划中的持久化文件

```
chroma_db/
├── ...                    # ChromaDB 数据
├── bm25_index.json        # BM25 索引（Phase 1 已有）
└── ingest_manifest.json   # 文件 path → SHA256 映射（Phase 3 新增）
```

## 增量入库原理

```
扫描 data/ 目录
    ↓
计算每个文件 SHA256
    ↓
与 ingest_manifest.json 对比
    ↓
新增 → embed + add
修改 → delete(by source) + embed + add
删除 → delete(by source)
    ↓
更新 manifest + BM25 索引
```

## 结构化分块原理

```
.md 文件
    ↓
MarkdownHeaderTextSplitter（按 # / ## / ###）
    ↓
section 超过 CHUNK_SIZE？
    ├─ 否 → 整块作为一个 chunk
    └─ 是 → RecursiveCharacterTextSplitter 二次切分
    ↓
保留 Header metadata
```

非 Markdown 文件（TXT / PDF / DOCX）仍使用字符分块，行为不变。

## 验证清单（实现后）

- [ ] 新增文件后增量入库，其他文件 chunk 数量不变
- [ ] 修改文件后，仅该 source 的 chunk 被替换
- [ ] 删除文件后，对应 chunk 从向量库移除
- [ ] `--full` 能完整重建
- [ ] Markdown 文档 chunk 带有 Header metadata
- [ ] BM25 索引与 ChromaDB 保持同步

## 常见问题（预期）

**Q: manifest 损坏怎么办？**  
使用 `python steps/step3_ingest_docs.py --full` 全量重建。

**Q: 增量入库后检索结果不对？**  
确认 BM25 索引已同步更新；必要时 `--full` 重建。

## 下一步

进入 [Phase 4：查询改写与 Agent RAG](./phase4-query-agent.md)。
