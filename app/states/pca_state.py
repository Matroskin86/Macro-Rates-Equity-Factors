import reflex as rx
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import numpy as np
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
import logging
import asyncio

TICKERS = {
    "Technology": [
        "AAPL",
        "MSFT",
        "NVDA",
        "AVGO",
        "ORCL",
        "ADBE",
        "CRM",
        "AMD",
        "INTC",
        "QCOM",
    ],
    "Communication": ["GOOGL", "META", "NFLX", "DIS", "TMUS", "VZ", "CMCSA", "T"],
    "Consumer Cyclical": ["AMZN", "TSLA", "HD", "MCD", "NKE", "SBUX", "LOW", "BKNG"],
    "Consumer Defensive": ["WMT", "PG", "COST", "KO", "PEP", "PM", "EL"],
    "Financial": ["JPM", "V", "MA", "BAC", "WFC", "GS", "MS", "BLK", "C"],
    "Healthcare": ["LLY", "UNH", "JNJ", "MRK", "ABBV", "TMO", "PFE", "AMGN"],
    "Industrial": ["CAT", "UNP", "GE", "HON", "UPS", "BA", "LMT", "RTX"],
    "Energy": ["XOM", "CVX", "COP", "SLB", "EOG", "MPC"],
    "Basic Materials": ["LIN", "SHW", "FCX", "NEM"],
    "Real Estate": ["PLD", "AMT", "EQIX", "CCI"],
    "Utilities": ["NEE", "SO", "DUK", "D"],
}
FLAT_TICKERS = [t for cat in TICKERS.values() for t in cat]
TICKER_TO_SECTOR = {t: sec for sec, tickers in TICKERS.items() for t in tickers}


