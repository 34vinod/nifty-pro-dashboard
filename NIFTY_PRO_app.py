import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import date, datetime

st.set_page_config(page_title="NIFTY PRO Institutional", page_icon="📈", layout="wide")
st.markdown("""
<style>
.block-container {padding-top:1rem;padding-bottom:2rem;max-width:1500px;}
[data-testid="stMetric"] {background:#111827;border:1px solid #263244;padding:12px;border-radius:12px;}
.hero {padding:18px;border-radius:16px;background:linear-gradient(120deg,#101827,#1c3554);border:1px solid #334155;}
.muted {color:#94a3b8;font-size:.88rem}
@media(max-width:700px){.block-container{padding-left:.7rem;padding-right:.7rem}h1{font-size:1.5rem!important}}
</style>
""", unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>📈 NIFTY PRO – Institutional Dashboard</h1><div class="muted">FII / DII • Participant OI • VWAP • EMA 20/50 • Buy/Sell Setup</div></div>', unsafe_allow_html=True)
st.caption("Educational analytics only. Sample data is simulated. No live market feed or order execution is connected.")

# ---------- Institutional data ----------
def demo_cash():
    return pd.DataFrame({
        "Date":pd.date_range(end=pd.Timestamp.today().normalize(),periods=10),
        "FII Buy":[11200,13800,12500,14900,13100,15800,14200,16600,15100,17400],
        "FII Sell":[14500,12900,15300,13600,14200,13100,15100,13900,14500,13200],
        "DII Buy":[9800,10500,11000,10200,11800,12100,11500,12400,13000,12800],
        "DII Sell":[8500,9200,9400,9000,9800,10100,9700,10500,10800,11000]})

def demo_participant():
    return pd.DataFrame({"Participant":["FII","DII","PRO","CLIENT"],
        "Index Futures Long":[92000,12000,54000,78000],"Index Futures Short":[168000,18000,88000,132000],
        "Index Options Long":[310000,44000,210000,370000],"Index Options Short":[420000,51000,245000,315000]})

def find_col(df,candidates):
    cols={str(c).strip().lower():c for c in df.columns}
    for cand in candidates:
        for low,original in cols.items():
            if cand in low:return original
    return None

def numeric_series(df,candidates):
    col=find_col(df,candidates)
    if col is None:return None
    return pd.to_numeric(df[col].astype(str).str.replace(",","").str.replace("₹",""),errors="coerce")

def net_value(df,buy_candidates,sell_candidates):
    buy=numeric_series(df,buy_candidates);sell=numeric_series(df,sell_candidates)
    if buy is None or sell is None:return None
    return float((buy-sell).fillna(0).iloc[-1])

with st.sidebar:
    st.header("Dashboard Controls")
    mode=st.radio("Institutional data mode",["Sample data (demo)","Upload NSE CSV reports","Manual entry"],index=0)
    st.divider()
    st.caption("Supported: FII/DII cash CSV, participant-wise OI CSV, optional option-chain CSV.")
    st.info("NSE reports are generally published after market hours. FII/DII positioning is not real-time.")

cash=demo_cash();participant=demo_participant();option_df=pd.DataFrame()
if mode=="Upload NSE CSV reports":
    st.subheader("Upload official NSE reports")
    c1,c2,c3=st.columns(3)
    cash_file=c1.file_uploader("FII/DII cash CSV",type=["csv"])
    part_file=c2.file_uploader("Participant-wise OI CSV",type=["csv"])
    opt_file=c3.file_uploader("Option-chain CSV (optional)",type=["csv"])
    if cash_file:
        try:cash=pd.read_csv(cash_file);st.success("Cash report loaded")
        except Exception as e:st.error(f"Cash CSV error: {e}")
    if part_file:
        try:participant=pd.read_csv(part_file);st.success("Participant OI loaded")
        except Exception as e:st.error(f"Participant CSV error: {e}")
    if opt_file:
        try:option_df=pd.read_csv(opt_file);st.success("Option-chain report loaded")
        except Exception as e:st.error(f"Option-chain CSV error: {e}")
if mode=="Manual entry":
    st.subheader("Manual institutional cash entry (₹ crore)")
    a,b,c,dcol=st.columns(4)
    fii_buy=a.number_input("FII Buy",min_value=0.0,value=15000.0)
    fii_sell=b.number_input("FII Sell",min_value=0.0,value=16000.0)
    dii_buy=c.number_input("DII Buy",min_value=0.0,value=14000.0)
    dii_sell=dcol.number_input("DII Sell",min_value=0.0,value=12000.0)
    cash=pd.DataFrame([{"Date":date.today(),"FII Buy":fii_buy,"FII Sell":fii_sell,"DII Buy":dii_buy,"DII Sell":dii_sell}])
    st.subheader("Participant-wise Index Futures OI")
    rows=[]
    for p_name in ["FII","DII","PRO","CLIENT"]:
        x1,x2=st.columns(2)
        lv=x1.number_input(f"{p_name} Futures Long",min_value=0,value=50000,key=f"{p_name}_long")
        sv=x2.number_input(f"{p_name} Futures Short",min_value=0,value=60000,key=f"{p_name}_short")
        rows.append({"Participant":p_name,"Index Futures Long":lv,"Index Futures Short":sv})
    participant=pd.DataFrame(rows)

st.divider();st.subheader("Institutional Cash Flow")
if all(find_col(cash,x) is not None for x in [["fii buy","buy value"],["fii sell","sell value"],["dii buy"],["dii sell"]]):
    fii_net=net_value(cash,["fii buy","buy value"],["fii sell","sell value"])
    dii_net=net_value(cash,["dii buy"],["dii sell"])
    m1,m2,m3=st.columns(3)
    m1.metric("FII / FPI Net",f"₹{fii_net:,.0f} Cr",delta="Net buying" if fii_net>0 else "Net selling")
    m2.metric("DII Net",f"₹{dii_net:,.0f} Cr",delta="Net buying" if dii_net>0 else "Net selling")
    m3.metric("Combined Net",f"₹{fii_net+dii_net:,.0f} Cr")
    cash_plot=cash.copy()
    for col in cash_plot.columns:
        if any(k in str(col).lower() for k in ["buy","sell"]):cash_plot[col]=pd.to_numeric(cash_plot[col].astype(str).str.replace(",",""),errors="coerce")
    fig=go.Figure()
    for label,buyc,sellc in [("FII Net",["fii buy"],["fii sell"]),("DII Net",["dii buy"],["dii sell"])]:
        bc=find_col(cash_plot,buyc);sc=find_col(cash_plot,sellc)
        if bc and sc:fig.add_trace(go.Bar(name=label,x=cash_plot.iloc[:,0],y=cash_plot[bc]-cash_plot[sc]))
    fig.update_layout(barmode="group",title="Daily Net Institutional Flow (₹ Cr)",template="plotly_dark",height=320)
    st.plotly_chart(fig,use_container_width=True)
else:
    fii_net=dii_net=0.0
    st.warning("Cash CSV columns not recognised. Expected FII Buy/Sell and DII Buy/Sell columns.")

st.divider();st.subheader("Participant-wise Index Futures Positioning")
pname=find_col(participant,["participant","client type","client"])
longcol=find_col(participant,["index futures long","future index long","futures long"])
shortcol=find_col(participant,["index futures short","future index short","futures short"])
if pname and longcol and shortcol:
    p=participant.copy()
    p[longcol]=pd.to_numeric(p[longcol].astype(str).str.replace(",",""),errors="coerce")
    p[shortcol]=pd.to_numeric(p[shortcol].astype(str).str.replace(",",""),errors="coerce")
    p["Net Futures"]=p[longcol]-p[shortcol]
    p["Long/Short"]=np.where(p[shortcol]>0,p[longcol]/p[shortcol],np.nan)
    left,right=st.columns([1.2,1])
    with left:
        f2=go.Figure();f2.add_trace(go.Bar(name="Long",x=p[pname],y=p[longcol]));f2.add_trace(go.Bar(name="Short",x=p[pname],y=p[shortcol]))
        f2.update_layout(barmode="group",title="Index Futures Long vs Short",template="plotly_dark",height=330)
        st.plotly_chart(f2,use_container_width=True)
    with right:st.dataframe(p[[pname,longcol,shortcol,"Net Futures","Long/Short"]],use_container_width=True,hide_index=True)
else:
    st.warning("Participant OI columns not recognised.")

st.subheader("Institutional Market Bias")
bias_inputs=[]
if fii_net is not None:bias_inputs.append(1 if fii_net>0 else -1 if fii_net<0 else 0)
if dii_net is not None:bias_inputs.append(1 if dii_net>0 else -1 if dii_net<0 else 0)
if pname and longcol and shortcol and "p" in locals():
    fr=p[p[pname].astype(str).str.upper().str.contains("FII|FPI",regex=True)]
    if not fr.empty:bias_inputs.append(1 if float(fr["Net Futures"].iloc[0])>0 else -1 if float(fr["Net Futures"].iloc[0])<0 else 0)
score=sum(bias_inputs)
if score>=2:st.markdown("### 🟢 Bullish — institutional inputs lean positive")
elif score<=-2:st.markdown("### 🔴 Bearish — institutional inputs lean negative")
else:st.markdown("### 🟡 Mixed / Neutral — wait for price confirmation")

# ---------- Price technicals: VWAP + EMA 20/50 ----------
st.divider();st.header("Price Action — VWAP + EMA 20/50")
st.caption("5-minute setup के लिए 5-minute OHLCV CSV upload करें. Sample data simulated है और live NIFTY price नहीं है.")
price_file=st.file_uploader("Upload NIFTY / BANK NIFTY OHLCV CSV",type=["csv"],key="price_ohlcv")
if price_file is None:
    st.info("Technical indicator देखने के लिए Angel One से 5-minute candle CSV export करके यहाँ upload करें. Required columns: Date, Open, High, Low, Close, Volume.")
else:
    try:
        raw=pd.read_csv(price_file)
        lookup={str(c).strip().lower().replace(" ","").replace("_",""):c for c in raw.columns}
        aliases={"Date":["date","datetime","timestamp","time"],"Open":["open","o"],"High":["high","h"],"Low":["low","l"],"Close":["close","ltp","last","price","c"],"Volume":["volume","vol","v"]}
        rename={}
        for target,names in aliases.items():
            for nm in names:
                if nm in lookup:rename[lookup[nm]]=target;break
        q=raw.rename(columns=rename).copy()
        missing=[x for x in ["Open","High","Low","Close"] if x not in q.columns]
        if missing:raise ValueError("Required columns missing: Open, High, Low, Close")
        if "Date" not in q.columns:q["Date"]=np.arange(len(q))
        else:q["Date"]=pd.to_datetime(q["Date"],errors="coerce")
        if "Volume" not in q.columns:q["Volume"]=0
        for col in ["Open","High","Low","Close","Volume"]:q[col]=pd.to_numeric(q[col].astype(str).str.replace(",",""),errors="coerce")
        q=q.dropna(subset=["Open","High","Low","Close"]).sort_values("Date").reset_index(drop=True)
        if len(q)<50:raise ValueError("Please upload at least 50 valid candles for EMA 50.")
        q["EMA20"]=q["Close"].ewm(span=20,adjust=False).mean()
        q["EMA50"]=q["Close"].ewm(span=50,adjust=False).mean()
        typical=(q["High"]+q["Low"]+q["Close"])/3
        q["VWAP"]=(typical*q["Volume"]).cumsum()/q["Volume"].replace(0,np.nan).cumsum()
        q["VWAP"]=q["VWAP"].fillna(typical.expanding().mean())
        prev_close=q["Close"].shift(1)
        tr=pd.concat([q["High"]-q["Low"],(q["High"]-prev_close).abs(),(q["Low"]-prev_close).abs()],axis=1).max(axis=1)
        q["ATR14"]=tr.ewm(alpha=1/14,adjust=False).mean()
        delta=q["Close"].diff();gain=delta.clip(lower=0).ewm(alpha=1/14,adjust=False).mean();loss=(-delta.clip(upper=0)).ewm(alpha=1/14,adjust=False).mean()
        q["RSI14"]=(100-100/(1+gain/loss.replace(0,np.nan))).fillna(50)
        e12=q["Close"].ewm(span=12,adjust=False).mean();e26=q["Close"].ewm(span=26,adjust=False).mean()
        q["MACD"]=e12-e26;q["MACD_Signal"]=q["MACD"].ewm(span=9,adjust=False).mean()
        last=q.iloc[-1]
        buy=(last.Close>last.VWAP and last.EMA20>last.EMA50 and last.Close>last.EMA20 and last.RSI14>50 and last.MACD>last.MACD_Signal)
        sell=(last.Close<last.VWAP and last.EMA20<last.EMA50 and last.Close<last.EMA20 and last.RSI14<50 and last.MACD<last.MACD_Signal)
        c1,c2,c3,c4=st.columns(4)
        c1.metric("Last Close",f"{last.Close:,.2f}")
        c2.metric("VWAP",f"{last.VWAP:,.2f}","Above" if last.Close>last.VWAP else "Below")
        c3.metric("EMA 20",f"{last.EMA20:,.2f}")
        c4.metric("EMA 50",f"{last.EMA50:,.2f}")
        chart=go.Figure();chart.add_trace(go.Candlestick(x=q.Date,open=q.Open,high=q.High,low=q.Low,close=q.Close,name="Price"))
        for col in ["VWAP","EMA20","EMA50"]:chart.add_trace(go.Scatter(x=q.Date,y=q[col],mode="lines",name=col))
        chart.update_layout(template="plotly_dark",height=480,xaxis_rangeslider_visible=False,legend=dict(orientation="h"))
        st.plotly_chart(chart,use_container_width=True)
        if buy or sell:
            direction="BUY" if buy else "SELL";entry=float(last.Close);risk=max(float(last.ATR14)*1.5,0.05)
            sl=entry-risk if buy else entry+risk;t1=entry+risk if buy else entry-risk;t2=entry+2*risk if buy else entry-2*risk
            st.markdown("### 🟢 BUY Setup" if buy else "### 🔴 SELL Setup")
            x1,x2,x3,x4=st.columns(4);x1.metric("Entry reference",f"{entry:,.2f}");x2.metric("Stop Loss",f"{sl:,.2f}");x3.metric("Target 1 (1R)",f"{t1:,.2f}");x4.metric("Target 2 (2R)",f"{t2:,.2f}")
        else:st.markdown("### 🟡 WAIT — no fully confirmed setup")
        st.caption(f"RSI: {last.RSI14:.1f} | MACD: {'Bullish' if last.MACD>last.MACD_Signal else 'Bearish'} | Candle count: {len(q)}")
        st.warning("Signal केवल uploaded candle data पर आधारित है. 5-minute CSV हो तभी इसे 5-minute setup समझें. VWAP dataset के शुरू से calculate हुआ है; intraday file को session start से रखें. यह guaranteed trade call नहीं है.")
        st.download_button("Download indicator CSV",q.to_csv(index=False).encode("utf-8"),"nifty_pro_indicators.csv","text/csv")
    except Exception as e:st.error(f"OHLCV CSV error: {e}")

with st.expander("Data notes & safe use"):
    st.write("""
    - Sample FII/DII and participant data are illustrative only, not live market data.
    - NSE participant OI reports show participant categories, not individual institution trades.
    - FII/DII cash activity and F&O participant positioning are different datasets.
    - VWAP and EMA indicators use the uploaded OHLCV candles; no Angel One live API is connected yet.
    - ATR-based stop and targets are reference calculations, not guaranteed risk limits.
    - This dashboard does not place orders. Verify data and manage risk before any trade.
    """)
st.download_button("Download current cash table (CSV)",cash.to_csv(index=False).encode("utf-8"),"institutional_cash.csv","text/csv")
st.download_button("Download participant table (CSV)",participant.to_csv(index=False).encode("utf-8"),"participant_oi.csv","text/csv")
st.caption(f"Dashboard generated • {datetime.now().strftime('%d-%m-%Y %H:%M')} • Institutional data mode: {mode}")
