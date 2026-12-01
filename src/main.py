"""App entry point: connects GameEngine to the Kivy UI and the frame clock."""
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window

from src.game.engine import GAME_OVER, PAUSED, PLAYING, GameEngine
from src.ui.layout import GameLayout

FRAME_INTERVAL = 1 / 60
MAX_FRAME_DT = 0.1          # clamp so a stall (app resume, GC) cannot teleport pieces
ANDROID_BACK_KEY = 27

STATUS_LABELS = {PLAYING: "SCORE", PAUSED: "PAUSED", GAME_OVER: "GAME OVER"}


class TetrisApp(App):
    title = "Tetris"

    def build(self):
        self.engine = GameEngine()
        self.layout = GameLayout(action_callback=self.on_action)
        Window.bind(on_keyboard=self.on_keyboard)
        # Runs on the main thread. The engine does constant work per tick.
        Clock.schedule_interval(self.on_frame, FRAME_INTERVAL)
        self._sync(force=True)
        return self.layout

    def on_frame(self, dt):
        self.engine.tick(min(dt, MAX_FRAME_DT))
        self._sync()

    def on_action(self, action):
        self.engine.handle(action)
        self._sync()

    def _sync(self, force=False):
        """Redraw only when the engine reports a change."""
        if not (force or self.engine.dirty):
            return
        self.engine.dirty = False
        self.layout.render(**self.engine.frame())
        self.layout.hud.caption.text = STATUS_LABELS[self.engine.state]

    def on_keyboard(self, window, key, *args):
        # Android back: pause a live game instead of exiting. Otherwise let the OS handle it.
        if key == ANDROID_BACK_KEY and self.engine.state == PLAYING:
            self.on_action("pause")
            return True
        return False

    def on_pause(self):
        # Android sends this when the app is backgrounded. Pause and keep the process alive.
        self.engine.pause()
        self._sync()
        return True

    def on_resume(self):
        # Stay paused. The player resumes explicitly from the HUD.
        pass


if __name__ == "__main__":
    TetrisApp().run()
