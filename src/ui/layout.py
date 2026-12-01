"""Screen composition: HUD on top, centered playfield, control dock on bottom.

Android 15 runs edge-to-edge, so the window spans the full screen behind the
status bar and gesture bar. Insets are read from the system and applied as
padding, keeping the HUD and dock clear of them.
"""
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.utils import platform

from src.ui.theme import (
    BTN, BTN_PRESSED, DOCK_CONTENT_DP, FALLBACK_BOTTOM_DP, FALLBACK_TOP_DP,
    HUD_CONTENT_DP, MARGIN_DP, SPACING_DP, TEXT, TEXT_BUTTON_SP,
    TEXT_CAPTION_SP, TEXT_DIM, TEXT_VALUE_SP,
)
from src.ui.board_widget import BoardWidget, PreviewWidget
from src.ui.controls_widget import ControlsWidget


def read_system_insets():
    """Return (top_px, bottom_px) covering status bar, cutout, and gesture bar.

    On Android this asks the window for its system-bar and cutout insets via
    pyjnius. On desktop it returns zero so the layout can be previewed in full.
    """
    if platform != "android":
        return 0, 0
    try:
        from jnius import autoclass

        activity = autoclass("org.kivy.android.PythonActivity").mActivity
        insets = activity.getWindow().getDecorView().getRootWindowInsets()
        if insets is None:
            raise RuntimeError("window not attached yet")
        insets_type = autoclass("android.view.WindowInsets$Type")
        mask = insets_type.systemBars() | insets_type.displayCutout()
        bars = insets.getInsetsIgnoringVisibility(mask)
        return int(bars.top), int(bars.bottom)
    except Exception:
        return int(dp(FALLBACK_TOP_DP)), int(dp(FALLBACK_BOTTOM_DP))


def _text(text, size_sp, dim=False):
    lbl = Label(
        text=text,
        font_size=sp(size_sp),
        color=TEXT_DIM if dim else TEXT,
        halign="left",
        valign="middle",
    )
    lbl.bind(size=lambda inst, val: setattr(inst, "text_size", val))
    return lbl


class HUD(BoxLayout):
    """Top bar: score stats, next-piece preview, pause and restart buttons."""

    def __init__(self, action_callback, **kwargs):
        super().__init__(orientation="horizontal", spacing=dp(SPACING_DP), **kwargs)
        self.action_callback = action_callback

        stats = BoxLayout(orientation="vertical", size_hint_x=0.38)
        self.caption = _text("SCORE", TEXT_CAPTION_SP, dim=True)
        self.score = _text("0", TEXT_VALUE_SP)
        self.meta = _text("Lv 1   Lines 0", TEXT_CAPTION_SP, dim=True)
        for w in (self.caption, self.score, self.meta):
            stats.add_widget(w)

        self.preview = PreviewWidget(size_hint_x=0.34)

        controls = BoxLayout(orientation="vertical", size_hint_x=0.28, spacing=dp(6))
        controls.add_widget(self._button("Pause", "pause"))
        controls.add_widget(self._button("Restart", "restart"))

        for w in (stats, self.preview, controls):
            self.add_widget(w)

    def _button(self, text, action):
        btn = Button(
            text=text,
            font_size=sp(TEXT_BUTTON_SP),
            background_normal="",
            background_color=BTN,
            color=TEXT,
        )
        btn.bind(on_press=lambda *_: self.action_callback(action))
        return btn

    def set_stats(self, score, level, lines):
        self.score.text = f"{score:,}"
        self.meta.text = f"Lv {level}   Lines {lines}"


class BoardArea(FloatLayout):
    """Middle region. Fits the playfield to the space and centers it."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.board = BoardWidget()
        self.add_widget(self.board)
        self.bind(size=self._fit, pos=self._fit)

    def _fit(self, *_):
        m = dp(MARGIN_DP)
        self.board.fit_to_box(self.width - 2 * m, self.height - 2 * m)
        self.board.center = self.center


class GameLayout(BoxLayout):
    """Root widget. Stacks HUD, board area, and control dock top to bottom."""

    def __init__(self, action_callback, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.hud = HUD(action_callback=action_callback, size_hint=(1, None))
        self.board_area = BoardArea(size_hint=(1, 1))
        self.dock = ControlsWidget(action_callback=action_callback, size_hint=(1, None))
        self.add_widget(self.hud)
        self.add_widget(self.board_area)
        self.add_widget(self.dock)

        Window.bind(size=lambda *_: self.refresh_insets())
        Clock.schedule_once(self.refresh_insets, 0)
        # Insets are often unavailable on the first frame; re-read once the window attaches.
        Clock.schedule_once(self.refresh_insets, 0.5)

    def refresh_insets(self, *_):
        top, bottom = read_system_insets()
        m = dp(MARGIN_DP)
        # HUD: safe top inset plus content, with small padding on each side.
        self.hud.height = top + dp(HUD_CONTENT_DP) + dp(8)
        self.hud.padding = [m, top + dp(4), m, dp(4)]
        # Dock: content plus safe bottom inset above the gesture bar.
        self.dock.height = dp(DOCK_CONTENT_DP) + dp(8) + bottom
        self.dock.padding = [m, dp(4), m, dp(4) + bottom]

    def render(self, grid, active, ghost, next_cells, next_color, score, level, lines):
        """Single entry point for the controller to push a frame."""
        self.board_area.board.set_state(grid, active, ghost)
        self.hud.set_stats(score, level, lines)
        self.hud.preview.set_piece(next_cells, next_color)
