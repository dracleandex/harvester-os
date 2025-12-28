import streamlit as st
import pandas as pd
import json
import os
import plotly.express as px
from datetime import datetime

# Page Config
st.set_page_config(page_title="Harvester Control Room", layout="wide")

st.title("🚀 Harvester Real-Time Monitor")
st.markdown("---")

# 1. Sidebar Controls
st.sidebar.header("Settings")
data_path = "data/processed/final_details.csv"
checkpoint_path = "data/raw/checkpoint.json"

if st.sidebar.button("Force Refresh Data"):
    st.rerun()

# 2. Key Metrics (The "Heartbeat")
cols = st.columns(4)

if os.path.exists(data_path):
    df = pd.read_csv(data_path)
    total_scraped = len(df)
else:
    total_scraped = 0
    df = pd.DataFrame()

with cols[0]:
    st.metric("Total Items", total_scraped)
with cols[1]:
    # Estimate progress based on your target (e.g., 1000 books)
    progress = min(total_scraped / 1000, 1.0)
    st.metric("Progress", f"{progress:.1%}")
with cols[2]:
    if not df.empty and 'category_name' in df.columns:
        cats = df['category_name'].nunique()
        st.metric("Categories Found", cats)
with cols[3]:
    st.metric("Status", "RUNNING" if total_scraped < 1000 else "IDLE")

# 3. Visualizations
st.subheader("📊 Data Insights")
viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    if not df.empty and 'category_name' in df.columns:
        fig = px.bar(df['category_name'].value_counts(), title="Items per Category")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No categorical data to display yet.")

with viz_col2:
    if not df.empty and 'price' in df.columns:
        # Simple price cleaning logic for the chart
        df['price_numeric'] = df['price'].str.replace('£', '').astype(float)
        fig2 = px.histogram(df, x="price_numeric", title="Price Distribution", nbins=20)
        st.plotly_chart(fig2, use_container_width=True)

# 4. Recent Logs / Data Preview
st.subheader("📋 Recent Extractions")
if not df.empty:
    st.dataframe(df.tail(10), use_container_width=True)
else:
    st.warning("Waiting for data stream...")

# 5. Real-time Checkpoint viewer
if os.path.exists(checkpoint_path):
    with st.expander("View Raw Checkpoint JSON"):
        with open(checkpoint_path, 'r') as f:
            st.json(json.load(f))

# Auto-refresh every 5 seconds
from streamlit_autorefresh import st_autorefresh
st_autorefresh(interval=5000, key="datarefresh")