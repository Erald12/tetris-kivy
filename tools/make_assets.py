import os
import random
from PIL import Image, ImageDraw, ImageFont

OUT = "src/assets/images"
BG = (14, 17, 23)
PANEL = (22, 27, 34)
GRID = (28, 35, 45)
TEXT = (230, 237, 243)
TEXT_DIM = (139, 148, 158)
PIECE_COLORS = [
    (0, 229, 255), (255, 214, 0), (180, 100, 255), (76, 217, 100),
    (255, 77, 77), (61, 123, 255), (255, 149, 0),
]
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def mix(color, bg, amount):
    return tuple(int(c * amount + b * (1 - amount)) for c, b in zip(color, bg))


def load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def fit_font(path, text, size, max_width, draw):
    font = load_font(path, size)
    while size > 10:
        left, _, right, _ = draw.textbbox((0, 0), text, font=font)
        if right - left <= max_width:
            break
        size -= 4
        font = load_font(path, size)
    return font


def draw_block(d, x, y, s, color):
    pad = max(2, s // 10)
    radius = max(2, s // 8)
    light = tuple(min(255, c + 50) for c in color)
    d.rounded_rectangle([x + pad, y + pad, x + s - pad, y + s - pad],
                        radius=radius, fill=color)
    d.rounded_rectangle([x + pad * 2, y + pad * 2, x + s - pad * 2, y + s // 2],
                        radius=radius, fill=light)


def draw_grid_background(img, cell, density, seed, dim):
    d = ImageDraw.Draw(img)
    w, h = img.size
    rng = random.Random(seed)
    for gy in range(0, h, cell):
        for gx in range(0, w, cell):
            d.rectangle([gx, gy, gx + cell - 1, gy + cell - 1], outline=GRID)
            if rng.random() < density:
                color = rng.choice(PIECE_COLORS)
                draw_block(d, gx, gy, cell, mix(color, BG, dim))


def centered(d, text, y, font, fill, cx):
    left, top, right, bottom = d.textbbox((0, 0), text, font=font)
    d.text((cx - (right - left) / 2 - left, y - top), text, font=font, fill=fill)
    return bottom - top


os.makedirs(OUT, exist_ok=True)

# App icon 512x512: launchers round the corners, so keep text in the centre.
icon = Image.new("RGB", (512, 512), BG)
draw_grid_background(icon, 64, 0.35, seed=3, dim=0.45)
d = ImageDraw.Draw(icon)
d.rounded_rectangle([56, 150, 456, 362], radius=36, fill=PANEL)
title = fit_font(BOLD, "TETRIS", 120, 360, d)
h = centered(d, "TETRIS", 170, title, TEXT, 256)
sub = fit_font(REG, "by Erald", 56, 340, d)
centered(d, "by Erald", 170 + h + 16, sub, (180, 100, 255), 256)
icon.save(os.path.join(OUT, "icon.png"))

# Presplash 1080x1920: grid of cells behind a centred title panel.
splash = Image.new("RGB", (1080, 1920), BG)
draw_grid_background(splash, 120, 0.22, seed=11, dim=0.3)
d = ImageDraw.Draw(splash)
d.rounded_rectangle([90, 800, 990, 1120], radius=48, fill=PANEL)
title = fit_font(BOLD, "TETRIS", 220, 820, d)
h = centered(d, "TETRIS", 860, title, TEXT, 540)
sub = fit_font(REG, "by Erald", 96, 760, d)
centered(d, "by Erald", 860 + h + 30, sub, TEXT_DIM, 540)
splash.save(os.path.join(OUT, "presplash.png"))

print("Created", os.path.join(OUT, "icon.png"), "and", os.path.join(OUT, "presplash.png"))
