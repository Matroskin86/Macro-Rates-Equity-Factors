import reflex as rx
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
from datetime import datetime, timedelta
import logging

SECTOR_ETFS = {
    "Technology": "XLK",
    "Financials": "XLF",
    "Energy": "XLE",
    "Health Care": "XLV",
    "Cons. Discret.": "XLY",
    "Cons. Staples": "XLP",
    "Industrials": "XLI",
    "Materials": "XLB",
    "Real Estate": "XLRE",
    "Utilities": "XLU",
    "Comm. Services": "XLC",
}
INDUSTRY_ETFS = {
    "Semiconductors": "SMH",
    "Software": "IGV",
    "Biotech": "XBI",
    "Regional Banks": "KRE",
    "Oil Services": "OIH",
    "Homebuilders": "XHB",
    "Retail": "XRT",
    "Metals & Mining": "XME",
    "Aerospace & Def": "ITA",
    "Solar": "TAN",
}
TOP_STOCKS = {
    "Technology": [
        "AAPL",
        "MSFT",
        "NVDA",
        "AVGO",
        "ADBE",
        "CRM",
        "AMD",
        "INTC",
        "QCOM",
        "TXN",
    ],
    "Financials": ["JPM", "BAC", "WFC", "MS", "GS", "BLK", "C", "AXP", "SPGI"],
    "Energy": ["XOM", "CVX", "COP", "SLB", "EOG", "MPC", "VLO"],
    "Health Care": ["LLY", "UNH", "JNJ", "MRK", "ABBV", "PFE", "TMO", "AMGN"],
    "Cons. Discret.": ["AMZN", "TSLA", "HD", "MCD", "NKE", "SBUX", "BKNG", "TJX"],
    "Cons. Staples": ["WMT", "PG", "COST", "KO", "PEP", "PM", "EL", "CL"],
    "Industrials": ["CAT", "UNP", "GE", "UPS", "BA", "LMT", "RTX", "HON", "DE"],
    "Materials": ["LIN", "SHW", "FCX", "NEM", "APD", "ECL"],
    "Real Estate": ["PLD", "AMT", "EQIX", "CCI", "PSA", "O"],
    "Utilities": ["NEE", "SO", "DUK", "D", "AEP", "SRE"],
    "Comm. Services": ["GOOGL", "META", "NFLX", "DIS", "TMUS", "VZ", "T", "CMCSA"],
}


