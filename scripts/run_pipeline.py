"""Fetch data, compute indicators, and launch dashboard.

Usage:
    python -m scripts.run_pipeline          # Fetch data + launch dashboard
    python -m scripts.run_pipeline --no-ui  # Fetch data + generate static charts only
"""

import sys
from pathlib import Path

from src.data.fetcher import fetch_stock_data, load_stock_data, save_stock_data
from src.features.portfolio import PortfolioAnalyzer
from src.features.technical_indicators import TechnicalIndicators
from src.utils.config import load_config
from src.utils.logger import get_logger
from src.visualization.charts import (
    create_candlestick_chart,
    create_comparison_chart,
    create_correlation_heatmap,
    create_technical_chart,
    create_volatility_chart,
)

logger = get_logger(__name__)


def main() -> None:
    config = load_config()
    no_ui = "--no-ui" in sys.argv

    tickers = config["data"]["tickers"]
    raw_dir = config["data"]["raw_path"]
    ti_config = config["technical_indicators"]

    # ── Step 1: Fetch or load data ──
    raw_path = Path(raw_dir)
    if raw_path.exists() and any(raw_path.glob("*.csv")):
        logger.info("Loading cached stock data")
        stock_data = load_stock_data(raw_dir, tickers)
    else:
        logger.info("Fetching stock data from Yahoo Finance")
        stock_data = fetch_stock_data(
            tickers, period=config["data"]["period"], interval=config["data"]["interval"]
        )
        save_stock_data(stock_data, raw_dir)

    if not stock_data:
        logger.error("No stock data available. Exiting.")
        return

    # ── Step 2: Compute technical indicators ──
    for ticker in stock_data:
        stock_data[ticker] = TechnicalIndicators.add_all_indicators(
            stock_data[ticker],
            sma_windows=ti_config["sma_windows"],
            ema_windows=ti_config["ema_windows"],
            rsi_period=ti_config["rsi_period"],
            macd_config=ti_config["macd"],
            bollinger_config=ti_config["bollinger"],
        )

    # ── Step 3: Generate static reports ──
    figures_dir = Path(config["paths"]["figures"])
    figures_dir.mkdir(parents=True, exist_ok=True)

    first_ticker = list(stock_data.keys())[0]
    fig = create_candlestick_chart(stock_data[first_ticker], first_ticker)
    fig.write_image(str(figures_dir / "candlestick_sample.png"), width=1200, height=600)

    fig = create_technical_chart(stock_data[first_ticker], first_ticker)
    fig.write_image(str(figures_dir / "technical_sample.png"), width=1200, height=800)

    fig = create_comparison_chart(stock_data)
    fig.write_image(str(figures_dir / "comparison.png"), width=1200, height=500)

    portfolio = PortfolioAnalyzer(stock_data)
    fig = create_correlation_heatmap(portfolio.correlation_matrix())
    fig.write_image(str(figures_dir / "correlation.png"), width=600, height=500)

    fig = create_volatility_chart(stock_data)
    fig.write_image(str(figures_dir / "volatility.png"), width=1200, height=450)

    logger.info(f"Static charts saved to {figures_dir}")

    # Portfolio summary
    stats = portfolio.summary_statistics()
    logger.info(f"\nPortfolio Summary:\n{stats.to_string()}")

    # ── Step 4: Launch dashboard ──
    if not no_ui:
        from src.visualization.dashboard import create_dashboard
        app = create_dashboard(stock_data, title=config["dashboard"]["title"])
        logger.info(f"Launching dashboard at http://localhost:{config['dashboard']['port']}")
        app.run(debug=config["dashboard"]["debug"], port=config["dashboard"]["port"])
    else:
        logger.info("Pipeline complete (no-ui mode)")


if __name__ == "__main__":
    main()
