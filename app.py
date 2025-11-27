# app.py
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(page_title="Stock Sentiment Dashboard", layout="wide")

# -------------------------
# Helpers: data generation
# -------------------------
def generate_analysis_data(stock: str, period: str):
    rng = np.random.default_rng()  # use numpy RNG
    base_price = 2000 + rng.random() * 1000
    days = 30 if period == "1mo" else 90 if period == "3mo" else 180

    price_rows = []
    sentiment_rows = []
    volatility_rows = []

    today = datetime.now().date()
    for i in range(days):
        date = today - timedelta(days=(days - i - 1))
        # sentiment range roughly -0.3..+0.5 (same idea as your JS function)
        sentiment = np.sin(i / 10) * 0.3 + (rng.random() * 0.4) - 0.2
        volatility = abs(np.sin(i / 5)) * 15 + (rng.random() * 10)
        price = base_price + np.sin(i / 8) * 200 + (rng.random() - 0.5) * 100

        price_rows.append({
            "date": date,
            "price": float(f"{price:.2f}"),
            "sentiment": float(f"{sentiment:.3f}")
        })

        # convert sentiment to positive/negative percentage approximations
        positive = max(0.0, sentiment * 100)
        negative = max(0.0, -sentiment * 100)
        neutral = 50.0 + rng.random() * 20.0

        sentiment_rows.append({
            "date": date,
            "positive": positive,
            "negative": negative,
            "neutral": neutral
        })

        volatility_rows.append({
            "date": date,
            "volatility": float(f"{volatility:.2f}")
        })

    price_df = pd.DataFrame(price_rows)
    sentiment_df = pd.DataFrame(sentiment_rows)
    volatility_df = pd.DataFrame(volatility_rows)

    current_sentiment = float(price_df.iloc[-1]["sentiment"])
    avg_volatility = volatility_df["volatility"].astype(float).mean()
    price_change = ((price_df.iloc[-1]["price"] - price_df.iloc[0]["price"]) / price_df.iloc[0]["price"]) * 100

    if avg_volatility > 15 and current_sentiment < -0.1:
        crash_risk = "HIGH"
    elif avg_volatility > 10 or current_sentiment < 0:
        crash_risk = "MEDIUM"
    else:
        crash_risk = "LOW"

    if (current_sentiment > 0.1) and (avg_volatility < 12):
        recommendation = "BUY"
    elif (current_sentiment < -0.1) or (avg_volatility > 15):
        recommendation = "SELL"
    else:
        recommendation = "HOLD"

    metrics = {
        "currentPrice": price_df.iloc[-1]["price"],
        "priceChange": round(price_change, 2),
        "sentimentScore": round(current_sentiment * 100, 2),
        "volatility": round(avg_volatility, 2),
        "crashRisk": crash_risk,
        "recommendation": recommendation
    }

    # For charts we trim sentiment bars to last 30 days (like your React code)
    sentiment_trim = sentiment_df.tail(30).reset_index(drop=True)

    return {
        "price_df": price_df,
        "sentiment_df": sentiment_trim,
        "volatility_df": volatility_df,
        "metrics": metrics
    }


# -------------------------
# UI: header + controls
# -------------------------
st.markdown("<h1 style='display:flex;align-items:center;gap:10px'>📈 Stock Market Sentiment Dashboard</h1>", unsafe_allow_html=True)

with st.sidebar:
    st.header("Controls")
    nifty_fifty = [
        ("RELIANCE.NS", "Reliance Industries"),
        ("TCS.NS", "TCS"),
        ("HDFCBANK.NS", "HDFC Bank"),
        ("INFY.NS", "Infosys"),
        ("ICICIBANK.NS", "ICICI Bank"),
        ("HINDUNILVR.NS", "Hindustan Unilever"),
        ("ITC.NS", "ITC"),
        ("SBIN.NS", "State Bank of India"),
        ("BHARTIARTL.NS", "Bharti Airtel"),
        ("KOTAKBANK.NS", "Kotak Mahindra Bank"),
    ]
    stock_map = {label: sym for sym, label in nifty_fifty}
    stock_labels = list(stock_map.keys())
    selected_label = st.selectbox("Select Stock", stock_labels, index=0)
    selected_stock = stock_map[selected_label]

    timeframe = st.selectbox("Timeframe", ["1mo", "3mo", "6mo"], index=0)

    if st.button("Analyze"):
        st.session_state["analyze_now"] = True
    # allow auto analyze on selection change
    if "analyze_now" not in st.session_state:
        st.session_state["analyze_now"] = True  # initial run


