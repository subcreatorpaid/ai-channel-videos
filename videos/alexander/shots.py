"""Shot list for "What If You Were Born As Alexander the Great?" (epic 3D format).
One entry per voice line, in script order: a shot dict, or a list of shots that split the line's time (optional weight "w").
Coordinates: metres, people face +z when ry = 0, cameras usually sit on +z looking back at them."""
import math
PI = math.pi

SK = dict(lion="#B07A3A")
CAST = {
    # Alexander at four ages: the same face, hair and colours so he reads as one person all the way through
    "alex_boy": {"skin": "olive", "age": "child", "hair": "lion", "hairCol": SK["lion"], "costume": "chiton", "col": "#EDE4CF", "col2": "#7A2E5E", "belt": "#7A2E5E"},
    "alex_teen": {"skin": "olive", "age": "teen", "hair": "lion", "hairCol": SK["lion"], "costume": "chiton", "col": "#E8DCC0", "himation": "#7A2E5E"},
    "alexander": {"skin": "olive", "hair": "lion", "hairCol": SK["lion"], "costume": "armor", "col2": "#7A2E5E", "cloak": True, "cloakCol": "#6A2A5A", "greaves": True, "props": {"r": "sword"}},
    "alex_spear": {"skin": "olive", "hair": "lion", "hairCol": SK["lion"], "costume": "armor", "col2": "#7A2E5E", "cloak": True, "cloakCol": "#6A2A5A", "greaves": True, "props": {"r": "spear"}},
    "alex_helm": {"skin": "olive", "hair": "lion", "hairCol": SK["lion"], "costume": "armor", "col2": "#7A2E5E", "cloak": True, "cloakCol": "#6A2A5A", "greaves": True, "head": "plumes", "props": {"r": "spear"}},
    "alex_king": {"skin": "olive", "hair": "lion", "hairCol": SK["lion"], "costume": "armor", "col2": "#7A2E5E", "cloak": True, "cloakCol": "#6A2A5A", "greaves": True, "head": "diadem"},
    "alex_persian": {"skin": "olive", "hair": "lion", "hairCol": SK["lion"], "costume": "robe", "col": "#6A2A5A", "col2": "#E3B04A", "head": "diadem", "cloak": True, "cloakCol": "#3A1A3A"},
    "alex_sick": {"skin": "olive", "hair": "lion", "hairCol": SK["lion"], "costume": "chiton", "col": "#EDE4CF", "col2": "#7A2E5E"},
    "philip": {"skin": "tan", "hair": "curly", "hairCol": "#2A1C14", "beard": "full", "beardCol": "#2A1C14", "costume": "chiton", "col": "#6A2A5A", "cloak": True, "cloakCol": "#8A2A2A", "eyeScar": True, "head": "diadem", "build": 1.12},
    "philip_war": {"skin": "tan", "hair": "curly", "hairCol": "#2A1C14", "beard": "full", "beardCol": "#2A1C14", "costume": "armor", "col2": "#8A2A2A", "cloak": True, "cloakCol": "#8A2A2A", "eyeScar": True, "build": 1.12, "greaves": True, "props": {"r": "sword"}},
    "philip_wed": {"skin": "tan", "hair": "curly", "hairCol": "#2A1C14", "beard": "full", "beardCol": "#2A1C14", "costume": "chiton", "col": "#F4F0E8", "long": True, "himation": "#F4F0E8", "eyeScar": True, "head": "wreath", "build": 1.12},
    "olympias": {"skin": "fair", "female": True, "hair": "bun", "hairCol": "#3A2418", "costume": "dress", "col": "#2E4A6A", "col2": "#C9A040", "head": "diadem"},
    "aristotle": {"skin": "fair", "hair": "balding", "hairCol": "#E8E4DC", "beard": "long", "beardCol": "#E8E4DC", "costume": "robe", "col": "#E8DCC0", "col2": "#8A6A4A", "age": "old", "props": {"r": "scroll"}},
    "heph_teen": {"skin": "fair", "age": "teen", "hair": "curly", "hairCol": "#3A2A1C", "costume": "chiton", "col": "#2E4A6A"},
    "hephaestion": {"skin": "fair", "hair": "curly", "hairCol": "#3A2A1C", "costume": "armor", "col2": "#2E4A6A", "cloak": True, "cloakCol": "#2E4A6A"},
    "heph_sick": {"skin": "fair", "hair": "curly", "hairCol": "#3A2A1C", "costume": "chiton", "col": "#EDE4CF"},
    "cleitus": {"skin": "tan", "hair": "short", "hairCol": "#2A2420", "beard": "full", "beardCol": "#2A2420", "costume": "armor", "col2": "#3A3A3A", "cloak": True, "cloakCol": "#2A2A2A", "build": 1.12, "head": "plumes", "props": {"r": "sword"}},
    "cleitus_old": {"skin": "tan", "hair": "short", "hairCol": "#7A7068", "beard": "full", "beardCol": "#8A8078", "costume": "chiton", "col": "#5A2A2A", "cloak": True, "cloakCol": "#2A2A2A", "build": 1.12, "props": {"r": "cup"}},
    "darius": {"skin": "tan", "hair": "long", "hairCol": "#1A1410", "beard": "persian", "beardCol": "#1A1410", "costume": "robe", "col": "#7A1E3A", "col2": "#E3B04A", "head": "tiara", "height": 1.08},
    "darius_dying": {"skin": "tan", "hair": "long", "hairCol": "#1A1410", "beard": "persian", "beardCol": "#1A1410", "costume": "robe", "col": "#7A1E3A", "col2": "#E3B04A"},
    "porus": {"skin": "brown", "hair": "long", "hairCol": "#1A1410", "beard": "full", "beardCol": "#1A1410", "costume": "chiton", "col": "#F2EAD8", "head": "turban", "col2": "#E8C060", "height": 1.16, "build": 1.15},
    "coenus": {"skin": "tan", "hair": "short", "hairCol": "#6A6058", "beard": "full", "beardCol": "#6A6058", "costume": "armor", "col2": "#6A4A2E", "cloak": True, "cloakCol": "#5A4A3A", "props": {"r": "spear"}},
    "officer": {"skin": "olive", "hair": "short", "hairCol": "#2A1C14", "beard": "full", "beardCol": "#2A1C14", "costume": "armor", "col2": "#8A2A2A", "cloak": True, "cloakCol": "#8A2A2A"},
    "roxana": {"skin": "fair", "female": True, "hair": "long", "hairCol": "#1A1410", "costume": "dress", "col": "#B0302A", "col2": "#E8DCC8", "head": "veil"},
    "dealer": {"skin": "tan", "hair": "curly", "hairCol": "#2A1C14", "beard": "full", "beardCol": "#3A2A1C", "costume": "tunic", "col": "#8A6A4A", "cloak": True, "cloakCol": "#5A4A3A"},
    "rider": {"skin": "tan", "hair": "short", "hairCol": "#3A2A1C", "beard": "full", "beardCol": "#3A2A1C", "costume": "tunic", "col": "#A8322A"},
    "soldier": {"skin": "olive", "hair": "short", "hairCol": "#3A2A1C", "beard": "full", "beardCol": "#3A2A1C", "costume": "armor", "col2": "#8A2A2A", "head": "phrygian", "props": {"r": "spear", "l": "shield"}},
    "soldier2": {"skin": "tan", "hair": "short", "hairCol": "#2A1C14", "costume": "armor", "col2": "#6A4A2E", "head": "phrygian", "props": {"r": "spear"}},
    "soldier3": {"skin": "olive", "hair": "curly", "hairCol": "#4A3424", "beard": "full", "beardCol": "#4A3424", "costume": "tunic", "col": "#A8322A", "props": {"r": "spear"}},
    "tired": {"skin": "tan", "hair": "short", "hairCol": "#4A3A2E", "beard": "full", "beardCol": "#5A4A3E", "costume": "tunic", "col": "#7A5A4A"},
    "noble": {"skin": "olive", "hair": "curly", "hairCol": "#2A1C14", "beard": "full", "beardCol": "#2A1C14", "costume": "chiton", "col": "#A8322A", "himation": "#E8DCC0"},
    "noble2": {"skin": "tan", "hair": "short", "hairCol": "#3A2A1C", "costume": "chiton", "col": "#2E4A6A", "himation": "#C9A040"},
    "persian": {"skin": "tan", "hair": "long", "hairCol": "#1A1410", "beard": "persian", "beardCol": "#1A1410", "costume": "tunic", "col": "#6A2A5A", "trousers": "#C9A040", "head": "phrygian", "props": {"r": "sword"}},
    "persian_noble": {"skin": "tan", "hair": "long", "hairCol": "#1A1410", "beard": "persian", "beardCol": "#1A1410", "costume": "robe", "col": "#2E5A6A", "col2": "#C9A040", "head": "turban"},
    "sisygambis": {"skin": "tan", "female": True, "age": "old", "hair": "bun", "hairCol": "#C8C0B8", "costume": "dress", "col": "#6A2A5A", "col2": "#E8DCC8", "head": "veil"},
    "persian_w": {"skin": "tan", "female": True, "hair": "long", "hairCol": "#1A1410", "costume": "dress", "col": "#2E5A6A", "col2": "#E8C060", "head": "veil"},
    "priest": {"skin": "brown", "hair": "bald", "costume": "robe", "col": "#F4F0E8", "col2": "#E3B04A"},
    "egyptian": {"skin": "brown", "hair": "short", "hairCol": "#1A1410", "costume": "tunic", "col": "#F4F0E8", "belt": "#C9A040"},
    "farmer": {"skin": "tan", "hair": "curly", "hairCol": "#3A2A1C", "beard": "full", "beardCol": "#3A2A1C", "costume": "tunic", "col": "#8A7A5A", "props": {"r": "spear"}},
    "farm_woman": {"skin": "tan", "female": True, "hair": "bun", "hairCol": "#2A1C14", "costume": "dress", "col": "#8A6A4A", "col2": "#C8B898", "head": "veil"},
    "kid": {"skin": "tan", "age": "child", "hair": "curly", "hairCol": "#2A1C14", "costume": "tunic", "col": "#C8B898"},
    "bodyguard": {"skin": "olive", "hair": "short", "hairCol": "#1A1410", "costume": "armor", "col2": "#3A3A3A", "props": {"r": "sword"}},
    "indian": {"skin": "brown", "hair": "long", "hairCol": "#1A1410", "beard": "full", "beardCol": "#1A1410", "costume": "chiton", "col": "#F2EAD8", "head": "turban", "col2": "#E8D8B0", "props": {"r": "spear"}},
    # horses
    "bucephalus": {"col": "#1E1A18", "mane": "#0C0A08", "star": True, "bridle": True, "cloth": "#6A2A5A"},
    "horse_brown": {"col": "#6A4228", "mane": "#2A1A10", "bridle": True, "cloth": "#8A2A2A"},
    "horse_grey": {"col": "#A8A49C", "mane": "#4A4440", "bridle": True, "cloth": "#3A3A3A"},
    "horse_white": {"col": "#E8E4DC", "mane": "#C8C0B0", "bridle": True, "cloth": "#7A1E3A"},
}
NAMES = {"philip": ("PHILIP II", "King of Macedon"), "olympias": ("OLYMPIAS", "Your mother"), "aristotle": ("ARISTOTLE", "Your teacher"),
         "alex_boy": ("ALEXANDER", "Age 12"), "alexander": ("ALEXANDER", "King of Macedon, 22"), "cleitus": ("CLEITUS", "'The Black'"),
         "darius": ("DARIUS III", "King of Persia"), "porus": ("PORUS", "King of the Paurava"), "coenus": ("COENUS", "Your officer"),
         "hephaestion": ("HEPHAESTION", "Your closest friend"), "roxana": ("ROXANA", "Princess of Bactria"), "bucephalus": ("BUCEPHALUS", "'Ox head'")}
