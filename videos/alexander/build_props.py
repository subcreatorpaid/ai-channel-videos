"""Merge the voice timeline with the shot list into Remotion props (frames, word frames, chapter cards, talking actors).
Usage: python videos/alexander/build_props.py  -> videos/alexander/spec.json (lines, voices, cast, shots in frames)"""
import json, pathlib, re, copy
import lines as LN, shots as SH
HERE = pathlib.Path(__file__).resolve().parent
FPS = 30

def main():
    tl = json.loads((HERE / "timeline.json").read_text()); T = tl["lines"]; lines = LN.parse(); assert len(T) == len(lines) == len(SH.L), (len(T), len(lines), len(SH.L))
    total = int(round(tl["total"] * FPS)); out = []; seen = set()
    fr = lambda s: int(round(s * FPS))
    for i, L in enumerate(lines):
        start = 0.0 if i == 0 else T[i]["t0"] - 0.12
        end = T[i + 1]["t0"] - 0.12 if i + 1 < len(lines) else tl["total"]
        chap = None
        if i + 1 < len(lines) and lines[i + 1]["sec"] != L["sec"] and lines[i + 1]["sec"].startswith("Chapter"):
            cs = T[i]["t1"] + 0.45; chap = (cs, end); end = cs
        items = SH.L[i] if isinstance(SH.L[i], list) else [SH.L[i]]
        ws = [it.get("w", 1) for it in items]; f0, f1 = fr(start), fr(end); acc = f0
        words = [{"w": w["w"], "f": fr(w["t"])} for w in T[i]["words"]]
        for k, it in enumerate(items):
            s = copy.deepcopy(it); s.pop("w", None)
            nxt = f1 if k == len(items) - 1 else acc + int(round((f1 - f0) * ws[k] / sum(ws)))
            s["from"], s["frames"] = acc, max(1, nxt - acc); acc = nxt
            s["words"] = words; s["line"] = i; s["who"] = L["who"]
            if L["who"] != "N":
                ids = SH.SPK.get(L["who"], [])
                for a in s.get("actors", []):
                    if a["id"] in ids: a["talk"] = True
                for h in s.get("horses", []):
                    if h.get("rider") in ids: h["riderTalk"] = True
            O = s.get("overlays", {})
            if "name" in O and O["name"].get("from") is None: O["name"]["from"] = s["from"] + 6
            out.append(s)
        if chap:
            n = int(re.match(r"Chapter (\d+)", lines[i + 1]["sec"]).group(1)); title = lines[i + 1]["sec"].split(": ", 1)[1]
            out.append({"type": "chapter", "n": n, "kicker": f"CHAPTER {n}", "title": title, "sub": SH.CHAPTERS.get(lines[i + 1]["sec"], ""), "from": fr(chap[0]), "frames": fr(chap[1]) - fr(chap[0]), "line": i})
    # raised floors (palace platform, Persian terrace, theatre orchestra): lift the camera with the actors
    def floor(st, x, z):
        if st == "pella": return 0.3 if abs(x) < 18 and abs(z) < 13 else 0
        if st == "persia": return 1.2 if abs(x) < 30 and -35 < z < 15 else 0
        if st == "theatre": return 0.2 if (x * x + z * z) < 100 else 0
        return 0
    for s in out:
        c = s.get("cam"); 
        if not c or not s.get("set"): continue
        lk = c.get("look", [0, 0, 0]); dy = floor(s["set"], lk[0], lk[2])
        if dy:
            for k in ("from", "to", "look", "lookTo"):
                if k in c: c[k] = [c[k][0], c[k][1] + dy, c[k][2]]
            if "height" in c: c["height"] += dy
    # sanity: contiguous
    for a, b in zip(out, out[1:]): assert a["from"] + a["frames"] == b["from"], (a.get("line"), a["from"], a["frames"], b["from"])
    spec = {"style": "epic", "fps": FPS, "total": total, "cast": SH.CAST, "shots": out, "audio": "epic/mix.wav", "fadeOut": True, "cues": SH.CUES}
    (HERE / "spec.json").write_text(json.dumps(spec))
    print(f"{len(out)} shots, {total} frames = {total / FPS / 60:.2f} min; shortest {min(s['frames'] for s in out)} f, mean {total / len(out) / FPS:.1f} s")

if __name__ == "__main__":
    main()
