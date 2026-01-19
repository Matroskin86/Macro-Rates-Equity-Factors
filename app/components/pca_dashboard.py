import reflex as rx
from app.states.pca_state import PCAState
from app.components.pca.explained_variance_chart import explained_variance_chart
from app.components.pca.pca_3d_scatter import pca_3d_scatter
from app.components.pca.correlation_heatmaps import correlation_heatmaps
from app.components.pca.cluster_sector_breakdown import cluster_sector_breakdown


def pca_dashboard() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.h2(
                    "S&P 500 Dimensionality Reduction",
                    class_name="text-2xl font-bold text-slate-100",
                ),
                rx.el.p(
                    "K-Means clustering on top 80 liquid stocks using 2-Year daily returns",
                    class_name="text-slate-400 text-sm mt-1",
                ),
                class_name="flex flex-col mb-4",
            ),
            rx.el.div(
                explained_variance_chart(),
                cluster_sector_breakdown(),
                class_name="grid grid-cols-1 lg:grid-cols-2 gap-6",
            ),
            pca_3d_scatter(),
            correlation_heatmaps(),
            class_name="flex flex-col gap-6 w-full max-w-[1600px] mx-auto px-4 sm:px-6 lg:px-8 py-8",
        ),
        rx.cond(
            PCAState.error_message != "",
            rx.el.div(
                rx.icon("trending_down", class_name="text-red-500 mr-2"),
                rx.el.span(
                    PCAState.error_message, class_name="text-red-200 font-medium"
                ),
                class_name="fixed bottom-4 right-4 bg-red-900/90 border border-red-700 p-4 rounded-lg shadow-2xl flex items-center animate-in fade-in slide-in-from-bottom-4",
            ),
        ),
        class_name="min-h-screen bg-slate-950 text-slate-200 font-sans pb-20",
    )