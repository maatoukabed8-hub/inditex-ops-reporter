import streamlit as st
import pandas as pd
import json
import io
from datetime import datetime
import requests

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Inditex Ops Reporter",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Mono', monospace;
}

h1, h2, h3 {
    font-family: 'Syne', sans-serif !important;
    font-weight: 800 !important;
}

.stApp {
    background-color: #0a0a0f;
    color: #e8e4dc;
}

section[data-testid="stSidebar"] {
    background-color: #111118 !important;
    border-right: 1px solid #2a2a3a;
}

.stTextInput input, .stTextArea textarea {
    background-color: #16161f !important;
    color: #e8e4dc !important;
    border: 1px solid #2a2a3a !important;
    font-family: 'DM Mono', monospace !important;
}

.stFileUploader {
    background-color: #16161f !important;
    border: 1px dashed #3a3a5c !important;
    border-radius: 8px;
}

.stButton > button {
    background: linear-gradient(135deg, #6c63ff 0%, #ff6584 100%) !important;
    color: white !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 6px !important;
    padding: 0.6rem 1.4rem !important;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    font-size: 0.85rem !important;
}

.stButton > button:hover {
    opacity: 0.85;
    transform: translateY(-1px);
}

.metric-card {
    background: #16161f;
    border: 1px solid #2a2a3a;
    border-radius: 10px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1rem;
}

.metric-label {
    font-size: 0.72rem;
    color: #6c6c8a;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin-bottom: 0.3rem;
    font-family: 'DM Mono', monospace;
}

.metric-value {
    font-size: 1.9rem;
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    color: #e8e4dc;
}

.metric-delta-up {
    font-size: 0.8rem;
    color: #4ade80;
    margin-top: 0.2rem;
}

.metric-delta-down {
    font-size: 0.8rem;
    color: #f87171;
    margin-top: 0.2rem;
}

.report-box {
    background: #12121a;
    border: 1px solid #2a2a3a;
    border-left: 4px solid #6c63ff;
    border-radius: 10px;
    padding: 2rem;
    font-family: 'DM Mono', monospace;
    font-size: 0.88rem;
    line-height: 1.9;
    color: #ccc8c0;
    white-space: pre-wrap;
}

.badge {
    display: inline-block;
    padding: 0.2rem 0.7rem;
    border-radius: 20px;
    font-size: 0.7rem;
    font-family: 'Syne', sans-serif;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.badge-warning { background: #3a2a10; color: #fbbf24; border: 1px solid #fbbf24; }
.badge-ok { background: #0a2a1a; color: #4ade80; border: 1px solid #4ade80; }
.badge-alert { background: #2a0a0a; color: #f87171; border: 1px solid #f87171; }

.section-header {
    font-family: 'Syne', sans-serif;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #6c6c8a;
    border-bottom: 1px solid #2a2a3a;
    padding-bottom: 0.5rem;
    margin: 1.5rem 0 1rem 0;
}

.stTabs [data-baseweb="tab"] {
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
    color: #6c6c8a !important;
}

.stTabs [aria-selected="true"] {
    color: #6c63ff !important;
    border-bottom-color: #6c63ff !important;
}

.stAlert {
    background-color: #16161f !important;
    border: 1px solid #2a2a3a !important;
}

div[data-testid="stMarkdownContainer"] p {
    font-family: 'DM Mono', monospace;
}
</style>
""", unsafe_allow_html=True)


# ── Helper: Call Claude API ───────────────────────────────────────────────────
def call_claude(prompt: str, api_key: str) -> str:
    headers = {
        "Content-Type": "application/json",
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
    }
    body = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 2000,
        "messages": [{"role": "user", "content": prompt}],
    }
    try:
        resp = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=body,
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["content"][0]["text"]
    except requests.exceptions.HTTPError as e:
        if resp.status_code == 401:
            return "❌ Invalid API key. Please check your key in the sidebar."
        return f"❌ API error: {e}"
    except Exception as e:
        return f"❌ Error calling Claude: {e}"


# ── Helper: Parse uploaded file ───────────────────────────────────────────────
def parse_file(uploaded_file) -> tuple[pd.DataFrame | None, str]:
    name = uploaded_file.name.lower()
    try:
        if name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        elif name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(uploaded_file)
        elif name.endswith(".json"):
            data = json.load(uploaded_file)
            df = pd.DataFrame(data if isinstance(data, list) else [data])
        else:
            return None, "Unsupported file type. Please upload CSV, Excel, or JSON."
        return df, ""
    except Exception as e:
        return None, f"Could not parse file: {e}"


# ── Helper: Build AI prompt ───────────────────────────────────────────────────
def build_prompt(df: pd.DataFrame, brand: str, report_date: str, focus: str, extra_context: str) -> str:
    summary_stats = df.describe(include="all").to_string()
    sample_rows = df.head(20).to_string(index=False)
    columns = ", ".join(df.columns.tolist())

    return f"""You are a senior ecommerce operations analyst for {brand} (part of Inditex Group).
Today's date: {report_date}
Report focus: {focus}
Additional context from the manager: {extra_context if extra_context else 'None'}

DATASET OVERVIEW:
- Columns: {columns}
- Total rows: {len(df)}

SAMPLE DATA (first 20 rows):
{sample_rows}

STATISTICAL SUMMARY:
{summary_stats}

Your task: Generate a concise, executive-level Daily Operations Report. Structure it exactly like this:

## 📊 DAILY OPERATIONS REPORT — {brand.upper()} — {report_date}

### 🔍 EXECUTIVE SUMMARY
(2-3 sentence overview of the day's performance. Be direct and data-driven.)

### 🚨 ANOMALIES & FLAGS
(List any spikes, drops, or unusual patterns. Use bullet points. If nothing notable, say so.)

### 📈 KEY METRICS SNAPSHOT
(Highlight 4-6 key figures from the data with context — e.g. if orders are up, mention %)

### ⚠️ RISKS & ISSUES
(Identify any operational risks — stockouts, return rate spikes, fulfilment delays, etc.)

### ✅ RECOMMENDED ACTIONS
(Give 3-5 concrete, prioritised actions the ops team should take today. Be specific.)

### 💡 TOMORROW'S WATCH ITEMS
(What to monitor closely in the next 24 hours based on today's data.)

Keep the tone professional but direct. Use numbers wherever possible. Be concise — this report will be read by department heads in under 2 minutes.
"""


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.markdown("---")

    api_key = st.text_input(
        "Anthropic API Key",
        type="password",
        placeholder="sk-ant-...",
        help="Get your key at console.anthropic.com"
    )

    st.markdown('<div class="section-header">Report Settings</div>', unsafe_allow_html=True)

    brand = st.selectbox(
        "Brand",
        ["Zara", "Pull&Bear", "Massimo Dutti", "Bershka", "Stradivarius", "Oysho", "Zara Home", "Lefties"],
    )

    report_date = st.date_input("Report Date", value=datetime.today())

    focus_area = st.selectbox(
        "Focus Area",
        [
            "Overall Ecommerce Operations",
            "Order Fulfilment & Logistics",
            "Returns & Refunds",
            "Inventory & Stock",
            "Omnichannel Performance",
            "Customer Experience",
        ],
    )

    extra_context = st.text_area(
        "Additional Context (optional)",
        placeholder="e.g. 'We ran a 20% off promotion yesterday' or 'New warehouse went live in Valencia'",
        height=100,
    )

    st.markdown("---")
    st.markdown('<p style="color:#3a3a5c; font-size:0.7rem;">Inditex AI Ops Suite · v1.0</p>', unsafe_allow_html=True)


# ── Main ──────────────────────────────────────────────────────────────────────
st.markdown("# 📊 Daily Ops Report Generator")
st.markdown('<p style="color:#6c6c8a; font-family:\'DM Mono\', monospace; font-size:0.85rem; margin-top:-0.8rem;">Inditex Ecommerce & Omnichannel · AI-Powered Operations Intelligence</p>', unsafe_allow_html=True)
st.markdown("---")

tab1, tab2, tab3 = st.tabs(["📁  Upload & Generate", "📋  Sample Data", "📖  How to Use"])

# ── TAB 1: Upload & Generate ──────────────────────────────────────────────────
with tab1:
    col_left, col_right = st.columns([1.2, 1], gap="large")

    with col_left:
        st.markdown('<div class="section-header">Upload Your Data</div>', unsafe_allow_html=True)
        st.markdown('<p style="color:#6c6c8a; font-size:0.8rem;">Accepts CSV, Excel (.xlsx), or JSON exports from your ops systems.</p>', unsafe_allow_html=True)

        uploaded_file = st.file_uploader(
            "Drop your daily data export here",
            type=["csv", "xlsx", "xls", "json"],
            label_visibility="collapsed",
        )

        if uploaded_file:
            df, error = parse_file(uploaded_file)
            if error:
                st.error(error)
            else:
                st.success(f"✅ Loaded **{len(df):,} rows** × **{len(df.columns)} columns**")

                # Quick metrics row
                st.markdown('<div class="section-header">Data Preview</div>', unsafe_allow_html=True)
                st.dataframe(df.head(8), use_container_width=True, height=220)

                # Auto-detected numeric columns as mini metrics
                numeric_cols = df.select_dtypes(include="number").columns.tolist()
                if numeric_cols:
                    st.markdown('<div class="section-header">Column Snapshot</div>', unsafe_allow_html=True)
                    cols = st.columns(min(len(numeric_cols), 4))
                    for i, col_name in enumerate(numeric_cols[:4]):
                        with cols[i]:
                            val = df[col_name].sum()
                            label = col_name.replace("_", " ").title()
                            formatted = f"{val:,.0f}" if val > 100 else f"{val:,.2f}"
                            st.markdown(f"""
                            <div class="metric-card">
                                <div class="metric-label">{label}</div>
                                <div class="metric-value">{formatted}</div>
                                <div class="metric-delta-up">∑ total</div>
                            </div>
                            """, unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="section-header">Generate Report</div>', unsafe_allow_html=True)

        ready = uploaded_file and api_key and 'df' in dir() and df is not None

        if not api_key:
            st.warning("🔑 Enter your Anthropic API key in the sidebar to enable generation.")
        if not uploaded_file:
            st.info("📁 Upload a data file on the left to get started.")

        if ready:
            st.markdown(f"""
            <div class="metric-card" style="margin-bottom:1.5rem;">
                <div class="metric-label">Ready to generate</div>
                <div style="font-family:'Syne',sans-serif; font-size:1rem; font-weight:700; margin-top:0.5rem;">{brand} · {focus_area}</div>
                <div style="color:#6c6c8a; font-size:0.75rem; margin-top:0.3rem;">{report_date.strftime('%A, %d %B %Y')}</div>
            </div>
            """, unsafe_allow_html=True)

            if st.button("⚡ Generate AI Report", use_container_width=True):
                with st.spinner("Analysing your data and generating report..."):
                    prompt = build_prompt(df, brand, report_date.strftime("%d %B %Y"), focus_area, extra_context)
                    report = call_claude(prompt, api_key)

                st.session_state["report"] = report
                st.session_state["report_brand"] = brand
                st.session_state["report_date"] = report_date.strftime("%d %B %Y")

        # Show report if generated
        if "report" in st.session_state:
            st.markdown("---")
            st.markdown('<div class="section-header">Generated Report</div>', unsafe_allow_html=True)

            report_text = st.session_state["report"]

            # Display in styled box
            st.markdown(f'<div class="report-box">{report_text}</div>', unsafe_allow_html=True)

            # Download button
            st.markdown("<br>", unsafe_allow_html=True)
            filename = f"ops_report_{st.session_state['report_brand'].lower()}_{st.session_state['report_date'].replace(' ', '_')}.txt"
            st.download_button(
                label="⬇️  Download Report as .txt",
                data=report_text,
                file_name=filename,
                mime="text/plain",
                use_container_width=True,
            )


# ── TAB 2: Sample Data ────────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="section-header">Download Sample Data to Test the App</div>', unsafe_allow_html=True)
    st.markdown('<p style="color:#6c6c8a; font-size:0.85rem;">If you don\'t have a data export ready, use this sample to demo the app in your workshop.</p>', unsafe_allow_html=True)

    import random
    from datetime import timedelta

    random.seed(42)
    base_date = datetime.today() - timedelta(days=1)

    sample_data = []
    brands_sample = ["Zara", "Pull&Bear", "Bershka", "Massimo Dutti", "Stradivarius"]
    channels = ["Online", "Click & Collect", "Store Return", "Marketplace"]
    countries = ["ES", "UK", "FR", "DE", "IT", "PL", "PT", "NL"]

    for i in range(120):
        orders = random.randint(80, 2400)
        returns = random.randint(5, int(orders * 0.3))
        sample_data.append({
            "date": base_date.strftime("%Y-%m-%d"),
            "brand": random.choice(brands_sample),
            "channel": random.choice(channels),
            "country": random.choice(countries),
            "orders": orders,
            "revenue_eur": round(orders * random.uniform(28, 85), 2),
            "returns": returns,
            "return_rate_pct": round((returns / orders) * 100, 1),
            "units_shipped": random.randint(orders, int(orders * 1.3)),
            "avg_delivery_days": round(random.uniform(1.2, 5.8), 1),
            "out_of_stock_skus": random.randint(0, 140),
            "cancelled_orders": random.randint(0, int(orders * 0.05)),
            "customer_complaints": random.randint(0, 30),
        })

    sample_df = pd.DataFrame(sample_data)
    csv_buffer = io.StringIO()
    sample_df.to_csv(csv_buffer, index=False)

    st.dataframe(sample_df.head(15), use_container_width=True, height=350)

    st.download_button(
        label="⬇️  Download Sample Data CSV",
        data=csv_buffer.getvalue(),
        file_name="inditex_sample_ops_data.csv",
        mime="text/csv",
        use_container_width=False,
    )


# ── TAB 3: How to Use ────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-header">Setup Guide</div>', unsafe_allow_html=True)

    st.markdown("""
<div style="font-family:'DM Mono',monospace; font-size:0.85rem; line-height:2; color:#ccc8c0;">

**Step 1 — Get your Anthropic API key**
Go to console.anthropic.com → Sign up → API Keys → Create key
Paste it in the sidebar on the left.

**Step 2 — Prepare your data file**
Export your daily ops data as a CSV or Excel file.
The app works with any columns — orders, returns, stock levels, etc.
Not sure? Use the sample CSV in the "Sample Data" tab.

**Step 3 — Configure the report**
Select your brand, report date, and focus area in the sidebar.
Add any extra context (e.g. promotions running, new launches).

**Step 4 — Upload & Generate**
Upload your file → Click "Generate AI Report"
The AI will analyse anomalies, flag risks, and give you recommended actions.

**Step 5 — Download & Share**
Download the report as a .txt file and paste into your daily ops email or Obsidian note.

---

**What data formats are supported?**
CSV · Excel (.xlsx / .xls) · JSON

**What columns does it need?**
Any columns work. The more context (brand, channel, country, returns, orders), the richer the report.

**Is my data sent anywhere other than Claude?**
No. Your data goes directly from your browser to the Anthropic API and is not stored.

</div>
""", unsafe_allow_html=True)
