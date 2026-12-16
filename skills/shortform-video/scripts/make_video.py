#!/usr/bin/env python3
"""Brief JSON -> vertical video (MP4) with voice, captions and music.

Usage:
    python3 make_video.py brief.json [--size 540x960] [--no-music] [--keep-frames]

Everything is local: PIL draws frames, ffmpeg encodes, edge-tts speaks, music.py
synthesises the bed. No paid API is required. See templates/brief.example.json.

Design rules that matter more than the code: hook in 1.5 s, one idea per scene,
captions of 4-8 words, a new visual every 2-3 s, end on an action.
"""
import argparse
import asyncio
import hashlib
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "..", "assets", "fonts")


def hexcolor(s, fallback):
    s = (s or fallback).lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


class Studio:
    def __init__(self, brief, out_dir, size_override=None):
        self.b = brief
        self.out = out_dir
        w, h = brief.get("size", [720, 1280])
        if size_override:
            w, h = size_override
        self.W, self.H = int(w), int(h)
        self.S = self.W / 720.0
        self.fps = int(brief.get("fps", 30))
        self.colors = brief.get("colors", {})
        self.bg = hexcolor(self.colors.get("bg"), "#F5EFE6")
        self.ink = hexcolor(self.colors.get("ink"), "#1C1917")
        self.accent = hexcolor(self.colors.get("accent"), "#FF5A1F")
        self.tag = brief.get("tag")
        self.f_title = ImageFont.truetype(os.path.join(FONT_DIR, "Baloo2-Bold.ttf"), int(62 * self.S))
        self.f_cap = ImageFont.truetype(os.path.join(FONT_DIR, "Baloo2-Bold.ttf"), int(46 * self.S))
        self.f_small = ImageFont.truetype(os.path.join(FONT_DIR, "Baloo2-Bold.ttf"), int(26 * self.S))
        self.f_big = ImageFont.truetype(os.path.join(FONT_DIR, "Anton-Regular.ttf"), int(190 * self.S))
        self.f_mid = ImageFont.truetype(os.path.join(FONT_DIR, "Anton-Regular.ttf"), int(96 * self.S))

    # ---------- drawing helpers ----------
    def wrap(self, draw, text, font, maxw):
        words, lines, cur = text.split(), [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=font) <= maxw:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def caption_layer(self, text, accent=None):
        layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        lines = self.wrap(d, text, self.f_cap, self.W - int(120 * self.S))
        lh = int(58 * self.S)
        top = int(self.H * 0.66)
        box_h = lh * len(lines) + int(56 * self.S)
        m = int(56 * self.S)
        d.rounded_rectangle([m, top, self.W - m, top + box_h], radius=int(28 * self.S),
                            fill=self.ink + (215,))
        d.rounded_rectangle([m, top, m + int(12 * self.S), top + box_h],
                            radius=int(6 * self.S), fill=self.accent)
        y = top + int(26 * self.S)
        for line in lines:
            x = m + int(36 * self.S)
            for word in line.split(" "):
                clean = word.strip(".,!?").lower()
                col = self.accent if accent and clean == accent.lower() else (250, 246, 240, 255)
                d.text((x, y), word, font=self.f_cap, fill=col)
                x += d.textlength(word + " ", font=self.f_cap)
            y += lh
        return layer

    def tag_layer(self):
        if not self.tag:
            return None
        layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        pad = int(18 * self.S)
        tw = d.textlength(self.tag, font=self.f_small)
        x1, y1 = self.W - int(40 * self.S), int(54 * self.S)
        x0 = int(x1 - tw - 2 * pad)
        d.rounded_rectangle([x0, y1, x1, y1 + int(52 * self.S)], radius=int(26 * self.S),
                            fill=self.ink + (150,))
        d.text((x0 + pad, y1 + int(12 * self.S)), self.tag, font=self.f_small, fill=(245, 239, 230, 235))
        return layer

    def photo_layer(self, path, focus=(0.5, 0.5)):
        im = Image.open(path).convert("RGB")
        s = max(self.W / im.width, self.H / im.height)
        im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
        x = int((im.width - self.W) * focus[0])
        y = int((im.height - self.H) * focus[1])
        return im.crop((x, y, x + self.W, y + self.H))

    def placeholder(self, text):
        im = Image.new("RGB", (self.W, self.H), self.bg)
        d = ImageDraw.Draw(im)
        for i in range(int(self.H * 0.35)):
            k = 1 - i / (self.H * 0.35)
            d.rectangle([0, i, self.W, i + 1],
                        fill=tuple(int(c + (255 - c) * 0.35 * k) for c in self.accent))
        lines = self.wrap(d, text or "Image", self.f_title, self.W - int(120 * self.S))
        y = int(self.H * 0.44)
        for line in lines:
            d.text(((self.W - d.textlength(line, font=self.f_title)) / 2, y), line,
                   font=self.f_title, fill=(255, 255, 255))
            y += int(74 * self.S)
        return im

    def card_price(self, sc):
        im = Image.new("RGB", (self.W, self.H), self.bg)
        d = ImageDraw.Draw(im)
        for i in range(int(240 * self.S)):
            k = 1 - i / (240 * self.S)
            d.rectangle([0, i, self.W, i + 1], fill=tuple(int(c + (255 - c) * 0.07 * k) for c in self.accent))
        x = int(72 * self.S)
        d.text((x, int(250 * self.S)), sc.get("kicker", "SIRF"), font=self.f_small, fill=self.ink)
        d.text((x - int(8 * self.S), int(288 * self.S)), sc.get("price", "Rs 499"),
               font=self.f_big, fill=self.ink)
        d.text((x, int(520 * self.S)), sc.get("sub", "se shuru"), font=self.f_mid, fill=self.accent)
        y = int(740 * self.S)
        d.line([x, int(700 * self.S), self.W - x, int(700 * self.S)], fill=self.ink, width=max(2, int(3 * self.S)))
        for bullet in sc.get("bullets", []):
            d.text((x, y), bullet, font=self.f_cap, fill=self.ink)
            y += int(60 * self.S)
        badge = sc.get("badge", "Link below")
        bw = d.textlength(badge, font=self.f_small) + int(64 * self.S)
        d.rounded_rectangle([x, int(920 * self.S), x + bw, int(1000 * self.S)],
                            radius=int(40 * self.S), fill=self.ink)
        d.text((x + int(32 * self.S), int(936 * self.S)), badge, font=self.f_small,
               fill=(245, 239, 230))
        return im

    def card_cta(self, sc):
        im = Image.new("RGB", (self.W, self.H), self.ink)
        d = ImageDraw.Draw(im)
        y = int(380 * self.S)
        for i, line in enumerate(sc.get("headline", ["Link", "comment", "mein hai"])):
            col = self.accent if i % 2 else (245, 239, 230)
            d.text((int(72 * self.S), y), line, font=self.f_big, fill=col)
            y += int(180 * self.S)
        d.line([int(72 * self.S), y + int(40 * self.S), int(380 * self.S), y + int(40 * self.S)],
               fill=self.accent, width=max(4, int(10 * self.S)))
        sub = sc.get("sub")
        if sub:
            d.text((int(72 * self.S), y + int(80 * self.S)), sub, font=self.f_cap, fill=(200, 192, 182))
        return im

    def card_quote(self, sc):
        im = Image.new("RGB", (self.W, self.H), self.bg)
        d = ImageDraw.Draw(im)
        text = sc.get("headline", "")
        lines = self.wrap(d, text, self.f_mid, self.W - int(140 * self.S))
        y = int(420 * self.S)
        for line in lines:
            d.text((int(70 * self.S), y), line, font=self.f_mid, fill=self.ink)
            y += int(110 * self.S)
        sub = sc.get("sub")
        if sub:
            d.text((int(70 * self.S), y + int(60 * self.S)), sub, font=self.f_cap, fill=self.accent)
        return im

    def base_for(self, sc):
        kind = sc.get("kind", "photo")
        if kind == "photo":
            path = sc.get("image")
            if path and os.path.exists(path):
                try:
                    return self.photo_layer(path, sc.get("focus", (0.5, 0.5)))
                except Exception as e:
                    print(f"  image {path} unreadable ({e}); using placeholder")
            return self.placeholder(sc.get("caption") or sc.get("line"))
        if kind == "price":
            return self.card_price(sc)
        if kind == "cta":
            return self.card_cta(sc)
        if kind == "quote":
            return self.card_quote(sc)
        raise ValueError(f"unknown scene kind: {kind}")


