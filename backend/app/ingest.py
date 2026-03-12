import os, json, argparse, uuid
from datetime import datetime

def ingest(input_dir, out_file):
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    os.makedirs(input_dir, exist_ok=True)
    
    if not os.listdir(input_dir):
        samples = ["Machine learning is fascinating.", "BM25 is a lexical scoring function.", "Vector search uses embeddings."]
        for i, text in enumerate(samples):
            with open(os.path.join(input_dir, f"doc{i}.txt"), "w") as f:
                f.write(text)

    docs = []
    for fname in os.listdir(input_dir):
        if fname.endswith(".txt") or fname.endswith(".md"):
            with open(os.path.join(input_dir, fname), "r", encoding="utf-8") as f:
                docs.append({
                    "doc_id": str(uuid.uuid4()),
                    "title": fname,
                    "text": f.read().strip(),
                    "source": "local",
                    "created_at": datetime.utcnow().isoformat()
                })

    with open(out_file, "w", encoding="utf-8") as f:
        for d in docs:
            f.write(json.dumps(d) + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    ingest(args.input, args.out)