"""Unit tests for technical indicators."""

import numpy as np
import pandas as pd
import pytest

from src.features.technical_indicators import TechnicalIndicators


@pytest.fixture
def sample_ohlcv() -> pd.DataFrame:
    """Generate sample OHLCV data."""
    rng = np.random.default_rng(42)
    n = 300
    dates = pd.date_range("2023-01-01", periods=n, freq="D")
    close = 100 + np.cumsum(rng.normal(0, 1, n))
    return pd.DataFrame({
        "Date": dates,
        "Open": close + rng.normal(0, 0.5, n),
        "High": close + abs(rng.normal(1, 0.5, n)),
        "Low": close - abs(rng.normal(1, 0.5, n)),
        "Close": close,
        "Volume": rng.integers(1_000_000, 10_000_000, size=n),
    })


class TestTechnicalIndicators:
    def test_sma(self, sample_ohlcv):
        result = TechnicalIndicators.sma(sample_ohlcv, windows=[20, 50])
        assert "SMA_20" in result.columns
        assert "SMA_50" in result.columns
        assert result["SMA_20"].iloc[19:].notna().all()

    def test_ema(self, sample_ohlcv):
        result = TechnicalIndicators.ema(sample_ohlcv, windows=[12, 26])
        assert "EMA_12" in result.columns
        assert "EMA_26" in result.columns

    def test_rsi_range(self, sample_ohlcv):
        result = TechnicalIndicators.rsi(sample_ohlcv, period=14)
        assert "RSI" in result.columns
        rsi_valid = result["RSI"].dropna()
        assert rsi_valid.min() >= 0
        assert rsi_valid.max() <= 100

    def test_macd(self, sample_ohlcv):
        result = TechnicalIndicators.macd(sample_ohlcv)
        assert "MACD" in result.columns
        assert "MACD_Signal" in result.columns
        assert "MACD_Histogram" in result.columns

    def test_bollinger_bands(self, sample_ohlcv):
        result = TechnicalIndicators.bollinger_bands(sample_ohlcv)
        assert "BB_Upper" in result.columns
        assert "BB_Lower" in result.columns
        assert "BB_Width" in result.columns
        valid = result.dropna(subset=["BB_Upper", "BB_Lower"])
        assert (valid["BB_Upper"] >= valid["BB_Lower"]).all()

    def test_daily_returns(self, sample_ohlcv):
        result = TechnicalIndicators.daily_returns(sample_ohlcv)
        assert "Daily_Return" in result.columns
        assert "Cumulative_Return" in result.columns

    def test_volatility(self, sample_ohlcv):
        result = TechnicalIndicators.volatility(sample_ohlcv)
        assert "Volatility_20d" in result.columns
        valid = result["Volatility_20d"].dropna()
        assert (valid >= 0).all()

    def test_volume_sma(self, sample_ohlcv):
        result = TechnicalIndicators.volume_sma(sample_ohlcv)
        assert "Volume_SMA_20" in result.columns
        assert "Volume_Ratio" in result.columns

    def test_add_all_indicators(self, sample_ohlcv):
        result = TechnicalIndicators.add_all_indicators(sample_ohlcv)
        expected = ["SMA_20", "SMA_50", "SMA_200", "EMA_12", "EMA_26",
                     "RSI", "MACD", "BB_Upper", "Daily_Return", "Volatility_20d"]
        for col in expected:
            assert col in result.columns
