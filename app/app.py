import reflex as rx
from app.states.treasury_state import TreasuryState
from app.states.pca_state import PCAState
from app.states.equity_state import EquityState
from app.components.header import header
from app.components.treasury_dashboard import treasury_dashboard
from app.components.pca_dashboard import pca_dashboard
from app.components.equity_dashboard import equity_dashboard


def index() -> rx.Component:
    return rx.el.div(
        header(), treasury_dashboard(), class_name="min-h-screen bg-slate-950 font-sans"
    )


def pca_page() -> rx.Component:
    return rx.el.div(
        header(), pca_dashboard(), class_name="min-h-screen bg-slate-950 font-sans"
    )


def equity_page() -> rx.Component:
    return rx.el.div(
        header(), equity_dashboard(), class_name="min-h-screen bg-slate-950 font-sans"
    )


app = rx.App(
    theme=rx.theme(appearance="light"),
    head_components=[
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;700&display=swap",
            rel="stylesheet",
        ),
    ],
    stylesheets=[
        "https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css"
    ],
)
app.add_page(
    index,
    route="/",
    on_load=TreasuryState.load_data,
    title="US Treasury Analytics | Market Dashboard",
)
app.add_page(
    pca_page,
    route="/pca",
    on_load=PCAState.load_pca_data,
    title="S&P 500 PCA & Clustering | Market Dashboard",
)
app.add_page(
    equity_page,
    route="/equities",
    on_load=EquityState.load_equity_data,
    title="U.S. Equity Analytics | Market Dashboard",
)