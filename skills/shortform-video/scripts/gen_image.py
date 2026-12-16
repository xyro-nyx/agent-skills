#!/usr/bin/env python3
"""Free image generation with validation and fallbacks.

Priority: Hugging Face FLUX / SD3.5 Spaces (no key needed), then image.pollinations.ai.
Both are free and rate-limited; read references/free-services.md before changing.

A free Hugging Face token in HF_TOKEN multiplies the anonymous GPU quota a lot,
and costs nothing: https://huggingface.co/settings/tokens

Usage:
    python3 gen_image.py "prompt" out.jpg [width height] [seed]
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

from PIL import Image

POLLINATIONS = "https://image.pollinations.ai/prompt/"
MIN_BYTES = 20000
HF_TOKEN = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_TOKEN") or ""

# Newest/best first. Each entry: space, extra params after (seed, randomize).
SPACES = [
    ("https://black-forest-labs-flux-1-schnell.hf.space", []),
    ("https://black-forest-labs-flux-1-dev.hf.space", [3.5, 4]),
    ("https://stabilityai-stable-diffusion-3-5-large-turbo.hf.space", [1.0, 4]),
]


def _headers(extra=None):
    h = {"User-Agent": "Mozilla/5.0"}
    if HF_TOKEN:
        h["Authorization"] = "Bearer " + HF_TOKEN
    if extra:
        h.update(extra)
    return h


def _download(url, timeout=180):
    with urllib.request.urlopen(urllib.request.Request(url, headers=_headers()), timeout=timeout) as r:
        return r.read()


def _valid(path):
    """A real image, not an error page. Cheap checks only."""
    try:
        if os.path.getsize(path) < MIN_BYTES:
            return False
        with Image.open(path) as im:
            im.verify()
        return True
    except Exception:
        return False


def _fit(path, width, height):
    """Spaces cap size (SD3.5 at 1024). Cover-crop up to the size the brief wants."""
    with Image.open(path) as im:
        im = im.convert("RGB")
        if im.width == width and im.height == height:
            return
        s = max(width / im.width, height / im.height)
        im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
        x, y = (im.width - width) // 2, (im.height - height) // 2
        im.crop((x, y, x + width, y + height)).save(path, quality=92)


class QuotaExhausted(Exception):
    pass


def hf_space(prompt, out, width, height, seed, space, extras, timeout=300):
    """Gradio space over plain HTTP (gradio_client cannot build on Android)."""
    # SD3.5 needs a negative prompt before the seed.
    if "stable-diffusion-3-5" in space:
        data = [prompt, "", seed, True, min(width, 640), min(height, 1024)] + extras
    else:
        data = [prompt, seed, True, width, height] + extras

    body = json.dumps({"data": data}).encode()
    req = urllib.request.Request(
        space + "/gradio_api/call/infer", data=body,
        headers=_headers({"Content-Type": "application/json"}),
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        event_id = json.load(r)["event_id"]

    result, deadline = None, time.time() + timeout
    while time.time() < deadline and not result:
        req = urllib.request.Request(
            space + f"/gradio_api/call/infer/{event_id}",
            headers=_headers({"Accept": "text/event-stream"}),
        )
        with urllib.request.urlopen(req, timeout=timeout) as r:
            event = None
            for raw in r:
                line = raw.decode("utf-8", "replace").strip()
                if line.startswith("event:"):
                    event = line.split(":", 1)[1].strip()
                elif line.startswith("data:"):
                    payload = line.split(":", 1)[1].strip()
                    if event == "complete":
                        result = json.loads(payload)
                    elif event == "error":
                        if "quota" in payload.lower():
                            raise QuotaExhausted(payload)
                        raise RuntimeError(payload)
        if not result:
            time.sleep(3)

    if not result:
        raise TimeoutError("HF space returned no result")
    item = result[0]
    url = item.get("url") or item.get("path")
    if not url:
        raise RuntimeError(f"HF result without file: {item}")
    if url.startswith("/"):
        url = space + "/gradio_api/file=" + url
    data = _download(url)
    if len(data) < MIN_BYTES:
        raise RuntimeError(f"HF image too small: {len(data)} bytes")
    with open(out, "wb") as f:
        f.write(data)
    _fit(out, width, height)
    return out


def pollinations(prompt, out, width=832, height=1472, seed=0, attempts=4):
    """Free, but one image per 45 s per IP. 402/503 mean slow down, not give up."""
    url = (POLLINATIONS + urllib.parse.quote(prompt)
           + f"?width={width}&height={height}&nologo=true&seed={seed}")
    for attempt in range(attempts):
        wait = 20
        try:
            data = _download(url, timeout=150)
            if len(data) >= MIN_BYTES:
                with open(out, "wb") as f:
                    f.write(data)
                _fit(out, width, height)
                return out
            print(f"  short response ({len(data)} bytes), waiting")
        except Exception as e:
            print(f"  pollinations attempt {attempt + 1}: {e}")
            # 402 is the per-IP rate limit (~45 s); 503 is a busy GPU pool, retry sooner.
            if "402" in str(e):
                wait = 48
        if attempt < attempts - 1:
            time.sleep(wait)
    raise RuntimeError("pollinations gave no usable image")


def generate(prompt, out, width=832, height=1472, seed=0):
    """Try HF spaces in order, then pollinations, then give up loudly."""
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    for space, extras in SPACES:
        name = space.split("//")[1].split(".")[0]
        try:
            hf_space(prompt, out, width, height, seed, space, extras)
            if _valid(out):
                print(f"ok {name} -> {out} ({os.path.getsize(out)} bytes)")
                return out
        except QuotaExhausted:
            print(f"{name}: anonymous GPU quota used up; using another source")
            break
        except Exception as e:
            print(f"{name} failed: {str(e)[:160]}")
    try:
        pollinations(prompt, out, width, height, seed)
        if _valid(out):
            print(f"ok pollinations -> {out} ({os.path.getsize(out)} bytes)")
            return out
    except Exception as e:
        print(f"pollinations failed: {e}")
    raise RuntimeError(f"no image source produced {out}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    prompt, out = sys.argv[1], sys.argv[2]
    w = int(sys.argv[3]) if len(sys.argv) > 3 else 832
    h = int(sys.argv[4]) if len(sys.argv) > 4 else 1472
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    generate(prompt, out, w, h, seed)
