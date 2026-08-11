import streamlit as st
import requests
import pandas as pd

API_BASE_URL = "http://127.0.0.1:8000/api/v1"

st.set_page_config(page_title="Incident Detail", page_icon="🔍", layout="wide")
st.title("🔍 Incident Investigation")

@st.cache_data(ttl=10)
def fetch_incidents():
    try:
        response = requests.get(f"{API_BASE_URL}/incidents/")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch incidents: {e}")
        return []

def fetch_root_cause(incident_id):
    try:
        response = requests.post(f"{API_BASE_URL}/incidents/{incident_id}/root-cause-analysis")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch root cause analysis: {e}")
        return None

def fetch_recommendations(incident_id):
    try:
        response = requests.get(f"{API_BASE_URL}/incidents/{incident_id}/recommendations")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch recommendations: {e}")
        return None

incidents = fetch_incidents()

if not incidents:
    st.warning("No incidents available. Go generate some anomalies and group them first!")
    st.stop()

incident_options = {
    f"{i['incident_code']} — {i['title']} ({i['severity']})": i["incident_id"]
    for i in incidents
}

selected_label = st.selectbox("Select an incident to investigate:", list(incident_options.keys()))
selected_incident_id = incident_options[selected_label]

selected_incident = next(i for i in incidents if i["incident_id"] == selected_incident_id)

st.divider()

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Severity", selected_incident.get("severity", "N/A").upper())
with col2:
    st.metric("Status", selected_incident.get("status", "N/A").upper())
with col3:
    st.metric("Started At", str(selected_incident.get("started_at", "N/A"))[:19])

st.write(f"**Description:** {selected_incident.get('description', 'N/A')}")

st.divider()

col_left, col_right = st.columns(2)

with col_left:
    st.subheader("🎯 Root Cause Analysis")
    if st.button("Run Root Cause Analysis", key="rca_btn"):
        with st.spinner("Analyzing..."):
            rca_result = fetch_root_cause(selected_incident_id)

        if rca_result and rca_result.get("root_causes"):
            for cause in rca_result["root_causes"]:
                confidence_pct = int(cause["confidence"] * 100)
                st.markdown(f"**#{cause['rank']} — {cause['factor_name'].replace('_', ' ').title()}**")
                st.progress(cause["confidence"], text=f"Confidence: {confidence_pct}%")
                for evidence in cause["evidence"]:
                    st.caption(f"• {evidence}")
                st.write("")
        else:
            st.info("No root causes identified (or no anomalies linked to this incident).")

with col_right:
    st.subheader("💡 Recommended Actions")
    if st.button("Get Recommendations", key="rec_btn"):
        with st.spinner("Generating recommendations..."):
            rec_result = fetch_recommendations(selected_incident_id)

        if rec_result and rec_result.get("recommendations"):
            for rec in rec_result["recommendations"]:
                safety_icon = "✅" if rec["safety_status"] == "approved" else "🚫"
                priority_color = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(rec["priority"], "⚪")

                st.markdown(f"{priority_color} **{rec['action_description']}** {safety_icon}")
                st.caption(
                    f"Related to: {rec['related_factor'].replace('_', ' ').title()} | "
                    f"Risk reduction: {rec['expected_risk_reduction']:.0%} | "
                    f"Cost: ${rec['estimated_cost']:.0f} | "
                    f"Downtime: {rec['estimated_downtime_minutes']} min"
                )
                st.write("")
        else:
            st.info("No recommendations available for this incident.")