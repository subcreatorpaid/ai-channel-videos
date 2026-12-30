#!/usr/bin/env python3
"""Music + sound effects + voice mix for the epic 3D format.
Usage: python animator/epic_mix.py videos/<slug>/spec.json <sfx_dir> <soundfont_dir> [<kenney_rpg_dir>] -> animator/public/epic/mix.wav

- Music is composed per cue from General MIDI soundfont samples (FluidR3, MIT): calm, tense, march, epic, eastern, sad, awe.
  Cues start on lines listed in spec "cues" ({line_prefix: mood}); "none" drops the music out.
- Ambience follows each shot: rain, wind, sea, fire, crowd, marching feet, hooves.
- Spot effects follow what happens: transitions (whoosh, hit, boom), overlays (slam, pop), swings, throws, falls, clashes.
- The music ducks under the voice with a sidechain envelope, so the levels move scene to scene.
All sources are CC0 / MIT or synthesised here; nothing from paid packs goes into the repo.
"""
import json, pathlib, subprocess, sys, hashlib
import numpy as np, soundfile as sf
from pedalboard import Pedalboard, Reverb, HighpassFilter, LowpassFilter, Compressor, Gain, Limiter

SR = 44100
FXG = 0.3
HERE = pathlib.Path(__file__).resolve().parent
rng = np.random.default_rng(7)
CACHE = pathlib.Path("/tmp/epic_mix_cache"); CACHE.mkdir(exist_ok=True)

def load(path, sr=SR):
    path = str(path); k = CACHE / (hashlib.md5(path.encode()).hexdigest() + ".npy")
    if k.exists(): return np.load(k)
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(out, np.float32).copy(); np.save(k, x); return x

class Bus:
    def __init__(self, n): self.L = np.zeros(n, np.float32); self.R = np.zeros(n, np.float32)
    def add(self, x, t, gain=1.0, pan=0.0):
        i = int(t * SR)
        if i >= len(self.L) or len(x) == 0: return
        if i < 0: x = x[-i:]; i = 0
        x = x[: len(self.L) - i] * gain
        self.L[i:i + len(x)] += x * np.sqrt(0.5 * (1 - pan)) * 1.414; self.R[i:i + len(x)] += x * np.sqrt(0.5 * (1 + pan)) * 1.414
    def st(self): return np.stack([self.L, self.R])

