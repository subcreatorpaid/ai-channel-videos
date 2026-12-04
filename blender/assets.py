"""Download free CC0 assets for the realistic 3D route and report what is reachable.
Usage: python3 blender/assets.py <asset_dir>"""
import json, os, sys, urllib.request, zipfile

D = sys.argv[1]
os.makedirs(D, exist_ok=True)
UA = {"User-Agent": "video-pipeline/1.0"}

def get(url, dest=None):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    if dest:
        with open(dest, "wb") as f:
            f.write(data)
    return data

def ph(asset, kind, res="2k"):
    """Poly Haven (CC0). kind: hdri | tex. Returns local paths."""
    files = json.loads(get(f"https://api.polyhaven.com/files/{asset}"))
    out = {}
    if kind == "hdri":
        u = files["hdri"][res]["exr"]["url"]
        p = os.path.join(D, f"{asset}_{res}.exr")
        if not os.path.exists(p): get(u, p)
        out["hdri"] = p
    else:
        for m in ("Diffuse", "nor_gl", "Rough", "Displacement", "AO"):
            if m in files and res in files[m]:
                f = files[m][res].get("jpg") or files[m][res].get("png")
                p = os.path.join(D, os.path.basename(f["url"]))
                if not os.path.exists(p): get(f["url"], p)
                out[m] = p
    return out

def probe(name, fn):
    try:
        r = fn()
        print(f"OK   {name}: {r if not isinstance(r, bytes) else len(r)}")
        return r
    except Exception as e:
        print(f"FAIL {name}: {e}")

man = {}
man["hdri"] = probe("polyhaven hdri", lambda: ph("kloofendal_48d_partly_cloudy_puresky", "hdri"))
man["ground"] = probe("polyhaven dirt", lambda: ph("aerial_rocks_02", "tex"))
man["stone"] = probe("polyhaven stone", lambda: ph("castle_wall_slates", "tex"))
man["plaster"] = probe("polyhaven plaster", lambda: ph("beige_wall_001", "tex"))

def mh():
    z = os.path.join(D, "mh_system_cc0.zip")
    if not os.path.exists(z):
        get("http://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip", z)
    return os.path.getsize(z)
man["makehuman_assets"] = probe("makehuman system assets", mh)
probe("mpfb github releases", lambda: [a["browser_download_url"] for r in json.loads(get("https://api.github.com/repos/makehumancommunity/mpfb2/releases"))[:1] for a in r["assets"]])
def mpfb():
    j = json.loads(get("https://extensions.blender.org/api/v1/extensions/"))
    for e in j.get("data", []):
        if e.get("id") == "mpfb":
            z = os.path.join(D, "mpfb.zip")
            if not os.path.exists(z): get(e["archive_url"], z)
            return e.get("version"), os.path.getsize(z)
    raise RuntimeError("mpfb not listed")
man["mpfb"] = probe("blender extensions mpfb", mpfb)
probe("rhubarb releases", lambda: [a["browser_download_url"] for a in json.loads(get("https://api.github.com/repos/DanielSWolf/rhubarb-lip-sync/releases/latest"))["assets"]])
probe("cmu mocap bvh (cgspeed mirror)", lambda: len(get("https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/001/01_01.amc")))
probe("poly pizza horse search", lambda: get("https://poly.pizza/api/search/horse")[:200])
probe("smithsonian 3d", lambda: get("https://3d-api.si.edu/api/v1.0/content/document/3d_package:d8c62e1e-4ebc-11ea-b77f-2e728ce88125")[:100])

with open(os.path.join(D, "manifest.json"), "w") as f:
    json.dump(man, f, indent=1)
