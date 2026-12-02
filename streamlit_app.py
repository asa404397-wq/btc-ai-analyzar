

import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="BBTC AI Analyzer",
    page_icon="₿",
    layout="wide"
)

st.title("₿ BBTC AI Analyzer")
st.subheader("Quotex 1-Minute Market Observer")

@st.cache_data(ttl=60)
def get_btc_data():
    df = yf.download(
        "BTC-USD",
        period="2d",
        interval="1m",
        progress=False,
        auto_adjust=False
    )

    if df.empty:
        return pd.DataFrame()

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.dropna(subset=["Close"]).copy()
    df["EMA9"] = df["Close"].ewm(span=9, adjust=False).mean()
    df["EMA21"] = df["Close"].ewm(span=21, adjust=False).mean()

    return df

if st.button("🔄 REFRESH BTC"):
    st.cache_data.clear()

try:
    df = get_btc_data()

    if df.empty or len(df) < 22:
        st.warning("Not enough BTC data. Please refresh later.")
    else:
        latest = df.iloc[-1]
        previous = df.iloc[-2]

        price = float(latest["Close"])
        ema9 = float(latest["EMA9"])
        ema21 = float(latest["EMA21"])

        if ema9 > ema21 and ema9 > float(previous["EMA9"]) and price > ema9:
            signal = "CALL"
            trend = "UP TREND"
        elif ema9 < ema21 and ema9 < float(previous["EMA9"]) and price < ema9:
            signal = "PUT"
            trend = "DOWN TREND"
        else:
            signal = "WAIT"
            trend = "SIDEWAYS / UNCLEAR"

        c1, c2, c3 = st.columns(3)
        c1.metric("BTC Price", f"${price:,.2f}")
        c2.metric("EMA 9", f"${ema9:,.2f}")
        c3.metric("EMA 21", f"${ema21:,.2f}")

        st.subheader("Market Trend")
        st.write(trend)

        st.subheader("Trading Signal")
        st.title(signal)

        st.subheader("BTC Price Chart")
        st.line_chart(df[["Close", "EMA9", "EMA21"]].tail(100))

        st.caption("Last update: " + str(datetime.now()))

except Exception as e:
    st.error("Data error: " + str(e))

st.warning(
    "Experimental analysis only. Signals are not guaranteed "
    "to be profitable. This app does not connect to Quotex "
    "or execute trades."
)
