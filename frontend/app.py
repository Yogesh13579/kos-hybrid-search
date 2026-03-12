import streamlit as st
import requests
import sqlite3
import pandas as pd
import os

st.set_page_config(page_title="Hybrid Search Dashboard", layout="wide")
st.title("Knowledge Search + KPI Dashboard")

tab1, tab2, tab3, tab4 = st.tabs(["Search", "KPI Dashboard", "Evaluation", "Debug Logs"])

with tab1:
    st.subheader("Hybrid Search")
    query = st.text_input("Enter your query:")
    alpha = st.slider("Hybrid Alpha (1.0 = BM25 only, 0.0 = Vector only)", 0.0, 1.0, 0.5)
    
    if st.button("Search") and query:
        try:
            res = requests.post("http://localhost:8000/search", json={"query": query, "alpha": alpha, "top_k": 5})
            data = res.json()
            st.write(f"**Latency:** {data.get('latency_ms', 0):.2f} ms")
            for r in data.get("results", []):
                st.markdown(f"### {r['title']}")
                st.write(f"**Score:** {r['hybrid_score']} (BM25: {r['bm25_score']}, Vector: {r['vector_score']})")
                st.write(f"Snippet: {r['snippet']}")
                st.divider()
        except Exception as e:
            st.error(f"API Error: {e}")

with tab2:
    st.subheader("System KPIs")
    try:
        conn = sqlite3.connect("data/metrics/logs.db")
        df = pd.read_sql_query("SELECT * FROM query_logs", conn)
        conn.close()
        
        if not df.empty:
            col1, col2 = st.columns(2)
            col1.metric("Total Searches", len(df))
            col2.metric("Avg Latency (ms)", round(df["latency_ms"].mean(), 2))
            st.write("Recent Queries")
            st.dataframe(df[["query", "latency_ms", "alpha", "result_count"]].tail())
        else:
            st.write("No queries logged yet.")
    except:
        st.write("Database not initialized or empty.")

with tab3:
    st.subheader("Evaluation Trends")
    st.write("Run the evaluation script to populate nDCG trends.")

with tab4:
    st.subheader("Structured Logs")
    try:
        conn = sqlite3.connect("data/metrics/logs.db")
        df_logs = pd.read_sql_query("SELECT * FROM query_logs ORDER BY rowid DESC LIMIT 50", conn)
        conn.close()
        st.dataframe(df_logs)
    except:
        st.write("No logs available.")