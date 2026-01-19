import reflex as rx
from app.states.pca_state import PCAState


def cluster_sector_breakdown() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3(
                "Cluster Attribution", class_name="text-slate-200 font-semibold mb-1"
            ),
            rx.el.p(
                "Sector composition of each identified cluster (Hover to see tickers)",
                class_name="text-slate-500 text-xs mb-4",
            ),
            class_name="flex flex-col",
        ),
        rx.cond(
            PCAState.is_loading,
            rx.el.div(
                rx.spinner(color="blue", size="3"),
                class_name="h-[400px] w-full flex items-center justify-center bg-slate-900/50 rounded-lg animate-pulse",
            ),
            rx.plotly(data=PCAState.attribution_chart_figure, height="400px"),
        ),
        class_name="p-5 bg-slate-800 rounded-xl border border-slate-700 shadow-xl h-full col-span-1",
    )