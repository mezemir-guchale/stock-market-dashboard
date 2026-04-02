# Stock Market Analytics Dashboard

An interactive financial markets dashboard built with Plotly Dash, featuring real-time stock data, technical indicators, portfolio comparison, and risk analytics. Designed for financial professionals who need actionable market intelligence.

## Problem Statement

Financial analysts and investors need a unified view of market data, technical signals, and portfolio risk metrics. This dashboard consolidates price analysis, technical indicators, and cross-asset correlation into a single interactive application.

## Architecture

```
03-stock-market-dashboard/
├── configs/              # Dashboard and data configuration
│   └── config.yaml
├── data/
│   ├── raw/              # Cached OHLCV data
│   └── processed/
├── reports/
│   └── figures/          # Static chart exports
├── scripts/
│   └── run_pipeline.py   # Data fetch + dashboard launcher
├── src/
│   ├── data/             # Yahoo Finance data fetcher
│   ├── features/         # Technical indicators + portfolio analytics
│   ├── visualization/    # Plotly charts + Dash dashboard
│   └── utils/            # Configuration and logging
└── tests/                # Unit tests
```

## Features

### Interactive Dashboard (4 Tabs)

1. **Price Analysis** — Candlestick charts with SMA overlays and volume bars
2. **Technical Indicators** — Bollinger Bands, RSI, MACD with signal lines
3. **Portfolio Comparison** — Normalized price comparison, correlation heatmap, volatility analysis
4. **Returns Analysis** — Distribution histograms with statistical annotations

### Technical Indicators
- Simple Moving Averages (20, 50, 200)
- Exponential Moving Averages (12, 26)
- Relative Strength Index (RSI)
- MACD with Signal Line and Histogram
- Bollinger Bands with bandwidth
- Rolling Volatility (annualized)
- Volume analysis with moving average

### Portfolio Analytics
- Correlation matrix across assets
- Sharpe ratio, max drawdown
- Annualized return and volatility
- Normalized price comparison

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.10+ | Core language |
| Plotly / Dash | Interactive visualization and web dashboard |
| yfinance | Market data API |
| pandas / NumPy | Data processing |
| Kaleido | Static chart export |

## Quick Start

```bash
git clone https://github.com/<username>/stock-market-dashboard.git
cd stock-market-dashboard
pip install -r requirements.txt
pip install -e .

# Launch the interactive dashboard
python -m scripts.run_pipeline

# Generate static charts only (no web server)
python -m scripts.run_pipeline --no-ui

# Run tests
pytest tests/ -v
```

Then open `http://localhost:8050` in your browser.

## Default Tickers

The dashboard tracks a diversified mix of tech and financial stocks:
AAPL, MSFT, GOOGL, AMZN, JPM, GS, BAC, V, MA, BRK-B

Easily configurable in `configs/config.yaml`.

## Domain Context

This dashboard is designed with a financial professional's workflow in mind:

- **Technical indicators** are the tools traders and analysts use daily for timing decisions
- **Correlation analysis** is essential for portfolio diversification — a core risk management concept
- **Volatility metrics** drive options pricing and risk-adjusted return calculations
- **Sharpe ratio and max drawdown** are standard institutional performance metrics

## Author

**Mezemir Neway Guchale**
- Email: gumezemir@gmail.com
- LinkedIn: [linkedin.com/in/mezemir-guchale](https://www.linkedin.com/in/mezemir-guchale)

## License

MIT
