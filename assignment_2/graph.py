"""LangGraph workflow for an educational end-of-day stock report."""
from datetime import date, timedelta
import re
from typing import TypedDict

import pandas as pd
import yfinance as yf
from langgraph.graph import StateGraph, START, END


class StockState(TypedDict, total=False):
    ticker: str
    closes: pd.Series
    sma10: float
    sma20: float
    rsi14: float
    signal: str
    reason: str
    report: str


def fetch_prices(state):
    ticker = (state.get("ticker") or "").strip().upper()
    if not re.fullmatch(r"[A-Z0-9]+(?:[.-][A-Z0-9]+)*", ticker) or len(ticker) > 20:
        raise ValueError("Enter one ticker such as AAPL or BRK-B.")
    end = date.today() + timedelta(days=1)  # yfinance excludes the end date
    try:
        prices = yf.Ticker(ticker).history(
            start=end - timedelta(days=60), end=end, interval="1d",
            auto_adjust=True, timeout=12, raise_errors=True,
        )
    except Exception as exc:
        # yfinance may raise provider, HTTP or parsing exceptions.
        raise RuntimeError(f"Could not retrieve {ticker}. Check the symbol or retry later.") from exc
    if prices is None or prices.empty or "Close" not in prices:
        raise ValueError(f"No closing prices for {ticker}. Check the ticker.")
    series = pd.to_numeric(prices["Close"], errors="coerce").dropna().sort_index()
    series = series[~series.index.duplicated(keep="last")]
    if not series.between(0, float("inf"), inclusive="neither").all():
        raise ValueError("Prices must be finite and positive.")
    return {"ticker": ticker, "closes": series}


def wilder_rsi(close, period=14):
    """Seed with the first period's simple averages, then smooth recursively."""
    changes = close.diff().dropna()
    if len(changes) < period:
        raise ValueError("Insufficient history for RSI.")
    gains = changes.clip(lower=0)
    losses = (-changes).clip(lower=0)
    gain = gains.iloc[:period].mean()
    loss = losses.iloc[:period].mean()
    for change in changes.iloc[period:]:
        gain = ((period - 1) * gain + max(change, 0)) / period
        loss = ((period - 1) * loss + max(-change, 0)) / period
    if gain + loss == 0:
        return 50.0  # neutral when prices are unchanged
    return float(100 * gain / (gain + loss))


def indicators(state):
    close = state["closes"]
    if len(close) < 20:
        raise ValueError("At least 20 trading sessions are required.")
    return {"sma10": float(close.tail(10).mean()), "sma20": float(close.tail(20).mean()),
            "rsi14": wilder_rsi(close)}


def recommend(state):
    short, long, rsi = state["sma10"], state["sma20"], state["rsi14"]
    if short > long and 50 < rsi < 70:
        return {"signal": "BUY", "reason": "SMA10 above SMA20 and RSI between 50 and 70."}
    if short < long and 30 < rsi < 50:
        return {"signal": "SELL", "reason": "SMA10 below SMA20 and RSI between 30 and 50."}
    return {"signal": "HOLD", "reason": "Mixed trend, neutral momentum or extreme RSI."}


def format_report(state):
    close = state["closes"]
    lines = [
        f"{state['ticker']} | 60 calendar days | {len(close)} trading sessions",
        f"Observed: {close.index[0]:%Y-%m-%d} to {close.index[-1]:%Y-%m-%d}",
        f"Last adjusted close  {close.iloc[-1]:10.2f}",
        f"SMA (10 sessions)    {state['sma10']:10.2f}",
        f"SMA (20 sessions)    {state['sma20']:10.2f}",
        f"Wilder RSI (14)      {state['rsi14']:10.2f}",
        f"Signal: {state['signal']} | {state['reason']}",
        "Educational simulation only. Figures use the ticker's quote currency.",
    ]
    return {"report": "\n".join(lines)}


builder = StateGraph(StockState)
previous = START
for node in (fetch_prices, indicators, recommend, format_report):
    builder.add_node(node.__name__, node)
    builder.add_edge(previous, node.__name__)
    previous = node.__name__
builder.add_edge(previous, END)
stock_agent = builder.compile()
