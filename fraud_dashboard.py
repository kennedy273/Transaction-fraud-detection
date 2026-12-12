
import streamlit as st
import pandas as pd
import numpy as np
import os

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Fraud Detection System",
    page_icon="🛡️",
    layout="wide"
)

# ==========================================
# 2. CUSTOM DASHBOARD DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: white;
}

h1, h2, h3 {
    color: #60a5fa;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

[data-testid="stMetric"] {
    background-color: #172033;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #263550;
}

.stTabs [data-baseweb="tab"] {
    color: white;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. ANIMATED POLICE CHASE
# ==========================================

st.image("police_chase.gif", use_container_width=True)

st.title("🛡️ TRANSACTION FRAUD DETECTION")
st.caption("🚨 FRAUD INVESTIGATION UNIT | MONITORING SUSPICIOUS TRANSACTIONS")

# ==========================================
# 4. DATASET PATH
# ==========================================

DATA_PATH = r"C:\Users\USER\Downloads\transaction_fraud_sample.csv"

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)

if not os.path.exists(DATA_PATH):
    st.error("Dataset not found. Check your CSV file path.")
    st.stop()

raw = load_data()

# ==========================================
# 5. DATA VALIDATION
# ==========================================

required_columns = [
    "transaction_id",
    "timestamp",
    "amount_kes",
    "location",
    "transactions_last_24h",
    "is_fraud"
]

missing_columns = [
    col for col in required_columns
    if col not in raw.columns
]

if missing_columns:
    st.error(f"Missing columns: {missing_columns}")
    st.stop()

df = raw.copy()

df["timestamp"] = pd.to_datetime(
    df["timestamp"], errors="coerce"
)

df["amount_kes"] = pd.to_numeric(
    df["amount_kes"], errors="coerce"
)

df["transactions_last_24h"] = pd.to_numeric(
    df["transactions_last_24h"], errors="coerce"
)

df = df.dropna(subset=[
    "timestamp",
    "amount_kes",
    "transactions_last_24h"
])

# ==========================================
# 6. SIDEBAR CONTROLS
# ==========================================

with st.sidebar:

    st.header("🚨 Investigation Controls")

    st.subheader("Detection Rules")

    z_thr = st.slider(
        "Unusual amount threshold",
        2.0, 10.0, 4.0, 0.5
    )

    vel_thr = st.slider(
        "Transactions in 24 hours",
        2, 15, 4
    )

    st.subheader("Risk Scoring")

    weights = {
        "amount": st.slider("Amount points", 0, 100, 30),
        "velocity": st.slider("Velocity points", 0, 100, 25),
        "geo": st.slider("Unknown location points", 0, 100, 20),
        "night": st.slider("Night activity points", 0, 100, 15)
    }

# ==========================================
# 7. AMOUNT ANOMALY DETECTION
# ==========================================

log_amount = np.log1p(df["amount_kes"])

median = log_amount.median()

mad = (log_amount - median).abs().median()

if pd.isna(mad) or mad == 0:
    df["amount_z"] = 0.0
else:
    df["amount_z"] = (
        0.6745 * (log_amount - median) / mad
    ).clip(lower=0)

# ==========================================
# 8. DETECTION FLAGS
# ==========================================

df["flag_amount"] = (
    df["amount_z"] >= z_thr
)

df["flag_velocity"] = (
    df["transactions_last_24h"] >= vel_thr
)

df["flag_geo"] = (
    df["location"].eq("Unknown")
)

df["flag_night"] = (
    df["timestamp"].dt.hour.between(0, 4)
)

# ==========================================
# 9. RISK SCORE CALCULATION
# ==========================================

df["risk_score"] = (
    df["flag_amount"].astype(int) * weights["amount"] +
    df["flag_velocity"].astype(int) * weights["velocity"] +
    df["flag_geo"].astype(int) * weights["geo"] +
    df["flag_night"].astype(int) * weights["night"]
).clip(upper=100).round(1)

df["risk_level"] = pd.cut(
    df["risk_score"],
    bins=[-1, 39.99, 69.99, 100],
    labels=["Low", "Medium", "High"]
)

# ==========================================
# 10. REASONS FOR FLAGGING
# ==========================================

flag_cols = [
    "flag_amount",
    "flag_velocity",
    "flag_geo",
    "flag_night"
]

df["reasons"] = df[flag_cols].apply(
    lambda row: ", ".join(
        col.replace("flag_", "")
        for col in flag_cols
        if row[col]
    ),
    axis=1
)

df["reasons"] = df["reasons"].replace(
    "", "No suspicious signals"
)

# ==========================================
# 11. DASHBOARD KPI METRICS
# ==========================================

st.markdown("## 📊 Investigation Overview")

k = st.columns(5)

k[0].metric(
    "Total Transactions",
    f"{len(df):,}"
)

k[1].metric(
    "High Risk",
    int((df["risk_level"] == "High").sum())
)

k[2].metric(
    "Medium Risk",
    int((df["risk_level"] == "Medium").sum())
)

k[3].metric(
    "Flagged Transactions",
    int((df["risk_score"] >= 40).sum())
)

high_amount = df.loc[
    df["risk_level"] == "High",
    "amount_kes"
].sum()

k[4].metric(
    "High Risk Amount",
    f"KSh {high_amount:,.0f}"
)

# ==========================================
# 12. DASHBOARD TABS
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Overview",
    "🚨 Flagged Transactions",
    "🔍 Transaction Ranking",
    "🕵️ Investigation"
])

