# 📊 Stock Market Sentiment Analysis Dashboard  
### Real-Time Price + News/Twitter Sentiment + ML-Based Scoring

This project is a **Streamlit-based Stock Market Sentiment Dashboard** that analyzes:

- 📈 **Real-time stock price data** (Yahoo Finance API)  
- 📰 **News sentiment** (Google News / APIs)  
- 🐦 **Twitter sentiment** (SNScrape or Twitter API)  
- 🤖 **Machine-learning based sentiment scoring** (TextBlob / VADER / Custom ML Model)  
- 📉 **Volatility, trends, risk score & buy/sell recommendation**

The dashboard visualizes everything using **Plotly** charts and produces human-like insights.

---

## 🚀 Features

### ✔ **1. Real Stock Market Data (Yahoo Finance API)**
- Fetches open, close, high, low prices  
- Calculates volatility, % change, trends  
- Supports any NSE/BSE/US stock symbol  

---

### ✔ **2. Real News Sentiment Analysis**  
- Fetches recent news headlines  
- Uses ML sentiment scoring  
- Aggregates into **positive/neutral/negative** buckets  

---

### ✔ **3. Twitter Sentiment (SNScrape)**  
- Scrapes latest tweets mentioning the stock  
- Performs ML-based polarity scoring  
- Computes daily sentiment trend

---

### ✔ **4. Machine Learning Based Sentiment Scoring**  
Supports multiple NLP models:  
- TextBlob  
- VADER  
- Custom transformers (optional upgrade)

Each headline/tweet is scored and averaged.

---

### ✔ **5. Interactive Dashboards**
Built using **Plotly**:
- Price vs sentiment combined chart  
- Sentiment stacked bar chart  
- Volatility trends  
- Risk prediction (LOW / MED / HIGH)

---

### ✔ **6. Automated Insights**
Generates:  
- Market mood  
- Volatility interpretation  
- Buy / Sell / Hold recommendation  
- Risk flags (crash probability)

---

## 🛠️ Installation

### 1️⃣ Clone the repository
```bash
git clone https://github.com/ananya1510/sentimental_analysis_stockdata.git
cd sentimental_analysis_stockdata
