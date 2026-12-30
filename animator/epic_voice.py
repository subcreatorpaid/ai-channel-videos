#!/usr/bin/env python3
"""Voices for the epic (cel-shaded 3D) format: a narrator plus characters who speak in their own voices.
Usage: python animator/epic_voice.py videos/<slug>/spec.json  -> animator/public/epic/voice.wav + videos/<slug>/timeline.json

spec.lines = [{"who": "N"|"PHILIP"|..., "tag": "calm|warm|tense|fast|whisper|shout|sad|wry|awe", "say": "...", "pad": seconds after}]
spec.voices = {"N": {"voice": "am_michael+am_puck", "speed": 1.05, "pitch": 0, "room": 0.1}, "PHILIP": {...}}
Delivery is Kokoro (free) plus per-tag processing: speed, pitch, level, EQ, room and a little drive on shouts, so the
narrator does not stay on one pitch and the characters sound like different people in different places.
Word times are estimated from character counts inside each trimmed clip (HuggingFace, for forced alignment, is blocked).
"""
import json, pathlib, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "renderer"))
from tts import kokoro_lines, SR  # noqa: E402
from pedalboard import Pedalboard, Reverb, HighpassFilter, LowpassFilter, Compressor, Distortion, Gain, PeakFilter, LowShelfFilter  # noqa: E402

# tag -> (speed factor, semitones, dB, extra room, drive dB)
TAGS = {"calm": (1.0, 0, 0, 0, 0), "warm": (0.97, -0.3, 0, 0.02, 0), "tense": (1.04, -0.6, 1, 0, 0), "fast": (1.12, 0.4, 1, 0, 0),
        "whisper": (0.93, -0.8, -7, 0.05, 0), "shout": (1.06, 1.2, 4, 0.06, 6), "sad": (0.9, -1.2, -2.5, 0.05, 0),
        "wry": (1.05, 0.6, 0, 0, 0), "awe": (0.92, -0.9, 1, 0.12, 0)}
GAP = {"N": 0.3, "dialog": 0.2}

def pitch(x, st):
    if abs(st) < 0.05: return x
    with tempfile.TemporaryDirectory() as d:
        a, b = f"{d}/a.wav", f"{d}/b.wav"; sf.write(a, x, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", f"rubberband=pitch={2 ** (st / 12):.5f}:formant=preserved", b], check=True)
        y, _ = sf.read(b, dtype="float32")
    return y

def process(x, tag, v):
    sp, st, db, room, drive = TAGS.get(tag, TAGS["calm"])
    x = pitch(x, st + v.get("pitch", 0))
    fx = [HighpassFilter(80), LowShelfFilter(cutoff_frequency_hz=180, gain_db=v.get("body", 1.5))]
    if tag == "whisper": fx += [HighpassFilter(220), PeakFilter(cutoff_frequency_hz=5200, gain_db=4, q=0.8)]
    if drive: fx += [Distortion(drive_db=drive), LowpassFilter(9000)]
    if v.get("age"): fx += [PeakFilter(cutoff_frequency_hz=2800, gain_db=-2, q=1)]
    fx += [Compressor(threshold_db=-20, ratio=3, attack_ms=5, release_ms=80), Gain(db)]
    r = v.get("room", 0.06) + room
    if r > 0.01: fx += [Reverb(room_size=min(0.9, 0.25 + r * 2), damping=0.6, wet_level=min(0.35, r), dry_level=1.0, width=0.6)]
    y = Pedalboard(fx)(x.astype(np.float32), SR)
    return y.astype(np.float32)

def main():
    spec_p = pathlib.Path(sys.argv[1]); spec = json.loads(spec_p.read_text())
    V, lines = spec["voices"], spec["lines"]
    clips = [None] * len(lines)
    # one Kokoro pass per (voice, speed) group, so the model loads once per voice
    groups = {}
    for i, L in enumerate(lines):
        v = V[L["who"]]; sp = round(v.get("speed", 1.0) * TAGS.get(L.get("tag", "calm"), TAGS["calm"])[0] * spec.get("pace", 1.0), 3)
        groups.setdefault((v["voice"], sp), []).append(i)
    for (voice, sp), idx in groups.items():
        out = kokoro_lines([lines[i]["say"] for i in idx], voice=voice, speed=sp)
        for i, x in zip(idx, out): clips[i] = process(x, lines[i].get("tag", "calm"), V[lines[i]["who"]])
        print(f"voice {voice} @ {sp}: {len(idx)} lines", flush=True)
    t, parts, tl = 0.45, [], []
    lead = np.zeros(int(t * SR), np.float32); parts.append(lead)
    for i, (L, x) in enumerate(zip(lines, clips)):
        dur = len(x) / SR
        # word times: proportional to letters, inside the clip's speech (trim pads 0.03 s / 0.12 s)
        words = re.findall(r"\S+", L["say"]); wl = [max(1, len(re.sub(r"[^\w]", "", w))) + 1 for w in words]
        span = max(0.1, dur - 0.15); acc, wt = 0, []
        for w, n in zip(words, wl):
            wt.append({"w": re.sub(r"[^\w'-]", "", w).lower(), "t": round(t + 0.03 + span * acc / sum(wl), 3)}); acc += n
        tl.append({"i": i, "who": L["who"], "tag": L.get("tag", "calm"), "say": L["say"], "t0": round(t, 3), "t1": round(t + dur, 3), "words": wt})
        parts.append(x)
        nxt = lines[i + 1]["who"] if i + 1 < len(lines) else None
        g = (GAP["dialog"] if (L["who"] != "N" or nxt not in (None, "N")) else GAP["N"]) + L.get("pad", 0)
        if i == len(lines) - 1: g = 2.5
        parts.append(np.zeros(int(g * SR), np.float32)); t += dur + g
    voice = np.concatenate(parts)
    peak = np.abs(voice).max(); voice = voice / peak * 0.89 if peak > 0 else voice
    out = HERE / "public" / "epic"; out.mkdir(parents=True, exist_ok=True)
    sf.write(out / "voice.wav", voice, SR)
    (spec_p.parent / "timeline.json").write_text(json.dumps({"total": round(len(voice) / SR, 3), "lines": tl}, indent=0))
    print(f"epic_voice: {len(lines)} lines, {len(voice) / SR:.1f} s")

if __name__ == "__main__":
    main()