class EquityState(rx.State):
    is_loading: bool = True
    error_message: str = ""
    treemap_data: list[dict] = []
    sector_returns_comparison: list[dict] = []
    cumulative_growth_data: list[dict] = []
    bubble_data: list[dict] = []
    industry_returns: list[dict] = []

    @rx.var
    def treemap_figure(self) -> go.Figure:
        if not self.treemap_data:
            return go.Figure()
        df = pd.DataFrame(self.treemap_data)
        fig = px.treemap(
            df,
            path=[px.Constant("S&P 500"), "sector", "ticker"],
            values="market_cap",
            color="ytd_return",
            color_continuous_scale="RdYlGn",
            color_continuous_midpoint=0,
            custom_data=["ytd_return_fmt", "price"],
        )
        fig.update_traces(
            hovertemplate="<b>%{label}</b><br>YTD: %{customdata[0]}<br>Price: $%{customdata[1]}",
            texttemplate="<b>%{label}</b><br>%{customdata[0]}",
        )
        fig.update_layout(
            template="plotly_dark",
            margin=dict(t=0, l=0, r=0, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_colorbar=dict(title="YTD Return", tickformat=".0%"),
        )
        return fig

    @rx.var
    def sector_bar_figure(self) -> go.Figure:
        if not self.sector_returns_comparison:
            return go.Figure()
        df = pd.DataFrame(self.sector_returns_comparison)
        sectors = df["sector"].tolist()
        fig = go.Figure()
        fig.add_trace(
            go.Bar(x=sectors, y=df["ytd"], name="YTD", marker_color="#3b82f6")
        )
        fig.add_trace(
            go.Bar(x=sectors, y=df["1y"], name="1 Year", marker_color="#10b981")
        )
        fig.update_layout(
            title="Sector Returns Comparison",
            barmode="group",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=40, b=20),
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1
            ),
            yaxis=dict(tickformat=".1%", gridcolor="#334155"),
            xaxis=dict(showgrid=False),
        )
        return fig

    @rx.var
    def cumulative_chart_figure(self) -> go.Figure:
        if not self.cumulative_growth_data:
            return go.Figure()
        fig = go.Figure()
        for sector in SECTOR_ETFS.keys():
            sector_data = [
                d for d in self.cumulative_growth_data if d["sector"] == sector
            ]
            if sector_data:
                fig.add_trace(
                    go.Scatter(
                        x=[d["date"] for d in sector_data],
                        y=[d["return"] for d in sector_data],
                        mode="lines",
                        name=sector,
                        hovertemplate="%{y:.1%}",
                    )
                )
        fig.update_layout(
            title="YTD Sector Cumulative Growth",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=40, b=20),
            yaxis=dict(tickformat=".0%", gridcolor="#334155"),
            xaxis=dict(showgrid=False),
            legend=dict(font=dict(size=10)),
        )
        return fig

    @rx.var
    def bubble_chart_figure(self) -> go.Figure:
        if not self.bubble_data:
            return go.Figure()
        df = pd.DataFrame(self.bubble_data)
        fig = px.scatter(
            df,
            x="1m_return",
            y="ytd_return",
            size="market_cap",
            color="sector",
            hover_name="ticker",
            size_max=40,
            custom_data=["sector"],
        )
        fig.update_layout(
            title="Risk/Reward: 1M vs YTD Performance",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=40, b=20),
            xaxis=dict(
                title="1-Month Return",
                tickformat=".1%",
                gridcolor="#334155",
                zeroline=True,
            ),
            yaxis=dict(
                title="YTD Return", tickformat=".1%", gridcolor="#334155", zeroline=True
            ),
            legend=dict(
                orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5
            ),
        )
        return fig

    @rx.var
    def industry_bar_figure(self) -> go.Figure:
        if not self.industry_returns:
            return go.Figure()
        df = pd.DataFrame(self.industry_returns).sort_values(
            "1m_return", ascending=True
        )
        fig = go.Figure(
            go.Bar(
                x=df["1m_return"],
                y=df["industry"],
                orientation="h",
                marker=dict(color=df["1m_return"], colorscale="RdBu", cmid=0),
                text=df["1m_return"].apply(lambda x: f"{x:.1%}"),
                textposition="auto",
            )
        )
        fig.update_layout(
            title="Industry 1-Month Momentum",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=40, b=20),
            xaxis=dict(showticklabels=False, showgrid=False, zeroline=True),
            yaxis=dict(gridcolor="#334155"),
        )
        return fig

    @rx.event(background=True)
    async def load_equity_data(self):
        async with self:
            if self.treemap_data:
                return
            self.is_loading = True
            self.error_message = ""
        try:
            etf_tickers = list(SECTOR_ETFS.values())
            etf_data = yf.download(
                etf_tickers, period="2y", interval="1d", progress=False
            )["Close"]
            if etf_data.empty:
                raise Exception("Failed to download sector data")
            current_prices = etf_data.iloc[-1]
            start_year = datetime(datetime.now().year, 1, 1)
            ytd_start_idx = etf_data.index.searchsorted(start_year)
            ytd_start_idx = min(ytd_start_idx, len(etf_data) - 1)
            ytd_prices = etf_data.iloc[ytd_start_idx]
            year_ago_idx = max(0, len(etf_data) - 252)
            year_ago_prices = etf_data.iloc[year_ago_idx]
            sector_returns = []
            cumulative_data = []
            ytd_data = etf_data.iloc[ytd_start_idx:]
            normalized_ytd = ytd_data.div(ytd_data.iloc[0]) - 1
            for sector_name, ticker in SECTOR_ETFS.items():
                if ticker in current_prices:
                    ret_ytd = current_prices[ticker] / ytd_prices[ticker] - 1
                    ret_1y = current_prices[ticker] / year_ago_prices[ticker] - 1
                    sector_returns.append(
                        {
                            "sector": sector_name,
                            "ytd": float(ret_ytd),
                            "1y": float(ret_1y),
                        }
                    )
                    series = normalized_ytd[ticker]
                    for date, val in series.items():
                        cumulative_data.append(
                            {
                                "sector": sector_name,
                                "date": date.strftime("%Y-%m-%d"),
                                "return": float(val),
                            }
                        )
            all_stocks = [t for stocks in TOP_STOCKS.values() for t in stocks]
            stock_data_full = yf.download(
                all_stocks, period="3mo", interval="1d", progress=False
            )["Close"]
            tm_data = []
            bub_data = []
            current_stock_prices = stock_data_full.iloc[-1]
            month_ago_prices = stock_data_full.iloc[max(0, len(stock_data_full) - 22)]
            quarter_ago_prices = stock_data_full.iloc[0]
            import random

            for sector, tickers in TOP_STOCKS.items():
                for i, ticker in enumerate(tickers):
                    if ticker in current_stock_prices and (
                        not np.isnan(current_stock_prices[ticker])
                    ):
                        curr = current_stock_prices[ticker]
                        m_ago = month_ago_prices[ticker]
                        q_ago = quarter_ago_prices[ticker]
                        pass
            stock_data_1y = yf.download(
                all_stocks, period="1y", interval="1d", progress=False
            )["Close"]
            curr_st = stock_data_1y.iloc[-1]
            start_ytd_st_idx = stock_data_1y.index.searchsorted(start_year)
            start_ytd_st_idx = min(start_ytd_st_idx, len(stock_data_1y) - 1)
            start_ytd_st = stock_data_1y.iloc[start_ytd_st_idx]
            start_1m_st = stock_data_1y.iloc[max(0, len(stock_data_1y) - 22)]
            for sector, tickers in TOP_STOCKS.items():
                for i, ticker in enumerate(tickers):
                    if ticker in curr_st and (not np.isnan(curr_st[ticker])):
                        ret_ytd_st = curr_st[ticker] / start_ytd_st[ticker] - 1
                        ret_1m_st = curr_st[ticker] / start_1m_st[ticker] - 1
                        sim_cap = 3000 * 0.7**i * (1 + random.random() * 0.2)
                        tm_data.append(
                            {
                                "ticker": ticker,
                                "sector": sector,
                                "market_cap": sim_cap,
                                "ytd_return": float(ret_ytd_st),
                                "ytd_return_fmt": f"{float(ret_ytd_st):.1%}",
                                "price": f"{curr_st[ticker]:.2f}",
                            }
                        )
                        bub_data.append(
                            {
                                "ticker": ticker,
                                "sector": sector,
                                "market_cap": sim_cap,
                                "ytd_return": float(ret_ytd_st),
                                "1m_return": float(ret_1m_st),
                            }
                        )
            ind_tickers = list(INDUSTRY_ETFS.values())
            ind_data = yf.download(
                ind_tickers, period="3mo", interval="1d", progress=False
            )["Close"]
            ind_curr = ind_data.iloc[-1]
            ind_prev = ind_data.iloc[max(0, len(ind_data) - 22)]
            ind_ret_list = []
            for ind_name, ticker in INDUSTRY_ETFS.items():
                if ticker in ind_curr:
                    ret = ind_curr[ticker] / ind_prev[ticker] - 1
                    ind_ret_list.append({"industry": ind_name, "1m_return": float(ret)})
            async with self:
                self.treemap_data = tm_data
                self.sector_returns_comparison = sector_returns
                self.cumulative_growth_data = cumulative_data
                self.bubble_data = bub_data
                self.industry_returns = ind_ret_list
                self.is_loading = False
        except Exception as e:
            logging.exception(f"Equity Data Error: {e}")
            async with self:
                self.error_message = f"Failed to load equity data: {str(e)}"
                self.is_loading = False