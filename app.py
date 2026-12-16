import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import date, datetime
from io import BytesIO

st.set_page_config(page_title="NIFTY PRO Institutional", page_icon="📈", layout="wide")

st.markdown("""
<style>
  .block-container {padding-top: 1rem; padding-bottom: 2rem; max-width: 1400px;}
  [data-testid="stMetric"] {background:#111827; border:1px solid #263244; padding:14px; border-radius:12px;}
  .hero {padding:18px; border-radius:16px; background:linear-gradient(120deg,#101827,#1c3554); border:1px solid #334155;}
  .muted {color:#94a3b8; font-size:0.88rem;}
  @media (max-width: 700px) {
    .block-container {padding-left:0.8rem; padding-right:0.8rem;}
    h1 {font-size:1.55rem !important;}
  }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>📈 NIFTY PRO – Institutional Dashboard</h1><div class="muted">FII / DII • Participant OI • Options • Market Bias</div></div>', unsafe_allow_html=True)
st.caption("Android Chrome friendly • Add to Home Screen • Educational analytics, not trade advice")

with st.sidebar:
    st.header("Dashboard Controls")
    mode = st.radio("Data mode", ["Sample data (demo)", "Upload NSE CSV reports", "Manual entry"], index=0)
    st.divider()
    st.markdown("**Reports supported**")
    st.caption("1. FII/DII cash market CSV")
    st.caption("2. Participant-wise OI CSV")
    st.caption("3. Optional option-chain CSV")
    st.info("NSE reports are generally published after market hours. This dashboard does not claim real-time FII/DII positioning.")

def demo_cash():
    return pd.DataFrame({
        "Date": pd.date_range(end=pd.Timestamp.today().normalize(), periods=10),
        "FII Buy": [11200,13800,12500,14900,13100,15800,14200,16600,15100,17400],
        "FII Sell": [14500,12900,15300,13600,14200,13100,15100,13900,14500,13200],
        "DII Buy": [9800,10500,11000,10200,11800,12100,11500,12400,13000,12800],
        "DII Sell": [8500,9200,9400,9000,9800,10100,9700,10500,10800,11000],
    })

def demo_participant():
    return pd.DataFrame({
        "Participant": ["FII", "DII", "PRO", "CLIENT"],
        "Index Futures Long": [92000, 12000, 54000, 78000],
        "Index Futures Short": [168000, 18000, 88000, 132000],
        "Index Options Long": [310000, 44000, 210000, 370000],
        "Index Options Short": [420000, 51000, 245000, 315000],
    })

cash = demo_cash()
participant = demo_participant()
option_df = pd.DataFrame()

if mode == "Upload NSE CSV reports":
    st.subheader("Upload official NSE report files")
    c1, c2, c3 = st.columns(3)
    cash_file = c1.file_uploader("FII/DII cash CSV", type=["csv"])
    part_file = c2.file_uploader("Participant-wise OI CSV", type=["csv"])
    opt_file = c3.file_uploader("Option-chain CSV (optional)", type=["csv"])
    if cash_file:
        try:
            cash = pd.read_csv(cash_file)
            st.success("Cash report loaded.")
        except Exception as e:
            st.error(f"Cash CSV could not be read: {e}")
    if part_file:
        try:
            participant = pd.read_csv(part_file)
            st.success("Participant OI report loaded.")
        except Exception as e:
            st.error(f"Participant CSV could not be read: {e}")
    if opt_file:
        try:
            option_df = pd.read_csv(opt_file)
            st.success("Option-chain report loaded.")
        except Exception as e:
            st.error(f"Option-chain CSV could not be read: {e}")

if mode == "Manual entry":
    st.subheader("Enter daily institutional cash data (₹ crore)")
    a,b,c,d = st.columns(4)
    fii_buy = a.number_input("FII Buy", min_value=0.0, value=15000.0)
    fii_sell = b.number_input("FII Sell", min_value=0.0, value=16000.0)
    dii_buy = c.number_input("DII Buy", min_value=0.0, value=14000.0)
    dii_sell = d.number_input("DII Sell", min_value=0.0, value=12000.0)
    cash = pd.DataFrame([{"Date": date.today(), "FII Buy":fii_buy, "FII Sell":fii_sell, "DII Buy":dii_buy, "DII Sell":dii_sell}])
    st.subheader("Participant-wise Index Futures OI")
    rows = []
    for p in ["FII","DII","PRO","CLIENT"]:
        x1,x2 = st.columns(2)
        longv = x1.number_input(f"{p} Futures Long", min_value=0, value=50000, key=f"{p}l")
        shortv = x2.number_input(f"{p} Futures Short", min_value=0, value=60000, key=f"{p}s")
        rows.append({"Participant":p,"Index Futures Long":longv,"Index Futures Short":shortv})
    participant = pd.DataFrame(rows)

def find_col(df, candidates):
    cols = {str(c).strip().lower(): c for c in df.columns}
    for cand in candidates:
        for low, original in cols.items():
            if cand in low:
                return original
    return None

def numeric_series(df, candidates):
    col = find_col(df, candidates)
    if col is None: return None
    return pd.to_numeric(df[col].astype(str).str.replace(",","").str.replace("₹",""), errors="coerce")

def net_value(df, buy_candidates, sell_candidates):
    buy = numeric_series(df, buy_candidates)
    sell = numeric_series(df, sell_candidates)
    if buy is None or sell is None: return None
    return float((buy - sell).fillna(0).iloc[-1])

st.divider()
st.subheader("Institutional Cash Flow")
if all(find_col(cash, x) is not None for x in [["fii buy","buy value"],["fii sell","sell value"],["dii buy"],["dii sell"]]):
    fii_net = net_value(cash, ["fii buy","buy value"], ["fii sell","sell value"])
    dii_net = net_value(cash, ["dii buy"], ["dii sell"])
    m1,m2,m3 = st.columns(3)
    m1.metric("FII / FPI Net", f"₹{fii_net:,.0f} Cr", delta="Net buying" if fii_net>0 else "Net selling")
    m2.metric("DII Net", f"₹{dii_net:,.0f} Cr", delta="Net buying" if dii_net>0 else "Net selling")
    m3.metric("Combined Net", f"₹{fii_net+dii_net:,.0f} Cr")
    cash_plot = cash.copy()
    for col in cash_plot.columns:
        if any(k in str(col).lower() for k in ["buy","sell"]):
            cash_plot[col] = pd.to_numeric(cash_plot[col].astype(str).str.replace(",",""), errors="coerce")
    fig = go.Figure()
    for label, candidates in [("FII Net",(["fii buy"],["fii sell"])),("DII Net",(["dii buy"],["dii sell"]))]:
        bcol, scol = find_col(cash_plot,candidates[0]), find_col(cash_plot,candidates[1])
        if bcol and scol:
            fig.add_trace(go.Bar(name=label, x=cash_plot.iloc[:,0], y=cash_plot[bcol]-cash_plot[scol]))
    fig.update_layout(barmode="group", title="Daily Net Institutional Flow (₹ Cr)", template="plotly_dark", height=330, margin=dict(l=10,r=10,t=45,b=10))
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("Cash CSV columns were not recognised. Upload a report containing FII Buy/Sell and DII Buy/Sell columns, or use Manual entry.")

st.divider()
st.subheader("Participant-wise Index Futures Positioning")
pname = find_col(participant, ["participant","client type","client"])
longcol = find_col(participant, ["index futures long","future index long","futures long"])
shortcol = find_col(participant, ["index futures short","future index short","futures short"])
if pname and longcol and shortcol:
    p = participant.copy()
    p[longcol] = pd.to_numeric(p[longcol].astype(str).str.replace(",",""), errors="coerce")
    p[shortcol] = pd.to_numeric(p[shortcol].astype(str).str.replace(",",""), errors="coerce")
    p["Net Futures"] = p[longcol] - p[shortcol]
    p["Long/Short"] = np.where(p[shortcol] > 0, p[longcol]/p[shortcol], np.nan)
    left,right = st.columns([1.2,1])
    with left:
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(name="Long",x=p[pname],y=p[longcol]))
        fig2.add_trace(go.Bar(name="Short",x=p[pname],y=p[shortcol]))
        fig2.update_layout(barmode="group",title="Index Futures Long vs Short (Contracts)",template="plotly_dark",height=350,margin=dict(l=10,r=10,t=45,b=10))
        st.plotly_chart(fig2,use_container_width=True)
    with right:
        st.dataframe(p[[pname,longcol,shortcol,"Net Futures","Long/Short"]],use_container_width=True,hide_index=True)
else:
    st.warning("Participant OI columns not recognised. Expected participant, Index Futures Long and Index Futures Short columns.")

st.divider()
st.subheader("Market Bias Engine")
bias_inputs = []
if 'fii_net' in locals(): bias_inputs.append(1 if fii_net>0 else -1 if fii_net<0 else 0)
if 'dii_net' in locals(): bias_inputs.append(1 if dii_net>0 else -1 if dii_net<0 else 0)
if pname and longcol and shortcol and 'p' in locals():
    fii_row = p[p[pname].astype(str).str.upper().str.contains("FII|FPI", regex=True)]
    if not fii_row.empty:
        bias_inputs.append(1 if float(fii_row["Net Futures"].iloc[0])>0 else -1 if float(fii_row["Net Futures"].iloc[0])<0 else 0)
score = sum(bias_inputs)
if score >= 2: label, color, desc = "Bullish", "🟢", "Institutional inputs lean positive."
elif score <= -2: label, color, desc = "Bearish", "🔴", "Institutional inputs lean negative."
else: label, color, desc = "Mixed / Neutral", "🟡", "Signals are mixed; wait for price confirmation."
st.markdown(f"### {color} {label}")
st.write(desc)
st.caption("Bias is a simple rule-based summary, not a prediction. Confirm with NIFTY price action, VWAP, breadth and volatility.")

with st.expander("Data notes & safe use"):
    st.write("""
    - Sample data is illustrative only and is clearly not live market data.
    - NSE participant-wise OI reports show participant categories, not the identity or exact trades of individual institutions.
    - FII/DII cash activity and F&O participant positioning are different datasets; do not combine them as if they were the same exposure.
    - Upload the latest official NSE CSV files to replace the demo data.
    - This dashboard does not place orders and is not investment advice.
    """)

st.download_button("Download current cash table (CSV)", cash.to_csv(index=False).encode("utf-8"), "institutional_cash.csv", "text/csv")
st.download_button("Download participant table (CSV)", participant.to_csv(index=False).encode("utf-8"), "participant_oi.csv", "text/csv")
st.caption(f"Dashboard generated • {datetime.now().strftime('%d-%m-%Y %H:%M')} • Data mode: {mode}")
