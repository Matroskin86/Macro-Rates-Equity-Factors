import reflex as rx
from app.states.equity_state import EquityState
from app.components.equity.sector_treemap import sector_treemap
from app.components.equity.sector_returns_bar import sector_returns_bar
from app.components.equity.cumulative_growth_chart import cumulative_growth_chart
from app.components.equity.bubble_scatter import bubble_scatter
from app.components.equity.industry_bar_chart import industry_bar_chart


def equity_dashboard() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    rx.el.h2(
                        "U.S. Equity Performance",
                        class_name="text-2xl font-bold text-slate-100",
                    ),
                    rx.el.p(
                        "Sector, Industry, and Constituent Analysis",
                        class_name="text-slate-400 text-sm mt-1",
                    ),
                    class_name="flex flex-col mb-2",
                ),
                sector_treemap(),
                rx.el.div(
                    sector_returns_bar(),
                    cumulative_growth_chart(),
                    class_name="grid grid-cols-1 lg:grid-cols-2 gap-6",
                ),
                rx.el.div(
                    bubble_scatter(),
                    industry_bar_chart(),
                    class_name="grid grid-cols-1 lg:grid-cols-2 gap-6",
                ),
                class_name="flex flex-col gap-6",
            ),
            class_name="w-full max-w-[1600px] mx-auto px-4 sm:px-6 lg:px-8 py-8",
        ),
        rx.cond(
            EquityState.error_message != "",
            rx.el.div(
                rx.icon("trending_down", class_name="text-red-500 mr-2"),
                rx.el.span(
                    EquityState.error_message, class_name="text-red-200 font-medium"
                ),
                class_name="fixed bottom-4 right-4 bg-red-900/90 border border-red-700 p-4 rounded-lg shadow-2xl flex items-center animate-in fade-in slide-in-from-bottom-4",
            ),
        ),
        class_name="min-h-screen bg-slate-950 text-slate-200 font-sans pb-20",
    )