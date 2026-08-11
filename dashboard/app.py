import streamlit as st
import requests
import pandas as pd
from datetime import datetime

API_BASE_URL = "http://127.0.0.1:8000/api/v1"

st.set_page_config(
    page_title="CauseFlow AI",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ CauseFlow AI — Operations Command Center")
st.caption("AI platform for smart manufacturing anomaly detection, root-cause analysis, and safe recommendations")

@st.cache_data(ttl=30)
def fetch_assets():
    try:
        response = requests.get(f"{API_BASE_URL}/assets/")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch assets: {e}")
        return []

@st.cache_data(ttl=30)
def fetch_incidents(status=None):
    try:
        params = {"status": status} if status else {}
        response = requests.get(f"{API_BASE_URL}/incidents/", params=params)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch incidents: {e}")
        return []

assets = fetch_assets()
incidents = fetch_incidents()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Assets", len(assets))

with col2:
    open_incidents = [i for i in incidents if i["status"] == "open"]
    st.metric("Open Incidents", len(open_incidents))

with col3:
    critical_incidents = [i for i in incidents if i.get("severity") == "critical"]
    st.metric("Critical Incidents", len(critical_incidents))

with col4:
    st.metric("Total Incidents (All Time)", len(incidents))

st.divider()

st.subheader("📋 Recent Incidents")

if incidents:
    df = pd.DataFrame(incidents)
    display_cols = ["incident_code", "title", "severity", "status", "started_at"]
    display_cols = [c for c in display_cols if c in df.columns]
    st.dataframe(df[display_cols], use_container_width=True, hide_index=True)
else:
    st.info("No incidents found. Run anomaly detection and incident grouping first.")

st.divider()

st.subheader("🏭 Assets Overview")

if assets:
    df_assets = pd.DataFrame(assets)
    display_cols = ["asset_name", "asset_type", "manufacturer", "operational_status"]
    display_cols = [c for c in display_cols if c in df_assets.columns]
    st.dataframe(df_assets[display_cols], use_container_width=True, hide_index=True)
else:
    st.info("No assets found.")