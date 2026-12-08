# Basics of RAG

A minimal local Retrieval-Augmented Generation (RAG) example using ChromaDB, SentenceTransformers, and Ollama.

## Files

- `textbook.txt` — Source text used as the knowledge base.
- `ingest.py` — Splits `textbook.txt` into overlapping character chunks (size 500, overlap 100), generates embeddings with `all-MiniLM-L6-v2`, and stores them in a local ChromaDB (`./chroma_db`) using cosine similarity.
- `query.py` — Embeds user questions, retrieves the top 3 matching chunks from ChromaDB, and queries `llama3.2` via Ollama with a strict context-only prompt.

## Setup & Usage

1. Install Python dependencies:
   ```bash
   pip install chromadb sentence-transformers ollama
   ```

2. Make sure [Ollama](https://ollama.com/) is installed and pull the `llama3.2` model:
   ```bash
   ollama pull llama3.2
   ```

3. Ingest the text into ChromaDB:
   ```bash
   python ingest.py
   ```

4. Run the interactive query loop:
   ```bash
   python query.py
   ```