SPK = {"PHILIP": ["philip", "philip_war", "philip_wed"], "ALEX_Y": ["alex_boy", "alex_teen"], "OLYMPIAS": ["olympias"], "ARISTOTLE": ["aristotle"],
       "ALEXANDER": ["alexander", "alex_spear", "alex_helm", "alex_king", "alex_persian", "alex_sick"], "CLEITUS": ["cleitus", "cleitus_old"],
       "DARIUS": ["darius"], "PORUS": ["porus"], "COENUS": ["coenus"], "OFFICER": ["officer"]}

# ---------------------------------------------------------------- helpers
def A(id, x=0, z=0, **k):
    if "dd" in k: k["def"] = k.pop("dd")
    return dict(id=id, x=x, z=z, **k)
def Hs(id="bucephalus", x=0, z=0, **k): return dict(id=id, x=x, z=z, **k)
def C(fr, lk, to=None, lkTo=None, fov=38, fovTo=None, **k):
    d = dict(fromm=list(fr), look=list(lk), fov=fov, **k)
    if to: d["to"] = list(to)
    if lkTo: d["lookTo"] = list(lkTo)
    if fovTo: d["fovTo"] = fovTo
    d["from"] = d.pop("fromm"); return d
def S(set, tod="day", actors=(), cam=None, **k):
    d = dict(set=set, tod=tod, actors=list(actors), cam=cam or C((0, 1.6, 6), (0, 1.4, 0))); d.update(k); return d
def CU(x, z, y=1.62, d=1.5, side=0.0, ry=0.0, fov=32, push=0.25, **k):
    """close-up on a face at (x, y, z) facing ry, camera d metres in front, side offset in metres"""
    fx, fz = math.sin(ry), math.cos(ry); sx, sz = math.cos(ry), -math.sin(ry)
    fr = (x + fx * d + sx * side, y + 0.02, z + fz * d + sz * side); to = (x + fx * (d - push) + sx * side, y + 0.02, z + fz * (d - push) + sz * side)
    return C(fr, (x, y - 0.02, z), to=to, fov=fov, **k)
def MS(x, z, d=3.6, side=0.0, ry=0.0, y=1.5, ly=1.3, fov=36, push=0.3, **k):
    fx, fz = math.sin(ry), math.cos(ry); sx, sz = math.cos(ry), -math.sin(ry)
    return C((x + fx * d + sx * side, y, z + fz * d + sz * side), (x, ly, z), to=(x + fx * (d - push) + sx * side, y, z + fz * (d - push) + sz * side), fov=fov, **k)

PH = dict(kind="phalanx", rows=8, cols=18)
SOL = lambda i, x, z, **k: A("soldier" if i % 3 == 0 else "soldier2" if i % 3 == 1 else "soldier3", x, z, **k)

L = []   # one entry per line
add = L.append

# ================================================================ HOOK
add(S("void", "glow", [A("alexander", 0, 0, pose="guard", act="breathe")], C((0, 1.0, 5.5), (0, 1.5, 0), orbit=[-0.5, 0.15], radius=5.0, height=1.1, fov=34),
      overlays={"hero": {"name": "ALEXANDER", "sub": "the Great", "word": "alexander", "x": 0.3, "y": 0.4}}))
add(S("pella", "golden", [A("alex_boy", 0, 3.2, ry=PI, pose="raise")], C((3.5, 0.7, 6.5), (0, 1.9, 0), to=(2.2, 0.6, 5.6), fov=40),
      horses=[Hs("bucephalus", 0, 0, ry=0.2, gait="rear", rearU=1)], tr="whip"))
add(S("plain", "golden", [], C((9, 1.4, 6), (0, 2.0, -2), to=(6, 1.0, 3), lkTo=(-2, 2.0, -4), fov=34),
      horses=[Hs("bucephalus", 0, 2, to=(-6, -4), ry=-0.9, gait="walk", rider="alexander", riderPose="ridepoint")],
      armies=[dict(kind="phalanx", rows=8, cols=16, x=4, z=-6, ry=-0.9, move=(-6, -6))], opts={"fx": "dust"}))
add(S("plain", "dusk", [SOL(0, -1, 2, pose="thrust", act="thrust"), A("persian", 0.2, 3.0, ry=PI, act="swing"), SOL(1, 1.6, 2.2, act="thrust")],
      C((14, 3.0, 2), (0, 1.5, 2), to=(12, 2.4, 2.5), fov=34, shake=0.12),
      armies=[dict(kind="macedon", rows=6, cols=16, x=0, z=-4), dict(kind="persian", rows=6, cols=16, x=0, z=8, ry=PI)], opts={"fx": ["dust", "sparks"]},
      overlays={"stamp": {"text": "UNDEFEATED", "word": "battle", "y": 0.16}}, tr="flash"))
add([S("india", "storm", [A("alexander", 0, 4, ry=PI, pose="point")] + [A("tired", -2 + i * 1.3, -1 - (i % 2), ry=0, pose="slump") for i in range(4)],
       C((0.3, 1.7, 8), (0, 1.5, 0), to=(0.3, 1.6, 6.5), fov=34), armies=[dict(kind="phalanx", rows=6, cols=16, x=0, z=-7)], opts={"fx": "rain"}),
     S("india", "storm", [A("tired", 0, 0, pose="slump"), A("tired", -1.2, -0.6, pose="slump")], CU(0, 0, y=1.5, d=1.6, side=0.4), opts={"fx": "rain"})])
add(S("map", "interior", [], C((-6, 18, 10), (0, 0, 0), to=(-10, 12, 6), lkTo=(-14, 0, -2), fov=36), route={"path": ["Pella", "Hyphasis"], "u0": 1, "u1": 0, "dur": 0.9}, tr="whip"))
add(S("map", "interior", [], C((-14.5, 7, 2), (-15.2, 0, -4.3), to=(-15, 2.2, -2.8), fovTo=30, ease="in"), route={"path": ["Pella"], "u0": 0, "u1": 0}))
add([S("pella", "golden", [A("olympias", 1.0, 0, ry=-0.6, pose="hold")], C((6, 3.5, 14), (0, 1.5, 0), to=(4, 2.5, 9), fov=36), things=[dict(kind="cradle", x=0, z=0.2)],
       overlays={"place": {"text": "PELLA, MACEDONIA", "sub": "SUMMER 356 BC"}}, tr="into"),
     S("pella", "golden", [A("olympias", 0.9, 0, ry=-0.9, pose="hold", act="breathe")], C((0.3, 2.3, 2.4), (0, 0.8, 0.2), to=(0.2, 2.0, 1.9), fov=32),
       things=[dict(kind="cradle", x=0, z=0.2), dict(kind="baby", x=0, z=0.15, y=0.68)])])
add(S("plain", "dusk", [], C((0, 1.0, 10), (0, 1.6, 0), to=(0, 1.2, 6.5), fov=30), horses=[Hs("bucephalus", 0, 0, ry=PI / 2, gait="stand", headTurn=-0.5)], tr="dip"))

# ================================================================ CHAPTER 1: THE WILD KINGDOM
add([S("village", "day", [A("farmer", 2, 4, to=(-2, 6), act="walk")], C((8, 6, 26), (0, 2, 0), to=(4, 4, 18), fov=38), overlays={"place": {"text": "MACEDONIA", "sub": "NORTH OF GREECE"}}),
     S("hall", "interior", [A("noble", -1.2, 0, ry=0.8, pose="drink"), A("soldier3", 1.0, 0.2, ry=-0.9, pose="guard", act="shout"), A("rider", 0.2, -1.4, pose="cheer", act="cheer")],
       C((0, 1.7, 5), (0, 1.4, 0), to=(0.6, 1.6, 3.8), fov=36))])
