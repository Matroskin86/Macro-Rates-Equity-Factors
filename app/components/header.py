import reflex as rx
from datetime import datetime
from app.states.treasury_state import TreasuryState


def nav_item(text: str, url: str) -> rx.Component:
    return rx.el.a(
        text,
        href=url,
        class_name=rx.cond(
            rx.State.router.page.path == url,
            "px-4 py-2 text-sm font-medium rounded-lg transition-colors cursor-pointer bg-slate-700 text-blue-400 border border-slate-600 shadow-sm",
            "px-4 py-2 text-sm font-medium rounded-lg transition-colors cursor-pointer text-slate-400 hover:text-slate-200 hover:bg-slate-800",
        ),
    )


def header() -> rx.Component:
    return rx.el.header(
        rx.el.div(
            rx.el.div(
                rx.icon("trending-up", class_name="text-blue-500 h-6 w-6 mr-3"),
                rx.el.h1(
                    "US MARKETS",
                    class_name="text-lg font-bold tracking-wider text-slate-100",
                ),
                rx.el.span(
                    "ANALYTICS",
                    class_name="text-lg font-light tracking-widest text-slate-400 ml-2",
                ),
                class_name="flex items-center",
            ),
            rx.el.nav(
                nav_item("Treasuries", url="/"),
                nav_item("Equities", url="/equities"),
                nav_item("PCA & Clustering", url="/pca"),
                class_name="flex items-center gap-2 mx-8 hidden md:flex",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.span(
                        "DATA AS OF",
                        class_name="text-[10px] uppercase text-slate-500 font-bold mb-0.5",
                    ),
                    rx.el.span(
                        TreasuryState.last_updated,
                        class_name="text-xs font-mono text-emerald-400",
                    ),
                    class_name="flex flex-col items-end mr-4",
                ),
                rx.cond(
                    TreasuryState.is_loading,
                    rx.spinner(size="2", color="blue"),
                    rx.icon("circle_check_big", class_name="text-emerald-500 h-5 w-5"),
                ),
                class_name="flex items-center ml-auto",
            ),
            class_name="flex items-center justify-between w-full max-w-[1600px] mx-auto px-4 sm:px-6 lg:px-8 h-16",
        ),
        class_name="w-full bg-slate-900 border-b border-slate-800 sticky top-0 z-50 backdrop-blur-md bg-opacity-90",
    )