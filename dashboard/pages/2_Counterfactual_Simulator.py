import streamlit as st
import requests

API_BASE_URL = "http://127.0.0.1:8000/api/v1"

st.set_page_config(page_title="Counterfactual Simulator", page_icon="🎛️", layout="wide")
st.title("🎛️ Counterfactual Simulation")
st.caption("What if we changed operational parameters? Explore the tradeoffs before committing.")

st.divider()

col_inputs, col_results = st.columns([1, 1.5])

with col_inputs:
    st.subheader("Adjust Parameters")

    conveyor_speed = st.slider(
        "Conveyor Speed (%)",
        min_value=50, max_value=110, value=100, step=1,
        help="Baseline is 100%. Lower speed generally reduces defect rate but reduces output."
    )

    cooling_flow = st.slider(
        "Cooling Flow (L/min)",
        min_value=20, max_value=60, value=35, step=1,
        help="Baseline is 35 L/min. Higher flow reduces temperature and failure risk."
    )

    horizon = st.selectbox("Simulation Horizon", [60, 120, 240, 480], index=1, format_func=lambda x: f"{x} minutes")

    run_button = st.button("Run Simulation", type="primary", use_container_width=True)

with col_results:
    st.subheader("Predicted Impact")

    if run_button:
        payload = {
            "interventions": [
                {"variable": "conveyor_speed_percent", "value": conveyor_speed},
                {"variable": "cooling_flow_l_min", "value": cooling_flow}
            ],
            "horizon_minutes": horizon
        }

        try:
            response = requests.post(f"{API_BASE_URL}/simulations/counterfactual", json=payload)
            response.raise_for_status()
            result = response.json()

            effect = result["predicted_effect"]
            tradeoffs = result["tradeoffs"]

            m1, m2 = st.columns(2)
            with m1:
                st.metric(
                    "Defect Rate",
                    f"{effect['expected_defect_rate']:.1%}",
                    delta=f"{(effect['expected_defect_rate'] - effect['current_defect_rate']):.1%}",
                    delta_color="inverse"
                )
            with m2:
                st.metric(
                    "Failure Probability",
                    f"{effect['expected_failure_probability']:.1%}",
                    delta=f"{(effect['expected_failure_probability'] - effect['current_failure_probability']):.1%}",
                    delta_color="inverse"
                )

            m3, m4 = st.columns(2)
            with m3:
                st.metric("Motor Temperature", f"{effect['expected_temperature_celsius']:.1f}°C")
            with m4:
                st.metric("Est. Cost / Hour", f"${tradeoffs['estimated_cost_per_hour']:.0f}")

            if tradeoffs["production_output_reduction_pct"] > 0:
                st.warning(f"⚠️ Production output reduced by {tradeoffs['production_output_reduction_pct']:.1%}")

            st.info(result["methodology_note"])

        except Exception as e:
            st.error(f"Simulation failed: {e}")
    else:
        st.info("Adjust parameters on the left and click 'Run Simulation' to see predicted impact.")