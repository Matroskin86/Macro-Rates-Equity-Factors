import reflex as rx
from app.states.treasury_state import TreasuryState


def yield_heatmap() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3(
                "Yield Intensity Heatmap",
                class_name="text-slate-200 font-semibold mb-1",
            ),
            rx.el.p(
                "Regime analysis: Red (High Yields) vs Blue (Low Yields)",
                class_name="text-slate-500 text-xs mb-4",
            ),
            class_name="flex flex-col",
        ),
        rx.cond(
            TreasuryState.chart_data,
            rx.plotly(data=TreasuryState.figure_heatmap, height="500px"),
            rx.el.div(
                rx.spinner(color="blue", size="3"),
                class_name="h-[500px] w-full flex items-center justify-center border border-slate-800 rounded-lg bg-slate-900/50",
            ),
        ),
        class_name="p-5 bg-slate-800 rounded-xl border border-slate-700 shadow-xl h-full flex flex-col",
    )