"""
app.py
Streamlit dashboard: pick a ticker + strategy + parameters, see how it
would have performed historically vs simply buying and holding.

Run with:  streamlit run app.py
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from src.data import fetch_data
from src.strategies import sma_crossover_signals, rsi_meanreversion_signals, bollinger_band_signals
from src.backtest import run_backtest
from src.metrics import summary_table

st.set_page_config(page_title="Algo Trading Backtester", layout="wide")
st.title("📈 Algorithmic Trading Backtester & Risk Dashboard")
st.caption("Backtest rule-based strategies against historical data. Educational use only — not investment advice.")

# ---------- Sidebar controls ----------
st.sidebar.header("Configuration")

ticker = st.sidebar.text_input("Ticker symbol", value="AAPL", help="e.g. AAPL, MSFT, TCS.NS, RELIANCE.NS")
col1, col2 = st.sidebar.columns(2)
start_date = col1.date_input("Start date", pd.to_datetime("2019-01-01"))
end_date = col2.date_input("End date", pd.to_datetime("2024-12-31"))

strategy_name = st.sidebar.selectbox(
    "Strategy",
    ["SMA Crossover", "RSI Mean Reversion", "Bollinger Bands"]
)

initial_capital = st.sidebar.number_input("Initial capital ($)", value=100_000, step=10_000)
risk_free_rate = st.sidebar.slider("Risk-free rate (annual, for Sharpe)", 0.0, 0.10, 0.02, 0.005)

st.sidebar.markdown("---")
if strategy_name == "SMA Crossover":
    short_window = st.sidebar.slider("Short SMA window", 5, 50, 20)
    long_window = st.sidebar.slider("Long SMA window", 20, 200, 50)
elif strategy_name == "RSI Mean Reversion":
    rsi_period = st.sidebar.slider("RSI period", 5, 30, 14)
    rsi_lower = st.sidebar.slider("Oversold threshold", 10, 40, 30)
    rsi_upper = st.sidebar.slider("Overbought threshold", 60, 90, 70)
elif strategy_name == "Bollinger Bands":
    bb_window = st.sidebar.slider("BB window", 10, 50, 20)
    bb_std = st.sidebar.slider("Std dev multiplier", 1.0, 3.0, 2.0, 0.5)

run_button = st.sidebar.button("Run Backtest", type="primary")

# ---------- Main panel ----------
if run_button:
    try:
        with st.spinner(f"Fetching data for {ticker}..."):
            df = fetch_data(ticker, str(start_date), str(end_date))

        # Generate signal based on selected strategy
        if strategy_name == "SMA Crossover":
            signal = sma_crossover_signals(df, short_window, long_window)
        elif strategy_name == "RSI Mean Reversion":
            signal = rsi_meanreversion_signals(df, rsi_period, rsi_lower, rsi_upper)
        else:
            signal, lower_band, upper_band, mid_band = bollinger_band_signals(df, bb_window, bb_std)

        result = run_backtest(df, signal, initial_capital=initial_capital)
        metrics = summary_table(result["equity_curve"], result["daily_returns"], risk_free_rate)
        bh_metrics = summary_table(result["buy_hold_curve"], result["buy_hold_returns"], risk_free_rate)

        # ---- Metrics row ----
        st.subheader("Performance Summary")
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("CAGR", f"{metrics['CAGR']*100:.2f}%", f"{(metrics['CAGR']-bh_metrics['CAGR'])*100:+.2f}% vs B&H")
        m2.metric("Sharpe Ratio", f"{metrics['Sharpe Ratio']:.2f}")
        m3.metric("Max Drawdown", f"{metrics['Max Drawdown']*100:.2f}%")
        m4.metric("Annual Volatility", f"{metrics['Annual Volatility']*100:.2f}%")
        m5.metric("95% Daily VaR", f"{metrics['95% Daily VaR']*100:.2f}%")
        st.caption(f"Total trades executed: {result['trades_count']} | Total return: {metrics['Total Return']*100:.2f}% "
                   f"(Buy & Hold: {bh_metrics['Total Return']*100:.2f}%)")

        # ---- Equity curve chart ----
        st.subheader("Equity Curve: Strategy vs Buy & Hold")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=result["equity_curve"].index, y=result["equity_curve"],
                                  name=strategy_name, line=dict(color="#2563eb", width=2)))
        fig.add_trace(go.Scatter(x=result["buy_hold_curve"].index, y=result["buy_hold_curve"],
                                  name="Buy & Hold", line=dict(color="#94a3b8", width=2, dash="dot")))
        fig.update_layout(height=450, yaxis_title="Portfolio Value ($)", xaxis_title="Date",
                           legend=dict(orientation="h", yanchor="bottom", y=1.02))
        st.plotly_chart(fig, use_container_width=True)

        # ---- Drawdown chart ----
        st.subheader("Drawdown Over Time")
        running_max = result["equity_curve"].cummax()
        drawdown_series = (result["equity_curve"] - running_max) / running_max
        fig_dd = go.Figure()
        fig_dd.add_trace(go.Scatter(x=drawdown_series.index, y=drawdown_series * 100,
                                     fill="tozeroy", line=dict(color="#dc2626"), name="Drawdown %"))
        fig_dd.update_layout(height=250, yaxis_title="Drawdown (%)", xaxis_title="Date")
        st.plotly_chart(fig_dd, use_container_width=True)

        # ---- Price chart with signals ----
        st.subheader("Price Chart with Position")
        fig_price = go.Figure()
        fig_price.add_trace(go.Scatter(x=df.index, y=df["Close"], name="Close Price", line=dict(color="#0f172a")))
        if strategy_name == "Bollinger Bands":
            fig_price.add_trace(go.Scatter(x=df.index, y=upper_band, name="Upper Band", line=dict(color="#94a3b8", dash="dot")))
            fig_price.add_trace(go.Scatter(x=df.index, y=lower_band, name="Lower Band", line=dict(color="#94a3b8", dash="dot")))
        in_position = df.index[signal == 1]
        fig_price.add_trace(go.Scatter(x=in_position, y=df.loc[in_position, "Close"], mode="markers",
                                        name="In Position", marker=dict(color="#16a34a", size=4)))
        fig_price.update_layout(height=400, yaxis_title="Price", xaxis_title="Date")
        st.plotly_chart(fig_price, use_container_width=True)

        with st.expander("What do these metrics mean? (cheat sheet for interviews)"):
            st.markdown("""
- **CAGR**: the smoothed annual growth rate of your portfolio over the period.
- **Sharpe Ratio**: return earned per unit of risk taken. Above 1 is decent, above 2 is strong.
- **Max Drawdown**: the worst peak-to-trough loss an investor would have experienced — key for risk tolerance.
- **Annual Volatility**: how much the portfolio value swings around, annualized.
- **95% Daily VaR**: on the worst 5% of days, expect to lose at least this fraction of the portfolio.
- **Look-ahead bias**: this backtest shifts signals by one day so you never trade on information you couldn't have had yet — a common rookie mistake to mention you avoided.
            """)

    except Exception as e:
        st.error(f"Something went wrong: {e}")
else:
    st.info("Set your parameters in the sidebar and click **Run Backtest** to get started.")
