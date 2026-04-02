"""Technical indicator calculations for stock market analysis.

Implements standard technical analysis indicators used by financial
analysts and traders to identify trends, momentum, and volatility.
"""

import numpy as np
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


class TechnicalIndicators:
    """Calculate technical indicators on OHLCV stock data."""

    @staticmethod
    def add_all_indicators(
        df: pd.DataFrame,
        sma_windows: list[int] | None = None,
        ema_windows: list[int] | None = None,
        rsi_period: int = 14,
        macd_config: dict | None = None,
        bollinger_config: dict | None = None,
    ) -> pd.DataFrame:
        """Add all technical indicators to the DataFrame."""
        df = df.copy()

        sma_windows = sma_windows or [20, 50, 200]
        ema_windows = ema_windows or [12, 26]
        macd_config = macd_config or {"fast": 12, "slow": 26, "signal": 9}
        bollinger_config = bollinger_config or {"window": 20, "num_std": 2}

        df = TechnicalIndicators.sma(df, windows=sma_windows)
        df = TechnicalIndicators.ema(df, windows=ema_windows)
        df = TechnicalIndicators.rsi(df, period=rsi_period)
        df = TechnicalIndicators.macd(df, **macd_config)
        df = TechnicalIndicators.bollinger_bands(df, **bollinger_config)
        df = TechnicalIndicators.daily_returns(df)
        df = TechnicalIndicators.volatility(df)
        df = TechnicalIndicators.volume_sma(df)

        logger.info(f"Added technical indicators: {df.shape[1]} total columns")
        return df

    @staticmethod
    def sma(df: pd.DataFrame, windows: list[int], col: str = "Close") -> pd.DataFrame:
        """Simple Moving Average."""
        for window in windows:
            df[f"SMA_{window}"] = df[col].rolling(window=window).mean()
        return df

    @staticmethod
    def ema(df: pd.DataFrame, windows: list[int], col: str = "Close") -> pd.DataFrame:
        """Exponential Moving Average."""
        for window in windows:
            df[f"EMA_{window}"] = df[col].ewm(span=window, adjust=False).mean()
        return df

    @staticmethod
    def rsi(df: pd.DataFrame, period: int = 14, col: str = "Close") -> pd.DataFrame:
        """Relative Strength Index."""
        delta = df[col].diff()
        gain = delta.where(delta > 0, 0.0)
        loss = (-delta).where(delta < 0, 0.0)

        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()

        rs = avg_gain / avg_loss.replace(0, np.nan)
        df["RSI"] = 100 - (100 / (1 + rs))
        return df

    @staticmethod
    def macd(
        df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9, col: str = "Close"
    ) -> pd.DataFrame:
        """Moving Average Convergence Divergence."""
        ema_fast = df[col].ewm(span=fast, adjust=False).mean()
        ema_slow = df[col].ewm(span=slow, adjust=False).mean()

        df["MACD"] = ema_fast - ema_slow
        df["MACD_Signal"] = df["MACD"].ewm(span=signal, adjust=False).mean()
        df["MACD_Histogram"] = df["MACD"] - df["MACD_Signal"]
        return df

    @staticmethod
    def bollinger_bands(
        df: pd.DataFrame, window: int = 20, num_std: int = 2, col: str = "Close"
    ) -> pd.DataFrame:
        """Bollinger Bands."""
        sma = df[col].rolling(window=window).mean()
        std = df[col].rolling(window=window).std()

        df["BB_Upper"] = sma + (num_std * std)
        df["BB_Middle"] = sma
        df["BB_Lower"] = sma - (num_std * std)
        df["BB_Width"] = (df["BB_Upper"] - df["BB_Lower"]) / df["BB_Middle"]
        return df

    @staticmethod
    def daily_returns(df: pd.DataFrame, col: str = "Close") -> pd.DataFrame:
        """Daily percentage returns."""
        df["Daily_Return"] = df[col].pct_change()
        df["Cumulative_Return"] = (1 + df["Daily_Return"]).cumprod() - 1
        return df

    @staticmethod
    def volatility(df: pd.DataFrame, window: int = 20) -> pd.DataFrame:
        """Rolling volatility (annualized standard deviation of returns)."""
        if "Daily_Return" not in df.columns:
            df = TechnicalIndicators.daily_returns(df)

        df["Volatility_20d"] = df["Daily_Return"].rolling(window=window).std() * np.sqrt(252)
        return df

    @staticmethod
    def volume_sma(df: pd.DataFrame, window: int = 20) -> pd.DataFrame:
        """Volume moving average for volume analysis."""
        df["Volume_SMA_20"] = df["Volume"].rolling(window=window).mean()
        df["Volume_Ratio"] = df["Volume"] / df["Volume_SMA_20"]
        return df
