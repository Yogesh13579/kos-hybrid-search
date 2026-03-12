from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import time, sqlite3, uuid, os, pickle, json
from sentence_transformers import SentenceTransformer
import faiss

app = FastAPI(title="Hybrid Search API")

def init_db():
    os.makedirs("data/metrics", exist_ok=True)
    conn = sqlite3.connect("data/metrics/logs.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS query_logs
                 (request_id TEXT, query TEXT, latency_ms REAL, top_k INTEGER, alpha REAL, result_count INTEGER, error TEXT)''')
    conn.commit()
    conn.close()

init_db()

# Load Indexes globally
try:
    with open("data/index/bm25/model.pkl", "rb") as f:
        bm25_data = pickle.load(f)
        bm25_model = bm25_data["bm25"]
        docs = bm25_data["docs"]
        doc_ids = bm25_data["doc_ids"]

    with open("data/index/vector/metadata.json", "r") as f:
        meta = json.load(f)
    vector_model = SentenceTransformer(meta["model_name"], device="cpu")
    vector_index = faiss.read_index("data/index/vector/index.faiss")
except Exception as e:
    print(f"Index loading failed: {e}")

class SearchRequest(BaseModel):
    query: str
    top_k: int = 10
    alpha: float = 0.5

@app.get("/health")
def health_check():
    return {"status": "OK", "version": "1.0.0", "commit_hash": "initial"}

@app.post("/search")
def search(req: SearchRequest):
    start_time = time.time()
    req_id = str(uuid.uuid4())
    
    try:
        # Lexical (BM25)
        tokenized_query = req.query.lower().split()
        bm25_scores = bm25_model.get_scores(tokenized_query)
        if bm25_scores.max() > 0:
            bm25_scores = bm25_scores / bm25_scores.max()
        
        # Semantic (Vector)
        q_emb = vector_model.encode([req.query], convert_to_numpy=True)
        distances, indices = vector_index.search(q_emb, len(docs))
        vector_scores = [0] * len(docs)
        for rank, idx in enumerate(indices[0]):
            if idx != -1:
                # Invert distance for similarity
                vector_scores[idx] = 1.0 / (1.0 + distances[0][rank]) 
        
        max_v = max(vector_scores) if max(vector_scores) > 0 else 1
        vector_scores = [v / max_v for v in vector_scores]

        # Hybrid
        results = []
        for i in range(len(docs)):
            h_score = (req.alpha * bm25_scores[i]) + ((1 - req.alpha) * vector_scores[i])
            if h_score > 0:
                results.append({
                    "doc_id": doc_ids[i],
                    "title": docs[i]["title"],
                    "hybrid_score": round(h_score, 4),
                    "bm25_score": round(bm25_scores[i], 4),
                    "vector_score": round(vector_scores[i], 4),
                    "snippet": docs[i]["text"][:200] + "..."
                })

        results = sorted(results, key=lambda x: x["hybrid_score"], reverse=True)[:req.top_k]
        lat_ms = (time.time() - start_time) * 1000
        
        conn = sqlite3.connect("data/metrics/logs.db")
        c = conn.cursor()
        c.execute("INSERT INTO query_logs VALUES (?, ?, ?, ?, ?, ?, ?)",
                  (req_id, req.query, lat_ms, req.top_k, req.alpha, len(results), None))
        conn.commit()
        conn.close()
        
        return {"request_id": req_id, "results": results, "latency_ms": lat_ms}
    except Exception as e:
        return {"error": str(e)}

@app.get("/metrics")
def metrics():
    conn = sqlite3.connect("data/metrics/logs.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*), AVG(latency_ms) FROM query_logs")
    row = c.fetchone()
    conn.close()
    return {"queries_logged": row[0] or 0, "avg_latency_ms": row[1] or 0.0}