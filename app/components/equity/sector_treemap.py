import reflex as rx
from app.states.equity_state import EquityState


def sector_treemap() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3(
                "S&P 500 Performance Map (YTD)",
                class_name="text-slate-200 font-semibold mb-1",
            ),
            rx.el.p(
                "Size = Market Cap Weight | Color = YTD Return",
                class_name="text-slate-500 text-xs mb-4",
            ),
            class_name="flex flex-col",
        ),
        rx.cond(
            EquityState.is_loading,
            rx.el.div(
                rx.spinner(color="blue", size="3"),
                class_name="h-[400px] w-full flex items-center justify-center bg-slate-900/50 rounded-lg animate-pulse",
            ),
            rx.plotly(data=EquityState.treemap_figure, height="400px"),
        ),
        class_name="p-5 bg-slate-800 rounded-xl border border-slate-700 shadow-xl h-full col-span-1 lg:col-span-2",
    )