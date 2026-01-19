import reflex as rx
from app.states.treasury_state import TreasuryState


def yield_curve_3d() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h3(
                "Yield Curve Surface Evolution",
                class_name="text-slate-200 font-semibold mb-1",
            ),
            rx.el.p(
                "3D visualization of term structure dynamics over time",
                class_name="text-slate-500 text-xs mb-4",
            ),
            class_name="flex flex-col",
        ),
        rx.cond(
            TreasuryState.chart_data,
            rx.plotly(
                data=TreasuryState.figure_3d_surface, height="500px", user_select=True
            ),
            rx.el.div(
                rx.spinner(color="blue", size="3"),
                class_name="h-[500px] w-full flex items-center justify-center border border-slate-800 rounded-lg bg-slate-900/50",
            ),
        ),
        class_name="p-5 bg-slate-800 rounded-xl border border-slate-700 shadow-xl h-full flex flex-col",
    )