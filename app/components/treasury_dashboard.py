import reflex as rx
from app.states.treasury_state import TreasuryState
from app.components.charts.yield_curve_3d import yield_curve_3d
from app.components.charts.yield_heatmap import yield_heatmap
from app.components.charts.curve_replay import curve_replay
from app.components.charts.spread_chart import spread_chart


def treasury_dashboard() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                yield_curve_3d(),
                yield_heatmap(),
                class_name="grid grid-cols-1 lg:grid-cols-2 gap-6",
            ),
            rx.el.div(
                curve_replay(),
                spread_chart(),
                class_name="grid grid-cols-1 lg:grid-cols-2 gap-6",
            ),
            class_name="flex flex-col gap-6 w-full max-w-[1600px] mx-auto px-4 sm:px-6 lg:px-8 py-8",
        ),
        rx.cond(
            TreasuryState.data_error != "",
            rx.el.div(
                rx.icon("trending_down", class_name="text-red-500 mr-2"),
                rx.el.span(
                    TreasuryState.data_error, class_name="text-red-200 font-medium"
                ),
                class_name="fixed bottom-4 right-4 bg-red-900/90 border border-red-700 p-4 rounded-lg shadow-2xl flex items-center animate-in fade-in slide-in-from-bottom-4",
            ),
        ),
        class_name="min-h-screen bg-slate-950 text-slate-200 font-sans pb-20",
    )