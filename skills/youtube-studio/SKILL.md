---
name: youtube-studio
description: >-
  End-to-end YouTube creator workflow: audit a channel, plan uploads, research
  what's working, write scripts/hooks, package titles+thumbnails, write SEO
  descriptions/tags/chapters, tighten edits from transcripts, cut Shorts,
  draft comment replies, and diagnose retention from Studio exports. Use when
  the user asks about YouTube growth, video ideas, scripts, hooks, titles,
  thumbnails, CTR, descriptions, tags, chapters, timestamps, editing, dead
  air, Shorts/clips, comments, retention, analytics exports, or channel audits.
---

# YouTube Studio (merged skill)

One skill for the full YouTube workflow. It combines the `yt-*` toolkits into one place and fixes cross-skill path/import gaps.

## Install / location

- Skill root: `~/.config/opencode/skills/youtube-studio/`
- Scripts: `~/.config/opencode/skills/youtube-studio/scripts/`
- Shared refs: `~/.config/opencode/skills/youtube-studio/references/`
- Voice profile (create when available): `~/.config/opencode/skills/youtube-studio/voice.md`

All scripts are Python 3 stdlib only.

## Non-negotiables

- **No fake numbers/sources/results.** If a metric would help and is unknown, ask for it or write without it.
- **No publishing actions.** This skill drafts/copies/EDLs only. User publishes manually.
- **Read before you guess.** Ask for the real inputs (transcript, retention CSV, channel/video list, analytics screenshot/export, audience goal).
- **Voice matters for scripts/replies.** If `voice.md` exists, follow it. If not, ask for 3 of the user's own videos/transcripts, infer voice, and draft `voice.md`.
- **End every deliverable with a copy-ready block and this question:** `Ship it, or change it?`

## Voice profile (`voice.md`)

Capture: audience, tone, pacing, sentence length, taboos/never-claim topics, words they use/never use, humor level, CTA style, emoji policy, formatting habits. Keep it short and concrete.

## Pick the workflow

| Need | Do this | Script/reference |
|---|---|---|
| Channel audit | Review last 10 titles/thumbnails/hooks/rhythm; give ONE biggest fix + 3 things working + what not to do yet | `scripts/title.py`, `scripts/hookscore.py` |
| Weekly plan | 1 anchor + 1 cheap + 3 Shorts from anchor (3 uploads/week default, not daily) | — |
| Viral/swipe research | Rank by multiple over channel median (needs >=4 videos/channel) | `scripts/swipe.py`, `references/hooks.json` |
| Script/hook | Write 5 hooks, score them, keep top 2; then beat-by-beat script with `[ON SCREEN: ...]` | `scripts/hookscore.py`, `references/hooks.json` |
| Packaging (title+thumbnail) | Write 10 titles, lint/rank; pair winner with thumbnail brief (3 words max, no title repetition) | `scripts/title.py` |
| SEO description/tags | First 2 lines = search snippet + promise; include link/chapters/long description; 10-15 disambiguation tags max | — |
| Chapters | Generate from SRT/VTT/Whisper JSON, validate rules, then retitle draft labels into real promises | `scripts/chapters.py` |
| Edit decision list | Find dead air/filler/restarts from transcript; outputs cuts only (no media edits) | `scripts/deadair.py` |
| Shorts/clips | Pick 20-55s self-contained moments with turn + clean ending; write new hook line + on-screen text + loop point | `scripts/hookscore.py` |
| Comment replies | Triage (questions/corrections/praise/bait), draft <30-word replies, recommend 1 pin + heart strategy | — |
| Retention diagnosis | Read Studio retention CSV; classify hook leak / cliff / slide; name ONE biggest leak + one change | `scripts/retention.py` |

## Scripts (run, don’t eyeball)

```bash
# Hook scoring (rank options)
python3 ~/.config/opencode/skills/youtube-studio/scripts/hookscore.py hooks.txt
python3 ~/.config/opencode/skills/youtube-studio/scripts/hookscore.py --hook "one line"

# Title/thumbnail lint
python3 ~/.config/opencode/skills/youtube-studio/scripts/title.py --title "..." --thumb "..."
python3 ~/.config/opencode/skills/youtube-studio/scripts/title.py titles.txt

# Chapters from transcript (SRT/VTT/Whisper JSON)
python3 ~/.config/opencode/skills/youtube-studio/scripts/chapters.py transcript.srt --target 8

# Edit decision list (dead air / filler / retakes)
python3 ~/.config/opencode/skills/youtube-studio/scripts/deadair.py transcript.srt
python3 ~/.config/opencode/skills/youtube-studio/scripts/deadair.py transcript.srt --floor 0.35 --json

# Retention diagnosis (Studio CSV export)
python3 ~/.config/opencode/skills/youtube-studio/scripts/retention.py retention.csv --duration 600
python3 ~/.config/opencode/skills/youtube-studio/scripts/retention.py retention.csv --transcript transcript.srt

# Viral outliers (needs >=4 videos/channel)
python3 ~/.config/opencode/skills/youtube-studio/scripts/swipe.py collected.json --min 2.0
```

## Workflow details

