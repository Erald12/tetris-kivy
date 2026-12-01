[app]

title = Tetris
package.name = tetris
package.domain = org.example
source.dir = .
source.include_exts = py,kv,png,jpg,wav,ogg,ttf
source.exclude_dirs = tests,bin,.github,.buildozer,.git,.pytest_cache,__pycache__
version = 1.0.0
icon.filename = %(source.dir)s/src/assets/images/icon.png
presplash.filename = %(source.dir)s/src/assets/images/presplash.png
android.presplash_color = #0E1117

requirements = python3,kivy==2.3.0

p4a.branch = v2024.01.21
orientation = portrait
fullscreen = 0

# Android 15 (API 35) targets edge-to-edge by default. The UI reads the system
# insets in src/ui/layout.py and pads the HUD and dock, so fullscreen stays 0.
android.api = 35
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True
android.allow_backup = False
android.permissions =
android.logcat_filters = *:S python:D

[buildozer]

log_level = 2
warn_on_root = 1
