"""Reference sheets: front / side / back of every recurring character, the horses and the main places, one frame each."""
import json, pathlib, shots as SH
HERE = pathlib.Path(__file__).resolve().parent
PEOPLE = ["alex_boy", "alex_teen", "alexander", "alex_helm", "alex_king", "alex_persian", "philip", "philip_war", "olympias", "aristotle", "hephaestion", "cleitus",
          "cleitus_old", "darius", "porus", "coenus", "roxana", "officer", "soldier", "soldier2", "persian", "indian", "sisygambis", "priest"]
HORSES = ["bucephalus", "horse_brown", "horse_white", "horse_grey"]
PLACES = [("pella", "golden", (10, 5, 22), (0, 2, 0)), ("village", "day", (6, 5, 24), (0, 2, -6)), ("hall", "interior", (0, 3, 9), (0, 1.5, -4)), ("mieza", "day", (4, 3, 12), (0, 1.5, -4)),
          ("theatre", "day", (0, 6, -10), (0, 3, 10)), ("sea", "golden", (14, 6, 30), (0, 1, -10)), ("gordium", "interior", (0, 2.6, 9), (0, 2, 0)), ("persia", "golden", (0, 4, 26), (0, 4, -10)),
          ("egypt", "desert", (0, 4, 22), (0, 4, -6)), ("india", "golden", (10, 4, 20), (0, 2, -20)), ("babylon", "golden", (0, 4, 30), (0, 6, -28)), ("tent", "interior", (3, 2.4, 5), (-1, 1.0, -1))]
shots, f, labels = [], 0, []
for p in PEOPLE:
    acts = [dict(id=p, x=-1.3 + k * 1.3, z=0, ry=r, pose="stand") for k, r in enumerate([0, 1.5708, 3.1416])]
    shots.append(dict(set="void", tod="glow", actors=acts, cam=dict({"from": [0, 1.1, 6.2], "look": [0, 0.95, 0], "fov": 34, "handheld": 0}), **{"from": f, "frames": 1})); labels.append(p); f += 1
for h in HORSES:
    shots.append(dict(set="void", tod="glow", actors=[], horses=[dict(id=h, x=-1.6, z=0, ry=1.5708, gait="stand"), dict(id=h, x=1.7, z=0, ry=0.5, gait="stand")],
                      cam=dict({"from": [0, 1.6, 7.5], "look": [0, 1.3, 0], "fov": 36, "handheld": 0}), **{"from": f, "frames": 1})); labels.append(h); f += 1
shots.append(dict(set="void", tod="glow", actors=[], elephants=[dict(x=0, z=0, ry=0.7)], cam=dict({"from": [0, 2.5, 10], "look": [0, 2, 0], "fov": 36, "handheld": 0}), **{"from": f, "frames": 1})); labels.append("elephant"); f += 1
shots.append(dict(set="void", tod="glow", actors=[], chariots=[dict(x=0, z=0, ry=0.9)], cam=dict({"from": [0, 2.2, 8], "look": [0, 1, 0], "fov": 36, "handheld": 0}), **{"from": f, "frames": 1})); labels.append("chariot"); f += 1
for name, tod, fr, lk in PLACES:
    shots.append(dict(set=name, tod=tod, actors=[], cam=dict({"from": list(fr), "look": list(lk), "fov": 40, "handheld": 0}), **{"from": f, "frames": 1})); labels.append("place: " + name); f += 1
(HERE / "ref_props.json").write_text(json.dumps({"style": "epic", "fps": 30, "total": f, "cast": SH.CAST, "shots": shots}))
(HERE / "ref_labels.json").write_text(json.dumps(labels)); print(f)