class PCAState(rx.State):
    is_loading: bool = True
    error_message: str = ""
    explained_variance_data: list[dict] = []
    scatter_3d_data: list[dict] = []
    cluster_sector_data: list[dict] = []
    heatmap_raw_z: list[list[float]] = []
    heatmap_raw_x: list[str] = []
    heatmap_raw_y: list[str] = []
    heatmap_clustered_z: list[list[float]] = []
    heatmap_clustered_x: list[str] = []
    heatmap_clustered_y: list[str] = []

    @rx.var
    def variance_chart_figure(self) -> go.Figure:
        if not self.explained_variance_data:
            return go.Figure()
        x_vals = [d["pc"] for d in self.explained_variance_data]
        y_vals = [d["var"] for d in self.explained_variance_data]
        cum_vals = [d["cum_var"] for d in self.explained_variance_data]
        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                x=x_vals, y=y_vals, name="Individual Variance", marker_color="#3b82f6"
            )
        )
        fig.add_trace(
            go.Scatter(
                x=x_vals,
                y=cum_vals,
                name="Cumulative Variance",
                mode="lines+markers",
                yaxis="y2",
                line=dict(color="#fbbf24", width=2),
            )
        )
        fig.update_layout(
            title="PCA Explained Variance",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=40, b=20),
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1
            ),
            yaxis=dict(title="Variance Ratio", showgrid=True, gridcolor="#334155"),
            yaxis2=dict(
                title="Cumulative",
                overlaying="y",
                side="right",
                range=[0, 1.1],
                showgrid=False,
            ),
            xaxis=dict(showgrid=False),
        )
        return fig

    @rx.var
    def scatter_3d_figure(self) -> go.Figure:
        if not self.scatter_3d_data:
            return go.Figure()
        df = pd.DataFrame(self.scatter_3d_data)
        fig = go.Figure()
        clusters = sorted(df["cluster"].unique())
        colors = [
            "#ef4444",
            "#f97316",
            "#f59e0b",
            "#84cc16",
            "#10b981",
            "#06b6d4",
            "#3b82f6",
            "#6366f1",
            "#8b5cf6",
            "#d946ef",
            "#f43f5e",
        ]
        for i, cluster in enumerate(clusters):
            cluster_df = df[df["cluster"] == cluster]
            color = colors[i % len(colors)]
            fig.add_trace(
                go.Scatter3d(
                    x=cluster_df["x"],
                    y=cluster_df["y"],
                    z=cluster_df["z"],
                    mode="markers",
                    name=f"Cluster {cluster}",
                    text=cluster_df.apply(
                        lambda r: f"{r['ticker']}<br>{r['sector']}", axis=1
                    ),
                    hoverinfo="text",
                    marker=dict(size=5, color=color, opacity=0.8),
                )
            )
        fig.update_layout(
            title="S&P 500 PCA Structure (11 Clusters)",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=40, b=0),
            scene=dict(
                xaxis=dict(
                    title="PC1", gridcolor="#334155", backgroundcolor="rgba(0,0,0,0)"
                ),
                yaxis=dict(
                    title="PC2", gridcolor="#334155", backgroundcolor="rgba(0,0,0,0)"
                ),
                zaxis=dict(
                    title="PC3", gridcolor="#334155", backgroundcolor="rgba(0,0,0,0)"
                ),
            ),
            legend=dict(itemsizing="constant"),
        )
        return fig

    @rx.var
    def attribution_chart_figure(self) -> go.Figure:
        if not self.cluster_sector_data:
            return go.Figure()
        df = pd.DataFrame(self.cluster_sector_data)
        fig = go.Figure()
        sectors = sorted(list(set((t for t in TICKER_TO_SECTOR.values()))))
        for sector in sectors:
            sector_data = df[df["sector"] == sector]
            if not sector_data.empty:
                fig.add_trace(
                    go.Bar(
                        name=sector,
                        x=sector_data["cluster"],
                        y=sector_data["count"],
                        text=sector_data["tickers"],
                        hovertemplate="<b>%{x}</b><br>%{y} stocks<br>%{text}",
                    )
                )
        fig.update_layout(
            title="Cluster Composition by Sector",
            barmode="stack",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=40, b=20),
            xaxis=dict(title="Cluster ID", showgrid=False),
            yaxis=dict(title="Number of Stocks", gridcolor="#334155"),
            legend=dict(
                orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5
            ),
        )
        return fig

    @rx.var
    def raw_heatmap_figure(self) -> go.Figure:
        if not self.heatmap_raw_z:
            return go.Figure()
        return self._create_heatmap(
            self.heatmap_raw_z,
            self.heatmap_raw_x,
            self.heatmap_raw_y,
            "Raw Correlation Matrix",
        )

    @rx.var
    def clustered_heatmap_figure(self) -> go.Figure:
        if not self.heatmap_clustered_z:
            return go.Figure()
        return self._create_heatmap(
            self.heatmap_clustered_z,
            self.heatmap_clustered_x,
            self.heatmap_clustered_y,
            "Clustered Correlation Matrix",
        )

    def _create_heatmap(self, z, x, y, title):
        fig = go.Figure(
            data=go.Heatmap(z=z, x=x, y=y, colorscale="RdBu_r", zmin=-1, zmax=1)
        )
        fig.update_layout(
            title=title,
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis=dict(showticklabels=False),
            yaxis=dict(showticklabels=False),
        )
        return fig

    @rx.event(background=True)
    async def load_pca_data(self):
        async with self:
            if self.explained_variance_data:
                return
            self.is_loading = True
            self.error_message = ""
        try:
            tickers_str = " ".join(FLAT_TICKERS)
            data = yf.download(tickers_str, period="2y", interval="1d", progress=False)[
                "Close"
            ]
            if data.empty:
                raise Exception("Failed to download data from Yahoo Finance")
            returns = data.pct_change().dropna()
            valid_tickers = returns.columns.tolist()
            pca = PCA(n_components=10)
            pca_features = pca.fit_transform(returns.T)
            ev_ratio = pca.explained_variance_ratio_
            cum_ev = np.cumsum(ev_ratio)
            ev_data = [
                {"pc": f"PC{i + 1}", "var": float(v), "cum_var": float(c)}
                for i, (v, c) in enumerate(zip(ev_ratio, cum_ev))
            ]
            n_clusters = 11
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            clusters = kmeans.fit_predict(pca_features)
            scatter_data = []
            for i, ticker in enumerate(valid_tickers):
                scatter_data.append(
                    {
                        "ticker": ticker,
                        "sector": TICKER_TO_SECTOR.get(ticker, "Unknown"),
                        "cluster": int(clusters[i]),
                        "x": float(pca_features[i, 0]),
                        "y": float(pca_features[i, 1]),
                        "z": float(pca_features[i, 2]),
                    }
                )
            corr_matrix = returns.corr()
            raw_z = corr_matrix.values.tolist()
            raw_x = corr_matrix.columns.tolist()
            sorted_indices = np.argsort(clusters)
            sorted_tickers = [valid_tickers[i] for i in sorted_indices]
            clustered_corr = returns[sorted_tickers].corr()
            clus_z = clustered_corr.values.tolist()
            clus_x = clustered_corr.columns.tolist()
            df_scatter = pd.DataFrame(scatter_data)
            attr_data = []
            for cluster in range(n_clusters):
                cluster_subset = df_scatter[df_scatter["cluster"] == cluster]
                sector_counts = cluster_subset["sector"].value_counts()
                for sector, count in sector_counts.items():
                    tickers_in_group = ", ".join(
                        cluster_subset[cluster_subset["sector"] == sector][
                            "ticker"
                        ].tolist()
                    )
                    attr_data.append(
                        {
                            "cluster": f"C{cluster}",
                            "sector": sector,
                            "count": int(count),
                            "tickers": tickers_in_group,
                        }
                    )
            async with self:
                self.explained_variance_data = ev_data
                self.scatter_3d_data = scatter_data
                self.heatmap_raw_z = raw_z
                self.heatmap_raw_x = raw_x
                self.heatmap_raw_y = raw_x
                self.heatmap_clustered_z = clus_z
                self.heatmap_clustered_x = clus_x
                self.heatmap_clustered_y = clus_x
                self.cluster_sector_data = attr_data
                self.is_loading = False
        except Exception as e:
            logging.exception(f"PCA Analysis Error: {e}")
            async with self:
                self.error_message = f"Analysis failed: {str(e)}"
                self.is_loading = False