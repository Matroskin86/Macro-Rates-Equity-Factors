import reflex as rx
from app.states.equity_state import EquityState


def sector_returns_bar() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3(
                "Sector Alpha: YTD vs 1-Year",
                class_name="text-slate-200 font-semibold mb-1",
            ),
            rx.el.p(
                "Relative performance across GICS sectors",
                class_name="text-slate-500 text-xs mb-4",
            ),
            class_name="flex flex-col",
        ),
        rx.cond(
            EquityState.is_loading,
            rx.el.div(
                class_name="h-[300px] w-full bg-slate-900/50 rounded-lg animate-pulse"
            ),
            rx.plotly(data=EquityState.sector_bar_figure, height="300px"),
        ),
        class_name="p-5 bg-slate-800 rounded-xl border border-slate-700 shadow-xl h-full col-span-1",
    )