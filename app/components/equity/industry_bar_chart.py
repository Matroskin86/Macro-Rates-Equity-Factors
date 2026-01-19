import reflex as rx
from app.states.equity_state import EquityState


def industry_bar_chart() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3(
                "Thematic Rotation (1-Month)",
                class_name="text-slate-200 font-semibold mb-1",
            ),
            rx.el.p(
                "Industry-level leaders and laggards",
                class_name="text-slate-500 text-xs mb-4",
            ),
            class_name="flex flex-col",
        ),
        rx.cond(
            EquityState.is_loading,
            rx.el.div(
                class_name="h-[450px] w-full bg-slate-900/50 rounded-lg animate-pulse"
            ),
            rx.plotly(data=EquityState.industry_bar_figure, height="450px"),
        ),
        class_name="p-5 bg-slate-800 rounded-xl border border-slate-700 shadow-xl h-full w-full",
    )