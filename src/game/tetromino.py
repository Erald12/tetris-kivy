"""Tetromino shapes, SRS rotation states, and wall-kick tables.

Cell coordinates are (x, y) inside a small bounding box with y=0 at the top,
matching the grid convention used by board.py and src/ui/board_widget.py.
Rotation states: 0 = spawn, 1 = clockwise once, 2 = 180 degrees, 3 = counter-clockwise once.
"""

STATES = 4

# Color IDs must match PIECE_COLORS in src/ui/theme.py.
I_ID, O_ID, T_ID, S_ID, Z_ID, J_ID, L_ID = 1, 2, 3, 4, 5, 6, 7

# name -> (color_id, [cells for each of the 4 rotation states])
SHAPES = {
    "I": (I_ID, [
        [(0, 1), (1, 1), (2, 1), (3, 1)],
        [(2, 0), (2, 1), (2, 2), (2, 3)],
        [(0, 2), (1, 2), (2, 2), (3, 2)],
        [(1, 0), (1, 1), (1, 2), (1, 3)],
    ]),
    "O": (O_ID, [
        [(1, 0), (2, 0), (1, 1), (2, 1)],
    ] * 4),
    "T": (T_ID, [
        [(1, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (1, 2)],
        [(1, 0), (0, 1), (1, 1), (1, 2)],
    ]),
    "S": (S_ID, [
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        [(1, 0), (1, 1), (2, 1), (2, 2)],
        [(1, 1), (2, 1), (0, 2), (1, 2)],
        [(0, 0), (0, 1), (1, 1), (1, 2)],
    ]),
    "Z": (Z_ID, [
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        [(2, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (1, 2), (2, 2)],
        [(1, 0), (0, 1), (1, 1), (0, 2)],
    ]),
    "J": (J_ID, [
        [(0, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (2, 2)],
        [(1, 0), (1, 1), (0, 2), (1, 2)],
    ]),
    "L": (L_ID, [
        [(2, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 2)],
        [(0, 1), (1, 1), (2, 1), (0, 2)],
        [(0, 0), (1, 0), (1, 1), (1, 2)],
    ]),
}

KINDS = tuple(SHAPES)

# SRS wall-kick offsets as (dx, dy) with y pointing UP, keyed by (from, to).
_JLSTZ_KICKS = {
    (0, 1): ((0, 0), (-1, 0), (-1, 1), (0, -2), (-1, -2)),
    (1, 0): ((0, 0), (1, 0), (1, -1), (0, 2), (1, 2)),
    (1, 2): ((0, 0), (1, 0), (1, -1), (0, 2), (1, 2)),
    (2, 1): ((0, 0), (-1, 0), (-1, 1), (0, -2), (-1, -2)),
    (2, 3): ((0, 0), (1, 0), (1, 1), (0, -2), (1, -2)),
    (3, 2): ((0, 0), (-1, 0), (-1, -1), (0, 2), (-1, 2)),
    (3, 0): ((0, 0), (-1, 0), (-1, -1), (0, 2), (-1, 2)),
    (0, 3): ((0, 0), (1, 0), (1, 1), (0, -2), (1, -2)),
}

_I_KICKS = {
    (0, 1): ((0, 0), (-2, 0), (1, 0), (-2, -1), (1, 2)),
    (1, 0): ((0, 0), (2, 0), (-1, 0), (2, 1), (-1, -2)),
    (1, 2): ((0, 0), (-1, 0), (2, 0), (-1, 2), (2, -1)),
    (2, 1): ((0, 0), (1, 0), (-2, 0), (1, -2), (-2, 1)),
    (2, 3): ((0, 0), (2, 0), (-1, 0), (2, 1), (-1, -2)),
    (3, 2): ((0, 0), (-2, 0), (1, 0), (-2, -1), (1, 2)),
    (3, 0): ((0, 0), (1, 0), (-2, 0), (1, -2), (-2, 1)),
    (0, 3): ((0, 0), (-1, 0), (2, 0), (-1, 2), (2, -1)),
}

_O_KICKS = {}  # O never needs a kick: its rotation is a no-op.


def kick_table(kind, from_state, to_state):
    if kind == "O":
        return ((0, 0),)
    table = _I_KICKS if kind == "I" else _JLSTZ_KICKS
    return table[(from_state, to_state)]


class Tetromino:
    """A piece's position and rotation. Holds no board state."""

    __slots__ = ("kind", "color_id", "x", "y", "rotation", "_states")

    def __init__(self, kind, x=0, y=0, rotation=0):
        self.kind = kind
        self.color_id, self._states = SHAPES[kind]
        self.x = x
        self.y = y
        self.rotation = rotation

    def cells(self, x=None, y=None, rotation=None):
        """Absolute grid cells for the given (or current) position and rotation."""
        ox = self.x if x is None else x
        oy = self.y if y is None else y
        r = self.rotation if rotation is None else rotation
        return [(ox + dx, oy + dy) for dx, dy in self._states[r]]

    def rotation_candidates(self):
        """Yield (x, y, rotation) for each clockwise wall-kick attempt, in order."""
        new_rot = (self.rotation + 1) % STATES
        for kx, ky in kick_table(self.kind, self.rotation, new_rot):
            # SRS offsets point up; the board's y axis points down.
            yield self.x + kx, self.y - ky, new_rot
