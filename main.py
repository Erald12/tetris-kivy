import traceback

from kivy.app import App
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView


class CrashApp(App):
    def __init__(self, message, **kwargs):
        super().__init__(**kwargs)
        self.message = message

    def build(self):
        label = Label(
            text=self.message,
            font_size="13sp",
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        label.bind(width=lambda inst, w: setattr(inst, "text_size", (w, None)))
        label.bind(texture_size=lambda inst, size: setattr(inst, "height", size[1]))
        scroll = ScrollView()
        scroll.add_widget(label)
        return scroll


def run_app():
    try:
        from src.main import TetrisApp
        TetrisApp().run()
    except Exception:
        # Show the full error on screen instead of closing the app.
        CrashApp(traceback.format_exc()).run()


if __name__ == "__main__":
    run_app()
