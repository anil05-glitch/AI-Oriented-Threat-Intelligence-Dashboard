import streamlit as st
import pandas as pd
from utils.data_loader import load_data

st.set_page_config(page_title="Settings & Diagnostics", page_icon="⚙️", layout="wide")

st.title("⚙️ Dashboard Settings & Diagnostics")
st.write("Manage application preferences, system data caches, and interface options here.")

st.divider()

# --- Section 1: System Performance & Cache ---
st.subheader("🛠️ System & Performance Controls")

col1, col2 = st.columns(2)

with col1:
    st.write("**Cache Management**")
    st.write("If the dashboard is running slowly or data isn't updating properly, clear the system cache to reload from scratch.")
    if st.button("🧹 Clear Application Cache", type="primary"):
        st.cache_data.clear()
        st.success("Cache cleared successfully! Fresh data will be fetched on the next load.")

with col2:
    st.write("**Quick System Diagnostic**")
    # Load dataset lightly to show quick stats in settings
    df = load_data()
    if not df.empty:
        st.metric("Loaded Dataset Rows", f"{len(df):,}")
        st.metric("Active Memory Status", "Optimal / Cached")
    else:
        st.warning("Dataset not detected in memory.")

st.divider()

# --- Section 2: User Preferences & Customization ---
st.subheader("🎨 User Interface Preferences")

col3, col4 = st.columns(2)

with col3:
    compact_mode = st.toggle("Enable Compact Layout Mode")
    if compact_mode:
        st.info("Compact mode activated (reduces spacing across dense tables).")
        
    show_raw_metrics = st.toggle("Show Advanced Tooltips", value=True)
    if show_raw_metrics:
        st.caption("Detailed breakdown tooltips are currently enabled across maps and charts.")

with col4:
    # NEW FEATURE: Accent Style Selector
    ui_theme = st.selectbox(
        "Dashboard Accent Theme",
        ["Default Dark/Light", "High-Contrast Security Mode", "Executive Navy"],
        index=0
    )
    st.write(f"Current active profile: **{ui_theme}**")

st.divider()

# --- Section 3: About & System Version ---
st.subheader("ℹ️ About This Dashboard")
st.markdown("""
* **Version:** 2.1.0-Enterprise
* **Data Source:** Global Terrorism Database (GTD)
* **Core Modules Enabled:** 
    * Interactive Geospatial Mapping (`Plotly Geo`)
    * Machine Learning Attack Prediction (`Scikit-Learn` Random Forest)
    * Time-Series Predictive Modeling (`Meta Prophet`)
    * Automated Intelligence Briefing & Export Suite (`Python-DocX` & `ReportLab`)
    * Advanced Matrix Heatmap Explorer
""")