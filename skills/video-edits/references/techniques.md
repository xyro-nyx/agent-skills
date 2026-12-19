# Shared techniques & tool settings

## Beat sync (all editors)

1. Import audio first. Find the beats: CapCut → tap audio → **Beats**; Premiere → show audio waveforms and add markers; DaVinci Fairlight → detect beats / tap tempo.
2. Mark the drop/chorus/hook explicitly. That's where the best clip goes.
3. Cut *on* the beat, not after. Time impact frames (hit, punch, explosion, kill) to the strongest hits.
4. Use quiet beats for held shots so loud moments stand out. Don't hit every beat — contrast is what reads as skill.
5. Review once muted and once with sound; fix anything that feels early or late.

## Speed curve / velocity

- Baseline 1x → accelerate **3x–6x** just before the impact → drop to **0.3x–0.5x** on the impact → return to 1x.
- Use a **curve** with Bezier/ease handles, never the flat speed slider. The organic acceleration is the effect.
- Smooth slow-mo: S-shaped curve, deceleration spread over 8–12 frames.
- CapCut: Speed → Curve. Premiere: Time Remapping + velocity/ease (adjust Layered). DaVinci: retime handles + Change speed, easing via spline in Keyframes.

## Shake, zoom, flash

- Shake: 3–8 frames, strongest at the hit, taper out. Add motion blur to smooth jitter.
- Zoom punch: scale 95% → 105% over ~3 frames on a beat.
- Flash: 1–2 frames, white at ~40% opacity, on the strongest hit only.

## Colour

- Pick one tone (cold blue, warm orange, dark/high-contrast, desaturated) and hold it across all clips.
- Push contrast/saturation moderately; keep gameplay detail and faces readable.
- Low-opacity grain/light leaks add depth; heavy overlays bury the footage.

## Captions

- Short-form: word-by-word animated captions, highlight colour on key words (e.g. yellow highlight, white bold base). CapCut → Auto Captions → Word Highlight.
- Long-form: cleaned auto captions minimum; upload accurate SRT; keep burned-in captions editable until the last render.

## Export

- High resolution and bitrate for fast anime/game motion; high-quality upload on YouTube.
- Keep a copy with editable captions and a project file before final render.

## ffmpeg quick reference

```bash
# clip a beat-aligned segment
ffmpeg -ss 00:12.5 -t 3 -i in.mp4 -c copy segment.mp4

# speed ramp pieces (then concat)
ffmpeg -i in.mp4 -filter:v "setpts=0.33*PTS" fast.mp4
ffmpeg -i in.mp4 -filter:v "setpts=2.5*PTS" slow.mp4

# subtle shake
ffmpeg -i in.mp4 -vf "crop=iw-16:ih-16:'8+8*sin(n/4)':'8+8*cos(n/4)'" shake.mp4

# soft glow
ffmpeg -i in.mp4 -filter_complex "[0:v]split[a][b];[b]gblur=sigma=8[blur];[a][blur]overlay=format=auto:blend=screen" glow.mp4

# normalize audio loudness for upload
ffmpeg -i in.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 out.mp4
```

Use interactive editors for fine beat alignment; ffmpeg for batch work, tests and scripted pipelines.
