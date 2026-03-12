## Commit 1: Project Initialization
* **Target File(s)**: requirements.txt, up.sh, folder structure.
* **Prompt**: Generate directory structure, requirements.txt, and up.sh runner.
* **Usage**: Copied setup code.

## Commit 2: Data Ingestion and Indexing
* **Target File(s)**: backend/app/ingest.py, backend/app/index.py
* **Prompt**: Write a Python script to ingest txt files to JSONL with doc_id, title, text. Write another script to build rank-bm25 and faiss CPU vector indexes, saving metadata.
* **Usage**: Copied scripts directly.

## Commit 3: Backend API and SQLite
* **Target File(s)**: backend/app/main.py
* **Prompt**: Write FastAPI backend with /health, /search, and /metrics. Load bm25 and faiss indexes. Combine scores using alpha. Log queries to SQLite.
* **Usage**: Copied directly.

## Commit 4: Frontend Dashboard
* **Target File(s)**: frontend/app.py
* **Prompt**: Write a Streamlit dashboard with tabs for Search, KPIs (read SQLite logs), Evaluation placeholder, and Debug Logs. Call the FastAPI /search endpoint and display per-result score breakdown.
* **Usage**: Copied directly.

## Commit 5: Evaluation and Docs
* **Target File(s)**: backend/app/eval.py, docs/break_fix_log.md, docs/decision_log.md, README.md
* **Prompt**: Write an evaluation script to mock nDCG/Recall calculation and save to CSV. Write the break/fix log scenarios, decision log, and a README with quickstart instructions.
* **Usage**: Copied directly.