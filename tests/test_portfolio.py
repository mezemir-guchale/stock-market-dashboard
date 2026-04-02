"""Unit tests for portfolio analytics."""

import numpy as np
import pandas as pd
import pytest

from src.features.portfolio import PortfolioAnalyzer


@pytest.fixture
def mock_stock_data() -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(42)
    dates = pd.date_range("2023-01-01", periods=100, freq="D")
    data = {}

    for ticker in ["AAPL", "MSFT", "GOOGL"]:
        close = 100 + np.cumsum(rng.normal(0.05, 1, 100))
        data[ticker] = pd.DataFrame({
            "Date": dates,
            "Open": close + rng.normal(0, 0.5, 100),
            "High": close + abs(rng.normal(1, 0.5, 100)),
            "Low": close - abs(rng.normal(1, 0.5, 100)),
            "Close": close,
            "Volume": rng.integers(1_000_000, 10_000_000, size=100),
        })

    return data


class TestPortfolioAnalyzer:
    def test_returns_matrix_shape(self, mock_stock_data):
        analyzer = PortfolioAnalyzer(mock_stock_data)
        returns = analyzer.get_returns_matrix()
        assert returns.shape[1] == 3
        assert set(returns.columns) == {"AAPL", "MSFT", "GOOGL"}

    def test_correlation_matrix(self, mock_stock_data):
        analyzer = PortfolioAnalyzer(mock_stock_data)
        corr = analyzer.correlation_matrix()
        assert corr.shape == (3, 3)
        # Diagonal should be 1.0
        for ticker in ["AAPL", "MSFT", "GOOGL"]:
            assert abs(corr.loc[ticker, ticker] - 1.0) < 1e-10

    def test_summary_statistics(self, mock_stock_data):
        analyzer = PortfolioAnalyzer(mock_stock_data)
        stats = analyzer.summary_statistics()
        assert len(stats) == 3
        expected_cols = ["total_return", "annual_return", "annual_volatility",
                         "sharpe_ratio", "max_drawdown"]
        for col in expected_cols:
            assert col in stats.columns

    def test_max_drawdown_negative(self, mock_stock_data):
        analyzer = PortfolioAnalyzer(mock_stock_data)
        stats = analyzer.summary_statistics()
        assert (stats["max_drawdown"] <= 0).all()

    def test_sector_comparison(self, mock_stock_data):
        analyzer = PortfolioAnalyzer(mock_stock_data)
        comparison = analyzer.sector_comparison()
        assert len(comparison) == 3
        assert "latest_price" in comparison.columns
        assert "period_return" in comparison.columns
