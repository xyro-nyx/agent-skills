# Free Services Ladder

Everything here works without an API key or a card. Order matters: the top of each
list is the best quality, the bottom is the one that almost never fails.

## Images

| Rank | Source | Quality | Limits and behaviour |
|---|---|---|---|
| 1 | User's real photos | Real | Always better than anything generated. Ask for 3-5 listing photos first. |
| 2 | HF Space, FLUX.1-schnell | High | 5-20 s. Runs on ZeroGPU: anonymous use has a **shared quota per IP**, and when it runs out the space returns the useless `error: null`. |
| 3 | HF Space, FLUX.1-dev / SD3.5 turbo | High | Same ZeroGPU quota. SD3.5 caps width and height at 1024. |
| 4 | `image.pollinations.ai` | Medium | 1 image per ~45 s per IP. `402 FREE_LIMIT` means wait, not blocked forever. `503` is common during peak. |
| 5 | Graded crop of an existing shot | Low | Reuse a good image with a different zoom/focus so scenes do not look identical. |
| 6 | Drawn placeholder (built into `make_video.py`) | Card | Never ship this; it only keeps the timeline honest while you fix assets. |

### The ZeroGPU quota, and why FLUX suddenly stops working

All Hugging Face Spaces that use ZeroGPU (FLUX, SD3.5, most fast image models)
share one quota per IP address for anonymous visitors. When it is gone:

- FLUX returns `event: error` / `data: null` with no explanation.
- SD3.5 returns `You have exceeded your ZeroGPU quota (60s requested vs. 0s left)`.

The quota refills over time (usually minutes to a couple of hours). Two things help:

1. **A free Hugging Face account token** gives a much larger quota. Create one at
   `huggingface.co/settings/tokens` (read access is enough) and export it:
   `export HF_TOKEN=hf_xxx`. `gen_image.py` sends it automatically.
2. **Do not loop on the same space.** `gen_image.py` tries schnell, dev, SD3.5, then
   falls back to pollinations. The quota error is detected and skips the rest of the
   HF ladder instead of burning three timeouts.
| 4 | Graded crop of an existing shot | Low | Reuse a good image with a different zoom/focus so scenes do not look identical. |
| 5 | Drawn placeholder (built into `make_video.py`) | Card | Never ship this; it only keeps the timeline honest while you fix assets. |

### FLUX Space (raw HTTP, no gradio_client)

`gradio_client` fails to install on Android because `hf-xet` needs a Rust build.
The raw protocol is two requests and is implemented in `scripts/gen_image.py`:

```
POST https://black-forest-labs-flux-1-schnell.hf.space/gradio_api/call/infer
     {"data": [prompt, seed, randomize_seed, width, height, steps]}
  -> {"event_id": "..."}
GET  .../gradio_api/call/infer/<event_id>      (Accept: text/event-stream)
  -> event: complete  /  data: [{"url": "..."}]
```

832x1472 at 4 steps is the sweet spot for vertical. Higher steps barely help;
schnell is distilled for 1-4 steps. FLUX.1-dev takes two extra parameters,
`guidance_scale` and `num_inference_steps`, inserted after height. SD3.5 takes a
`negative_prompt` right after the prompt, and refuses any side over 1024, so ask it
for 576x1024 and let `gen_image.py` crop-cover up to 832x1472.

Prompt pattern that works: subject, material, setting, light, lens, framing,
`no text`. Keep it under ~60 words. Avoid "hand holding", "person using",
"woman smiling" unless needed; those trip the safety filter more often.

### Pollinations

```
https://image.pollinations.ai/prompt/<urlencoded>?width=832&height=1472&nologo=true&seed=N
```

No key. One request per IP per 45 s. Sleep 48 s between attempts.

## Voice

| Source | Quality | Notes |
|---|---|---|
| `edge-tts` | Best free | Microsoft neural voices, no key, no quota seen. Reaches Azure from this phone. |
| `gTTS` | Fallback | Robotic, flat. Only for when Edge is unreachable. |
| Device TTS (`termux-tts-speak`) | Avoid | Cannot be captured to file cleanly. |

Install: `pip install edge-tts`. Hindi voices: `hi-IN-SwaraNeural` (female),
`hi-IN-MadhurNeural` (male). Indian English: `en-IN-NeerjaNeural`,
`en-IN-PrabhatNeural`. Rate `+6%` to `+12%` for social; `+0%` sounds slow.

Edge can also do styles if you use SSML through a wrapper, but plain rate/pitch
control covers most promos.

## Music

The bundled mp3s in old video extensions are 0-byte placeholders. Do not use them.
`scripts/music.py` synthesises a bed from chords, bass, kick, hats. No licence, no
attribution, no download, deterministic per seed. Three moods: `lofi`, `upbeat`,
`calm`.

If you need a real track, Pixabay Music and Mixkit are free for commercial use and
do not require attribution, but downloading is one more failure point; synthesis is
faster on a phone.

## Local processing

| Tool | Where it comes from | Note |
|---|---|---|
| `ffmpeg`, `ffprobe` | Termux packages | Official mirrors were unreachable; `termux.librehat.com/apt/termux-main` worked. |
| `numpy`, `Pillow` | pip | numpy 2.x wheels exist for Android arm64. Pillow needs no build. |
| fonts | `assets/fonts/` | Baloo2 covers Devanagari + Latin; Anton for big numbers. |

Do not run `pkg install` blindly if mirrors time out. Add the mirror explicitly to
`$PREFIX/etc/apt/sources.list` instead.

## What is not free or not available

- OpenCode image models: fail with empty balance. Do not retry in a loop.
- Paid TTS (ElevenLabs, OpenAI): better, not needed for a first cut.
- Stock video sites: good for b-roll, require accounts and downloads.

## Video (real motion)

Generated motion is usually worse than well-cut stills for a product ad: models morph
logos, text and hands. Use it for b-roll or atmosphere, not for the product itself.

- **Google Flow** (`google_flow_mcp` plugin, if installed): Nano Banana 2.1 / Pro
  images and Veo 3.1 / Omni clips, using the user's own Google account. Best quality
  free-ish option by far. On this phone it is logged in as the user's account, but the
  composer lookup currently fails with `Flow settings button was not found` on every
  call, including `dry_run`. That is a plugin/UI mismatch (Google changed Flow around
  Dec 2026), not a prompt problem. Check for a plugin update or a dialog on the Flow
  page before relying on it. `flow_status` and `flow_list_projects` still work.
- **Hugging Face video spaces** (LTX-Video, Wan, Stable Video Diffusion): also ZeroGPU,
  so the same quota wall, and much slower. Not a reliable fallback.
- **This renderer**: Ken Burns moves on stills, crossfades, captions, cards. Reliable,
  fast, on-device. This is the default for a reason.

## Manual browser sources

When an MCP or API fails, the browser is still a source. Generate, download, then use
the local file:

| Site | Good for | Catch |
|---|---|---|
| Google Flow (flow.google.com) | Nano Banana images, Veo clips | Needs the user's Google plan/credits |
| Meta AI (meta.ai) | Quick images | Manual save, style is generic |
| Canva | Posters, thumbnails, text-heavy cards | Free plan watermarks some exports |
| Ideogram / Leonardo | Text-in-image, logos | Daily credit limits |
| Pixabay / Mixkit | Music and b-roll | Downloads, attribution varies |

Rules for manual sourcing: keep the original file, note where it came from, and never
label a generated image as the real product.

## Rate-limit discipline


Generating 6 images should take ~2 minutes with FLUX. If you fall back to
pollinations for 6 images, budget 5 minutes, run them in the background, and write
the script first so rendering is not blocked.