add(S("hall", "interior", [A("noble", 0, 0, act="fall"), A("rider", 1.5, -0.8, ry=-0.6, pose="cheer", act="cheer")], MS(0, 0, d=3.4, side=0.8, ly=1.0)))
add([S("village", "golden", [A("farmer", 3, 2, to=(1, 5), act="walk")], C((0, 1.3, 11), (3, 1.0, 3), to=(1, 1.2, 9.5), fov=36)),
     S("village", "day", [A("farm_woman", 0, 0, pose="kneel", hx=-0.5)], C((0.9, 0.5, 2.4), (0, 1.0, 0), to=(0.7, 0.45, 2.0), lkTo=(0, 1.6, -2), fov=36)),
     S("village", "storm", [A("farm_woman", 0, 0, act="mourn", ry=0.4)], C((2.5, 1.6, 4.5), (0, 0.9, 0), to=(2, 1.4, 3.6), fov=34), things=[dict(kind="mound", x=0.3, z=0.9, args=[0.6, 0.25])], opts={"fx": "snow"})])
add([S("pella", "day", [A("alex_boy", -4, 2, to=(3, 3), act="run"), A("kid", -5, 1, to=(2, 2), act="run")], C((0, 1.0, 9), (-3, 1.0, 2), lkTo=(3, 1.0, 3), fov=34)),
     S("pella", "golden", [A("philip", 0, 0, pose="hips", act="breathe")], CU(0, 0, d=1.7, side=0.25, fov=30, ry=0), overlays={"name": {"name": "PHILIP II", "sub": "KING OF MACEDON"}})])
add([S("plain", "day", [A("philip_war", 0, 4, ry=PI, pose="shout", act="shout")], C((1.0, 1.1, 1.5), (0, 1.8, 4), to=(0.8, 1.0, 1.9), fov=38),
       armies=[dict(kind="hoplite", rows=5, cols=14, x=0, z=-3)], opts={"fx": "dust"}),
     S("plain", "day", [SOL(i, -3 + i * 1.2, 0, pose="shieldup") for i in range(6)], C((-4, 1.4, 4), (0, 1.3, 0), to=(4, 1.4, 4), fov=34),
       armies=[dict(kind="hoplite", rows=4, cols=14, x=0, z=-3)])])
add(S("chamber", "interior", [A("olympias", 0, 0, ry=0.2, act="breathe")], MS(0, 0, d=3.2, side=-0.7, ly=1.2),
      things=[dict(kind="snake", x=0.9, z=0.6, s=1.2, spin=0.3), dict(kind="snake", x=-1.1, z=0.2, s=0.9, col="#5A4A2A", spin=-0.25)],
      overlays={"name": {"name": "OLYMPIAS", "sub": "PRINCESS OF EPIRUS"}}))
add(S("chamber", "interior", [A("olympias", 0.4, 0, ry=-1.2, pose="kneel"), A("alex_boy", -0.4, 0.1, ry=1.2, pose="stand", act="breathe")],
      C((-1.4, 1.1, 1.4), (0.35, 1.0, 0), to=(-1.2, 1.05, 1.1), fov=32)))
add(S("pella", "golden", [A("alex_boy", 0, 0, pose="hips", act="breathe")], C((0, 0.4, 2.4), (0, 1.1, 0), to=(0, 0.5, 1.8), fov=34)))
add([S("village", "day", [], C((10, 1.6, 6), (0, 1.0, 0), to=(4, 1.4, 6), lkTo=(-6, 1.0, 0), fov=36),
       horses=[Hs("horse_brown", 4, 0, to=(-6, 0), gait="gallop", rider="kid"), Hs("horse_grey", 6, 1.8, to=(-4, 1.8), gait="gallop", rider="alex_boy", t0=0.3)]),
     S("village", "day", [A("alex_boy", -0.35, 0, ry=PI / 2, pose="guard", act="swing"), A("kid", 0.35, 0, ry=-PI / 2, pose="guard", act="thrust")], MS(0, 0, d=2.6, ly=0.8, y=1.0)),
     S("mieza", "day", [A("alex_boy", 0, 0, ry=0.6, act="throw", dd={"props": {"r": "spear"}})], C((-2.5, 0.9, 2.8), (0.5, 0.9, 1), to=(-2, 0.9, 2.2), fov=36),
       things=[dict(kind="boar", x=3, z=3.5, ry=-2.2)])])
add([S("hall", "interior", [A("noble", -2, -3.5, ry=0, pose="recline", y=0.75), A("philip", 2, -3.5, pose="recline", y=0.75), A("noble2", 6, -3.5, pose="recline", y=0.75)],
       C((0, 1.6, 4.5), (1, 1.0, -3), to=(2, 1.5, 3.5), fov=36)),
     S("mieza", "dusk", [A("alex_teen", 0, 0, ry=0.4, pose="guard", dd={"props": {"r": "spear"}})], C((-1.6, 0.6, -1.8), (0.6, 0.7, 1.5), to=(-1.2, 0.6, -1.4), fov=36),
       things=[dict(kind="boar", x=0.8, z=2.2, ry=PI + 0.3)])])
add(S("hall", "interior", [A("alex_teen", 0, -2.2, pose="drink", act="breathe"), A("noble", -2, -3.5, pose="recline", y=0.75), A("philip", 2, -3.5, pose="recline", y=0.75)],
      MS(0, -2.2, d=3.2, side=0.8, ly=1.3, push=0.6)))

# ================================================================ CHAPTER 2: THE HORSE
add([S("pella", "day", [A("dealer", 4, 2, to=(1, 1.5), act="walk", ry=-PI / 2), A("philip", -3, -2, ry=0.7, pose="hips"), A("noble", -4.2, -1.5, ry=0.8), A("noble2", -2, -3.2, ry=0.5),
        A("alex_boy", -3.4, -0.6, ry=0.9)], C((0, 1.7, 10), (0, 1.3, 0), to=(0, 1.6, 8.5), fov=36), horses=[Hs("bucephalus", 5.2, 2.2, to=(2.2, 1.7), gait="walk")]),
     S("pella", "day", [], C((2.4, 2.1, 3.2), (0, 2.0, 0.6), to=(2.0, 2.1, 2.7), fov=30), horses=[Hs("bucephalus", 0, 0, ry=0.3, gait="stand", headTurn=0.3)],
       overlays={"name": {"name": "BUCEPHALUS", "sub": "'OX HEAD'"}})])
add([S("pella", "day", [A("rider", 1.5, 1.2, ry=-1, pose="raise")], C((5, 1.0, 5), (0, 1.8, 0), fov=36, shake=0.08), horses=[Hs("bucephalus", 0, 0, ry=0.5, gait="rear", rearU=1)], opts={"fx": "dust"}),
     S("pella", "day", [A("rider", 0, 0, act="fall", ry=0.3)], C((2.5, 1.0, 3.5), (0, 0.9, 0), fov=36, shake=0.14, shakeDecay=0.8), horses=[Hs("bucephalus", -1.5, -1.5, ry=1.2, gait="gallop")]),
     S("pella", "day", [A("noble2", 0, 0, pose="fallen")], C((1.2, 0.5, 2.2), (0, 0.4, 0), to=(1.0, 0.6, 1.8), fov=36), horses=[Hs("bucephalus", -2, -3, ry=0.6, gait="rear", rearU=0.7)])])
add(S("pella", "day", [A("philip", 0, 0, ry=0.4, pose="point", act="talk"), A("noble", -1.2, -0.6, ry=0.4)], CU(0, 0, d=2.0, side=0.5, ry=0.4, fov=32)))
add(S("pella", "day", [A("alex_boy", -2, 1, to=(-1, 1.2), act="walk", poseTo="point", at=0.4)], C((1.5, 1.0, 3.5), (-1.3, 1.0, 1), to=(1.0, 0.9, 3.0), fov=34),
      overlays={"name": {"name": "ALEXANDER", "sub": "AGE 12"}}))
add(S("pella", "day", [A("philip", 0, 0, ry=-0.3, pose="hips", brow=1)], CU(0, 0, d=1.7, ry=-0.3, side=-0.3)))
add(S("pella", "day", [A("alex_boy", 0, 0, ry=0.3, pose="stand", act="breathe")], C((0.6, 0.85, 1.3), (0, 1.05, 0), to=(0.5, 0.85, 1.0), fov=32)))
add([S("pella", "day", [A("noble", -1.5, 0, act="cheer"), A("noble2", 0, -0.5, act="cheer", t0=0.4), A("rider", 1.5, 0.2, act="cheer", t0=0.2), A("philip", 3, -0.4, pose="hips")],
       C((0.5, 1.7, 6), (0.5, 1.4, 0), to=(0.5, 1.6, 5), fov=36)),
     S("pella", "golden", [A("alex_boy", 2.5, 2.5, ry=-2.4)], C((-3.4, 0.9, 5.2), (0, 1.3, 0.3), to=(-3.0, 0.8, 4.6), fov=34), horses=[Hs("bucephalus", 0, 0, ry=0.2, gait="stand", headDown=0.3)],
       things=[dict(kind="cloth", x=0.3, z=1.9, y=0.32, col="#1A1008", args=[1.0, 2.6], ry=0.25)])])
add([S("pella", "golden", [A("alex_boy", 0.9, 1.0, ry=-2.2, pose="hold", act="talk")], C((3, 1.2, 3.5), (0, 1.3, 0), to=(2.4, 1.2, 2.8), fov=34), horses=[Hs("bucephalus", 0, 0, ry=0.4, gait="walk", headTurn=0.6)]),
     S("pella", "golden", [], C((2.6, 1.6, 3.2), (0, 1.8, 0), to=(2.0, 1.7, 2.6), fov=34), horses=[Hs("bucephalus", 0, 0, ry=0.3, gait="stand", rider="alex_boy")]),
     S("plain", "golden", [], C((6, 1.5, 6), (0, 1.5, 0), lkTo=(0, 1.5, 0), fov=30, orbit=[0.9, -0.3], radius=7, height=1.4), horses=[Hs("bucephalus", 6, 0, to=(-6, 0), gait="gallop", rider="alex_boy", riderPose="rideraise", moveEase="linear")], opts={"fx": "dust"})])
