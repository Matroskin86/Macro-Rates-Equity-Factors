import reflex as rx
from app.states.equity_state import EquityState


def cumulative_growth_chart() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3(
                "Sector Momentum Trends", class_name="text-slate-200 font-semibold mb-1"
            ),
            rx.el.p(
                "Normalized YTD growth trajectories",
                class_name="text-slate-500 text-xs mb-4",
            ),
            class_name="flex flex-col",
        ),
        rx.cond(
            EquityState.is_loading,
            rx.el.div(
                class_name="h-[300px] w-full bg-slate-900/50 rounded-lg animate-pulse"
            ),
            rx.plotly(data=EquityState.cumulative_chart_figure, height="300px"),
        ),
        class_name="p-5 bg-slate-800 rounded-xl border border-slate-700 shadow-xl h-full col-span-1",
    )