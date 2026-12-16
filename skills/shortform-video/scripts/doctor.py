#!/usr/bin/env python3
"""Check that this phone can actually render a video, before you promise one.

    python3 doctor.py

Exit code 0 means every required piece is present. Warnings are things that
still work but will cost quality (for example: gTTS instead of Edge TTS).
"""
import importlib
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "..", "assets", "fonts")

fail, warn = [], []


def check(name, ok, detail="", required=True):
    mark = "ok  " if ok else ("FAIL" if required else "warn")
    print(f"[{mark}] {name}{(' - ' + detail) if detail else ''}")
    if not ok:
        (fail if required else warn).append(name)


for tool in ("ffmpeg", "ffprobe"):
    check(tool, bool(shutil.which(tool)), shutil.which(tool) or "not on PATH")

for mod in ("numpy", "PIL"):
    try:
        m = importlib.import_module(mod)
        check(mod, True, getattr(m, "__version__", ""))
    except Exception as e:
        check(mod, False, str(e))

try:
    import edge_tts  # noqa: F401
    check("edge-tts", True, "neural voice available")
except Exception:
    try:
        import gtts  # noqa: F401
        check("edge-tts", False, "missing; gTTS fallback only", required=False)
    except Exception:
        check("edge-tts", False, "missing, and gTTS is missing too")

for font in ("Baloo2-Bold.ttf", "Anton-Regular.ttf"):
    p = os.path.join(FONT_DIR, font)
    check(font, os.path.exists(p), f"{os.path.getsize(p) // 1024} KB" if os.path.exists(p) else p)

try:
    enc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True, timeout=20
    ).stdout
    check("libx264", "libx264" in enc, "H.264 encoder")
    check("aac", " aac " in enc or "aac" in enc, "audio encoder")
except Exception as e:
    check("ffmpeg encoders", False, str(e))

print()
if fail:
    print("Missing:", ", ".join(fail))
    print("See references/troubleshooting.md for install commands.")
    sys.exit(1)
print("Ready. Draft with: python3 make_video.py brief.json --size 540x960")
