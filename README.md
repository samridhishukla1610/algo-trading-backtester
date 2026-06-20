# Algorithmic Trading Backtester & Risk Dashboard

Backtests rule-based trading strategies against historical stock data and compares
them to a simple Buy & Hold baseline, with proper risk metrics (Sharpe ratio,
max drawdown, VaR) — not just raw profit/loss.

## Why this project

Built to demonstrate skills relevant to quant/trading and risk-analytics roles:
correctly avoiding look-ahead bias, computing standard risk metrics, and
presenting results through an interactive dashboard.

## Setup

```bash
git clone <your-repo-url>
cd trading-backtester
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL Streamlit prints (usually `http://localhost:8501`).

## Project structure

```
trading-backtester/
├── app.py                 # Streamlit dashboard (entry point)
├── requirements.txt
└── src/
    ├── data.py             # fetches historical OHLCV data via yfinance
    ├── strategies.py       # SMA Crossover, RSI Mean Reversion, Bollinger Bands
    ├── backtest.py         # converts signals -> equity curve, handles transaction costs
    └── metrics.py          # CAGR, Sharpe, Max Drawdown, Volatility, VaR
```

## Strategies implemented

1. **SMA Crossover** — trend-following: long when short-term average > long-term average.
2. **RSI Mean Reversion** — buy oversold (RSI < 30), exit overbought (RSI > 70).
3. **Bollinger Bands** — buy when price dips below the lower band, exit at the mean.

## Key design decisions worth mentioning in an interview

- **No look-ahead bias**: signals are shifted by one day before being applied —
  you can only trade on yesterday's signal, never today's close.
- **Transaction costs included**: every position change incurs a small cost (bps),
  so results aren't artificially inflated by frequent free trading.
- **Risk-adjusted comparison**: a strategy that "wins" on raw return but has a much
  worse Sharpe ratio or drawdown than Buy & Hold is not actually a better strategy —
  the dashboard surfaces this directly.

## Possible extensions (good "what I'd do next" answers)

- Add a logistic regression / XGBoost model predicting next-day direction using
  technical indicators as features, and compare its Sharpe ratio to the rule-based strategies.
- Walk-forward / out-of-sample validation instead of a single backtest window.
- Position sizing based on volatility (e.g. risk parity) instead of all-in/all-out.
- Multi-asset portfolio backtesting instead of single ticker.

## Disclaimer

Educational project only. Not investment advice. Past backtested performance
does not guarantee future results.
