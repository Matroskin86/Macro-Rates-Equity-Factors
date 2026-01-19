import reflex as rx
from app.states.equity_state import EquityState


def bubble_scatter() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3(
                "Market Breadth & Dispersion",
                class_name="text-slate-200 font-semibold mb-1",
            ),
            rx.el.p(
                "Short-term (1M) vs Medium-term (YTD) Reversal/Momentum",
                class_name="text-slate-500 text-xs mb-4",
            ),
            class_name="flex flex-col",
        ),
        rx.cond(
            EquityState.is_loading,
            rx.el.div(
                rx.spinner(color="blue", size="3"),
                class_name="h-[450px] w-full flex items-center justify-center bg-slate-900/50 rounded-lg animate-pulse",
            ),
            rx.plotly(data=EquityState.bubble_chart_figure, height="450px"),
        ),
        class_name="p-5 bg-slate-800 rounded-xl border border-slate-700 shadow-xl h-full w-full",
    )