#!/usr/bin/env bash
set -e
if [ ! -d ".venv" ]; then
    python -m venv .venv
fi
source .venv/Scripts/activate
pip install -r requirements.txt

uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 &
API_PID=$!

streamlit run frontend/app.py &
UI_PID=$!

trap "kill $API_PID $UI_PID; exit" SIGINT SIGTERM
wait