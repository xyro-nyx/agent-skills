#!/usr/bin/env python3
"""Voiceover with Edge neural TTS (free, no key), gTTS as fallback.

Usage:
    python3 tts.py "text" out.mp3 [voice] [rate]
    python3 tts.py --list

Voices worth knowing:
    hi-IN-SwaraNeural    Hindi female, warm, good for promos
    hi-IN-MadhurNeural   Hindi male, calmer
    en-IN-NeerjaNeural   Indian English female
    en-IN-PrabhatNeural  Indian English male
    en-US-AriaNeural     US English female
"""
import asyncio
import subprocess
import sys


def duration(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", path]
    ).decode().strip()
    return float(out)


async def _edge(text, path, voice, rate):
    import edge_tts

    await edge_tts.Communicate(text, voice, rate=rate).save(path)


def speak(text, path, voice="hi-IN-SwaraNeural", rate="+8%", lang="hi"):
    """Edge first; gTTS if the Edge endpoint is unreachable."""
    try:
        asyncio.run(_edge(text, path, voice, rate))
        if duration(path) > 0.2:
            return duration(path)
    except Exception as e:
        print(f"  edge-tts failed ({e}); falling back to gTTS")
    from gtts import gTTS

    gTTS(text, lang=lang).save(path)
    return duration(path)


def list_voices():
    import edge_tts

    voices = asyncio.run(edge_tts.list_voices())
    for v in voices:
        if v["Locale"].startswith(("hi-", "en-IN")):
            print(v["ShortName"], "|", v["Gender"], "|", v["Locale"])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--list":
        list_voices()
        sys.exit(0)
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    text, out = sys.argv[1], sys.argv[2]
    voice = sys.argv[3] if len(sys.argv) > 3 else "hi-IN-SwaraNeural"
    rate = sys.argv[4] if len(sys.argv) > 4 else "+8%"
    print(f"{speak(text, out, voice, rate):.2f}s -> {out}")