# perform generation
if st.session_state.get("analyze_now", False):
    with st.spinner("Analyzing stock data and sentiment..."):
        data = generate_analysis_data(selected_stock, timeframe)
    st.session_state["last_data"] = data
    st.session_state["analyze_now"] = False
else:
    data = st.session_state.get("last_data")
    if data is None:
        data = generate_analysis_data(selected_stock, timeframe)
        st.session_state["last_data"] = data

metrics = data["metrics"]
price_df = data["price_df"]
sentiment_df = data["sentiment_df"]
volatility_df = data["volatility_df"]

# -------------------------
# Metrics cards
# -------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Current Price", f"₹{metrics['currentPrice']:.2f}", delta=f"{metrics['priceChange']}%")
col2.metric("Sentiment Score", f"{metrics['sentimentScore']}", delta=None)
col3.metric("Volatility (avg %)", f"{metrics['volatility']}%", delta=None)
col4.metric("Crash Risk", metrics["crashRisk"], delta=f"Recommendation: {metrics['recommendation']}")

# Alert banner
if metrics["crashRisk"] == "HIGH":
    st.error("⚠️ High Crash Risk Detected — High volatility combined with negative sentiment suggests increased risk. Consider defensive positions.")

st.markdown("---")

# -------------------------
# Charts grid
# -------------------------
# Price + Sentiment (area + line with dual y axis)
fig_price = go.Figure()
fig_price.add_trace(go.Scatter(
    x=price_df["date"],
    y=price_df["price"],
    mode="lines",
    name="Price (₹)",
    line=dict(color="#3b82f6"),
    fill="tozeroy",
    yaxis="y1"
))
fig_price.add_trace(go.Scatter(
    x=price_df["date"],
    y=price_df["sentiment"],
    mode="lines",
    name="Sentiment",
    line=dict(color="#f59e0b", width=2),
    yaxis="y2"
))

fig_price.update_layout(
    title="Price & Sentiment Trend",
    xaxis=dict(title="Date"),
    yaxis=dict(title="Price (₹)", side="left", showgrid=False),
    yaxis2=dict(title="Sentiment", overlaying="y", side="right", showgrid=False, rangemode="tozero"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    margin=dict(t=50, b=20, l=40, r=40),
    height=370
)

# Sentiment stacked bar chart (last 30 days)
sent_fig = px.bar(
    sentiment_df,
    x="date",
    y=["positive", "neutral", "negative"],
    labels={"value": "Percentage", "date": "Date"},
    title="Sentiment Analysis (Last 30 Days)"
)
sent_fig.update_layout(barmode="stack", height=370, legend=dict(orientation="h", y=1.02, x=0.01))

# Volatility line
vol_fig = px.line(volatility_df, x="date", y="volatility", title="Volatility Index", labels={"volatility": "Volatility %"})
vol_fig.update_traces(line=dict(width=2))
vol_fig.update_layout(height=370)

# place charts in two-column layout
left_col, right_col = st.columns((1, 1))
with left_col:
    st.plotly_chart(fig_price, use_container_width=True)
with right_col:
    st.plotly_chart(sent_fig, use_container_width=True)

st.plotly_chart(vol_fig, use_container_width=True)

st.markdown("---")

# -------------------------
# Insights text (similar to your React component)
# -------------------------
st.subheader("Key Insights & Recommendations")

sent_label = "positive" if metrics["sentimentScore"] > 0 else "negative"
vol_level = "high" if metrics["volatility"] > 15 else "moderate" if metrics["volatility"] > 10 else "low"

st.write(f"**Sentiment Analysis:** Current sentiment score is **{metrics['sentimentScore']}**, indicating **{sent_label}** market sentiment based on simulated news and social-media signals.")
st.write(f"**Volatility Assessment:** Average volatility of **{metrics['volatility']}%** suggests **{vol_level}** market risk.")
st.write(f"**Trading Recommendation:** Based on sentiment trends and volatility indicators, the system recommends **{metrics['recommendation']}** for this stock.")

# final small footer
st.write("---")
st.caption("This dashboard uses simulated sentiment & price data for demo purposes. Replace data generation with real APIs (Yahoo Finance, news/sentiment APIs) for production use.")
