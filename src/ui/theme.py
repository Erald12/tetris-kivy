"""Single source of truth for colors, spacing, and touch sizes.

All dimensions are dp/sp so they scale with the Vivo Y27's density.
Nothing here is a pixel value.
"""
from kivy.metrics import dp, sp  # noqa: F401  (re-exported for convenience)


def rgba(hex_str, alpha=1.0):
    """Convert '#RRGGBB' to a Kivy (r, g, b, a) tuple in 0..1."""
    h = hex_str.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (r, g, b, alpha)


# Palette
BG = rgba("#0E1117")
PANEL = rgba("#161B22")
BOARD_BG = rgba("#0A0D12")
GRID_LINE = rgba("#1C232D")
TEXT = rgba("#E6EDF3")
TEXT_DIM = rgba("#8B949E")
BTN = rgba("#21262D")
BTN_PRESSED = rgba("#30363D")
BTN_DROP = rgba("#B62324")

# Piece color IDs (0 = empty). The game module's shapes.py must use the same IDs.
PIECE_COLORS = {
    1: rgba("#00E5FF"),  # I
    2: rgba("#FFD600"),  # O
    3: rgba("#B464FF"),  # T
    4: rgba("#4CD964"),  # S
    5: rgba("#FF4D4D"),  # Z
    6: rgba("#3D7BFF"),  # J
    7: rgba("#FF9500"),  # L
}

# Spacing (dp)
MARGIN_DP = 12
SPACING_DP = 8

# Vertical regions (dp). Safe-area insets are added on top of these at runtime.
HUD_CONTENT_DP = 112     # Stats, next-piece preview, pause/restart column
DOCK_CONTENT_DP = 64     # Touch control row

# Touch targets (dp). Android guidance is 48dp minimum.
MIN_TOUCH_DP = 48

# Typography (sp)
TEXT_CAPTION_SP = 11
TEXT_VALUE_SP = 20
TEXT_BUTTON_SP = 15

# Fallback system-bar heights (dp) used on Android if insets cannot be read.
FALLBACK_TOP_DP = 40      # Status bar and camera cutout area
FALLBACK_BOTTOM_DP = 36   # Gesture navigation bar

# Key-repeat timing (seconds)
REPEAT_DELAY = 0.30
REPEAT_INTERVAL = 0.06
