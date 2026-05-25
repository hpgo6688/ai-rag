## 1. Project Scaffolding

- [x] 1.1 Create project directory structure (`src/`, `steps/`, `data/`)
- [x] 1.2 Add `requirements.txt` with pinned dependencies (langchain, langchain-openai, langchain-community, chromadb, sentence-transformers, pypdf, python-docx, python-dotenv)
- [x] 1.3 Add `.env.example` with DeepSeek and ChromaDB config template
- [x] 1.4 Add `.gitignore` (`.env`, `chroma_db/`, `.venv/`, `__pycache__/`, model cache)
- [x] 1.5 Add `.cursorrules` with RAG project context and coding conventions
- [x] 1.6 Add sample document `data/sample.txt` for testing

## 2. Core Configuration

- [x] 2.1 Implement `src/config.py` — load `.env`, export DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, CHROMA_PERSIST_DIR, HF_ENDPOINT
- [x] 2.2 Add validation: raise clear error if and exit if DEEPSEEK_API_KEY is missing

## 3. Embedding Module

- [x] 3.1 Implement `src/embeddings.py` — initialize HuggingFaceEmbeddings with Qwen3-Embedding-0.6B
- [x] 3.2 Support HF_ENDPOINT mirror via environment variable for model download

## 4. Document Ingestion

- [x] 4.1 Implement `src/loader.py` — load TXT, Markdown, PDF, DOCX from `data/` directory
- [x] 4.2 Implement `src/splitter.py` — RecursiveCharacterTextSplitter (chunk_size=500, overlap=50)
- [x] 4.3 Implement `src/vector_store.py` — create/load ChromaDB collection, ingest function (load → split → embed → persist)

## 5. RAG Chain

- [x] 5.1 Implement `src/rag_chain.py` — DeepSeek LLM via ChatOpenAI (OpenAI-compatible)
- [x] 5.2 Build RAG chain with LCEL: retriever → prompt → llm → output parser
- [x] 5.3 Add Chinese system prompt requiring grounded answers and source citation
- [x] 5.4 Implement `query()` function returning answer + source documents

## 6. Step-by-Step Learning Scripts

- [x] 6.1 Create `steps/step1_test_deepseek.py` — test DeepSeek API connectivity
- [x] 6.2 Create `steps/step2_test_embedding.py` — embed two sentences, print similarity score
- [x] 6.3 Create `steps/step3_ingest_docs.py` — ingest `data/` into ChromaDB, print chunk count
- [x] 6.4 Create `steps/step4_test_retrieval.py` — query vector store, print top-k chunks
- [x] 6.5 Create `steps/step5_rag_qa.py` — full RAG query with answer and sources

## 7. Interactive Entry Point

- [x] 7.1 Implement `src/main.py` — interactive CLI loop for Q&A with source display
- [x] 7.2 Auto-check vector store on startup; prompt user to run ingestion if empty

## 8. Documentation

- [x] 8.1 Write `README.md` with setup instructions, learning path (step1→step5), and usage guide
- [x] 8.2 Document `.env` configuration and HF mirror setup for China network
