"""Portfolio analytics and performance metrics.

Calculates portfolio-level statistics, correlation analysis,
and risk metrics relevant to investment analysis.
"""

import numpy as np
import pandas as pd

from src.utils.logger import get_logger

logger = get_logger(__name__)


class PortfolioAnalyzer:
    """Analyze portfolio of stocks with risk and return metrics."""

    def __init__(self, stock_data: dict[str, pd.DataFrame]):
        self.stock_data = stock_data
        self._returns_df: pd.DataFrame | None = None

    def get_returns_matrix(self) -> pd.DataFrame:
        """Build a matrix of daily returns for all tickers."""
        if self._returns_df is not None:
            return self._returns_df

        returns = {}
        for ticker, df in self.stock_data.items():
            returns[ticker] = df.set_index("Date")["Close"].pct_change()

        self._returns_df = pd.DataFrame(returns).dropna()
        return self._returns_df

    def correlation_matrix(self) -> pd.DataFrame:
        """Compute pairwise correlation of returns."""
        returns = self.get_returns_matrix()
        return returns.corr()

    def summary_statistics(self) -> pd.DataFrame:
        """Compute key statistics for each ticker."""
        returns = self.get_returns_matrix()
        stats = []

        for ticker in returns.columns:
            r = returns[ticker]
            total_return = (1 + r).prod() - 1
            annual_return = (1 + total_return) ** (252 / len(r)) - 1
            annual_vol = r.std() * np.sqrt(252)
            sharpe = annual_return / annual_vol if annual_vol > 0 else 0
            max_dd = self._max_drawdown(r)

            stats.append({
                "ticker": ticker,
                "total_return": total_return,
                "annual_return": annual_return,
                "annual_volatility": annual_vol,
                "sharpe_ratio": sharpe,
                "max_drawdown": max_dd,
                "daily_mean": r.mean(),
                "daily_std": r.std(),
            })

        return pd.DataFrame(stats).set_index("ticker").round(4)

    def sector_comparison(self) -> pd.DataFrame:
        """Get latest price and performance for all tickers."""
        summary = []
        for ticker, df in self.stock_data.items():
            if len(df) < 2:
                continue

            latest = df.iloc[-1]
            first = df.iloc[0]
            period_return = (latest["Close"] - first["Close"]) / first["Close"]

            summary.append({
                "ticker": ticker,
                "latest_price": latest["Close"],
                "period_return": period_return,
                "avg_volume": df["Volume"].mean(),
            })

        return pd.DataFrame(summary).set_index("ticker").round(4)

    @staticmethod
    def _max_drawdown(returns: pd.Series) -> float:
        """Calculate maximum drawdown from a returns series."""
        cumulative = (1 + returns).cumprod()
        running_max = cumulative.cummax()
        drawdown = (cumulative - running_max) / running_max
        return float(drawdown.min())
