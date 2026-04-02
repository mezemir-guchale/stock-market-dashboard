"""Interactive Dash dashboard for stock market analytics.

Provides a multi-tab dashboard with price analysis, technical
indicators, portfolio comparison, and risk metrics.
"""

import dash
from dash import dcc, html
from dash.dependencies import Input, Output

from src.features.portfolio import PortfolioAnalyzer
from src.visualization.charts import (
    create_candlestick_chart,
    create_comparison_chart,
    create_correlation_heatmap,
    create_returns_distribution,
    create_technical_chart,
    create_volatility_chart,
)


def create_dashboard(
    stock_data: dict, title: str = "Financial Markets Analytics Dashboard"
) -> dash.Dash:
    """Build the interactive Dash application."""
    app = dash.Dash(__name__, title=title)
    tickers = list(stock_data.keys())
    portfolio = PortfolioAnalyzer(stock_data)

    app.layout = html.Div([
        # Header
        html.Div([
            html.H1(title, style={
                "textAlign": "center", "color": "#1e293b",
                "fontFamily": "system-ui", "marginBottom": "5px",
            }),
            html.P(
                "Real-time financial analysis with technical indicators and portfolio metrics",
                style={"textAlign": "center", "color": "#64748b", "fontSize": "14px"},
            ),
        ], style={"padding": "20px", "backgroundColor": "#f8fafc", "borderBottom": "1px solid #e2e8f0"}),

        # Tabs
        dcc.Tabs([
            # Tab 1: Price Analysis
            dcc.Tab(label="Price Analysis", children=[
                html.Div([
                    html.Div([
                        html.Label("Select Ticker:", style={"fontWeight": "bold"}),
                        dcc.Dropdown(
                            id="ticker-dropdown",
                            options=[{"label": t, "value": t} for t in tickers],
                            value=tickers[0] if tickers else None,
                            style={"width": "200px"},
                        ),
                    ], style={"padding": "15px"}),
                    dcc.Graph(id="candlestick-chart"),
                ]),
            ]),

            # Tab 2: Technical Indicators
            dcc.Tab(label="Technical Indicators", children=[
                html.Div([
                    html.Div([
                        html.Label("Select Ticker:", style={"fontWeight": "bold"}),
                        dcc.Dropdown(
                            id="tech-ticker-dropdown",
                            options=[{"label": t, "value": t} for t in tickers],
                            value=tickers[0] if tickers else None,
                            style={"width": "200px"},
                        ),
                    ], style={"padding": "15px"}),
                    dcc.Graph(id="technical-chart"),
                ]),
            ]),

            # Tab 3: Portfolio Comparison
            dcc.Tab(label="Portfolio Comparison", children=[
                html.Div([
                    dcc.Graph(figure=create_comparison_chart(stock_data)),
                    html.Div([
                        dcc.Graph(
                            figure=create_correlation_heatmap(portfolio.correlation_matrix()),
                            style={"display": "inline-block", "width": "48%"},
                        ),
                        dcc.Graph(
                            figure=create_volatility_chart(stock_data),
                            style={"display": "inline-block", "width": "48%"},
                        ),
                    ]),
                    html.Div([
                        html.H3("Portfolio Summary Statistics",
                                style={"padding": "15px", "color": "#1e293b"}),
                        _create_stats_table(portfolio.summary_statistics()),
                    ]),
                ]),
            ]),

            # Tab 4: Returns Analysis
            dcc.Tab(label="Returns Analysis", children=[
                html.Div([
                    html.Div([
                        html.Label("Select Ticker:", style={"fontWeight": "bold"}),
                        dcc.Dropdown(
                            id="returns-ticker-dropdown",
                            options=[{"label": t, "value": t} for t in tickers],
                            value=tickers[0] if tickers else None,
                            style={"width": "200px"},
                        ),
                    ], style={"padding": "15px"}),
                    dcc.Graph(id="returns-chart"),
                ]),
            ]),
        ], style={"fontFamily": "system-ui"}),
    ], style={"fontFamily": "system-ui", "maxWidth": "1400px", "margin": "0 auto"})

    # Callbacks
    @app.callback(Output("candlestick-chart", "figure"), Input("ticker-dropdown", "value"))
    def update_candlestick(ticker):
        if ticker and ticker in stock_data:
            return create_candlestick_chart(stock_data[ticker], ticker)
        return {}

    @app.callback(Output("technical-chart", "figure"), Input("tech-ticker-dropdown", "value"))
    def update_technical(ticker):
        if ticker and ticker in stock_data:
            return create_technical_chart(stock_data[ticker], ticker)
        return {}

    @app.callback(Output("returns-chart", "figure"), Input("returns-ticker-dropdown", "value"))
    def update_returns(ticker):
        if ticker and ticker in stock_data:
            return create_returns_distribution(stock_data, ticker)
        return {}

    return app


def _create_stats_table(stats_df) -> html.Table:
    """Create an HTML table from the summary statistics DataFrame."""
    stats_df = stats_df.reset_index()
    header = html.Tr([html.Th(col, style={"padding": "8px 12px", "borderBottom": "2px solid #e2e8f0"})
                       for col in stats_df.columns])

    rows = []
    for _, row in stats_df.iterrows():
        cells = []
        for col in stats_df.columns:
            val = row[col]
            if isinstance(val, float):
                if col in ["total_return", "annual_return", "max_drawdown", "annual_volatility"]:
                    val = f"{val:.2%}"
                else:
                    val = f"{val:.4f}"
            cells.append(html.Td(val, style={"padding": "6px 12px", "borderBottom": "1px solid #f1f5f9"}))
        rows.append(html.Tr(cells))

    return html.Table(
        [html.Thead(header), html.Tbody(rows)],
        style={"borderCollapse": "collapse", "width": "100%", "margin": "15px", "fontSize": "13px"},
    )
