
import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime, timezone

st.set_page_config(
    page_title="BBTC AI Analyzer",
    page_icon="₿",
    layout="centered"
)

st.title("₿ BBTC AI Analyzer")
st.subheader("Quotex 1-Minute Market Observer")

st.caption("BTC/USD • Experimental AI-style market analysis")

@st.cache_data(ttl=30)
def get_btc_data():
    df = yf.download(
        "BTC-USD",
        period="1d",
        interval="1m",
        progress=False
    )

    if df.empty:
        return pd.DataFrame()

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.dropna(subset=["Close"]).copy()
    df["EMA 9"] = df["Close"].ewm(span=9, adjust=False).mean()
    df["EMA 21"] = df["Close"].ewm(span=21, adjust=False).mean()

    return df

if st.button("🔄 REFRESH BTC", use_container_width=True):
    st.cache_data.clear()

try:
    df = get_btc_data()

    if df.empty or len(df) < 22:
        st.warning("BTC data is not available. Please refresh.")
    else:
        latest = df.iloc[-1]
        previous = df.iloc[-2]

        price = float(latest["Close"])
        ema9 = float(latest["EMA 9"])
        ema21 = float(latest["EMA 21"])

        if ema9 > ema21 and price > ema9 and ema9 > float(previous["EMA 9"]):
            signal = "CALL"
            color = "green"
            trend = "UP TREND"
        elif ema9 < ema21 and price < ema9 and ema9 < float(previous["EMA 9"]):
            signal = "PUT"
            color = "red"
            trend = "DOWN TREND"
        else:
            signal = "WAIT"
            color = "orange"
            trend = "SIDEWAYS / UNCLEAR"

        st.divider()
        st.subheader("BTC Market Data")

        c1, c2 = st.columns(2)
        c1.metric("BTC Price", f"${price:,.2f}")
        c2.metric("EMA 9", f"${ema9:,.2f}")

        st.metric("EMA 21", f"${ema21:,.2f}")

        st.divider()
        st.subheader("Market Trend")
        st.markdown(f"### :{color}[{trend}]")

        st.subheader("1-Minute Analysis Signal")

        if signal == "CALL":
            st.success("🟢 CALL")
        elif signal == "PUT":
            st.error("🔴 PUT")
        else:
            st.warning("🟠 WAIT")

        st.caption(
            "Last BTC candle: "
            + str(df.index[-1])
        )

        st.subheader("BTC Price Chart")
        st.line_chart(df[["Close", "EMA 9", "EMA 21"]])

        st.caption(
            "Data source: Yahoo Finance | "
            "Last checked: "
            + datetime.now().strftime("%H:%M:%S")
        )

except Exception as e:
    st.error("Could not load BTC data.")
    st.caption(str(e))

st.divider()
st.warning(
    "Experimental analysis only. "
    "Signals are not guaranteed and are not financial advice. "
    "This app does not connect to Quotex or execute trades."
)
