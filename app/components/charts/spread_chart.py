import reflex as rx
from app.states.treasury_state import TreasuryState


def spread_chart() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3(
                "Recession Indicator", class_name="text-slate-200 font-semibold mb-1"
            ),
            rx.el.p(
                "10Y - 3M Term Spread (Negative = Inversion/Recession Signal)",
                class_name="text-slate-500 text-xs mb-4",
            ),
            class_name="flex flex-col",
        ),
        rx.cond(
            TreasuryState.spread_data,
            rx.plotly(data=TreasuryState.figure_spread, height="350px"),
            rx.el.div(
                class_name="h-[350px] w-full bg-slate-900/50 rounded-lg animate-pulse"
            ),
        ),
        class_name="p-5 bg-slate-800 rounded-xl border border-slate-700 shadow-xl h-full col-span-1",
    )