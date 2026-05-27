import streamlit as st
import pandas as pd
import plotly.express as px
import json
import time

from main import analyze_code_structured

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="CodeScope Professional Analyzer",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- HEADER ---
st.title("💎 CodeScope Advanced C Analyzer")
st.markdown("Analyze, detect issues, and auto-correct C programs")

# --- SIDEBAR ---
st.sidebar.header("⚙️ Settings")
show_metrics = st.sidebar.checkbox("Show Metrics", True)
show_symbols = st.sidebar.checkbox("Show Symbol Table", True)
show_suggestions = st.sidebar.checkbox("Show Suggestions", True)

# --- INPUT SECTION ---
st.markdown("### 📝 Enter Your C Code")
code = st.text_area("Paste your code here", height=300)

analyze_btn = st.button("🚀 Analyze Code")

# --- MAIN LOGIC ---
if analyze_btn and code.strip():

    with st.spinner("Analyzing your code..."):
        result = analyze_code_structured(code)

    # --- ERROR HANDLING ---
    if not result["success"]:
        st.error(f"❌ Error: {result.get('error')}")
        st.stop()

    # --- METRICS ---
    if show_metrics:
        st.markdown("## 📊 Metrics")
        col1, col2 = st.columns(2)

        col1.metric("Lines of Code", result["metrics"]["loc"])
        col2.metric("Total Lines", result["metrics"]["total_lines"])

        if result["metrics"]["functions"]:
            df = pd.DataFrame(result["metrics"]["functions"])
            fig = px.bar(df, x="name", y="cc", title="Cyclomatic Complexity")
            st.plotly_chart(fig, use_container_width=True)

    # --- ERRORS ---
    st.markdown("## ❌ Errors")
    if result["errors"]:
        for e in result["errors"]:
            st.error(f"Line {e['line']} [{e['code']}] → {e['message']}")
    else:
        st.success("No Errors Found")

    # --- WARNINGS ---
    st.markdown("## ⚠️ Warnings")
    if result["warnings"]:
        for w in result["warnings"]:
            st.warning(f"Line {w['line']} [{w['code']}] → {w['message']}")
    else:
        st.success("No Warnings")

    # --- SUGGESTIONS ---
    if show_suggestions:
        st.markdown("## 💡 Suggestions")
        for s in result["suggestions"]:
            st.info(s)

    # --- SYMBOL TABLE ---
    if show_symbols:
        st.markdown("## 🔎 Symbol Table")
        if result["symbols"]:
            df_symbols = pd.DataFrame(result["symbols"])
            st.dataframe(df_symbols, use_container_width=True)
        else:
            st.info("No symbols found")

    # 🔥 --- NEW FEATURE: CORRECTED CODE ---
    st.markdown("## ✅ Corrected Code")

    if result.get("corrected_code"):
        st.code(result["corrected_code"], language="c")
    else:
        st.info("No corrections needed")

    # --- PERFORMANCE ---
    st.markdown("## ⚡ Performance")
    st.write(f"Execution Time: {result['performance']:.4f} seconds")

else:
    st.info("Enter code and click 'Analyze Code'")