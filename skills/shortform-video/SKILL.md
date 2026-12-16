---
name: shortform-video
description: |
  Produce short vertical videos (Reels, Shorts, product promos, explainers) end to end on
  this phone: script and hooks, images, voiceover, music, burned captions, and an MP4
  rendered with ffmpeg. Includes working free-service ladders (Hugging Face FLUX,
  pollinations, Edge neural TTS, Google Flow if installed) with no API keys, plus
  troubleshooting for Android/Python/ffmpeg failures.
  Use when the user asks to make, assemble or improve a video, promo, Reel, Short,
  explainer, ad, slideshow or audio-visual post, or asks for free tools for any of it.
---

# Short-Form Video Production

Build a video someone would stop to watch, from a phone, mostly for free.
This is the working pipeline, not theory: every script here has rendered a real MP4
on Android. Start with `scripts/doctor.py`; if it is green, you can ship in ten minutes.

## Quickstart

```bash
S=~/.config/opencode/skills/shortform-video
python3 $S/scripts/doctor.py                      # environment check
cp $S/templates/brief.example.json myvideo/brief.json
python3 $S/scripts/make_video.py myvideo/brief.json --size 540x960   # draft
python3 $S/scripts/make_video.py myvideo/brief.json                  # final 720p
```

Output: `render/master.mp4`, `render/still_*.jpg` (one per scene), `render/timings.json`.
Draft at 540x960; final at 720x1280. 1080p triples render time on a phone for little
visible gain.

## Decide the shape first

| Ask | Result |
|---|---|
| 15-30 s product promo | 5-7 scenes, one benefit each, price card, CTA card |
| 30-60 s explainer | 8-12 scenes, hook, 3 beats, payoff, CTA |
| 60-90 s story | 12-20 scenes, beats every 3-5 s, captions carry it |
| Faceless channel episode | 3-10 min, 1 visual per 1-1.5 s, chapters |

## The brief

`make_video.py` reads JSON. One scene = one spoken line + one caption + one visual.
Scene lengths come from the voice files, so never guess timing.

| Field | Meaning |
|---|---|
| `line` | What the voice says. One idea, one breath, 6-14 words. |
| `caption` | What the eye reads. 4-8 words, can differ from the line. |
| `accent` | One word in the caption to colour. Pick the benefit. |
| `kind` | `photo`, `price`, `cta`, `quote`. |
| `image` | Path relative to the brief. |
| `focus` | `[x, y]` 0-1 crop centre. Use it to reframe the same photo. |
| `hold` | Seconds, only for scenes without a `line`. |

Global: `size`, `fps`, `gap` (0.35-0.5), `tag` ("SAMPLE DEMO"), `colors`, `voice`,
`music` (`mood`, `level`), `out_dir`.

## Working with real product photos (the main job)

1. Ask for 3-5 photos from the listing: front, detail, in use, packaging, size.
2. Do not crop them into unrecognisable shapes. One photo per benefit, plus one
   different crop of the hero for the hook.
3. Captions must repeat the listing's words, not your guess at them.
4. If the photo is square and the video is 9:16, `photo_layer` scales and crops to fill.
   Set `focus` so the subject is not cut off (0.5, 0.35 for a tall bottle).
5. Never present a generated image as the real product.

## Workflow

1. **Brief.** Write lines and captions before anything else. See `templates/brief.example.json`
   and `references/script-formulas.md` for hooks, the 25-second spine and CTAs.
2. **Assets.** Real photos first. Otherwise `scripts/gen_image.py` (see the ladder below).
   Check every file opens and is not a grey placeholder.
3. **Voice.** `scripts/tts.py`, Edge neural TTS. Hindi `hi-IN-SwaraNeural` (female) /
   `hi-IN-MadhurNeural` (male). English-India `en-IN-NeerjaNeural` / `en-IN-PrabhatNeural`.
   Rate +6% to +12%. Cached per line, so edit the line to force a re-take.
4. **Music.** `scripts/music.py`, synthesised locally, no licence. Keep it at 0.15-0.25.
5. **Render.** `python3 scripts/make_video.py brief.json`.
6. **Review.** Export stills, show them, ask what to fix. You may not be able to see
   images; do not pretend you checked them.
7. **Post copy.** `templates/post-copy.md`: title, 3 caption lines, 3-5 hashtags,
   link in first comment, disclosure.

## Quality bar

- Hook in the first 1.5 s: a question, a mistake, or a number. Not a logo.
- One caption block, high contrast, above the bottom UI zone.
- A new visual every 1.5-3 s; a static image longer than 4 s kills retention.
- Voice and caption should not repeat the same sentence.
- End on an action: link in comments, save this, comment a word.
- Loudness near -14 LUFS, music 10-20% of voice.
- No text smaller than 26 px at 720 wide; it disappears on a phone.

## Honesty rules

- Demo videos carry a visible "SAMPLE DEMO" tag.
- Claims must match the real listing. No invented capacity, battery, warranty, certification.
- Affiliate content needs #ad or #affiliate visible; link goes in the first comment.
- Generated product images cannot be used to sell a real product. Generated people
  cannot be shown endorsing one.

## Scripts

- `scripts/doctor.py` — checks ffmpeg, encoders, numpy, Pillow, Edge TTS, fonts.
- `scripts/make_video.py` — brief to master.mp4 + stills + timings.
- `scripts/gen_image.py` — FLUX/SD3.5 spaces, then pollinations; validates and crop-fits.
- `scripts/tts.py` — Edge TTS with gTTS fallback; prints duration.
- `scripts/music.py` — lofi / upbeat / calm beds.
- `assets/fonts/` — Baloo2 (Devanagari + Latin), Anton (numbers, headlines).

## Free services ladder

Full endpoints and limits in `references/free-services.md`. Short version:

| Need | First choice | Then |
|---|---|---|
| Images | User's real photos | Hugging Face FLUX Space (quota) → SD3.5 Space → pollinations (1 per 45 s) |
| Motion | Well-cut stills + captions (this renderer) | Google Flow Veo/Omni if the `google_flow_mcp` plugin works; HF video spaces need quota |
| Voice | Edge neural TTS | gTTS |
| Music | `music.py` synthesis | Pixabay / Mixkit (manual download) |
| Polish | ffmpeg + PIL | ClipPolish MCP for animated overlays |

A free `HF_TOKEN` from huggingface.co multiplies the anonymous GPU quota; export it
and `gen_image.py` uses it automatically.

Browser-only sources (Google Flow, Meta AI, Canva, Ideogram, Leonardo free tiers) are
manual: generate in the tab, download to storage, then reference the local file.
That is acceptable for placeholder visuals, never for a real product's listing shots.

## When it breaks

`references/troubleshooting.md` covers: missing ffmpeg/numpy/Pillow, mirror failures,
`error: null` from HF, 402/503 from pollinations, silent video, audio drift, caption
placement, missing Devanagari glyphs, slow renders.

## Known traps

- Relative image paths resolve against the brief's folder, not the shell's cwd.
- Voice files are cached by a hash of the line; old audio causes drift after edits.
- `-shortest` trims to the shorter stream; verify both streams after every render.
- HF FLUX returns `null` when the shared ZeroGPU quota is gone. Fall back, do not loop.
- `gradio_client` does not install on Android (`hf-xet`); use raw HTTP.
