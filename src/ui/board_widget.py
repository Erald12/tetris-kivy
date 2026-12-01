"""Playfield and next-piece drawing. Pure canvas instructions, no child widgets."""
from kivy.graphics import Color, Line, Rectangle
from kivy.uix.widget import Widget

from src.ui.theme import BOARD_BG, GRID_LINE, PANEL, PIECE_COLORS, TEXT_DIM

# Keep in sync with src/game/constants.py.
COLS = 10
ROWS = 20


def fit_cell(avail_w, avail_h, cols=COLS, rows=ROWS):
    """Largest square cell (whole pixels) that fits cols x rows in the box."""
    return max(1, int(min(avail_w / cols, avail_h / rows)))


class BoardWidget(Widget):
    """Draws the 10x20 grid.

    Grid coordinates: grid[y][x], with y=0 at the top row.
    Cell values: 0 = empty, 1..7 = piece color ID.
    Active and ghost cells are (x, y, color_id) tuples.
    """

    def __init__(self, **kwargs):
        super().__init__(size_hint=(None, None), **kwargs)
        self.cell = 0
        self.grid = [[0] * COLS for _ in range(ROWS)]
        self.active = []
        self.ghost = []
        self.bind(pos=self.draw)

    def fit_to_box(self, avail_w, avail_h):
        """Size the board to the largest square-celled grid that fits."""
        self.cell = fit_cell(avail_w, avail_h)
        self.size = (self.cell * COLS, self.cell * ROWS)
        self.draw()

    def set_state(self, grid, active=(), ghost=()):
        self.grid = grid
        self.active = list(active)
        self.ghost = list(ghost)
        self.draw()

    def draw(self, *_):
        self.canvas.clear()
        if self.cell <= 0:
            return
        c = self.cell
        x0, y0 = self.x, self.y
        with self.canvas:
            Color(*BOARD_BG)
            Rectangle(pos=self.pos, size=self.size)

            Color(*GRID_LINE)
            for i in range(1, COLS):
                Rectangle(pos=(x0 + i * c, y0), size=(1, self.height))
            for j in range(1, ROWS):
                Rectangle(pos=(x0, y0 + j * c), size=(self.width, 1))

            for y, row in enumerate(self.grid):
                for x, value in enumerate(row):
                    if value:
                        self._draw_block(x, y, value)
            for x, y, value in self.ghost:
                self._draw_ghost(x, y, value)
            for x, y, value in self.active:
                self._draw_block(x, y, value)

    def _cell_rect(self, x, y):
        c = self.cell
        pad = max(1, c // 14)
        px = self.x + x * c + pad
        py = self.y + (ROWS - 1 - y) * c + pad  # flip: Kivy y grows upward
        return px, py, c - 2 * pad

    def _draw_block(self, x, y, color_id):
        px, py, s = self._cell_rect(x, y)
        base = PIECE_COLORS.get(color_id, TEXT_DIM)
        Color(*base)
        Rectangle(pos=(px, py), size=(s, s))
        Color(1, 1, 1, 0.18)  # simple top-half highlight for depth
        Rectangle(pos=(px, py + s * 0.5), size=(s, s * 0.5))

    def _draw_ghost(self, x, y, color_id):
        px, py, s = self._cell_rect(x, y)
        base = PIECE_COLORS.get(color_id, TEXT_DIM)
        Color(base[0], base[1], base[2], 0.35)
        Line(rectangle=(px, py, s, s), width=max(1.0, self.cell * 0.04))


class PreviewWidget(Widget):
    """Draws a single piece centered in a square 4x4 preview box.

    set_piece takes cells as (x, y) offsets, with y=0 at the top, and a color ID.
    """

    GRID = 4

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.cells = []
        self.color_id = 0
        self.bind(pos=self.draw, size=self.draw)

    def set_piece(self, cells, color_id):
        self.cells = list(cells)
        self.color_id = color_id
        self.draw()

    def draw(self, *_):
        self.canvas.clear()
        if self.width <= 0 or self.height <= 0:
            return
        side = min(self.width, self.height)
        cell = side / self.GRID
        ox = self.x + (self.width - side) / 2
        oy = self.y + (self.height - side) / 2
        with self.canvas:
            Color(*PANEL)
            Rectangle(pos=(ox, oy), size=(side, side))
            if not self.cells:
                return
            xs = [x for x, _ in self.cells]
            ys = [y for _, y in self.cells]
            w = max(xs) - min(xs) + 1
            h = max(ys) - min(ys) + 1
            off_x = (self.GRID - w) / 2 - min(xs)
            off_y = (self.GRID - h) / 2 - min(ys)
            base = PIECE_COLORS.get(self.color_id, TEXT_DIM)
            pad = max(1.0, cell * 0.08)
            Color(*base)
            for x, y in self.cells:
                gx, gy = x + off_x, y + off_y
                px = ox + gx * cell + pad
                py = oy + (self.GRID - 1 - gy) * cell + pad
                Rectangle(pos=(px, py), size=(cell - 2 * pad, cell - 2 * pad))
