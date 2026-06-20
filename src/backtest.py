"""
backtest.py
The engine that turns a strategy's signal series into an equity curve,
and compares it against a simple Buy & Hold baseline.
"""

import pandas as pd


def run_backtest(df: pd.DataFrame, signal: pd.Series, initial_capital: float = 100_000.0,
                  transaction_cost_bps: float = 5.0) -> dict:
    """
    Args:
        df: price DataFrame with a 'Close' column
        signal: Series of 1 (long) / 0 (flat), same index as df
        initial_capital: starting portfolio value
        transaction_cost_bps: cost per trade in basis points (5 bps = 0.05%), applied
                               whenever the position changes, to keep results realistic.

    Returns:
        dict with: equity_curve, buy_hold_curve, daily_returns, trades_count
    """
    daily_returns = df["Close"].pct_change().fillna(0)

    # Shift signal by 1 day: you can only trade on TODAY based on YESTERDAY's signal.
    # This is the single most important line to prevent look-ahead bias.
    position = signal.shift(1).fillna(0)

    # Transaction costs: charged whenever position changes (entry or exit)
    position_change = position.diff().abs().fillna(0)
    cost = position_change * (transaction_cost_bps / 10_000)

    strategy_returns = (position * daily_returns) - cost
    equity_curve = (1 + strategy_returns).cumprod() * initial_capital

    buy_hold_curve = (1 + daily_returns).cumprod() * initial_capital

    return {
        "equity_curve": equity_curve,
        "buy_hold_curve": buy_hold_curve,
        "daily_returns": strategy_returns,
        "buy_hold_returns": daily_returns,
        "trades_count": int(position_change.sum()),
    }
