---
name: video-edits
description: >
  Research-backed guide to trending video edits on TikTok, Instagram Reels, YouTube Shorts and long-form YouTube.
  Covers anime edits, gaming edits, velocity/beat-sync, caption styles, and retention-focused pacing, with concrete
  how-to steps and tool settings. Use when the user asks how to make a trending edit, what edit styles are popular,
  which tools/settings to use, or wants social-video technique research distilled into one place.
---

# Video Edits — Trending Styles & How-To

Current (2025–2026) edit styles gathered from YouTube, TikTok/Reels trend reporting, Bilibili and Xiaohongshu, with practical build steps. Research notes and source links live in `references/`.

## Pick your lane

| Goal | Reference |
|---|---|
| TikTok / Reels / Shorts trends | `references/shortform.md` |
| Anime edits, AMVs, manga/panel edits | `references/anime-edits.md` |
| Gaming montages, clutch/cinematic edits | `references/gaming-edits.md` |
| Long-form YouTube, essays, documentaries | `references/longform-youtube.md` |
| Other genres: vlogs, food, fashion, ASMR, podcasts, reactions, memes, faceless, explainers, ads, music video, motion graphics, stop-motion, AI | `references/other-genres.md` |
| Shared technique settings + ffmpeg | `references/techniques.md` |

## Rules that hold across every format

1. **Audio first.** Lay the track down and mark beats before cutting picture. Put the strongest clip on the drop.
2. **Captions are table stakes.** ~85% of short-form is watched muted; word-by-word animated captions with a highlight colour are now expected. Auto captions cleaned up are the minimum for long-form.
3. **One look, held throughout.** Consistent grading plus a restrained effect vocabulary reads as intentional; throwing every effect at one edit reads as beginner. For 9:16 from 16:9 sources, keep the whole frame centered over a blurred fill — `force_original_aspect_ratio=increase,crop` slices the subject and reads as broken. Strip baked-in letterbox bars and normalize every source to one full-bleed canvas before cutting; per-shot zoom accents change the visible picture size and break the blend.
4. **Hook in the first 1–2 seconds.** No slow intro. Strongest visual or the song's hook.
5. **Cut on meaning, not on a metronome.** Impact frames land on the biggest hits; quiet beats get held shots.
6. **Keep the footage in-world.** Movie/series trailers, teasers and clips are fine; real-world event footage (Comic-Con, interviews, product appearances) breaks the fiction — leave it out.
7. **Export high.** Fast anime/game motion compresses badly — high resolution and bitrate, plus high-quality upload.
8. **Read embedded lyrics.** `ffprobe -show_entries format_tags=lyrics` often has the full lyric sheet. Map each line to a shot theme before choosing clips; a beat-perfect cut with unrelated pictures still feels wrong.
9. **Vary cut density by section, not a fixed interval.** Chorus/hook on ~1 beat, pre-chorus ~2, verses ~3, bridge ~4. One cut per 4–5 beats everywhere feels like the edit is skipping the song. Cap any recurring source (especially a fan-favourite character) and keep the same clip out of consecutive shots.
10. **Strip promo residue.** Drop the first ~1s (channel titles/logos) and last ~8s (release dates, "in theaters", "where to watch") of trailer/clip downloads. Resolve the ending on a fade instead of a hard stop.
11. **ffmpeg gotcha:** `setpts=N` only yields correct frame timestamps if an `fps=` filter precedes it; without it the encoder timebase collapses and most frames are dropped. Verify with `ffprobe -count_frames` after a test chunk, not just on the final file.
12. **More cuts ≠ more variety.** If the planner picks a clip then draws every shot from the same offset inside it, a higher cut count just repeats the same frames faster. Run scene-change detection (`select='gt(scene,0.30)',showinfo`) to split each clip into distinct shot windows, then assign one window per cut — least-used first, with a cooldown per source clip. Verify with a distinct-window count and max-same-clip-run before rendering; if a lyric theme has a one-clip pool, widen it or the repetition is baked in.

## Fast style index

- **Velocity edit:** speed spikes (3x–6x) into a beat, drops to 0.3x–0.5x on the impact. #1 TikTok edit trend; built with a speed *curve*, not the basic slider.
- **Wide beat-sync panel:** 2–4 panels revealing in sync, scale punch 95→105%, 2-frame white flash at 40% opacity. Works for anime, gaming, sports.
- **Symbiote / Prem / Life Force:** named 2025 TikTok styles — cutout of subject, black-screen reveal, high-quality audio, lyric/typing overlays, guitar-pick sync.
- **Anime edit:** 10–60s vertical, character-focused, beat-synced, with short shake, zoom, glow, chromatic aberration and velocity on hits. Styles: smooth, hype/hard, manga-panel, typography.
- **Gaming edit:** velocity on kills, beat-synced zoom, controlled shake, cinematic grade, brief RGB split; captions on ~80% of clips.
- **Long-form retention edit:** cut every 3–6s normally, 1–2s at peaks, 8–12s for a genuinely strong held moment; 30–50% b-roll; one designed sound transition per 20–40s.
- **Video essay / documentary:** picture plan for every narration line, short borrowed clips as evidence with on-screen source cards, chapters at argument turns.
- **Other genres:** 18 more lanes with trend notes and build steps — mini-vlog/travel, phone-first cinematic, food, fashion/flat-lay, hands-only ASMR, fitness, wedding/event, talking-head/podcast clips, reaction, brainrot-stack compilation, faceless storytime, explainer, listicle, product ad/UGC, audio-reactive music video, kinetic type, stop-motion/collage, AI-generated edits, cinematic colour grade. Pick one lane and keep it for two weeks.

## Re-researching trends

Trends move fast. Refresh with the installed `agent-reach` CLI (read-only; never log in or post):

```bash
agent-reach channels
agent-reach youtube search "trending shorts edit tutorial 2026" --limit 8
agent-reach web search "TikTok edit trends this week" --limit 8
agent-reach bilibili hot --limit 12
agent-reach youtube subtitle <video-url>      # full transcript of a tutorial
```

Concurrency is capped at 2 calls per platform and 4 total; keep batches small and give each call a generous timeout. `bilibili search` needs `bili` installed (`agent-reach doctor`); `bilibili hot` works without it. TikTok has no native channel — use `web search/read`.

## Copyright note

Anime and game footage is usually copyrighted. Keep clips short, transform them with commentary/analysis, credit the source, and follow the platform's fair-use guidance. Credit alone does not make a copy fair use.