# ---------------------------------------------------------------- instruments
NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
class Inst:
    def __init__(self, sfdir, name): self.d = pathlib.Path(sfdir) / f"{name}-mp3"; self.c = {}
    def note(self, midi, dur, vel=0.8, rel=0.35):
        midi = int(midi)
        if midi not in self.c:
            p = self.d / f"{NAMES[midi % 12]}{midi // 12 - 1}.mp3"
            self.c[midi] = load(p) if p.exists() else np.zeros(SR, np.float32)
        x = self.c[midi]; n = int((dur + rel) * SR)
        if len(x) < n:   # sustain past the sample: loop the tail with a crossfade
            reps = [x]; seg = x[len(x) // 3:]
            while sum(len(r) for r in reps) < n: reps.append(seg)
            x = np.concatenate(reps)
        y = x[:n].copy(); r = int(rel * SR)
        if r > 0: y[-r:] *= np.linspace(1, 0, r) ** 2
        a = min(len(y), 64); y[:a] *= np.linspace(0, 1, a)
        return y * vel

def chord(root, q):  # q: 'm', 'M'
    return [root, root + (3 if q == "m" else 4), root + 7]

D = 50  # D3
PROG = {"minor": [(D, "m"), (D - 4, "M"), (D + 3, "M"), (D - 2, "M")],          # Dm Bb F C
        "sad": [(D, "m"), (D - 4, "M"), (D - 7, "m"), (D - 5, "M")],            # Dm Bb Gm A
        "tense": [(D, "m"), (D + 1, "M"), (D, "m"), (D - 2, "M")]}             # Dm Eb Dm C
SCALE_MIN = [0, 2, 3, 5, 7, 8, 10]; SCALE_EAST = [0, 1, 4, 5, 7, 8, 10]

def compose(mood, dur, I, inten=1.0):
    """returns stereo array for one cue of length dur"""
    n = int((dur + 3) * SR); B = Bus(n)
    bpm = {"calm": 76, "tense": 92, "march": 100, "epic": 104, "eastern": 88, "sad": 60, "awe": 66}[mood]
    beat = 60 / bpm; bar = beat * 4; nb = int(dur / bar) + 2
    prog = PROG["sad" if mood in ("sad",) else "tense" if mood == "tense" else "minor"]
    for b in range(nb):
        t = b * bar; root, q = prog[(b // (1 if mood in ("epic", "march") else 2)) % 4]; ch = chord(root, q)
        if mood == "calm":
            for k, nn in enumerate((ch + [c + 12 for c in ch])[:6] * 2):
                if rng.random() < 0.92: B.add(I["harp"].note(nn + 12, beat * 0.5, 0.5, 0.6), t + k * beat / 2, 0.55, -0.3 + 0.1 * (k % 6))
            if b % 2 == 0: [B.add(I["pad"].note(c, bar * 2, 0.35, 1.0), t, 0.35, 0) for c in ch]
            if rng.random() < 0.7:
                for k in range(2):
                    deg = SCALE_MIN[rng.integers(0, 7)]; B.add(I["flute"].note(D + 24 + deg, beat * 1.6, 0.45, 0.4), t + k * beat * 2 + beat * 0.02, 0.4, 0.25)
        elif mood == "tense":
            if b % 2 == 0:
                B.add(I["trem"].note(D - 12, bar * 2, 0.5, 0.8), t, 0.5, -0.2); B.add(I["trem"].note(D - 5, bar * 2, 0.4, 0.8), t, 0.4, 0.2)
            pat = [D, D, D + 1, D, D + 3, D, D + 1, D - 2]
            for k in range(8): B.add(I["pizz"].note(pat[k] + 12, beat * 0.4, 0.55, 0.2), t + k * beat / 2, 0.6 * inten, 0.15)
            B.add(I["timp"].note(D - 12, beat, 0.6, 0.6), t, 0.55 * inten, 0)
        elif mood == "march":
            for k in (0, 1, 2, 3): B.add(I["taiko"].note(48, beat, 0.6 if k % 2 else 0.85, 0.3), t + k * beat, 0.5, 0)
            for k in range(8): B.add(I["wood"].note(76, 0.1, 0.4, 0.05), t + k * beat / 2 + 0.01, 0.18 if k % 2 else 0.25, 0.3)
            for k, nn in enumerate([0, 0, 7, 0, 3, 0, 7, 5]): B.add(I["pizz"].note(root + nn, beat * 0.4, 0.6, 0.2), t + k * beat / 2, 0.5, -0.2)
            if b % 2 == 0: [B.add(I["horn"].note(c + 12, bar * 2, 0.5, 0.6), t, 0.35, 0.1) for c in ch]
        elif mood == "epic":
            for k, w in [(0, 1), (1.5, 0.7), (2, 0.9), (3, 0.6), (3.5, 0.8)]: B.add(I["taiko"].note(45, beat, 0.9, 0.3), t + k * beat, 0.75 * w * inten, 0)
            B.add(I["timp"].note(D - 12, beat, 0.9, 0.6), t, 0.6 * inten, 0); B.add(I["timp"].note(D - 5, beat, 0.8, 0.6), t + 2 * beat, 0.5 * inten, 0)
            for k, nn in enumerate([0, 0, 12, 0, 7, 0, 10, 7] * 2): B.add(I["str"].note(root + nn, beat * 0.25, 0.7, 0.12), t + k * beat / 4, 0.45, -0.25)
            [B.add(I["horn"].note(c + 12, bar, 0.75, 0.5), t, 0.5, 0.15) for c in ch]; B.add(I["bone"].note(root - 12, bar, 0.7, 0.4), t, 0.45, 0)
            if inten > 0.8: [B.add(I["choir"].note(c + 24, bar, 0.5, 0.6), t, 0.3, 0) for c in ch[:2]]
        elif mood == "eastern":
            if b % 2 == 0: B.add(I["bass"].note(D - 12, bar * 2, 0.5, 0.8), t, 0.5, 0); B.add(I["pad"].note(D + 7, bar * 2, 0.3, 0.8), t, 0.3, 0)
            for k, w in [(0, 1), (1.5, 0.6), (2, 0.8), (2.5, 0.5), (3, 0.7)]: B.add(I["taiko"].note(57, beat, 0.6, 0.2), t + k * beat, 0.32 * w, 0.1)
            deg = 3
            for k in range(8):
                if rng.random() < 0.72:
                    deg = int(np.clip(deg + rng.integers(-2, 3), 0, 9)); nn = D + 12 + SCALE_EAST[deg % 7] + 12 * (deg // 7)
                    B.add(I["sitar"].note(nn, beat * 0.5, 0.6, 0.4), t + k * beat / 2, 0.42, -0.3)
            if b % 2 == 1: B.add(I["oboe"].note(D + 12 + SCALE_EAST[rng.integers(0, 7)], bar, 0.5, 0.5), t, 0.3, 0.3)
        elif mood == "sad":
            [B.add(I["str"].note(c, bar, 0.45, 1.0), t, 0.38, 0) for c in ch]
            for k in range(2): B.add(I["cello"].note(root + [0, 3, 7, 5][(b + k) % 4], beat * 2, 0.55, 0.7), t + k * beat * 2, 0.5, -0.3)
            if b % 2 == 1: [B.add(I["choir"].note(c + 12, bar, 0.4, 1.0), t, 0.25, 0.2) for c in ch[:2]]
        elif mood == "awe":
            [B.add(I["choir"].note(c + 12, bar, 0.55, 1.2), t, 0.4, 0) for c in ch]; [B.add(I["str"].note(c, bar, 0.5, 1.2), t, 0.4, 0) for c in ch]
            B.add(I["horn"].note(ch[0] + 12, bar, 0.6, 0.8), t, 0.35, 0.2); B.add(I["timp"].note(D - 12, beat, 0.6, 0.8), t, 0.35, 0)
            for k, nn in enumerate((ch + [ch[0] + 12]) * 2): B.add(I["harp"].note(nn + 12, beat * 0.5, 0.45, 0.6), t + k * beat / 2, 0.3, -0.4)
    y = B.st()[:, : int(dur * SR)]
    fade = min(int(1.2 * SR), y.shape[1] // 3)
    if fade > 0: y[:, :fade] *= np.linspace(0, 1, fade); y[:, -fade:] *= np.linspace(1, 0, fade)
    return y

# ---------------------------------------------------------------- synthesised effects
def noise(n): return rng.standard_normal(n).astype(np.float32)
def bp(x, lo, hi): return Pedalboard([HighpassFilter(lo), LowpassFilter(hi)])(x[None, :], SR)[0]
def env_ar(n, a=0.01, r=None):
    e = np.ones(n, np.float32); ai = max(1, int(a * SR)); e[:ai] = np.linspace(0, 1, ai)
    if r: ri = min(n, int(r * SR)); e[-ri:] *= np.linspace(1, 0, ri)
    return e
def rain(d): n = int(d * SR); return bp(noise(n), 900, 9000) * 0.25
def wind(d, lo=200, hi=1600):
    n = int(d * SR); m = 0.6 + 0.4 * np.sin(np.linspace(0, d * 0.7, n) * 2 * np.pi + rng.random() * 6)
    return bp(noise(n), lo, hi) * m.astype(np.float32) * 0.35
def sea(d):
    n = int(d * SR); m = 0.5 + 0.5 * np.sin(np.linspace(0, d / 6, n) * 2 * np.pi) ** 2
    return bp(noise(n), 150, 2500) * m.astype(np.float32) * 0.4
def crowd(d, roar=False):
    n = int(d * SR); x = np.zeros(n, np.float32)
    for k in range(6):
        m = 0.5 + 0.5 * np.sin(np.linspace(0, d * (1.5 + k * 0.7), n) * 2 * np.pi + k)
        x += bp(noise(n), 250 + k * 80, 1200 + k * 300) * m.astype(np.float32)
    return x * (0.12 if not roar else 0.3)
def fire(d):
    n = int(d * SR); x = bp(noise(n), 300, 3000) * 0.05
    for _ in range(int(d * 14)): i = rng.integers(0, max(1, n - 400)); x[i:i + 300] += bp(noise(300), 1500, 8000) * np.linspace(1, 0, 300) * rng.uniform(0.1, 0.5)
    return x
def thump(f=70, d=0.18, v=1.0):
    n = int(d * SR); t = np.arange(n) / SR; fr = f * (1 + 1.5 * np.exp(-t * 40))
    return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 22) * v).astype(np.float32) + bp(noise(n), 200, 2000) * np.exp(-t * 60).astype(np.float32) * 0.2 * v
def hooves(d, rate=2.2, n_horses=1):
    x = np.zeros(int((d + 0.5) * SR), np.float32)
    for h in range(n_horses):
        ph = rng.random() * 0.4
        for c in np.arange(ph, d, 1 / rate):
            for k, off in enumerate([0, 0.06, 0.13, 0.19]):
                y = thump(rng.uniform(90, 130), 0.09, rng.uniform(0.5, 0.9)); i = int((c + off) * SR); x[i:i + len(y)] += y[: len(x) - i]
    return x[: int(d * SR)] * 0.5
def march(d, rate=1.8):
    x = np.zeros(int((d + 0.5) * SR), np.float32)
    for c in np.arange(0, d, 1 / rate):
        for j in range(8): y = thump(rng.uniform(60, 90), 0.14, rng.uniform(0.3, 0.6)); i = int((c + rng.uniform(0, 0.07)) * SR); x[i:i + len(y)] += y[: len(x) - i]
        y = bp(noise(int(0.15 * SR)), 3000, 9000) * np.linspace(1, 0, int(0.15 * SR)) * 0.08; i = int(c * SR); x[i:i + len(y)] += y[: len(x) - i]
    return x[: int(d * SR)] * 0.45
def clang(v=1.0):
    n = int(0.9 * SR); t = np.arange(n) / SR; f0 = rng.uniform(900, 1400); x = np.zeros(n, np.float32)
    for k, r in enumerate([1, 2.76, 5.4, 8.93, 13.3]): x += (np.sin(2 * np.pi * f0 * r * t + rng.random() * 6) * np.exp(-t * (6 + k * 5)) / (k + 1)).astype(np.float32)
    x += bp(noise(n), 2000, 10000) * np.exp(-t * 50).astype(np.float32) * 0.6
    return x * 0.5 * v
def trickle(d):
    n = int(d * SR); x = bp(noise(n), 800, 5000) * 0.05
    for _ in range(int(d * 30)):
        i = rng.integers(0, max(1, n - 800)); t = np.arange(600) / SR; f = rng.uniform(800, 2400)
        x[i:i + 600] += (np.sin(2 * np.pi * f * (1 + 2 * t) * t) * np.exp(-t * 60) * 0.2).astype(np.float32)
    return x

# ---------------------------------------------------------------- main
def main():
    spec_p = pathlib.Path(sys.argv[1]); SFX = pathlib.Path(sys.argv[2]); SF = sys.argv[3]
    STEPS = pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 else None   # Kenney RPG sounds (CC0) for footsteps
    spec = json.loads(spec_p.read_text()); fps = spec["fps"]; total = spec["total"] / fps
    tl = json.loads((spec_p.parent / "timeline.json").read_text())["lines"]
    voice, vsr = sf.read(HERE / "public" / "epic" / "voice.wav", dtype="float32"); assert vsr == SR
    N = int(total * SR) + SR; voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
    I = {k: Inst(SF, v) for k, v in dict(harp="orchestral_harp", pad="pad_2_warm", flute="flute", trem="tremolo_strings", pizz="pizzicato_strings", timp="timpani",
         taiko="taiko_drum", wood="woodblock", horn="french_horn", bone="trombone", str="string_ensemble_1", choir="choir_aahs", bass="contrabass", sitar="sitar",
         oboe="oboe", cello="cello").items()}
    fx = lambda rel: load(SFX / rel)
    # ---- music cues
    cues = spec.get("cues", {}); starts = []
    for L in tl:
        for pre, mood in cues.items():
            if L["say"].startswith(pre): starts.append((max(0, L["t0"] - 0.4), mood))
    starts.sort(); music = Bus(N)
    for k, (t0, mood) in enumerate(starts):
        t1 = starts[k + 1][0] + 1.2 if k + 1 < len(starts) else total
        if mood == "none": continue
        inten = 0.6 if mood.endswith("_soft") else 1.0; mood = mood.replace("_soft", "")
        y = compose(mood, t1 - t0, I, inten); lvl = {"calm": 0.8, "tense": 0.85, "march": 0.8, "epic": 1.0, "eastern": 0.85, "sad": 0.8, "awe": 0.95}[mood] * inten
        music.add(y[0], t0, lvl, -0.15); music.add(y[1] if y.shape[0] > 1 else y[0], t0, lvl, 0.15)
        print(f"cue {mood:8s} {t0:7.1f} -> {t1:7.1f}", flush=True)
    M = music.st(); M = Pedalboard([Reverb(room_size=0.7, wet_level=0.22, dry_level=0.85, width=1.0), HighpassFilter(40)])(M, SR)
    # sidechain: duck under the voice
    w = int(0.05 * SR); env = np.sqrt(np.convolve(voice ** 2, np.ones(w) / w, "same")); env = np.minimum(1, env / 0.08)
    sm = np.zeros_like(env); a, r = np.exp(-1 / (0.03 * SR)), np.exp(-1 / (0.6 * SR)); s = 0.0
    step = 64
    for i in range(0, len(env), step):
        v = env[i]; s = a * s + (1 - a) * v if v > s else r * s + (1 - r) * v; sm[i:i + step] = s
    M *= (0.75 * (1 - 0.6 * sm))[None, :]
    # ---- ambience + spot effects per shot
    A = Bus(N)
    def mono(path_or_arr, t, g, pan=0.0):
        A.add(path_or_arr if isinstance(path_or_arr, np.ndarray) else fx(path_or_arr), t, g, pan)
    shots = spec["shots"]
    for k, s in enumerate(shots):
        t0, d = s["from"] / fps, s["frames"] / fps; O = s.get("overlays", {}); opts = s.get("opts", {}); fxl = opts.get("fx", []); fxl = [fxl] if isinstance(fxl, str) else fxl
        tr = s.get("tr")
        if tr == "whip": mono("whooshes/whoosh-fast-hard.wav", t0 - 0.18, 0.5, 0.3)
        if tr in ("zoom", "into"): mono("reverse-whooshes/reverse-whoosh-short-strong.wav", t0 - 0.5, 0.45); mono("whooshes/whoosh-medium-medium.wav", t0, 0.35)
        if tr == "flash": mono("cinematic-hits/cinematic-thunder-big.wav" if s.get("tod") in ("storm", "night") else "cinematic-hits/cinematic-metal-big.wav", t0, 0.55)
        if tr == "dip": mono("booms-and-bass/boom-drop-soft.wav", t0, 0.45)
        if s.get("type") == "chapter":
            mono("risers-and-fallers/riser-1s-soft.wav", t0 - 0.9, 0.35); mono("cinematic-hits/cinematic-drum-big.wav", t0 + 0.1, 0.6); continue
        if "hero" in O: mono("cinematic-hits/cinematic-drum-massive.wav", t0 + 0.3, 0.6)
        if "stamp" in O:
            wf = next((q["f"] for q in s.get("words", []) if q["w"] == O["stamp"]["word"]), s["from"]) / fps; mono("cinematic-hits/cinematic-slam-big.wav", wf, 0.6)
        if "counter" in O:
            for st in O["counter"]["steps"]:
                wf = next((q["f"] for q in s.get("words", []) if q["w"] == st["word"]), s["from"]) / fps; mono("impacts/impact-light-firm.wav", wf, 0.5); mono("booms-and-bass/boom-hit-soft.wav", wf, 0.35)
        if "place" in O: mono("swishes-and-zips/swish-soft.wav", t0 + 0.2, 0.3, -0.4)
        if "end" in O: mono("cinematic-hits/cinematic-drum-big.wav", t0 + 0.4, 0.5)
        # ambience
        tod, st_ = s.get("tod"), s.get("set")
        if "rain" in fxl: mono(rain(d), t0, 0.5)
        if tod == "storm" or st_ == "desert" or "snow" in fxl: mono(wind(d), t0, 0.45 if tod == "storm" else 0.3, rng.uniform(-0.3, 0.3))
        if st_ == "sea": mono(sea(d), t0, 0.5)
        if "embers" in fxl or any(th.get("kind") == "fire" for th in s.get("things", [])) or st_ in ("tent", "hall", "gordium", "chamber"): mono(fire(d), t0, 0.35 if st_ in ("tent", "chamber", "gordium") else 0.5)
        nact = len(s.get("actors", []))
        if st_ in ("hall", "theatre") or (st_ == "pella" and nact >= 4): mono(crowd(d), t0, 0.5)
        if any(a.get("act") == "cheer" for a in s.get("actors", [])): mono(crowd(d, True), t0, 0.5)
        if any(a.get("move") for a in s.get("armies", [])): mono(march(d), t0, 0.6)
        gal = [h for h in s.get("horses", []) if h.get("gait") == "gallop"]
        if gal: mono(hooves(d, 2.2, min(3, len(gal))), t0, 0.7)
        if any(h.get("gait") == "walk" for h in s.get("horses", [])): mono(hooves(d, 0.9), t0, 0.4)
        if any(h.get("gait") == "rear" for h in s.get("horses", [])): mono("impacts/impact-heavy-soft.wav", t0 + 0.3, 0.4)
        if s.get("elephants"): mono(thump(40, 0.4, 1.0), t0 + 0.2, 0.5); mono(thump(40, 0.4, 1.0), t0 + 1.0, 0.5)
        if s.get("chariots"): mono(hooves(d, 2.4, 2), t0, 0.5); mono(bp(noise(int(d * SR)), 100, 700) * 0.25, t0, 0.4)
        # battle: clashes and roar
        battle = "sparks" in fxl or sum(a.get("act") in ("swing", "thrust") for a in s.get("actors", [])) >= 2
        if battle:
            mono(crowd(d, True), t0, 0.6)
            for c in np.arange(0.1, d, 0.38): mono(clang(rng.uniform(0.5, 1.0)), t0 + c + rng.uniform(0, 0.15), 0.45, rng.uniform(-0.6, 0.6))
        for a in s.get("actors", []):
            act = a.get("act")
            if act == "swing" and not battle: mono("swishes-and-zips/swish-hard.wav", t0 + 0.25, 0.5)
            if act == "throw": mono("whooshes/whoosh-fast-medium.wav", t0 + 0.35, 0.5); mono("impacts/impact-medium-firm.wav", t0 + 0.9, 0.4)
            if act == "fall": mono("impacts/impact-heavy-firm.wav", t0 + 0.62, 0.55)
            if act in ("walk", "run", "march") and a.get("to"):
                rate = 1.8 if act == "walk" else 3.2
                if STEPS:
                    for c in np.arange(0.05, d, 1 / rate): mono(load(STEPS / f"footstep0{int(rng.integers(0, 10))}.ogg"), t0 + c, 0.35, rng.uniform(-0.2, 0.2))
        if s.get("knotCut") is not None: mono("swishes-and-zips/swish-hard.wav", t0 + d * s["knotCut"] - 0.1, 0.6); mono("cinematic-hits/cinematic-metal-big.wav", t0 + d * s["knotCut"], 0.5)
        if any(th.get("kind") == "pour" for th in s.get("things", [])): mono(trickle(min(d, 3)), t0 + 0.2, 0.5)
        if any(th.get("kind") == "spear" for th in s.get("things", [])): mono("impacts/impact-medium-hard.wav", t0 + 0.05, 0.5)
    Aa = A.st(); Aa = Pedalboard([Reverb(room_size=0.4, wet_level=0.12, dry_level=0.9)])(Aa, SR)
    V = np.stack([voice, voice])
    db = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9)
    print(f"levels (RMS dB): voice {db(V):.1f}  music {db(M):.1f}  fx {db(Aa * FXG):.1f}")
    mix = V * 1.0 + M + Aa * FXG
    mix = Pedalboard([Compressor(threshold_db=-14, ratio=2.5, attack_ms=10, release_ms=120), Limiter(threshold_db=-1.0)])(mix.astype(np.float32), SR)
    mix = mix[:, : int(total * SR)]
    out = HERE / "public" / "epic" / "mix.wav"; sf.write(out, mix.T, SR)
    print(f"epic_mix: {mix.shape[1] / SR:.1f} s -> {out}")

if __name__ == "__main__":
    main()
