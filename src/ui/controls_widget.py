"""Bottom control dock: Left, Right, Rotate, Soft Drop, Hard Drop.

Each button emits an action string through action_callback. Left, Right, and
Soft Drop auto-repeat while held. Hard Drop fires once per press.
"""
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button

from src.ui.theme import (
    BTN, BTN_DROP, BTN_PRESSED, REPEAT_DELAY, REPEAT_INTERVAL,
    SPACING_DP, TEXT, TEXT_BUTTON_SP,
)

# (label, action, width weight). Hard Drop is slightly wider as a deliberate target.
ACTIONS = (
    ("Left", "left", 1.0),
    ("Right", "right", 1.0),
    ("Rotate", "rotate", 1.1),
    ("Soft", "soft_drop", 1.0),
    ("Drop", "hard_drop", 1.2),
)
REPEATABLE = frozenset({"left", "right", "soft_drop"})


class ControlsWidget(BoxLayout):
    """Horizontal row of touch buttons. Its height and padding are set by GameLayout."""

    def __init__(self, action_callback, **kwargs):
        super().__init__(orientation="horizontal", spacing=dp(SPACING_DP), **kwargs)
        self.action_callback = action_callback
        self._repeat_event = None
        self._repeat_action = None
        for label, action, weight in ACTIONS:
            self.add_widget(self._make_button(label, action, weight))

    def _make_button(self, label, action, weight):
        base = BTN_DROP if action == "hard_drop" else BTN
        btn = Button(
            text=label,
            font_size=sp(TEXT_BUTTON_SP),
            size_hint_x=weight,  # size_hint_y defaults to 1, so each button fills the dock height
            background_normal="",
            background_color=base,
            color=TEXT,
        )
        btn.bind(
            on_press=lambda b: self._pressed(b, action, base),
            on_release=lambda b: self._released(b, base),
        )
        return btn

    def _pressed(self, btn, action, base):
        btn.background_color = BTN_PRESSED
        self.action_callback(action)
        self._start_repeat(action)

    def _released(self, btn, base):
        btn.background_color = base
        self._stop_repeat()

    def _start_repeat(self, action):
        self._stop_repeat()
        if action not in REPEATABLE:
            return
        self._repeat_action = action
        self._repeat_event = Clock.schedule_once(self._begin_repeat, REPEAT_DELAY)

    def _begin_repeat(self, _dt):
        self._repeat_event = Clock.schedule_interval(self._tick_repeat, REPEAT_INTERVAL)

    def _tick_repeat(self, _dt):
        if self._repeat_action:
            self.action_callback(self._repeat_action)

    def _stop_repeat(self):
        if self._repeat_event is not None:
            self._repeat_event.cancel()
            self._repeat_event = None
        self._repeat_action = None
