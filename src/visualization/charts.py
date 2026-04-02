"""Chart builders for the stock market dashboard.

Creates interactive Plotly charts for price analysis, technical
indicators, portfolio comparison, and volume analysis.
"""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.utils.logger import get_logger

logger = get_logger(__name__)


def create_candlestick_chart(df: pd.DataFrame, ticker: str) -> go.Figure:
    """Create an interactive candlestick chart with volume."""
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.75, 0.25],
        subplot_titles=[f"{ticker} — Price Action", "Volume"],
    )

    fig.add_trace(
        go.Candlestick(
            x=df["Date"],
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name="OHLC",
        ),
        row=1, col=1,
    )

    # Add SMAs if available
    for col in ["SMA_20", "SMA_50", "SMA_200"]:
        if col in df.columns:
            colors = {"SMA_20": "#f59e0b", "SMA_50": "#2563eb", "SMA_200": "#dc2626"}
            fig.add_trace(
                go.Scatter(
                    x=df["Date"], y=df[col],
                    name=col, line=dict(width=1.5, color=colors.get(col, "#666")),
                ),
                row=1, col=1,
            )

    # Volume bars
    colors = ["#16a34a" if c >= o else "#dc2626" for c, o in zip(df["Close"], df["Open"])]
    fig.add_trace(
        go.Bar(x=df["Date"], y=df["Volume"], name="Volume", marker_color=colors),
        row=2, col=1,
    )

    fig.update_layout(
        height=600,
        template="plotly_white",
        xaxis_rangeslider_visible=False,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return fig


def create_technical_chart(df: pd.DataFrame, ticker: str) -> go.Figure:
    """Create a chart with RSI, MACD, and Bollinger Bands."""
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        row_heights=[0.5, 0.25, 0.25],
        subplot_titles=[
            f"{ticker} — Bollinger Bands",
            "RSI (Relative Strength Index)",
            "MACD",
        ],
    )

    # Bollinger Bands
    fig.add_trace(
        go.Scatter(x=df["Date"], y=df["BB_Upper"], name="BB Upper",
                   line=dict(color="#94a3b8", width=1, dash="dash")),
        row=1, col=1,
    )
    fig.add_trace(
        go.Scatter(x=df["Date"], y=df["BB_Lower"], name="BB Lower",
                   line=dict(color="#94a3b8", width=1, dash="dash"),
                   fill="tonexty", fillcolor="rgba(148, 163, 184, 0.1)"),
        row=1, col=1,
    )
    fig.add_trace(
        go.Scatter(x=df["Date"], y=df["Close"], name="Close",
                   line=dict(color="#2563eb", width=2)),
        row=1, col=1,
    )

    # RSI
    if "RSI" in df.columns:
        fig.add_trace(
            go.Scatter(x=df["Date"], y=df["RSI"], name="RSI",
                       line=dict(color="#7c3aed", width=1.5)),
            row=2, col=1,
        )
        fig.add_hline(y=70, line_dash="dash", line_color="#dc2626", row=2, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="#16a34a", row=2, col=1)

    # MACD
    if "MACD" in df.columns:
        fig.add_trace(
            go.Scatter(x=df["Date"], y=df["MACD"], name="MACD",
                       line=dict(color="#2563eb", width=1.5)),
            row=3, col=1,
        )
        fig.add_trace(
            go.Scatter(x=df["Date"], y=df["MACD_Signal"], name="Signal",
                       line=dict(color="#dc2626", width=1.5)),
            row=3, col=1,
        )
        colors = ["#16a34a" if v >= 0 else "#dc2626" for v in df["MACD_Histogram"]]
        fig.add_trace(
            go.Bar(x=df["Date"], y=df["MACD_Histogram"], name="Histogram",
                   marker_color=colors),
            row=3, col=1,
        )

    fig.update_layout(
        height=800,
        template="plotly_white",
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return fig


def create_comparison_chart(stock_data: dict[str, pd.DataFrame]) -> go.Figure:
    """Create a normalized price comparison across tickers."""
    fig = go.Figure()

    for ticker, df in stock_data.items():
        if df.empty:
            continue
        normalized = df["Close"] / df["Close"].iloc[0] * 100
        fig.add_trace(
            go.Scatter(x=df["Date"], y=normalized, name=ticker, mode="lines")
        )

    fig.update_layout(
        title="Normalized Price Comparison (Base = 100)",
        yaxis_title="Normalized Price",
        xaxis_title="Date",
        height=500,
        template="plotly_white",
        hovermode="x unified",
    )
    return fig


def create_correlation_heatmap(corr_matrix: pd.DataFrame) -> go.Figure:
    """Create an interactive correlation heatmap."""
    fig = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.index,
        colorscale="RdBu_r",
        zmid=0,
        text=corr_matrix.values.round(2),
        texttemplate="%{text}",
        textfont={"size": 11},
    ))

    fig.update_layout(
        title="Return Correlation Matrix",
        height=500,
        width=600,
        template="plotly_white",
    )
    return fig


def create_returns_distribution(stock_data: dict[str, pd.DataFrame], ticker: str) -> go.Figure:
    """Create a returns distribution histogram for a ticker."""
    df = stock_data.get(ticker)
    if df is None or "Daily_Return" not in df.columns:
        return go.Figure()

    returns = df["Daily_Return"].dropna()

    fig = go.Figure()
    fig.add_trace(
        go.Histogram(x=returns, nbinsx=50, name=ticker,
                     marker_color="#2563eb", opacity=0.7)
    )
    fig.add_vline(x=returns.mean(), line_dash="dash", line_color="#dc2626",
                  annotation_text=f"Mean: {returns.mean():.4f}")

    fig.update_layout(
        title=f"{ticker} — Daily Returns Distribution",
        xaxis_title="Daily Return",
        yaxis_title="Frequency",
        height=400,
        template="plotly_white",
    )
    return fig


def create_volatility_chart(stock_data: dict[str, pd.DataFrame]) -> go.Figure:
    """Create a rolling volatility comparison."""
    fig = go.Figure()

    for ticker, df in stock_data.items():
        if "Volatility_20d" in df.columns:
            fig.add_trace(
                go.Scatter(x=df["Date"], y=df["Volatility_20d"],
                           name=ticker, mode="lines")
            )

    fig.update_layout(
        title="20-Day Rolling Volatility (Annualized)",
        yaxis_title="Volatility",
        xaxis_title="Date",
        height=450,
        template="plotly_white",
        hovermode="x unified",
    )
    return fig
