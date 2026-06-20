"""
strategies.py
Each function takes a price DataFrame and returns a 'signal' Series:
    1  -> be long (hold the stock)
    0  -> be flat (hold cash)

Signals are LAGGED by one day in backtest.py to avoid look-ahead bias
(you can only act on yesterday's close, not today's).
"""

import pandas as pd
import numpy as np


def sma_crossover_signals(df: pd.DataFrame, short_window: int = 20, long_window: int = 50) -> pd.Series:
    """
    Classic trend-following strategy.
    Go long when the short-term moving average is ABOVE the long-term moving average
    (the trend is up). Go flat when it crosses below.
    """
    short_ma = df["Close"].rolling(window=short_window).mean()
    long_ma = df["Close"].rolling(window=long_window).mean()

    signal = pd.Series(0, index=df.index)
    signal[short_ma > long_ma] = 1
    return signal


def compute_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
    """Relative Strength Index (0-100). >70 = overbought, <30 = oversold."""
    delta = prices.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50)  # neutral fill for the warm-up period


def rsi_meanreversion_signals(df: pd.DataFrame, period: int = 14, lower: int = 30, upper: int = 70) -> pd.Series:
    """
    Mean-reversion strategy.
    Buy when RSI dips below 'lower' (oversold, expect bounce-back).
    Exit when RSI rises above 'upper' (overbought, expect pullback).
    """
    rsi = compute_rsi(df["Close"], period)

    signal = pd.Series(0, index=df.index)
    position = 0
    for i in range(len(df)):
        if position == 0 and rsi.iloc[i] < lower:
            position = 1
        elif position == 1 and rsi.iloc[i] > upper:
            position = 0
        signal.iloc[i] = position
    return signal


def bollinger_band_signals(df: pd.DataFrame, window: int = 20, num_std: float = 2.0) -> pd.Series:
    """
    Mean-reversion strategy using Bollinger Bands.
    Buy when price touches/crosses below the lower band (cheap relative to recent volatility).
    Exit when price crosses back above the middle band (the moving average).
    """
    mid = df["Close"].rolling(window=window).mean()
    std = df["Close"].rolling(window=window).std()
    lower_band = mid - num_std * std
    upper_band = mid + num_std * std

    signal = pd.Series(0, index=df.index)
    position = 0
    for i in range(len(df)):
        price = df["Close"].iloc[i]
        if position == 0 and price < lower_band.iloc[i]:
            position = 1
        elif position == 1 and price > mid.iloc[i]:
            position = 0
        signal.iloc[i] = position
    return signal, lower_band, upper_band, mid