### 1) Audit (`/audit` mindset)
- Look at last 10 titles as a set (pattern fatigue?). Run `title.py`.
- Check thumbnails at feed size (mobile readability). If 3+ unreadable, that’s the fix.
- Score first 15s of 3 recent videos with `hookscore.py` (needs transcripts).
- Check upload rhythm for consistency, not raw frequency.
- If retention export exists, use `retention.py`.
- Output: **one biggest fix this week**, 3 specific strengths, what NOT to do yet.

### 2) Plan
- One anchor video (best slot per channel analytics; ask, don’t assume).
- One cheap video from existing material (clip/reaction/follow-up to active comment).
- Three Shorts cut from the anchor (not separately scripted from scratch).
- Deliver a table: day, format, working title, one-sentence promise, existing assets. Add honest hour cost and first thing to drop if week goes wrong.

### 3) Viral / swipe research
Input JSON (`collected.json`):
```json
[{"channel":"...","title":"...","views":412000,"url":"...","duration":613}]
```
- Collect from public listings only (never logged-in session/credentials). `yt-dlp --flat-playlist -J <channel_url>` is fine when available.
- Rank by **multiple over channel median** (not raw views).
- Report top 5 with multiples + formula label + one shared structural pattern.
- Say which idea the user can realistically make this week in their voice.

### 4) Script + hooks
- First 15 seconds must: confirm the click, open a curiosity gap, prove payoff exists.
- Write 5 hooks using `references/hooks.json` formulas; score with `hookscore.py`; show top 2 with scores.
- Beat structure: Hook (0-15s) → Turn (15-45s, one-sentence promise, no intro/subscribe beg) → Body (one idea/beat, each with `[ON SCREEN: ...]`) → Payoff (deliver promised thing explicitly) → Close (one ask).
- Deliver: top 2 hooks + scored panels, beat-by-beat script, runtime estimate at 150 wpm, winning formula + why.

### 5) Packaging (title + thumbnail)
- Title and thumbnail are ONE unit. Thumbnail must not repeat title.
- Thumbnail text: max 3 words, readable at feed size.
- Title: aim <=60 chars (desktop), check <=40 mobile survival; front-load subject; prefer number/name/date over vague adjectives; max 2 ALL-CAPS words.
- Generate 10, run `title.py`, show top 3 with issues. For winner give thumbnail brief: expression/framing/3 words/background contrast.

### 6) SEO description / tags
- First 2 lines: what viewer gets, in query language (visible above "more").
- Then link/resource (if any), chapters, then full description (who it’s for, what’s covered, prerequisites).
- Tags are weak disambiguation only (spellings/names/abbreviations). ~15 max; no unrelated stuffing.
- Query test: write 3 target queries; verify title + first 2 description lines contain those words.

### 7) Chapters
- Use `chapters.py` on a timestamped transcript.
- Rules (hard): starts at `00:00`, >=3 chapters, each >=10 seconds.
- Script output titles are draft keywords; rewrite every line as a 3-5 word promise in the user’s voice.
- If a section can’t be named in 5 words, it’s two sections or filler.

### 8) Edit decision list
- Use `deadair.py` on SRT/VTT/Whisper JSON.
- It reports DEAD gaps, FILLER-only cues, REPEAT restarts. It does NOT cut media.
- Default floor 0.45s; adjust with `--floor`.
- Sanity-check against footage (silent demos/intentional pauses can look like dead air).

### 9) Shorts
- Pick 20-55s spans that: open on a complete thought, contain a turn (claim + complication/proof), end on a line (not trail-off).
- Show top 5 candidates with timecodes + first line before writing.
- For each selected clip: write a NEW first line (score with `hookscore.py`), add on-screen text for first 2 seconds (different words), define loop point, note 9:16 crop/framing risk.

### 10) Comments
- Triage first: Questions / Corrections / Praise / Bait. Report counts before drafting.
- Replies: <30 words, answer first sentence first, one real question back max.
- Corrections: if right, admit plainly; never argue unchecked facts.
- Praise: reply to a few with specific detail; avoid copy-paste "thanks!".
- Bait: do not reply.
- Recommend ONE pin (the common question, not the nicest compliment). Heart generously.

### 11) Retention
- Get CSV: YouTube Studio -> video -> Analytics -> Engagement -> audience retention chart -> download.
- Run `retention.py` (optionally with `--transcript` for cliff context).
- Diagnose: HOOK LEAK (first 30s; >25% bad), CLIFFS (moment-specific), SLIDE (pacing bleed).
- Report ONE biggest leak + one change. If hook healthy and slide flat, say “video is fine; fix packaging” and route to Packaging.

## Quality checks (gaps filled)

- **No fabricated analytics:** never invent CTR/AVD/subscriber counts; label estimates.
- **Claims/evidence:** no unverifiable numbers; mark assumptions.
- **Mobile-first packaging:** title truncation and thumbnail legibility checked.
- **Metadata hygiene:** no misleading tags/claims; no keyword stuffing.
- **Shorts safety:** avoid clipped context that changes meaning.
- **Comment safety:** no harassment/comeback bait; no promises you won’t keep.
- **Accessibility/readability:** clear chapter names, captions/transcript recommended.

## Output format

For each task return:
1. Recommendation (one clear primary action)
2. The artifact (script/title set/chapters/EDL/replies/plan)
3. Copy-ready block
4. Final line: `Ship it, or change it?`
