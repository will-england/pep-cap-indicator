"""VIX, S&P 500 and Nasdaq 100 index levels from Yahoo Finance."""
import pandas as pd
import yfinance as yf


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
    return df.dropna(how="all")


def fetch_vix(start: str) -> pd.DataFrame:
    """Daily OHLC for ^VIX."""
    df = yf.download("^VIX", start=start, interval="1d", auto_adjust=False, progress=False)
    df = _clean(df)
    if df.empty:
        raise RuntimeError("No VIX data returned from Yahoo")
    return df[["High", "Close"]]


def fetch_index(symbol: str, start: str) -> pd.Series:
    """Daily closes for an index (price only, no dividends)."""
    df = yf.download(symbol, start=start, interval="1d", auto_adjust=False, progress=False)
    df = _clean(df)
    if df.empty:
        raise RuntimeError(f"No {symbol} data returned from Yahoo")
    return df["Close"].dropna()


def fetch_spx(start: str) -> pd.Series:
    return fetch_index("^GSPC", start)


def fetch_ndx(start: str) -> pd.Series:
    return fetch_index("^NDX", start)


def ma_distance(close: pd.Series, window: int = 200) -> pd.Series:
    """% distance of each close from its `window`-day simple moving average."""
    ma = close.rolling(window, min_periods=window).mean()
    return (close / ma - 1) * 100
