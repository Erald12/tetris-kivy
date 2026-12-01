<p align="center">
  <img src="src/assets/images/icon.png" alt="Tetris by Erald icon" width="160">
</p>

# Tetris by Erald

A Tetris game for Android, written in Python with Kivy. The APK is built automatically in GitHub Actions with Buildozer.

<p align="center">
  <img src="src/assets/images/presplash.png" alt="Tetris by Erald startup screen" width="300">
</p>

## Features

- Seven standard tetrominoes with distinct colors
- Rotation with SRS wall kicks
- Ghost piece showing where the active piece will land
- Next-piece preview
- Soft drop and hard drop
- Line clears, scoring, and level progression
- Pause and resume, and game over with restart
- Layout that fits the screen, including Android edge-to-edge padding

## Controls

| Button  | Action                                |
|---------|---------------------------------------|
| Left    | Move left (hold to repeat)            |
| Right   | Move right (hold to repeat)           |
| Rotate  | Rotate clockwise with wall kicks      |
| Soft    | Drop one row faster (hold to repeat)  |
| Drop    | Hard drop, lock the piece immediately |
| Pause   | Pause or resume                       |
| Restart | Start a new game                      |

Pressing the phone's Back button during a game pauses it.

## Scoring

- Line clear: 100, 300, 500, or 800 points for 1 to 4 lines, multiplied by the level
- Soft drop: 1 point per cell
- Hard drop: 2 points per cell
- Level goes up every 10 lines, and gravity speeds up with each level

## Project structure

```text
tetris-kivy/
├── main.py                    # Root entry point used by Buildozer
├── buildozer.spec             # Android build settings
├── requirements.txt           # Development and test dependencies
├── src/
│   ├── main.py                # App setup: connects engine, UI, and frame clock
│   ├── game/                  # Game rules (no Kivy imports)
│   │   ├── tetromino.py       # Shapes, rotation states, wall-kick tables
│   │   ├── board.py           # 10x20 grid, collisions, line clears
│   │   └── engine.py          # Gravity, locking, scoring, state machine
│   ├── ui/                    # Kivy interface
│   │   ├── theme.py           # Colors, spacing, touch sizes
│   │   ├── layout.py          # Screen layout and system-inset handling
│   │   ├── board_widget.py    # Playfield and preview drawing
│   │   └── controls_widget.py # Touch buttons and key repeat
│   └── assets/images/         # App icon and presplash
├── tools/make_assets.py       # Generates the icon and presplash images
├── tests/                     # Tests for the game logic
└── .github/workflows/
    └── build-apk.yml          # CI: builds the debug APK (and optional release)
```

## Building the APK

The APK is built in GitHub Actions, so you don't need to compile anything locally.

1. Push to the `main` branch, or open the **Actions** tab and run **Build APK** manually.
2. Wait for the run to finish green. The first run takes 45 to 90 minutes. Later runs are faster because of caching.
3. Download the `tetris-debug-apk` artifact from the run page, unzip it, and install the `.apk` on your Android phone.

To build a signed release APK, run the workflow manually with **Also build and sign a release APK** checked. This needs the repository secrets `ANDROID_KEYSTORE_B64`, `ANDROID_KEY_ALIAS`, and `ANDROID_KEYSTORE_PASSWORD`.

## Build configuration

- python-for-android pinned to a 2024 release: `p4a.branch = v2024.01.21`
- Kivy `2.3.0`
- Android NDK `25b`
- Target API 35, minimum API 24, `arm64-v8a` only
- Portrait orientation, `fullscreen = 0`

## Regenerating the icon and presplash

```bash
python3 tools/make_assets.py
```

This needs Pillow and the DejaVu fonts. The script writes `icon.png` and `presplash.png` to `src/assets/images/`.

## Known limitations

- No hold piece
- High scores are not saved between sessions
- Pause and game over are shown as a status label, without an overlay
- Only arm64 phones are supported

## Troubleshooting

- **Build fails in the toolchain step:** check the NDK and p4a settings in `buildozer.spec`.
- **App closes on launch:** check that every folder under `src/` has an `__init__.py`. Crashes now show a traceback on screen.
- **Old icon still shows:** uninstall the app, then install the new APK.

## License

Add a license here if you plan to share the project.
