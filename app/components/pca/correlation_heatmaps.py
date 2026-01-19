import reflex as rx
from app.states.pca_state import PCAState


def correlation_heatmaps() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3(
                "Correlation Regime Detection",
                class_name="text-slate-200 font-semibold mb-1",
            ),
            rx.el.p(
                "Left: Unstructured Raw Correlations vs. Right: Cluster-Sorted Structure",
                class_name="text-slate-500 text-xs mb-4",
            ),
            class_name="flex flex-col",
        ),
        rx.cond(
            PCAState.is_loading,
            rx.el.div(
                rx.el.div(
                    class_name="h-[400px] bg-slate-900/50 rounded-lg animate-pulse"
                ),
                rx.el.div(
                    class_name="h-[400px] bg-slate-900/50 rounded-lg animate-pulse"
                ),
                class_name="grid grid-cols-1 md:grid-cols-2 gap-4",
            ),
            rx.el.div(
                rx.plotly(data=PCAState.raw_heatmap_figure, height="400px"),
                rx.plotly(data=PCAState.clustered_heatmap_figure, height="400px"),
                class_name="grid grid-cols-1 md:grid-cols-2 gap-4",
            ),
        ),
        class_name="p-5 bg-slate-800 rounded-xl border border-slate-700 shadow-xl h-full col-span-1 lg:col-span-2",
    )