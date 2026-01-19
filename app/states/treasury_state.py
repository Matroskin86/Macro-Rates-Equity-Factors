import reflex as rx
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import numpy as np
from datetime import datetime
import asyncio
import logging


class TreasuryState(rx.State):
    is_loading: bool = False
    data_error: str = ""
    last_updated: str = ""
    dates: list[str] = []
    maturities: list[str] = ["3M", "5Y", "10Y", "30Y"]
    chart_data: list[dict] = []
    spread_data: list[dict] = []
    selected_date_index: int = 0
    is_playing: bool = False
    playback_speed: float = 0.1

    @rx.var
    def current_date_display(self) -> str:
        if not self.dates or self.selected_date_index >= len(self.dates):
            return "Loading..."
        return self.dates[self.selected_date_index]

    @rx.var
    def max_date_index(self) -> int:
        return max(0, len(self.dates) - 1)

    @rx.var
    def current_curve_data(self) -> list[dict]:
        """Returns the yield curve data for the currently selected date."""
        if not self.chart_data or self.selected_date_index >= len(self.chart_data):
            return []
        row = self.chart_data[self.selected_date_index]
        return [
            {"maturity": "3M", "yield": row.get("3M"), "order": 0},
            {"maturity": "5Y", "yield": row.get("5Y"), "order": 1},
            {"maturity": "10Y", "yield": row.get("10Y"), "order": 2},
            {"maturity": "30Y", "yield": row.get("30Y"), "order": 3},
        ]

    @rx.var
    def figure_3d_surface(self) -> go.Figure:
        """Generates the 3D Surface Plot of the Yield Curve History."""
        if not self.chart_data:
            return go.Figure()
        step = 1
        subset_data = self.chart_data[::step]
        subset_dates = self.dates[::step]
        z_data = []
        for row in subset_data:
            z_row = [row.get(m) for m in self.maturities]
            z_data.append(z_row)
        fig = go.Figure(
            data=[
                go.Surface(
                    z=z_data,
                    x=self.maturities,
                    y=subset_dates,
                    colorscale="RdBu_r",
                    colorbar=dict(title=dict(text="Yield (%)")),
                    contours_z=dict(
                        show=True,
                        usecolormap=True,
                        highlightcolor="limegreen",
                        project_z=True,
                    ),
                )
            ]
        )
        fig.update_layout(
            autosize=True,
            title="Yield Curve Evolution (Monthly)",
            title_font=dict(size=14, color="#e2e8f0"),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#94a3b8"),
            margin=dict(l=0, r=0, b=0, t=30),
            scene=dict(
                xaxis=dict(title="Maturity", gridcolor="#334155", showbackground=False),
                yaxis=dict(title="Date", gridcolor="#334155", showbackground=False),
                zaxis=dict(title="Yield %", gridcolor="#334155", showbackground=False),
                camera=dict(eye=dict(x=1.8, y=1.8, z=0.8)),
            ),
        )
        return fig

    @rx.var
    def figure_heatmap(self) -> go.Figure:
        """Generates the 2D Heatmap."""
        if not self.chart_data:
            return go.Figure()
        z_data = [[row.get(m) for row in self.chart_data] for m in self.maturities]
        fig = go.Figure(
            data=go.Heatmap(
                z=z_data,
                x=self.dates,
                y=self.maturities,
                colorscale="RdBu_r",
                colorbar=dict(title=dict(text="Yield %", side="right")),
            )
        )
        fig.update_layout(
            title="Yield Intensity Heatmap",
            title_font=dict(size=14, color="#e2e8f0"),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#94a3b8"),
            margin=dict(l=50, r=0, b=30, t=30),
            xaxis=dict(gridcolor="#334155"),
            yaxis=dict(gridcolor="#334155"),
        )
        return fig

    @rx.var
    def figure_replay(self) -> go.Figure:
        """Generates the snapshot line chart for the Replay Player."""
        current_data = self.current_curve_data
        if not current_data:
            return go.Figure()
        x_vals = [d["maturity"] for d in current_data]
        y_vals = [d["yield"] for d in current_data]
        prev_y_vals = []
        if self.selected_date_index > 0:
            prev_row = self.chart_data[self.selected_date_index - 1]
            prev_y_vals = [prev_row.get(m) for m in self.maturities]
        data = []
        if prev_y_vals:
            data.append(
                go.Scatter(
                    x=x_vals,
                    y=prev_y_vals,
                    mode="lines",
                    line=dict(color="rgba(255,255,255,0.2)", width=1, dash="dot"),
                    name="Prev Month",
                )
            )
        data.append(
            go.Scatter(
                x=x_vals,
                y=y_vals,
                mode="lines+markers",
                line=dict(color="#38bdf8", width=3, shape="spline"),
                marker=dict(size=8, color="#0ea5e9"),
                name="Current",
                fill="tozeroy",
                fillcolor="rgba(56, 189, 248, 0.1)",
            )
        )
        fig = go.Figure(data=data)
        fig.update_layout(
            title=f"Yield Curve Snapshot: {self.current_date_display}",
            title_font=dict(size=14, color="#e2e8f0"),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#94a3b8"),
            margin=dict(l=40, r=20, b=30, t=40),
            xaxis=dict(title="Maturity", gridcolor="#334155", zeroline=False),
            yaxis=dict(
                title="Yield %", gridcolor="#334155", zeroline=False, range=[0, 16]
            ),
            showlegend=False,
        )
        return fig

    @rx.var
    def figure_spread(self) -> go.Figure:
        """Generates the 10Y-3M Spread Area Chart."""
        if not self.spread_data:
            return go.Figure()
        dates = [d["Date"] for d in self.spread_data]
        spreads = [d["Spread"] for d in self.spread_data]
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=dates,
                y=spreads,
                mode="lines",
                line=dict(color="#fbbf24", width=1),
                fill="tozeroy",
                name="10Y-3M Spread",
            )
        )
        fig.add_hline(y=0, line_dash="dash", line_color="white", opacity=0.5)
        fig.update_layout(
            title="Recession Indicator: 10Y - 3M Treasury Spread",
            title_font=dict(size=14, color="#e2e8f0"),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#94a3b8"),
            margin=dict(l=40, r=20, b=30, t=40),
            xaxis=dict(gridcolor="#334155"),
            yaxis=dict(title="Spread (bps)", gridcolor="#334155"),
            shapes=[],
        )
        return fig

    @rx.event(background=True)
    async def load_data(self):
        async with self:
            if self.chart_data:
                return
            self.is_loading = True
            self.data_error = ""
        try:
            tickers = {"^IRX": "3M", "^FVX": "5Y", "^TNX": "10Y", "^TYX": "30Y"}
            df_list = []
            for ticker, label in tickers.items():
                t = yf.Ticker(ticker)
                hist = t.history(period="max")
                if not hist.empty:
                    s = hist["Close"].rename(label)
                    df_list.append(s)
            if df_list:
                df = pd.concat(df_list, axis=1)
                try:
                    df_monthly = df.resample("ME").mean()
                except Exception as e:
                    logging.exception(f"Resampling error, falling back to 'M': {e}")
                    df_monthly = df.resample("M").mean()
                df_monthly = df_monthly.interpolate(method="linear", limit=2)
                df_monthly = df_monthly.dropna(how="any")
                df_monthly = df_monthly.reset_index()
                df_monthly["Spread"] = df_monthly["10Y"] - df_monthly["3M"]
                dates_str = df_monthly["Date"].dt.strftime("%Y-%m-%d").tolist()
                chart_data_dicts = df_monthly.to_dict("records")
                for row in chart_data_dicts:
                    row["Date"] = row["Date"].strftime("%Y-%m-%d")
                async with self:
                    self.dates = dates_str
                    self.chart_data = chart_data_dicts
                    self.spread_data = [
                        {"Date": r["Date"], "Spread": r["Spread"]}
                        for r in chart_data_dicts
                    ]
                    self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    self.selected_date_index = len(self.dates) - 1
                    self.is_loading = False
            else:
                async with self:
                    self.data_error = "No data returned from API."
                    self.is_loading = False
        except Exception as e:
            logging.exception(f"Error fetching treasury data: {e}")
            async with self:
                self.data_error = f"Failed to load data: {str(e)}"
                self.is_loading = False

    @rx.event
    def set_date_index(self, value: list[int]):
        """Handler for the slider (deprecated or used if list passed)."""
        if value:
            self.selected_date_index = value[0]

    @rx.event
    def set_date_index_from_slider(self, value: str):
        """Handler for the HTML input range slider which returns a string."""
        try:
            self.selected_date_index = int(float(value))
        except ValueError as e:
            logging.exception(f"Error parsing slider value: {e}")

    @rx.event
    def toggle_playback(self):
        self.is_playing = not self.is_playing
        if self.is_playing:
            return TreasuryState.playback_step

    @rx.event(background=True)
    async def playback_step(self):
        while True:
            async with self:
                if not self.is_playing:
                    break
                next_idx = self.selected_date_index + 1
                if next_idx >= len(self.dates):
                    self.selected_date_index = 0
                else:
                    self.selected_date_index = next_idx
            await asyncio.sleep(self.playback_speed)

    @rx.event
    def change_speed(self, speed: str):
        if speed == "slow":
            self.playback_speed = 0.3
        elif speed == "normal":
            self.playback_speed = 0.1
        elif speed == "fast":
            self.playback_speed = 0.05