add(S("pella", "golden", [A("philip", 0, 0, ry=0.3, act="mourn")], CU(0, 0, y=1.55, d=1.8, ry=0.3, side=0.2)))
add(S("pella", "golden", [A("philip", -0.45, 0, ry=0.8, pose="hold", act="talk"), A("alex_boy", 0.45, 0.2, ry=-0.9, pose="stand")], C((0.2, 1.4, 2.8), (0, 1.25, 0), to=(0.2, 1.4, 2.3), fov=34)))
add(S("plain", "golden", [], C((0, 1.0, 14), (0, 2.6, 0), to=(0, 0.8, 11), fov=30), horses=[Hs("bucephalus", 0, 0, ry=0.6, gait="rear", rearU=1, rider="alexander", riderPose="rideraise")],
      opts={"amp": 9}, overlays={"counter": {"label": "TOGETHER", "steps": [{"value": "20 YEARS", "word": "twenty"}]}}, tr="dip"))

# ================================================================ CHAPTER 3: THE TEACHER
add(S("mieza", "day", [A("aristotle", 2, 2, to=(-0.5, 2.5), act="walk")], C((1, 1.6, 7.5), (0.5, 1.4, 2), to=(0.2, 1.6, 6.5), fov=34),
      overlays={"name": {"name": "ARISTOTLE", "sub": "THE SMARTEST MAN ALIVE"}}))
add(S("mieza", "day", [A("aristotle", 0.6, 0, ry=-1.1, act="talk"), A("alex_teen", -0.7, 0.4, ry=1.2)], C((-1.6, 1.6, 1.8), (0.6, 1.55, 0), to=(-1.3, 1.6, 1.5), fov=32)))
add(S("mieza", "day", [A("alex_teen", 0, 0, ry=0.3, pose="hips")], CU(0, 0, y=1.45, d=1.4, ry=0.3, side=0.2, push=0.15)))
add(S("mieza", "day", [A("aristotle", 0, 0, to=(-1.8, -1.2), act="walk", ry=-0.6), A("alex_teen", 1.3, 1.4, ry=-2.4)], C((2.2, 1.6, 3.2), (-0.5, 1.5, -0.4), to=(2.0, 1.6, 2.8), fov=34)))
add([S("mieza", "day", [A("aristotle", 0, -0.5, act="talk")] + [A(["alex_teen", "heph_teen", "noble2", "kid"][i], -3 + i * 2.6, 1.5 + (i % 2), pose="sit", ry=PI, dy=-0.5) for i in range(4)],
       C((6, 3.2, 9), (0, 1.0, 0), to=(4, 2.6, 7), fov=36), overlays={"place": {"text": "MIEZA", "sub": "THE SCHOOL OF THE NYMPHS"}}),
     S("mieza", "day", [A("aristotle", -6, -2, ry=0.9, pose="point", act="talk"), A("alex_teen", -4.8, -0.9, ry=-2.6)], C((-3.5, 1.5, 1.8), (-6, 1.6, -2.6), to=(-3.8, 1.6, 1.4), fov=34)),
     S("mieza", "night", [A("alex_teen", 0, 0, pose="point", ry=PI), A("heph_teen", 0.9, 0.2, ry=PI, hx=-0.4)], C((0.4, 0.6, 2.2), (0, 6, -8), to=(0.3, 0.5, 2.0), fov=40))])
add([S("tent", "interior", [A("alex_teen", 0.2, 0.6, ry=-0.5, pose="hold", dd={"props": {"r": "scroll"}})], MS(0.2, 0.6, d=2.6, ry=-0.4, ly=1.35, fov=34)),
     S("tent", "interior", [A("alex_teen", -3, -2.4, pose="lie", y=0.78, ry=PI)], C((-1.4, 2.0, -1.0), (-3, 0.8, -2.2), to=(-1.8, 1.7, -1.4), fov=36))])
add(S("tent", "interior", [], C((-2.95, 2.0, -2.9), (-3, 0.8, -3.0), to=(-2.95, 1.4, -2.95), fov=34),
      things=[dict(kind="scroll", x=-3.15, z=-3.0, y=0.88), dict(kind="sword", x=-2.8, z=-3.05, y=0.86, rx=-PI / 2, ry=0.3, s=0.6)]))
add(S("mieza", "golden", [A("alex_teen", -0.4, 0, ry=0.25, pose="cross"), A("heph_teen", 0.45, 0.1, ry=-0.2, pose="hips", act="breathe"), A("noble2", -1.6, -1.2, ry=0.3), A("kid", 1.5, -1.0, ry=-0.2, dd={"age": "teen"})],
      C((0.3, 1.5, 3.5), (0.2, 1.4, 0), to=(0.4, 1.5, 2.6), fov=34), overlays={"name": {"name": "HEPHAESTION", "sub": "YOUR CLOSEST FRIEND", "from": None}}, tr="dip"))

# ================================================================ CHAPTER 4: THE PRINCE OF WAR
add([S("pella", "day", [A("alex_teen", 0, -3, pose="sit", y=0.72, dd={"head": "diadem"}), A("rider", 0, -0.8, ry=PI, pose="kneel")], C((2.5, 1.5, 3.5), (0, 1.3, -2.5), to=(1.8, 1.4, 2.6), fov=34),
       things=[dict(kind="block", x=0, z=-3.1, args=[1.0, 0.75, 0.8], col="#C8A86A")]),
     S("plain", "day", [], C((10, 1.0, 2), (0, 1.5, 0), to=(4, 0.8, 4), lkTo=(-6, 1.5, 0), fov=34, shake=0.06),
       horses=[Hs("horse_white", 6, 0, to=(-8, 0), gait="gallop", rider="alex_teen", riderPose="ridepoint"), Hs("horse_brown", 8, 2, to=(-6, 2), gait="gallop", rider="soldier3", t0=0.2),
               Hs("horse_grey", 8.5, -2, to=(-5.5, -2), gait="gallop", rider="rider", t0=0.5)], opts={"fx": "dust"}),
     S("village", "day", [A("alex_teen", -1, 2, pose="point", ry=0.6), A("farmer", 1.5, 0, act="swing", ry=-0.5), A("tired", 2.5, -1, pose="hold")],
       C((-3, 2.2, 6), (1, 1.0, 0), to=(-2.5, 2.0, 5.2), fov=36), things=[dict(kind="block", x=1.8, z=0.4, args=[1.2, 0.5, 0.6]), dict(kind="block", x=1.8, z=0.4, y=0.5, args=[1.0, 0.5, 0.6])])])
add(S("village", "golden", [A("alex_teen", 0, 6, ry=PI, pose="hips")], C((0, 2.6, 12), (0, 2.0, -6), to=(0, 2.4, 10), fov=34), overlays={"stamp": {"text": "ALEXANDROUPOLIS", "word": "name", "y": 0.18, "size": 70}}))
add([S("map", "interior", [], C((-15, 9, 4), (-15.2, 0, -2), to=(-15, 6, 2), fov=34), route={"path": ["Pella", "Chaeronea"], "dur": 0.8}),
     S("plain", "dawn" if False else "golden", [], C((0, 4, 20), (0, 1.5, 0), to=(0, 3, 15), fov=36), armies=[dict(kind="macedon", rows=8, cols=24, x=0, z=6), dict(kind="hoplite", rows=8, cols=24, x=0, z=-14, ry=PI)],
       opts={"fx": "dust"}, overlays={"place": {"text": "CHAERONEA", "sub": "338 BC"}}, tr="into")])
add(S("plain", "golden", [], C((1.8, 1.3, 3.2), (0, 2.3, 0), to=(1.4, 1.2, 2.6), fov=34), horses=[Hs("horse_brown", 0, 0, ry=0.5, gait="stand", rider="philip_war", riderPose="ridepoint", headTurn=0.3)],
      armies=[dict(kind="macedon", rows=6, cols=16, x=0, z=-8)]))
add([S("plain", "golden", [], C((0, 0.5, 4), (0, 1.8, 10), to=(0, 0.5, 2), fov=40, shake=0.1),
       horses=[Hs("horse_white", 0, 18, to=(0, 4), gait="gallop", rider="alexander", riderPose="rideraise"), Hs("horse_brown", -2.5, 20, to=(-2.5, 6), gait="gallop", rider="soldier3", t0=0.3),
               Hs("horse_grey", 2.5, 21, to=(2.5, 7), gait="gallop", rider="rider", t0=0.6)], opts={"fx": "dust"}),
     S("plain", "golden", [SOL(0, 0, 1, act="thrust", ry=PI), A("soldier2", 1.2, 0.6, act="swing", ry=PI)], C((3, 1.4, 6), (0, 1.5, -1), fov=36, shake=0.2, shakeDecay=1.2),
       horses=[Hs("horse_white", -1, 3, ry=PI, gait="rear", rearU=0.8, rider="alexander", riderPose="rideraise")], armies=[dict(kind="hoplite", rows=6, cols=10, x=0, z=-4, ry=0)],
       opts={"fx": ["dust", "sparks"]}, overlays={"counter": {"label": "SACRED BAND", "steps": [{"value": "300", "word": "three"}]}}, tr="flash")])
add([S("plain", "dusk", [A("soldier2", -1, 0, pose="fallen", ry=0.6), A("soldier", 1.2, 1.5, pose="fallen", ry=2.2), A("soldier3", 3, -1, pose="fallen", ry=-1)],
       C((-4, 1.2, 6), (1, 0.3, 0), to=(-2, 1.0, 6), fov=34), opts={"fx": "embers"}),
     S("plain", "dusk", [A("philip_war", 0, 0, act="cheer")] + [SOL(i, -3 + i * 1.5, -2, act="cheer", t0=i * 0.3) for i in range(5)], C((0, 1.0, 6), (0, 1.8, 0), to=(0, 0.9, 5), fov=36))])
