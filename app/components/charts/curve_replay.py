import reflex as rx
from app.states.treasury_state import TreasuryState


def control_button(icon: str, on_click, active: bool = False):
    return rx.el.button(
        rx.icon(icon, size=18, class_name="text-slate-200"),
        on_click=on_click,
        class_name=f"p-2 rounded-lg transition-all {rx.cond(active, 'bg-blue-600 hover:bg-blue-700', 'bg-slate-700 hover:bg-slate-600')}",
    )


def curve_replay() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.h3(
                    "Monthly Curve Replay", class_name="text-slate-200 font-semibold"
                ),
                rx.el.span(
                    TreasuryState.current_date_display,
                    class_name="text-blue-400 font-mono font-bold text-lg",
                ),
                class_name="flex justify-between items-center mb-4",
            ),
            rx.cond(
                TreasuryState.chart_data,
                rx.plotly(data=TreasuryState.figure_replay, height="350px"),
                rx.el.div(
                    class_name="h-[350px] w-full bg-slate-900/50 rounded-lg animate-pulse"
                ),
            ),
            rx.el.div(
                rx.el.div(
                    control_button(
                        rx.cond(TreasuryState.is_playing, "pause", "play"),
                        TreasuryState.toggle_playback,
                        active=TreasuryState.is_playing,
                    ),
                    rx.el.div(
                        rx.el.button(
                            "1x",
                            on_click=lambda: TreasuryState.change_speed("slow"),
                            class_name="text-xs px-2 py-1 bg-slate-700 text-slate-300 rounded hover:text-white",
                        ),
                        rx.el.button(
                            "2x",
                            on_click=lambda: TreasuryState.change_speed("normal"),
                            class_name="text-xs px-2 py-1 bg-slate-700 text-slate-300 rounded hover:text-white",
                        ),
                        rx.el.button(
                            "5x",
                            on_click=lambda: TreasuryState.change_speed("fast"),
                            class_name="text-xs px-2 py-1 bg-slate-700 text-slate-300 rounded hover:text-white",
                        ),
                        class_name="flex gap-1",
                    ),
                    class_name="flex items-center gap-4",
                ),
                rx.el.div(
                    rx.el.input(
                        type="range",
                        min="0",
                        max=TreasuryState.max_date_index,
                        default_value=TreasuryState.selected_date_index,
                        key=TreasuryState.selected_date_index.to_string(),
                        on_change=TreasuryState.set_date_index_from_slider.throttle(
                            100
                        ),
                        class_name="w-full h-2 bg-slate-700 rounded-lg appearance-none cursor-pointer accent-blue-500",
                    ),
                    class_name="flex-1 px-4",
                ),
                class_name="flex items-center mt-4 bg-slate-900/50 p-3 rounded-lg border border-slate-700/50",
            ),
            class_name="flex flex-col h-full",
        ),
        class_name="p-5 bg-slate-800 rounded-xl border border-slate-700 shadow-xl h-full col-span-1",
    )