def probe(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", path]).decode().strip())


def ensure_dirs(*paths):
    for p in paths:
        os.makedirs(p, exist_ok=True)


def voice_for(scene, idx, brief, workdir):
    line = scene.get("line")
    if not line:
        return None, 0.0
    v = brief.get("voice", {})
    key = hashlib.sha1((line + v.get("name", "") + v.get("rate", "")).encode()).hexdigest()[:12]
    path = os.path.join(workdir, f"v_{idx}_{key}.mp3")
    if os.path.exists(path) and probe(path) > 0.2:
        return path, probe(path)
    sys.path.insert(0, HERE)
    from tts import speak

    d = speak(line, path, v.get("name", "hi-IN-SwaraNeural"), v.get("rate", "+8%"),
              v.get("lang", "hi"))
    return path, d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("brief")
    ap.add_argument("--size", help="WxH override, e.g. 540x960")
    ap.add_argument("--no-music", action="store_true")
    args = ap.parse_args()

    with open(args.brief, encoding="utf-8") as f:
        brief = json.load(f)

    base = os.path.dirname(os.path.abspath(args.brief))
    # Image paths in a brief are relative to the brief, not the shell's cwd.
    for sc in brief["scenes"]:
        img = sc.get("image")
        if img and not os.path.isabs(img):
            sc["image"] = os.path.join(base, img)
    out_dir = brief.get("out_dir") or os.path.join(base, "render")
    if not os.path.isabs(out_dir):
        out_dir = os.path.join(base, out_dir)
    work = os.path.join(out_dir, "work")
    ensure_dirs(out_dir, work)

    size = None
    if args.size:
        w, h = args.size.lower().split("x")
        size = (int(w), int(h))

    st = Studio(brief, out_dir, size)
    print(f"canvas {st.W}x{st.H} @ {st.fps}fps, {len(brief['scenes'])} scenes")

    # voice + timing
    gap = float(brief.get("gap", 0.42))
    scenes, starts, t = [], [], 0.0
    for i, sc in enumerate(brief["scenes"]):
        path, dur = voice_for(sc, i, brief, work)
        hold = float(sc.get("hold", 2.6))
        length = (dur + gap) if path else hold
        starts.append(t)
        scenes.append({"sc": sc, "voice": path, "dur": length})
        t += length
    total = t
    print(f"total {total:.2f}s")

    # layers
    bases, caps = [], []
    for item in scenes:
        sc = item["sc"]
        bases.append(st.base_for(sc))
        caps.append(st.caption_layer(sc["caption"], sc.get("accent"))
                    if sc.get("caption") else None)
    tag = st.tag_layer()

    # frames -> ffmpeg
    silent = os.path.join(out_dir, "_video.mp4")
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{st.W}x{st.H}", "-r", str(st.fps), "-i", "-", "-an",
           "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22",
           "-pix_fmt", "yuv420p", silent]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)

    xf = 0.28
    nframes = max(1, int(total * st.fps))

    def scene_at(time_s):
        for i, s in enumerate(starts):
            if time_s < s + scenes[i]["dur"]:
                return i
        return len(starts) - 1

    def frame_image(i, lt):
        zoom = 1.03 + 0.07 * min(1.0, max(0.0, lt))
        base = bases[i]
        cw, ch = int(st.W / zoom), int(st.H / zoom)
        cx = (st.W - cw) // 2 + int(math.sin(min(1.0, lt) * math.pi) * 14 * st.S)
        cy = (st.H - ch) // 2 - int(min(1.0, lt) * 18 * st.S)
        cx = max(0, min(st.W - cw, cx))
        cy = max(0, min(st.H - ch, cy))
        fr = base.crop((cx, cy, cx + cw, cy + ch)).resize((st.W, st.H), Image.BILINEAR).convert("RGBA")
        if caps[i] is not None:
            fr.alpha_composite(caps[i])
        return fr

    for f in range(nframes):
        tsec = f / st.fps
        i = scene_at(tsec)
        lt = (tsec - starts[i]) / scenes[i]["dur"]
        fr = frame_image(i, lt)
        if i + 1 < len(starts) and tsec > starts[i] + scenes[i]["dur"] - xf:
            a = (tsec - (starts[i] + scenes[i]["dur"] - xf)) / xf
            fr = Image.blend(fr, frame_image(i + 1, 0.0), min(1.0, a))
        if tag is not None:
            fr.alpha_composite(tag)
        if tsec < 0.35:
            fr = Image.blend(Image.new("RGBA", (st.W, st.H), st.bg + (255,)), fr, tsec / 0.35)
        if total - tsec < 0.6:
            fr = Image.blend(Image.new("RGBA", (st.W, st.H), st.ink + (255,)), fr,
                             (total - tsec) / 0.6)
        proc.stdin.write(fr.convert("RGB").tobytes())
        if f % (st.fps * 5) == 0:
            print(f"  frame {f}/{nframes}")

    proc.stdin.close()
    proc.wait()
    if proc.returncode:
        sys.exit("ffmpeg failed while encoding video")

    # voice track
    voice_mp3 = os.path.join(work, "voice.mp3")
    concat = os.path.join(work, "concat.txt")
    gapfile = os.path.join(work, f"gap_{gap:.2f}.mp3")
    if not os.path.exists(gapfile):
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                        "-t", str(gap), "-q:a", "9", gapfile],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with open(concat, "w") as fh:
        for item in scenes:
            if item["voice"]:
                fh.write(f"file '{os.path.abspath(item['voice'])}'\n")
                fh.write(f"file '{os.path.abspath(gapfile)}'\n")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat,
                    "-c:a", "libmp3lame", "-q:a", "4", voice_mp3],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # music
    mood = brief.get("music", {}).get("mood", "lofi")
    music = os.path.join(work, f"music_{mood}.wav")
    if not args.no_music:
        sys.path.insert(0, HERE)
        import music as music_mod

        if not os.path.exists(music):
            music_mod.write(music, mood, total + 2.0)
        print("music", mood)

    master = os.path.join(out_dir, "master.mp4")
    level = float(brief.get("music", {}).get("level", 0.22))
    if args.no_music or not os.path.exists(music):
        subprocess.run(["ffmpeg", "-y", "-i", silent, "-i", voice_mp3,
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "160k", "-shortest", master],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        fc = (f"[1:a]aresample=44100,volume=1.0[v];"
              f"[2:a]aresample=44100,volume={level},afade=t=in:st=0:d=0.8,"
              f"afade=t=out:st={max(0.0, total - 1.2):.2f}:d=1.2[m];"
              f"[v][m]amix=inputs=2:duration=first:dropout_transition=0,"
              f"alimiter=limit=0.95[a]")
        subprocess.run(["ffmpeg", "-y", "-i", silent, "-i", voice_mp3,
                        "-stream_loop", "-1", "-i", music, "-filter_complex", fc,
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "160k", "-shortest", master],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # timings + stills
    timing = [{"scene": i, "start": round(starts[i], 2), "end": round(starts[i] + scenes[i]["dur"], 2),
               "caption": s["sc"].get("caption"), "line": s["sc"].get("line")}
              for i, s in enumerate(scenes)]
    with open(os.path.join(out_dir, "timings.json"), "w", encoding="utf-8") as f:
        json.dump({"total": round(total, 2), "scenes": timing}, f, ensure_ascii=False, indent=2)

    stills = []
    for n in range(min(6, len(starts))):
        tsec = starts[n] + 0.4
        p = os.path.join(out_dir, f"still_{n + 1}.jpg")
        subprocess.run(["ffmpeg", "-y", "-ss", f"{tsec:.2f}", "-i", master, "-frames:v", "1",
                        p, "-loglevel", "error"], check=False)
        stills.append(p)

    print(f"\nmaster: {master}")
    print(f"length: {probe(master):.2f}s")
    for p in stills:
        print("still:", p)


if __name__ == "__main__":
    main()
