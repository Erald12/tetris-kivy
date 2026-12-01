"""The 10x20 playfield. Pure Python, no Kivy imports.

grid[y][x] with y=0 at the top. Cell values: 0 = empty, 1..7 = piece color ID.
Cells with y < 0 are the hidden area above the visible field.
"""

COLS = 10
ROWS = 20


class Board:
    def __init__(self):
        self.grid = [[0] * COLS for _ in range(ROWS)]

    def reset(self):
        self.grid = [[0] * COLS for _ in range(ROWS)]

    def is_free(self, cells):
        """True if every cell is inside the walls, above the floor, and empty.

        Cells above the top edge (y < 0) are allowed, so pieces can rotate
        partly out of view just as they do on guideline Tetris.
        """
        for x, y in cells:
            if x < 0 or x >= COLS or y >= ROWS:
                return False
            if y >= 0 and self.grid[y][x]:
                return False
        return True

    def place(self, cells, color_id):
        """Write locked cells into the grid. Returns True if any cell landed above the field."""
        topped_out = False
        for x, y in cells:
            if y < 0:
                topped_out = True
                continue
            self.grid[y][x] = color_id
        return topped_out

    def clear_full_rows(self):
        """Remove full rows, shift the rest down, and return how many were cleared."""
        kept = [row for row in self.grid if not all(row)]
        cleared = ROWS - len(kept)
        if cleared:
            self.grid = [[0] * COLS for _ in range(cleared)] + kept
        return cleared

    def snapshot(self):
        """Copy of the grid, safe to hand to the UI."""
        return [row[:] for row in self.grid]