add([S("theatre", "day", [A("philip_wed", 0, 6, to=(0, 2), act="walk", ry=PI), A("noble", -2, 4, ry=PI), A("noble2", 2, 4.4, ry=PI)], C((0, 6, -9), (0, 1.5, 4), to=(0, 4, -6), fov=36),
       overlays={"place": {"text": "AEGAE", "sub": "336 BC, A ROYAL WEDDING"}}),
     S("theatre", "day", [A("bodyguard", 3, 4, to=(0.6, 2.4), act="walk")], C((4.5, 1.6, 0.5), (1.5, 1.3, 3.2), to=(3.5, 1.5, 1.0), fov=32))])
add(S("theatre", "day", [A("philip_wed", 0, 2, pose="fallen")], C((0, 9, 2.1), (0, 0, 2), to=(0, 6, 2.05), fov=34, handheld=0), tr="flash"))
add(S("pella", "dusk", [A("alex_king", 0, 0, pose="stand", act="breathe")] + [SOL(i, -4 + i * 2, -3 - (i % 2), act="cheer", t0=i * 0.2) for i in range(5)], C((0.5, 1.3, 3.2), (0, 1.6, 0), to=(0.3, 1.4, 2.4), fov=34),
      overlays={"stamp": {"text": "KING", "word": "king", "y": 0.12, "size": 110}}, tr="dip"))

# ================================================================ CHAPTER 5: INTO ASIA
add(S("village", "day", [SOL(i, -3 + i * 1.5, 0, act="shout", t0=i * 0.4) for i in range(5)], C((0, 1.2, 6), (0, 1.6, 0), to=(0, 1.1, 5), fov=36), overlays={"place": {"text": "THEBES", "sub": "335 BC"}}))
add(S("village", "night", [], C((-6, 4, 26), (0, 3, -14), to=(-3, 3.5, 22), fov=36), horses=[Hs("horse_white", 0, 14, ry=PI, gait="stand", rider="alex_king")],
      things=[dict(kind="fire", x=x, z=z, s=s) for x, z, s in [(-12, -16, 3), (-4, -18, 4), (3, -15, 3.5), (10, -19, 4), (16, -14, 3)]], opts={"fx": "embers"}))
add([S("map", "interior", [], C((-15, 10, 6), (-13, 0, -2), to=(-12, 8, 4), fov=34), route={"path": ["Pella", "Granicus"], "dur": 0.7},
       overlays={"counter": {"label": "YOUR ARMY", "steps": [{"value": "40,000", "word": "forty"}]}}),
     S("sea", "day", [], C((14, 6, 30), (0, 1, -10), to=(8, 4, 20), fov=36), tr="into")])
add([S("sea", "golden", [A("alex_spear", 0, 40, ry=PI, act="throw")], C((4, 1.6, 45), (0, 1.8, 38), to=(3, 1.4, 44), fov=34)),
     S("sea", "golden", [], C((0.8, 0.6, 38.5), (0, 0.8, 37), to=(0.6, 0.5, 38.0), fov=32), things=[dict(kind="spear", x=0, z=37, y=0.2, rx=0.3, args=[2.4])])])
add(S("sea", "golden", [A("alex_spear", 0, 40, ry=0, pose="raise")], C((1.2, 0.5, 42.5), (0, 2.0, 40), to=(1.0, 0.6, 42.0), fov=38),
      armies=[dict(kind="macedon", rows=4, cols=12, x=0, z=33, ry=0)], overlays={"name": {"name": "ALEXANDER", "sub": "KING OF MACEDON, 22"}}))
add([S("plain", "day", [], C((0, 34, 18), (0, 0, 0), to=(0, 30, 12), fov=36, handheld=0.01), armies=[dict(kind="phalanx", rows=16, cols=16, x=0, z=0, move=(0, 3))],
       overlays={"counter": {"label": "PHALANX", "steps": [{"value": "16 DEEP", "word": "sixteen"}, {"value": "6 m PIKES", "word": "pike"}]}}),
     S("plain", "day", [], C((0, 0.6, 6), (0, 2.5, -4), to=(0, 0.5, 5), fov=40), armies=[dict(kind="phalanx", rows=8, cols=14, x=0, z=-6, move=(0, 4))], opts={"fx": "dust"})])
add([S("plain", "golden", [], C((14, 2.5, 6), (0, 1.4, 0), to=(10, 2.2, 4), lkTo=(-4, 1.4, 0), fov=36), armies=[dict(kind="macedon", rows=4, cols=30, x=4, z=0, ry=PI / 2, move=(-8, 0))],
       overlays={"counter": {"label": "EVERY DAY", "steps": [{"value": "25 km", "word": "twenty-five"}]}}, opts={"fx": "dust"}),
     S("plain", "dusk", [A("soldier3", -1, 0, pose="sit", ry=0.8, dy=-0.5), A("tired", 1.1, 0.3, pose="drink", ry=-0.9), A("soldier2", 0, -1.2, pose="sit", dy=-0.5, dd={"props": {}})],
       C((0.5, 1.4, 3.5), (0, 0.8, 0), to=(0.3, 1.3, 2.9), fov=34), things=[dict(kind="fire", x=0, z=0.3, s=0.5)])])
add(S("plain", "golden", [], C((6, 1.0, 8), (0, 1.8, 0), to=(4, 0.8, 4), lkTo=(-4, 1.8, -2), fov=36, shake=0.08), opts={"river": True, "riverW": 10, "riverZ": 0, "fx": "dust"},
      horses=[Hs("bucephalus", 6, 4, to=(-6, -4), gait="gallop", rider="alex_helm", riderPose="rideraise"), Hs("horse_brown", 8, 6, to=(-4, -2), gait="gallop", rider="cleitus", t0=0.3)],
      overlays={"place": {"text": "THE GRANICUS", "sub": "334 BC"}}))
add(S("plain", "golden", [], C((-2.2, 1.6, 3.4), (0, 2.4, 0), to=(-1.9, 1.5, 2.9), fov=34), opts={"river": True, "riverW": 10, "riverZ": 0},
      horses=[Hs("bucephalus", 0.6, 0.8, ry=0.2, gait="stand", rider="alex_helm", riderPose="ridepoint"), Hs("horse_grey", -0.8, -1.2, ry=0.5, gait="stand", rider="persian", riderPose="rideraise")]))
add(S("plain", "golden", [], C((2.0, 1.9, 2.4), (0, 2.4, 0), to=(1.7, 1.9, 2.0), fov=32), opts={"river": True, "riverW": 10, "riverZ": 0},
      horses=[Hs("horse_brown", 0, 0, ry=0.4, gait="gallop", rider="cleitus", riderPose="ridepoint")], overlays={"name": {"name": "CLEITUS", "sub": "'THE BLACK'"}}))
add(S("plain", "golden", [A("persian", 0.4, 0.5, act="fall", ry=0.4)], C((3, 1.6, 4), (0, 1.6, 0), fov=36, shake=0.18, shakeDecay=0.7), opts={"river": True, "riverW": 10, "riverZ": 0, "fx": "sparks"},
      horses=[Hs("horse_brown", -1.2, -0.6, ry=0.8, gait="rear", rearU=0.6, rider="cleitus", riderPose="rideraise")], tr="flash"))
add(S("plain", "golden", [], CU(0, 0, y=2.55, d=2.3, ry=0.3, fov=30), opts={"river": True, "riverW": 10, "riverZ": 0},
      horses=[Hs("horse_brown", 0, 0, ry=0.3, gait="stand", rider="cleitus", riderPose="ride")], tr="cut"))

# ================================================================ CHAPTER 6: THE KING OF KINGS
add(S("gordium", "interior", [], C((0, 2.6, 12), (0, 2.1, 1.3), to=(0, 2.2, 4), fov=36), overlays={"place": {"text": "GORDIUM", "sub": "333 BC"}}, tr="dip"))
add(S("gordium", "interior", [A("alex_king", 0.3, 3.2, ry=PI - 0.1, pose="cross", act="breathe")], C((0.9, 1.9, 5.0), (0, 2.0, 1.3), to=(0.8, 1.95, 4.6), fov=32)))
add(S("gordium", "interior", [A("alexander", 0.3, 2.6, ry=PI, act="swing")], C((2.4, 2.0, 3.6), (0, 1.9, 1.3), fov=34, shake=0.1), knotCut=0.45,
      things=[dict(kind="knothalf", x=-0.3, z=1.3, y=2.0, to=(-0.6, 0.15, 1.6), rx=0.4), dict(kind="knothalf", x=0.3, z=1.3, y=2.0, to=(0.7, 0.15, 1.1), rz=PI)], tr="whip"))
add([S("map", "interior", [], C((-8, 10, 6), (-6, 0, -1), to=(-6, 8, 4), fov=34), route={"path": ["Pella", "Granicus", "Gordium", "Issus"], "u0": 0.6, "dur": 0.7}),
     S("plain", "golden", [], C((0, 5, 18), (0, 1.5, -10), to=(0, 3.5, 12), fov=36), opts={"mtn": "#A0A4B0"}, chariots=[dict(x=0, z=-6, ry=0)],
       armies=[dict(kind="persian", rows=10, cols=30, x=0, z=-14, ry=0)], overlays={"place": {"text": "ISSUS", "sub": "333 BC"}, "name": {"name": "DARIUS III", "sub": "KING OF PERSIA", "from": None}}, tr="into")])
add(S("plain", "golden", [A("darius", 0, 0, pose="point", act="talk"), A("persian", -1.3, -0.8), A("persian", 1.4, -0.7)], C((0.6, 1.2, 2.4), (0, 1.75, 0), to=(0.5, 1.15, 2.0), fov=34),
      armies=[dict(kind="persian", rows=6, cols=20, x=0, z=-8)]))
