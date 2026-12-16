# Troubleshooting

## `ffmpeg: command not found`

```
pkg update
```
If mirrors fail with connection errors, point apt at a working mirror:

```
echo "deb https://termux.librehat.com/apt/termux-main stable main" > $PREFIX/etc/apt/sources.list
pkg update && pkg install ffmpeg
```

Check with `ffmpeg -version | head -1`. `ffprobe` ships with the same package.

## `ModuleNotFoundError: numpy` / `PIL`

```
pip install numpy Pillow
```
If numpy tries to build from source, the wheel index is stale: `pip install --upgrade pip`
then retry. numpy 2.x and Pillow 13 both have arm64 Android wheels.

## `edge-tts` hangs or raises `ClientConnectorError`

Edge talks to Microsoft over TLS. A flaky network gives a timeout, not a quota error.
Retry up to 3 times, then fall back to gTTS (`tts.py` does this automatically).
If every call fails, the audio files are probably truncated: delete `work/v_*.mp3`
so they get re-synthesised.

## FLUX Space returns `error: null`

The Gradio app crashed on that prompt, usually a safety filter or an OOM on their
side. It is not your request being malformed. Do this in order:

1. Change the seed.
2. Reword: remove people, hands, brands, and "photo of a person using".
3. Lower resolution to 768x1344.
4. Fall back to pollinations.

Do not retry the identical request more than twice; it fails the same way.

## `402 FREE_LIMIT` from pollinations

One image per IP per ~45 s. Sleep 48 s and retry. Batch your prompts and run the
whole batch in the background rather than blocking the render.

## `503` from pollinations

Their GPU pool is saturated. Wait 30-60 s. If it persists for 10 minutes, use FLUX
or reuse an existing image.

## Rendered video is silent

`-shortest` trims audio to the shorter stream. If the voice track is shorter than
the video, you lose the tail. Check:

```
ffprobe -v error -show_entries stream=codec_type,duration -of compact master.mp4
```

Make sure both `video` and `audio` streams exist. If audio is missing, the concat
list referenced a file that does not exist; `ffmpeg -f concat` silently skips those.

## Audio and video drift apart

Each scene length is `voice duration + gap`. If a voice file is cached from an
older script, you get drift. Voice files are named by a hash of the line, so editing
the line produces a new file; deleting `work/` forces a clean pass.

## Captions overlap the face or the UI

Captions sit at 66% of the frame height. Reels and Shorts put their UI at the very
bottom and top. If the subject's face is at 66%, move the caption block down with
`top` in `caption_layer` or change the scene's `focus` so the crop shifts.

## Text renders as boxes

The font lacks Devanagari. Use Baloo2 for Hindi, or a font with the script.
`fc-list :lang=hi` shows what is installed.

## Render is slow

720x1280 at 30 fps takes ~45 s for 28 s on a mid-range phone. 1080x1920 roughly
doubles or triples it. Use `--size 540x960` for drafts, render final at 720p.

`-preset ultrafast` is deliberate: quality difference is small on a phone screen and
it keeps the encode faster than the frame generation.
