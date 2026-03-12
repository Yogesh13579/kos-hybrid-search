# Decision Log

* [cite_start]**Backend Framework**: FastAPI for fast, async execution and clear API contracts[cite: 30].
* [cite_start]**Search Indices**: `rank-bm25` for lexical scoring and `faiss-cpu` with `sentence-transformers` for vector search to ensure CPU-only compatibility[cite: 31].
* [cite_start]**Normalization Strategy**: Used Min-Max normalization for both BM25 and Vector scores to ensure they are on the same 0-1 scale before applying the hybrid alpha weight[cite: 57].