add([S("plain", "golden", [], C((-1.5, 0.6, 2), (0, 2, -10), to=(-1.5, 0.6, 1), fov=38, shake=0.12), horses=[Hs("bucephalus", 0, -14, to=(0, 0), gait="gallop", rider="alex_helm", riderPose="rideraise")], opts={"fx": "dust"}),
     S("plain", "golden", [], C((6, 2, 6), (0, 1, 0), lkTo=(-8, 1, -4), fov=34), chariots=[dict(x=2, z=1, to=(-12, -6))], opts={"fx": "dust"}),
     S("tent", "interior", [A("persian_w", -1.6, 0.4, pose="kneel", ry=0.3), A("sisygambis", -0.4, 0.9, pose="kneel", ry=0.1), A("persian_w", 0.8, 0.5, pose="kneel", ry=-0.2)],
       C((0, 1.6, 5), (0, 1.0, 0), to=(0, 1.4, 4), fov=36), things=[dict(kind="block", x=2.6, z=-1, args=[0.6, 0.5, 0.5], col="#E3B04A"), dict(kind="block", x=3.2, z=-0.6, args=[0.5, 0.4, 0.5], col="#E3B04A")])])
add(S("tent", "interior", [A("sisygambis", 0, 0, pose="kneel", poseTo="stand", at=0.35, atDur=0.4, ry=0.5), A("alex_king", 0.8, 0.9, ry=-2.3, pose="hold")], C((-1.8, 1.4, 2.4), (0.3, 1.2, 0.4), to=(-1.5, 1.4, 2.0), fov=34)))
add([S("egypt", "desert", [A("alex_king", 0, 2, to=(0, -2), act="walk", ry=PI)] + [A("egyptian", -3 + (i % 2) * 6, 1 - i * 1.2, pose="prostrate", ry=PI / 2 if i % 2 == 0 else -PI / 2) for i in range(6)],
       C((0, 2.5, 14), (0, 2, -4), to=(0, 2, 9), fov=36), overlays={"place": {"text": "EGYPT", "sub": "332 BC"}}),
     S("egypt", "desert", [A("alex_king", 0, 0, dd={"head": "tiara", "col2": "#F4F0E8"}, pose="stand")], C((0.4, 1.4, 2.6), (0, 1.9, 0), to=(0.3, 1.3, 2.0), fov=34),
       overlays={"stamp": {"text": "PHARAOH", "word": "pharaoh", "y": 0.12}}),
     S("desert", "desert", [A("priest", 0.6, 0, ry=-0.9, pose="bow"), A("alex_king", -0.8, 0.4, ry=1.0)], C((-0.3, 1.5, 3.6), (0, 1.3, 0), to=(-0.3, 1.5, 3), fov=34), opts={"palms": True},
       overlays={"place": {"text": "SIWA OASIS", "sub": "THE ORACLE OF AMMON"}})])
add(S("void", "glow", [A("olympias", 0, 0, act="talk", brow=1)], CU(0, 0, d=1.5, fov=30, push=0.2), tr="flash"))
add([S("map", "interior", [], C((-2, 10, 6), (-3, 0, -1), to=(-2, 8, 4), fov=34), route={"path": ["Pella", "Granicus", "Gordium", "Issus", "Tyre", "Alexandria", "Siwa", "Gaugamela"], "u0": 0.5, "dur": 0.7}),
     S("plain", "desert", [], C((18, 3.0, 14), (2, 1.0, 0), to=(15, 2.5, 12), lkTo=(-2, 1, 2), fov=36, shake=0.06), chariots=[dict(x=10, z=-8, to=(-6, 8)), dict(x=14, z=-6, to=(-2, 10)), dict(x=6, z=-12, to=(-10, 4))],
       armies=[dict(kind="persian", rows=10, cols=40, x=0, z=-30)], opts={"fx": "dust", "ground": ["#C8B48A", "#D8C094", "#A89870", 10]},
       overlays={"place": {"text": "GAUGAMELA", "sub": "331 BC"}}, tr="into")])
add(S("plain", "desert", [], C((0, 26, 14), (0, 0, -1), to=(0, 22, 10), fov=36, handheld=0.01), chariots=[dict(x=0, z=-24, to=(0, 18)), dict(x=-1.2, z=-28, to=(-1.2, 14))],
      armies=[dict(kind="phalanx", rows=8, cols=10, x=-9, z=0), dict(kind="phalanx", rows=8, cols=10, x=9, z=0)], opts={"ground": ["#C8B48A", "#D8C094", "#A89870", 10]}))
add([S("plain", "desert", [], C((0, 0.7, 3), (0, 2, -10), to=(0, 0.7, 1.5), fov=40, shake=0.15), horses=[Hs("bucephalus", 0, -16, to=(0, 0), gait="gallop", rider="alex_helm", riderPose="rideraise"),
       Hs("horse_brown", -2.4, -18, to=(-2.4, -2), gait="gallop", rider="hephaestion", t0=0.4)], opts={"fx": "dust", "ground": ["#C8B48A", "#D8C094", "#A89870", 10]}),
     S("plain", "desert", [], C((-4, 2, 4), (0, 1.2, -2), lkTo=(6, 1.2, -10), fov=34), chariots=[dict(x=0, z=-2, to=(10, -16))], opts={"fx": "dust", "ground": ["#C8B48A", "#D8C094", "#A89870", 10]})])
add([S("desert", "dusk", [A("darius_dying", 0, 0, pose="lie", y=1.18, ry=PI / 2)], C((3, 2.4, 3.5), (0, 1.0, 0), to=(2.4, 2.2, 2.9), fov=34), things=[dict(kind="cart", x=0, z=0, ry=PI / 2)]),
     S("desert", "dusk", [A("darius_dying", 0, 0, pose="lie", y=1.18, ry=PI / 2), A("alex_king", 0, 1.6, ry=PI, act="mourn")], C((-2.4, 1.8, 3.4), (0, 1.1, 0.3), to=(-2.0, 1.7, 3.0), fov=34),
       things=[dict(kind="cart", x=0, z=0, ry=PI / 2), dict(kind="cloth", x=0, z=0, y=1.28, col="#6A2A5A", args=[1.8, 0.7])])])
