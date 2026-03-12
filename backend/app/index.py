import os, json, argparse, pickle
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

def build_index(input_file):
    docs = []
    with open(input_file, "r", encoding="utf-8") as f:
        for line in f:
            docs.append(json.loads(line))

    texts = [d["title"] + " " + d["text"] for d in docs]
    doc_ids = [d["doc_id"] for d in docs]

    os.makedirs("data/index/bm25", exist_ok=True)
    tokenized = [t.lower().split() for t in texts]
    bm25 = BM25Okapi(tokenized)
    with open("data/index/bm25/model.pkl", "wb") as f:
        pickle.dump({"bm25": bm25, "doc_ids": doc_ids, "docs": docs}, f)

    os.makedirs("data/index/vector", exist_ok=True)
    model_name = "all-MiniLM-L6-v2"
    model = SentenceTransformer(model_name, device="cpu")
    embeddings = model.encode(texts, convert_to_numpy=True)
    
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)
    faiss.write_index(index, "data/index/vector/index.faiss")
    
    with open("data/index/vector/metadata.json", "w") as f:
        json.dump({"model_name": model_name, "dimension": dim, "count": len(docs)}, f)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    args = parser.parse_args()
    build_index(args.input)