# ==========================================
# TAB 1: OVERVIEW
# ==========================================

with tab1:

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Risk Distribution")

        risk_counts = (
            df["risk_level"]
            .value_counts()
            .reindex(
                ["Low", "Medium", "High"],
                fill_value=0
            )
        )

        st.bar_chart(risk_counts)

    with c2:
        st.subheader("Detection Flags")

        flag_counts = pd.Series({
            "Unusual Amount": df["flag_amount"].sum(),
            "High Velocity": df["flag_velocity"].sum(),
            "Unknown Location": df["flag_geo"].sum(),
            "Night Activity": df["flag_night"].sum()
        })

        st.bar_chart(flag_counts)

    st.subheader("High-Risk Transactions Over Time")

    daily = (
        df[df["risk_level"] == "High"]
        .set_index("timestamp")
        .resample("D")
        .size()
    )

    st.line_chart(daily)

    st.subheader("Transaction Amount Distribution")

    st.line_chart(
        df.sort_values("timestamp")
        .set_index("timestamp")["amount_kes"]
    )

# ==========================================
# TAB 2: FLAGGED TRANSACTIONS
# ==========================================

with tab2:

    st.subheader("🚨 Suspicious Transactions")

    selected_levels = st.multiselect(
        "Filter by risk level",
        ["High", "Medium", "Low"],
        default=["High", "Medium"]
    )

    view = df[
        df["risk_level"].isin(selected_levels)
    ].sort_values(
        "risk_score",
        ascending=False
    )

    st.dataframe(
        view[[
            "transaction_id",
            "timestamp",
            "amount_kes",
            "location",
            "risk_score",
            "risk_level",
            "reasons"
        ]],
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "📥 Download Flagged Transactions",
        view.to_csv(index=False),
        "flagged_transactions.csv",
        "text/csv"
    )

# ==========================================
# TAB 3: TRANSACTION RANKING
# ==========================================

with tab3:

    st.subheader("🔍 Highest Risk Transactions")

    ranked = df.sort_values(
        "risk_score",
        ascending=False
    )

    st.dataframe(
        ranked[[
            "transaction_id",
            "amount_kes",
            "location",
            "transactions_last_24h",
            "risk_score",
            "risk_level",
            "reasons"
        ]].head(50),
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# TAB 4: TRANSACTION INVESTIGATION
# ==========================================

with tab4:

    st.subheader("🕵️ Investigate a Transaction")

    transaction_id = st.selectbox(
        "Select Transaction ID",
        df["transaction_id"].tolist()
    )

    selected = df[
        df["transaction_id"] == transaction_id
    ].iloc[0]

    m = st.columns(4)

    m[0].metric(
        "Risk Score",
        selected["risk_score"]
    )

    m[1].metric(
        "Risk Level",
        str(selected["risk_level"])
    )

    m[2].metric(
        "Transaction Amount",
        f"KSh {selected['amount_kes']:,.2f}"
    )

    m[3].metric(
        "Transactions in 24h",
        int(selected["transactions_last_24h"])
    )

    st.markdown("### 🚨 Detection Results")

    st.write("**Reasons flagged:**", selected["reasons"])

    st.markdown("### Detection Signals")

    st.dataframe(
        selected[flag_cols].to_frame("Triggered"),
        use_container_width=True
    )

    st.markdown("### Transaction Information")

    st.dataframe(
        selected.to_frame("Value"),
        use_container_width=True
    )

# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.caption(
    "🛡️ Fraud Detection Investigation System | "
    "Rule-based risk scoring | Educational project"
)