add(S("persia", "golden", [A("alex_king", 0, -14, ry=0, pose="raise")] + [A("persian_noble" if i % 2 else "persian", -3 + (i % 4) * 2, -8 + (i // 4) * 2, pose="prostrate", ry=PI) for i in range(8)],
      C((0, 2.0, 6), (0, 2.6, -14), to=(0, 2.0, -2), fov=34), overlays={"stamp": {"text": "KING OF ASIA", "word": "king", "y": 0.12}}, tr="dip"))

# ================================================================ CHAPTER 7: THE EDGE OF THE WORLD
add([S("map", "interior", [], C((4, 10, 4), (5, 0, -2), to=(6, 8, 2), fov=34), route={"path": ["Gaugamela", "Babylon", "Persepolis", "Bactria"], "dur": 0.7}),
     S("plain", "storm", [], C((14, 3, 10), (0, 2, 0), to=(10, 2.5, 8), fov=36), armies=[dict(kind="macedon", rows=3, cols=26, x=0, z=0, ry=PI / 2 - 0.3, move=(-6, 2))],
       opts={"fx": "snow", "amp": 14, "ground": ["#D8DCE0", "#B8BCC0", "#8A8E92", 10], "mtn": "#C8D0D8"}, tr="into"),
     S("persia", "golden", [A("roxana", 0.5, 0, ry=-0.6, pose="stand"), A("alex_king", -0.5, 0.1, ry=0.6, pose="hold")], C((0.2, 1.7, 3.2), (0, 1.5, 0), to=(0.1, 1.6, 2.6), fov=34),
       overlays={"name": {"name": "ROXANA", "sub": "BACTRIAN NOBLEWOMAN"}})])
add([S("persia", "golden", [A("alex_persian", 0, -2, pose="hips", act="breathe")], C((1.5, 1.2, 1.5), (0, 1.6, -2), to=(1.0, 1.4, 0.5), fov=34)),
     S("persia", "golden", [A("alex_persian", 0, -4, pose="stand")] + [A("persian_noble", -2 + i * 2, -1, ry=PI, pose="prostrate") for i in range(3)] + [A("cleitus", 3.5, 0, ry=PI + 0.4, pose="cross")],
       C((5, 2.2, 4), (0, 1.2, -2), to=(4, 2.0, 3), fov=36))])
add(S("hall", "interior", [A("cleitus_old", 0, -1.5, pose="drink", act="breathe"), A("noble", -2, -3.5, pose="recline", y=0.75), A("hephaestion", 2, -3.5, pose="recline", y=0.75)],
      MS(0, -1.5, d=3.0, side=-0.6, ly=1.3, push=0.4, roll=[0.0, 0.06])))
add([S("hall", "interior", [A("cleitus_old", 0, 0, ry=0.4, pose="shout", act="shout")], CU(0, 0, d=1.9, ry=0.4, side=0.3, fov=32, shake=0.03)),
     S("hall", "interior", [A("alex_persian", 0, 0, ry=-0.4, pose="stand", frown=1)], CU(0, 0, d=1.6, ry=-0.4, side=-0.2, fov=30))])
add(S("hall", "interior", [A("alexander", 0, 0, ry=0.3, pose="hold", dd={"props": {"r": "spear"}, "costume": "robe", "col": "#6A2A5A", "col2": "#E3B04A", "head": "diadem"})],
      C((1.4, 1.4, 1.5), (0, 1.3, 0), to=(0.8, 1.35, 0.9), fov=34, ease="in"), tr="whip"))
add(S("hall", "interior", [A("cleitus_old", 0, 0, act="fall", ry=0.3)], C((2.8, 1.0, 3.2), (0, 0.8, 0), to=(2.6, 0.9, 3.0), fov=34, handheld=0.01)))
add(S("tent", "interior", [A("alex_persian", -3, -0.6, pose="slump", ry=0.2, dy=-0.1)], C((0.5, 1.4, 2.5), (-3, 0.8, -1), to=(0, 1.3, 2.0), fov=34),
      overlays={"counter": {"label": "NO FOOD", "steps": [{"value": "3 DAYS", "word": "three"}]}}, tr="dip"))
add([S("map", "interior", [], C((10, 10, 4), (11, 0, -2), to=(12, 8, 2), fov=34), route={"path": ["Bactria", "Hydaspes"], "dur": 0.6}),
     S("india", "day", [A("porus", 0, -30, pose="hips")], C((0, 2.2, -6), (0, 2.0, -30), to=(0, 2.0, -12), fov=30), elephants=[dict(x=-5, z=-32, ry=0, gait="walk"), dict(x=6, z=-33, ry=0, gait="walk"), dict(x=14, z=-34, ry=0)],
       armies=[dict(kind="indian", rows=4, cols=20, x=0, z=-37)], overlays={"place": {"text": "THE HYDASPES", "sub": "326 BC"}, "name": {"name": "PORUS", "sub": "KING OF THE PAURAVA", "from": None}}, tr="into")])
add([S("india", "night", [], C((10, 3, 12), (0, 1, -25), to=(8, 2.5, 8), fov=36), armies=[dict(kind="macedon", rows=4, cols=16, x=0, z=-14, move=(0, -10))], opts={"fx": "rain"}, tr="flash"),
     S("india", "storm", [], C((3, 1.0, -14), (0, 2.5, -24), to=(2, 0.8, -15), fov=40, shake=0.15), elephants=[dict(x=0, z=-34, to=(0, -20), gait="charge", trumpet=True)],
       armies=[dict(kind="macedon", rows=3, cols=10, x=0, z=-12, ry=PI)], opts={"fx": "rain"}, tr="flash")])
add(S("india", "day", [A("alexander", -0.6, 0, ry=0.9, act="talk"), A("porus", 0.7, -0.2, ry=-1.0, pose="stand")], C((-1.9, 1.75, 1.6), (0.3, 1.7, 0), to=(-1.6, 1.75, 1.3), fov=32)))
add(S("india", "day", [A("porus", 0, 0, ry=-0.3, pose="stand")], C((-0.4, 1.3, 1.6), (0, 1.95, 0), to=(-0.35, 1.35, 1.35), fov=32)))
add(S("india", "golden", [A("alexander", -0.45, 0, ry=0.8, pose="hold"), A("porus", 0.5, -0.1, ry=-0.9)], C((0, 1.5, 4), (0, 1.5, 0), to=(0, 1.6, 3.2), fov=34)))
add([S("india", "golden", [A("alexander", 0.4, 1.4, ry=PI + 0.3, act="mourn")], C((3.5, 1.6, 4.5), (0, 0.8, 0.5), to=(2.8, 1.4, 3.6), fov=34), horses=[Hs("bucephalus", 0, 0, ry=PI / 2, lie=True, gait="stand")]),
     S("india", "golden", [], C((0, 6, 26), (0, 2, 0), to=(0, 5, 20), fov=36), things=[dict(kind="house", x=-6 + i * 4, z=-4 - (i % 2) * 3, args=[3.5, 3, 2.6]) for i in range(5)],
       overlays={"stamp": {"text": "BUCEPHALA", "word": "name", "y": 0.16}})])

# ================================================================ CHAPTER 8: THE MEN WHO SAID NO
add(S("india", "storm", [], C((-10, 4, 18), (0, 1.5, 0), to=(-6, 3, 14), fov=36), armies=[dict(kind="macedon", rows=10, cols=24, x=0, z=0)], opts={"riverZ": -20},
      overlays={"place": {"text": "THE HYPHASIS", "sub": "326 BC"}}, tr="dip"))
add([S("map", "interior", [], C((0, 22, 10), (0, 0, 0), to=(0, 18, 8), fov=36), route={"path": ["Pella", "Granicus", "Gordium", "Issus", "Tyre", "Alexandria", "Siwa", "Gaugamela", "Babylon", "Persepolis", "Bactria", "Hydaspes", "Hyphasis"], "dur": 0.9},
       overlays={"counter": {"label": "ON THE MARCH", "steps": [{"value": "8 YEARS", "word": "eight"}]}}),
     S("india", "storm", [A("tired", -0.6, 0, pose="slump", ry=0.2), A("soldier3", 0.6, -0.4, pose="slump", ry=-0.2), A("soldier2", 0, -1.4, pose="slump")], C((0.3, 1.5, 2.5), (0, 1.2, -0.3), to=(0.2, 1.4, 2.0), fov=34))])
add(S("india", "storm", [A("alexander", 0, 0, pose="raise", act="talk", dy=1.0)], C((0.6, 0.8, 4), (0, 2.6, 0), to=(0.5, 0.9, 3.4), fov=36), things=[dict(kind="rock", x=0, z=0, y=-0.2, args=[1.2])],
      armies=[dict(kind="macedon", rows=6, cols=16, x=0, z=8, ry=PI)]))
add(S("india", "storm", [A("alexander", 0, -3, ry=0, pose="stand", dy=1.0)], C((0, 1.7, 14), (0, 1.5, 2), to=(0, 1.7, 13.4), fov=34, handheld=0.0), things=[dict(kind="rock", x=0, z=-3, y=-0.2, args=[1.2])],
      armies=[dict(kind="macedon", rows=8, cols=16, x=0, z=7, ry=PI)], opts={"fx": "dust"}))
add(S("india", "storm", [A("coenus", 0, 3, to=(0, 1), act="walk", ry=PI)], C((1.5, 1.6, -2.5), (0, 1.5, 2), to=(1.2, 1.6, -2.0), fov=34), armies=[dict(kind="macedon", rows=6, cols=14, x=0, z=8, ry=PI)],
      overlays={"name": {"name": "COENUS", "sub": "YOUR OFFICER"}}))
add([S("india", "storm", [A("coenus", 0, 0, ry=PI, act="talk")], CU(0, 0, d=1.7, ry=PI, side=0.3, fov=32)),
     S("india", "storm", [A("alexander", 0, 0, pose="stand", frown=1)], CU(0, 0, d=1.6, side=-0.25, fov=30))])
add([S("tent", "interior", [A("alexander", -3, -0.6, pose="slump", ry=0.2, dy=-0.1)], C((0.5, 1.4, 2.5), (-3, 0.8, -1), to=(0, 1.3, 2.0), fov=34)),
     S("plain", "dusk", [A("tired", i * 1.6 - 3, (i % 2) * 0.7, pose="sit", dy=-0.5, ry=PI * (i % 2)) for i in range(5)], C((0, 2.2, 7), (0, 0.8, 0), to=(0, 2.0, 6), fov=34), things=[dict(kind="tent", x=0, z=-6, args=[1.4])])])
add(S("india", "golden", [A("alexander", 0, 8, ry=PI, pose="stand")], C((0, 5, 18), (0, 1.5, 0), to=(0, 6, 22), fov=36),
      armies=[dict(kind="macedon", rows=8, cols=20, x=0, z=0, ry=PI, move=(0, -8))], overlays={"stamp": {"text": "HOMESICKNESS", "word": "homesickness", "y": 0.16, "size": 76}}))
add(S("desert", "desert", [A("tired", -1 + i * 0.4, -i * 2.2, ry=PI * 0.1, act="walk", to=(-1 + i * 0.4 + 0.5, -i * 2.2 + 1.5)) for i in range(4)] + [A("soldier3", 2, -1, pose="fallen")],
      C((5, 1.2, 6), (0, 1.2, -2), to=(4, 1.0, 4.5), fov=34), opts={"fx": "dust"}, overlays={"place": {"text": "GEDROSIAN DESERT", "sub": "325 BC"}}))
add(S("desert", "desert", [A("tired", 0, 0, pose="kneel", ry=PI + 0.4, dd={"props": {"r": "helmetbowl"}}), A("alexander", -0.3, -1.1, ry=0.2, pose="stand")],
      C((1.6, 1.2, -2.3), (0, 1.0, -0.4), to=(1.3, 1.15, -1.9), fov=32)))
add([S("desert", "desert", [A("alexander", 0, 0, ry=0.3, pose="hold")], C((2.0, 1.3, 2.4), (0.3, 0.9, 0.3), fov=32),
       things=[dict(kind="helmetbowl", x=0.75, z=0.5, y=1.1, rz=1.6), dict(kind="pour", x=0.8, z=0.5, y=1.02)]),
     S("desert", "desert", [A("alexander", 0, 0, ry=0.3, pose="stand")] + [A("tired", -2 + i * 1.3, 2.5, ry=PI, pose="stand") for i in range(4)], C((6, 1.0, 10), (0, 1.5, 0), to=(4, 1.2, 8), fov=34), opts={"fx": "dust"}, tr="dip")])

# ================================================================ CHAPTER 9: THE LAST FEAST
add([S("babylon", "golden", [], C((0, 3, 34), (0, 6, -28), to=(0, 2.5, 22), fov=36), overlays={"place": {"text": "BABYLON", "sub": "323 BC"}}, tr="into"),
     S("babylon", "golden", [A("alex_persian", 0, 0, pose="point", ry=-0.6), A("hephaestion", 1.4, -0.4, ry=-0.9), A("officer", -1.2, -0.8, ry=-0.3)], C((1.5, 1.6, 4), (0, 1.5, 0), to=(1.2, 1.6, 3.4), fov=34))])
add(S("chamber", "interior", [A("heph_sick", 0, -2, pose="lie", y=0.8, ry=-PI / 2), A("alex_persian", 0.2, -0.6, ry=PI, act="mourn")], C((2.4, 1.8, 2.2), (0, 0.9, -1.6), to=(2.0, 1.7, 1.8), fov=34), tr="dip"))
add(S("hall", "interior", [A("alex_persian", 0, -1.5, pose="drink", act="breathe")], MS(0, -1.5, d=2.8, side=0.6, ly=1.4, push=0.5, roll=[0.0, -0.08])))
add([S("chamber", "interior", [A("alex_sick", 0, -2, pose="lie", y=0.8, ry=-PI / 2), A("soldier2", -3, 0, to=(1.5, 0), act="walk", dd={"props": {}}), A("tired", -5, 0.3, to=(0, 0.3), act="walk", dd={"props": {}})],
       C((0, 2.0, 4.5), (0, 0.9, -1.4), to=(0, 1.8, 3.8), fov=36)),
     S("chamber", "interior", [A("alex_sick", 0, -2, pose="lie", y=0.8, ry=-PI / 2), A("soldier3", 1.0, -0.5, ry=-2.4, pose="bow", dd={"props": {}})], C((-1.6, 1.6, 0.6), (0.2, 1.0, -1.6), to=(-1.4, 1.5, 0.3), fov=34))])
add(S("chamber", "interior", [A("alex_sick", 0, -2, pose="lie", y=0.8, ry=-PI / 2), A("officer", 0.2, -0.9, ry=PI, pose="kneel", act="talk")], C((-1.2, 1.2, 0.5), (0.15, 1.1, -1.0), to=(-1.0, 1.15, 0.2), fov=32)))
add(S("chamber", "interior", [A("alex_sick", 0, -2, pose="lie", y=0.8, ry=-PI / 2)], C((1.5, 1.3, -1.2), (0.9, 0.95, -2.0), to=(1.35, 1.22, -1.4), fov=30, handheld=0.006)))
add([S("void", "dusk", [], C((0, 4, 8), (0, 1, 0), fov=36), things=[dict(kind="bed", x=0, z=0, ry=PI / 2)], tr="dip"),
     S("plain", "dusk", [A("soldier", -0.5, 0, act="swing", ry=0.8), A("soldier2", 0.6, 0.4, act="thrust", ry=-2.2)], C((3, 1.5, 6), (0, 1.4, 0), to=(2, 1.2, 5), fov=36, shake=0.12),
       armies=[dict(kind="macedon", rows=6, cols=14, x=-4, z=-6, ry=0.8), dict(kind="macedon", rows=6, cols=14, x=6, z=-4, ry=-0.9)], opts={"fx": ["dust", "embers"]})])

# ================================================================ ENDING
add(S("map", "interior", [], C((0, 24, 12), (0, 0, 0), to=(0, 20, 10), fov=38), route={"path": ["Pella", "Granicus", "Gordium", "Issus", "Tyre", "Alexandria", "Siwa", "Gaugamela", "Babylon", "Persepolis", "Bactria", "Hydaspes", "Hyphasis", "Gedrosia", "Babylon"], "dur": 0.8},
      overlays={"counter": {"label": "CONQUERED", "steps": [{"value": "5,000,000 km²", "word": "five"}]}}, tr="dip"))
add(S("india", "golden", [], C((0, 1.6, 6), (0, 1.6, 0), fov=32, orbit=[0.6, -0.4], radius=6, height=1.5), horses=[Hs("bucephalus", 0, 0, ry=0.6, gait="stand", headTurn=-0.3)]))
add([S("plain", "golden", [], C((0, 0.8, 10), (0, 2.5, 0), to=(0, 0.7, 8), fov=32), horses=[Hs("bucephalus", 0, 0, ry=0.6, gait="rear", rearU=1, rider="alexander", riderPose="rideraise")]),
     S("hall", "interior", [A("cleitus_old", 0, 0, pose="fallen")], C((1.5, 2.2, 2.2), (0, 0.3, 0), fov=34)),
     S("india", "storm", [A("tired", -0.6, 0, pose="slump", ry=0.2), A("soldier3", 0.6, -0.4, pose="slump", ry=-0.2)], C((0, 1.5, 2.6), (0, 1.3, -0.2), fov=34))])
add(S("void", "glow", [A("alexander", 0, 0, pose="stand", act="breathe")], C((0, 1.6, 6), (0, 1.5, 0), to=(0, 1.6, 4.2), fov=34),
      overlays={"end": {"question": "Would you still choose to be born as Alexander the Great?", "text": "Tell us in the comments."}}))

CHAPTERS = {"Chapter 1: The Wild Kingdom": "Born among hill men", "Chapter 2: The Horse": "Scared of his own shadow", "Chapter 3: The Teacher": "The smartest man alive",
            "Chapter 4: The Prince of War": "Sixteen years old", "Chapter 5: Into Asia": "Won by the spear", "Chapter 6: The King of Kings": "Cut the knot",
            "Chapter 7: The Edge of the World": "The cost of changing", "Chapter 8: The Men Who Said No": "One more step", "Chapter 9: The Last Feast": "To the strongest"}

# ---------------------------------------------------------------- era-life lines (inserted, highest index first so the earlier indices stay valid)
EXTRA = {
    81: ("before", [[S("india", "storm", [A("tired", -1, 0, pose="slump", ry=0.4), A("soldier3", 0.8, -0.6, pose="cross")], C((4, 2.0, 7), (0, 1.2, -2), to=(3, 1.8, 6), fov=36),
                      things=[dict(kind="tent", x=-3, z=-4, args=[1.2]), dict(kind="tent", x=2.5, z=-6, args=[1.2])], elephants=[dict(x=10, z=-16, ry=-0.8, gait="walk", **{"def": {"tower": False}})], opts={"fx": "rain"}),
                     S("tent", "interior", [A("tired", -3, -2.4, pose="lie", y=0.78, ry=PI)], C((-1.8, 1.2, -0.8), (-2.6, 0.8, -2.2), to=(-2.0, 1.0, -1.2), fov=34),
                       things=[dict(kind="snake", x=-1.9, z=-1.6, y=0.02, s=1.0, spin=0.4)])]]),
    66: ("after", [S("persia", "golden", [A("persian_noble", -1.5, 4, ry=0.3), A("persian", 1.6, 3.6, ry=-0.4)], C((0, 3, 24), (0, 5, -10), to=(0, 2.4, 16), fov=36),
                     things=[dict(kind="block", x=0, z=-23.5, y=3.2, args=[3, 0.2, 1.5], col="#E3B04A")], overlays={"place": {"text": "THE PERSIAN EMPIRE", "sub": "FROM EGYPT TO INDIA"}})]),
    54: ("after", [S("plain", "day", [SOL(i, -1.2 + (i % 2) * 2.4, -i * 1.5, act="march", to=(-1.2 + (i % 2) * 2.4, -i * 1.5 + 6), d=None) for i in range(6)],
                     C((3.5, 1.4, 5), (0, 1.3, 0), to=(3.5, 1.4, 9), lkTo=(0, 1.3, 4), fov=34), opts={"fx": "dust"}),
                   S("tent", "interior", [A("tired", 2.5, 1.5, pose="sit", dy=-0.5, ry=0.3), A("noble2", 3.4, 1.9, ry=-1.2, pose="hold", dd={"props": {"r": "cup"}})], C((1.6, 1.4, 4.2), (2.8, 0.9, 1.5), to=(1.8, 1.3, 3.8), fov=32))]),
    11: ("after", [S("village", "dusk", [A("farmer", -0.8, 1.8, pose="sit", dy=-0.5, ry=0.7), A("farm_woman", 0.9, 1.9, pose="sit", dy=-0.5, ry=-0.7), A("kid", 0, 2.8, pose="sit", dy=-0.3, ry=PI)],
                     C((1.2, 1.9, 6.8), (0, 0.8, 1.8), to=(0.9, 1.7, 5.8), fov=34), things=[dict(kind="house", x=0, z=-2, args=[4.5, 3.5, 2.6]), dict(kind="fire", x=0, z=1.9, s=0.35)]),
                   S("village", "dusk", [A("kid", 0, 0, pose="drink", ry=0.3), A("farm_woman", 0.9, -0.2, ry=-0.8, pose="hold")], CU(0.4, 0, y=1.05, d=1.8, fov=34), things=[dict(kind="fire", x=0.3, z=0.9, s=0.3)])]),
}
for idx in sorted(EXTRA, reverse=True):
    where, items = EXTRA[idx]
    pos = idx if where == "before" else idx + 1
    for it in reversed(items): L.insert(pos, it)
for sh_ in (x for e in L for x in (e if isinstance(e, list) else [e])):
    for a in sh_.get("actors", []): a.pop("d", None)

# music cue sheet: the line a cue starts on -> mood (calm, tense, march, epic, eastern, sad, awe; *_soft = lower; none = silence)
CUES = {"If you were born as Alexander": "epic", "So why would your own soldiers": "tense", "But right now,": "calm", "Remember that horse.": "tense_soft",
        "Macedonia isn't Athens": "calm", "Again! Shields up": "march", "Your mother is Olympias": "tense_soft", "She says this a lot": "calm",
        "You're about twelve": "calm", "Nobody can ride him": "tense", "So you turn his head into the sun": "awe", "When you ride back": "calm",
        "At thirteen": "calm", "At sixteen": "march", "At eighteen, you ride": "epic", "By sunset": "sad", "But two years later": "tense",
        "Your father is dead.": "sad", "You're twenty years old": "awe", "Everyone expects": "tense", "In 334 BC": "epic", "They march around": "march",
        "At the river Granicus": "epic", "Remember Cleitus": "tense_soft", "At Gordium": "eastern", "At Issus": "epic", "You treat his mother": "calm",
        "Persia is another world": "eastern", "At Gaugamela": "epic", "Months later": "sad", "At twenty-five": "awe", "You keep going": "eastern",
        "One night, at a feast": "tense", "Cleitus is dead": "sad", "India is nothing like home": "eastern", "You cross at night": "epic", "How do you wish": "calm",
        "But soon after, your old horse": "sad", "And then, at the river Hyphasis": "tense", "Silence.": "none", "Then your officer Coenus": "sad",
        "On the way home": "tense", "You pour it onto the sand": "awe", "You make it back to Babylon": "eastern", "But Hephaestion": "sad",
        "In June of 323": "tense", "It gets worse": "sad", "You conquered more than": "awe"}
