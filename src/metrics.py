"""
metrics.py
Standard performance & risk metrics used by traders and risk teams.
These are exactly the numbers you should be ready to explain in an interview.
"""

import numpy as np
import pandas as pd

TRADING_DAYS_PER_YEAR = 252


def cagr(equity_curve: pd.Series) -> float:
    """Compound Annual Growth Rate — the smoothed yearly growth rate of the portfolio."""
    n_years = len(equity_curve) / TRADING_DAYS_PER_YEAR
    if n_years <= 0 or equity_curve.iloc[0] <= 0:
        return 0.0
    total_return = equity_curve.iloc[-1] / equity_curve.iloc[0]
    return total_return ** (1 / n_years) - 1


def annual_volatility(daily_returns: pd.Series) -> float:
    """Annualized standard deviation of daily returns — how 'bumpy' the ride is."""
    return daily_returns.std() * np.sqrt(TRADING_DAYS_PER_YEAR)


def sharpe_ratio(daily_returns: pd.Series, risk_free_rate: float = 0.0) -> float:
    """
    Risk-adjusted return: excess return per unit of volatility.
    Higher is better. >1 is considered decent, >2 is very good.
    """
    excess_daily = daily_returns - (risk_free_rate / TRADING_DAYS_PER_YEAR)
    vol = excess_daily.std()
    if vol == 0 or np.isnan(vol):
        return 0.0
    return (excess_daily.mean() / vol) * np.sqrt(TRADING_DAYS_PER_YEAR)


def max_drawdown(equity_curve: pd.Series) -> float:
    """
    Maximum peak-to-trough decline. The single number every risk manager asks for first.
    Returned as a negative fraction, e.g. -0.23 means a 23% drawdown.
    """
    running_max = equity_curve.cummax()
    drawdown = (equity_curve - running_max) / running_max
    return drawdown.min()


def historical_var(daily_returns: pd.Series, confidence: float = 0.95) -> float:
    """
    Historical Value at Risk.
    "On the worst 5% of days, you should expect to lose at least this much (as a fraction)."
    Returned as a negative number.
    """
    return np.percentile(daily_returns.dropna(), (1 - confidence) * 100)


def summary_table(equity_curve: pd.Series, daily_returns: pd.Series, risk_free_rate: float = 0.0) -> dict:
    """Bundle all metrics into one dict for easy display."""
    return {
        "CAGR": cagr(equity_curve),
        "Annual Volatility": annual_volatility(daily_returns),
        "Sharpe Ratio": sharpe_ratio(daily_returns, risk_free_rate),
        "Max Drawdown": max_drawdown(equity_curve),
        "95% Daily VaR": historical_var(daily_returns, 0.95),
        "Total Return": equity_curve.iloc[-1] / equity_curve.iloc[0] - 1,
    }
