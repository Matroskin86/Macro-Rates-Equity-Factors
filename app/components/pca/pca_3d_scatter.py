import reflex as rx
from app.states.pca_state import PCAState


def pca_3d_scatter() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3(
                "S&P 500 Market Geometry",
                class_name="text-slate-200 font-semibold mb-1",
            ),
            rx.el.p(
                "3D Feature Space (PC1, PC2, PC3) colored by K-Means Cluster",
                class_name="text-slate-500 text-xs mb-4",
            ),
            class_name="flex flex-col",
        ),
        rx.cond(
            PCAState.is_loading,
            rx.el.div(
                rx.spinner(color="blue", size="3"),
                class_name="h-[600px] w-full flex items-center justify-center bg-slate-900/50 rounded-lg animate-pulse",
            ),
            rx.plotly(
                data=PCAState.scatter_3d_figure, height="600px", user_select=True
            ),
        ),
        class_name="p-5 bg-slate-800 rounded-xl border border-slate-700 shadow-xl h-full col-span-1 lg:col-span-2",
    )