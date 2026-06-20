"""
data.py
Fetches historical OHLCV (Open-High-Low-Close-Volume) price data for a stock.
"""

import pandas as pd
import yfinance as yf


def fetch_data(ticker: str, start: str, end: str) -> pd.DataFrame:
    """
    Download historical daily price data for a ticker.

    Args:
        ticker: stock symbol, e.g. "AAPL", "RELIANCE.NS", "TCS.NS"
        start: start date "YYYY-MM-DD"
        end: end date "YYYY-MM-DD"

    Returns:
        DataFrame indexed by date with columns: Open, High, Low, Close, Volume
    """
    df = yf.download(ticker, start=start, end=end, progress=False, auto_adjust=True)

    if df.empty:
        raise ValueError(f"No data returned for ticker '{ticker}'. Check the symbol or date range.")

    # yfinance sometimes returns multi-index columns (e.g. when grouping) — flatten if so
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
    return df
