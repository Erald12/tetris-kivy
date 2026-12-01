"""Game rules and state machine. Pure Python, no Kivy imports.

Everything runs on the Kivy main thread through tick() and handle(). Each call
does bounded work, so there are no threads or locks, and nothing blocks the UI.
"""
import random

from src.game.board import Board
from src.game.tetromino import KINDS, Tetromino

PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "game_over"

SPAWN_X = 3
LOCK_DELAY = 0.5          # seconds a grounded piece waits before it locks
MAX_LOCK_RESETS = 15      # moving or rotating while grounded can extend the delay this many times
LINE_POINTS = {1: 100, 2: 300, 3: 500, 4: 800}   # multiplied by the level at clear time
SOFT_DROP_POINTS = 1      # per cell
HARD_DROP_POINTS = 2      # per cell
LINES_PER_LEVEL = 10


def gravity_interval(level):
    """Seconds per row, using the guideline formula. Clamped so late levels stay playable."""
    base = 0.8 - (level - 1) * 0.007
    return max(0.05, base ** (level - 1))


class SevenBag:
    """Each of the 7 pieces appears once per bag, in random order."""

    def __init__(self, rng=None):
        self._rng = rng or random.Random()
        self._bag = []

    def reset(self):
        self._bag = []

    def next(self):
        if not self._bag:
            self._bag = list(KINDS)
            self._rng.shuffle(self._bag)
        return self._bag.pop()


class GameEngine:
    def __init__(self, rng=None):
        self._bag = SevenBag(rng)
        self.board = Board()
        self.active = None
        self.next_kind = None
        self.state = GAME_OVER
        self.score = 0
        self.lines = 0
        self.level = 1
        self.dirty = True           # set when the UI should redraw
        self._fall_acc = 0.0
        self._lock_timer = 0.0
        self._lock_resets = 0
        self.restart()

    # ---- lifecycle ------------------------------------------------------

    def restart(self):
        self._bag.reset()
        self.board.reset()
        self.score = 0
        self.lines = 0
        self.level = 1
        self.state = PLAYING
        self.next_kind = self._bag.next()
        self._spawn()
        self.dirty = True

    def toggle_pause(self):
        if self.state == PLAYING:
            self.state = PAUSED
        elif self.state == PAUSED:
            self.state = PLAYING
        else:
            return
        self.dirty = True

    def pause(self):
        if self.state == PLAYING:
            self.state = PAUSED
            self.dirty = True

    # ---- input ----------------------------------------------------------

    def handle(self, action):
        """Apply one action string from src/ui/controls_widget.py or the HUD."""
        if action == "restart":
            self.restart()
            return
        if action == "pause":
            self.toggle_pause()
            return
        if self.state != PLAYING or self.active is None:
            return

        if action == "left":
            if self._try_move(-1, 0):
                self._on_piece_moved()
        elif action == "right":
            if self._try_move(1, 0):
                self._on_piece_moved()
        elif action == "rotate":
            self._rotate()
        elif action == "soft_drop":
            self._soft_drop()
        elif action == "hard_drop":
            self._hard_drop()

    # ---- frame update ---------------------------------------------------

    def tick(self, dt):
        """Advance gravity and lock timing. Called once per frame by the app."""
        if self.state != PLAYING or self.active is None:
            return

        if not self._is_grounded():
            self._lock_timer = 0.0
            self._fall_acc += dt
            interval = gravity_interval(self.level)
            while self._fall_acc >= interval:
                self._fall_acc -= interval
                if self._try_move(0, 1):
                    continue
                self._fall_acc = 0.0
                break
        else:
            self._lock_timer += dt
            if self._lock_timer >= LOCK_DELAY:
                self._lock_piece()

    def frame(self):
        """Everything the UI needs for one draw. Keys match GameLayout.render()."""
        grid = self.board.snapshot()
        active, ghost = [], []
        if self.active is not None:
            color = self.active.color_id
            ghost_y = self._ghost_y()
            ghost = [(x, y, color) for x, y in self.active.cells(y=ghost_y) if y >= 0]
            active = [(x, y, color) for x, y in self.active.cells() if y >= 0]
        preview = Tetromino(self.next_kind)
        return {
            "grid": grid,
            "active": active,
            "ghost": ghost,
            "next_cells": preview.cells(),
            "next_color": preview.color_id,
            "score": self.score,
            "level": self.level,
            "lines": self.lines,
        }

    # ---- internals ------------------------------------------------------

    def _spawn(self):
        kind = self.next_kind
        self.next_kind = self._bag.next()
        self.active = Tetromino(kind, SPAWN_X, 0)
        self._fall_acc = 0.0
        self._lock_timer = 0.0
        self._lock_resets = 0
        if not self.board.is_free(self.active.cells()):
            self.state = GAME_OVER
        self.dirty = True

    def _try_move(self, dx, dy):
        p = self.active
        if self.board.is_free(p.cells(p.x + dx, p.y + dy)):
            p.x += dx
            p.y += dy
            self.dirty = True
            return True
        return False

    def _is_grounded(self):
        return not self.board.is_free(self.active.cells(y=self.active.y + 1))

    def _on_piece_moved(self):
        # Sliding or rotating a grounded piece gives the player more time to slide it off.
        if self._is_grounded() and self._lock_resets < MAX_LOCK_RESETS:
            self._lock_timer = 0.0
            self._lock_resets += 1

    def _rotate(self):
        p = self.active
        for nx, ny, nr in p.rotation_candidates():
            if self.board.is_free(p.cells(nx, ny, nr)):
                p.x, p.y, p.rotation = nx, ny, nr
                self.dirty = True
                self._on_piece_moved()
                return True
        return False

    def _soft_drop(self):
        if self._try_move(0, 1):
            self.score += SOFT_DROP_POINTS

    def _hard_drop(self):
        distance = 0
        while self._try_move(0, 1):
            distance += 1
        self.score += distance * HARD_DROP_POINTS
        self._lock_piece()

    def _ghost_y(self):
        p = self.active
        y = p.y
        while self.board.is_free(p.cells(y=y + 1)):
            y += 1
        return y

    def _lock_piece(self):
        p = self.active
        topped_out = self.board.place(p.cells(), p.color_id)
        self.active = None
        if topped_out:
            self.state = GAME_OVER
            self.dirty = True
            return

        cleared = self.board.clear_full_rows()
        if cleared:
            self.score += LINE_POINTS[cleared] * self.level
            self.lines += cleared
            self.level = self.lines // LINES_PER_LEVEL + 1

        self._spawn()
        self.dirty = True
