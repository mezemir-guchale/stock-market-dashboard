"""Stock market data fetcher using yfinance.

Downloads historical OHLCV data for specified tickers
and caches locally for offline analysis.
"""

from pathlib import Path

import pandas as pd
import yfinance as yf

from src.utils.logger import get_logger

logger = get_logger(__name__)


def fetch_stock_data(
    tickers: list[str],
    period: str = "2y",
    interval: str = "1d",
) -> dict[str, pd.DataFrame]:
    """Fetch historical stock data for multiple tickers.

    Args:
        tickers: List of stock ticker symbols.
        period: Data period (e.g., '1y', '2y', '5y').
        interval: Data interval (e.g., '1d', '1wk').

    Returns:
        Dictionary mapping ticker to OHLCV DataFrame.
    """
    logger.info(f"Fetching data for {len(tickers)} tickers (period={period}, interval={interval})")
    stock_data = {}

    for ticker in tickers:
        try:
            data = yf.download(ticker, period=period, interval=interval, progress=False)
            if data.empty:
                logger.warning(f"No data returned for {ticker}")
                continue

            # Flatten multi-level columns if present
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = data.columns.get_level_values(0)

            data = data.reset_index()
            data["ticker"] = ticker
            stock_data[ticker] = data
            logger.info(f"  {ticker}: {len(data):,} records")
        except Exception as e:
            logger.error(f"  {ticker}: Failed to fetch — {e}")

    logger.info(f"Successfully fetched {len(stock_data)}/{len(tickers)} tickers")
    return stock_data


def save_stock_data(stock_data: dict[str, pd.DataFrame], output_dir: str) -> None:
    """Save fetched stock data to CSV files."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    for ticker, df in stock_data.items():
        filepath = output_path / f"{ticker}.csv"
        df.to_csv(filepath, index=False)
        logger.info(f"Saved {ticker} to {filepath}")


def load_stock_data(data_dir: str, tickers: list[str]) -> dict[str, pd.DataFrame]:
    """Load previously saved stock data from CSV files."""
    data_path = Path(data_dir)
    stock_data = {}

    for ticker in tickers:
        filepath = data_path / f"{ticker}.csv"
        if filepath.exists():
            df = pd.read_csv(filepath, parse_dates=["Date"])
            stock_data[ticker] = df
        else:
            logger.warning(f"No cached data for {ticker}")

    logger.info(f"Loaded {len(stock_data)} tickers from cache")
    return stock_data


def get_combined_data(stock_data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Combine all ticker data into a single DataFrame."""
    if not stock_data:
        return pd.DataFrame()

    combined = pd.concat(stock_data.values(), ignore_index=True)
    combined = combined.sort_values(["ticker", "Date"]).reset_index(drop=True)
    return combined
