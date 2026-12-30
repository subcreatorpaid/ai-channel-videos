"""Realistic people for the Blender route, built with MPFB (MakeHuman for Blender, CC0 system assets).

make_person(spec) -> (basemesh, rig). spec keys (all optional):
  gender 0..1 (1 = male), age 0..1 (0.5 = 25 years), muscle 0..1, weight 0..1, height 0..1,
  skin: substring of a skin name, hair, eyebrows, eyes: substrings of asset names,
  clothes: list of substrings, targets: {target_name: value} for face shape tweaks.
setup_mpfb(mpfb_zip, assets_zip) installs the add-on and the asset pack once per Blender run."""
import bpy, os, sys, zipfile
from importlib import import_module

M = None


def _svc(name):
    return import_module(M + ".services." + name)


def setup_mpfb(mpfb_zip, assets_zip):
    global M
    if not any("mpfb" in k for k in bpy.context.preferences.addons.keys()):
        bpy.ops.extensions.package_install_files(filepath=mpfb_zip, repo="user_default", enable_on_install=True)
    M = next(k for k in sys.modules if k.endswith(".mpfb"))
    LS = _svc("locationservice").LocationService
    ud = LS.get_user_data("")
    if not os.path.isdir(os.path.join(ud, "skins")):
        os.makedirs(ud, exist_ok=True)
        with zipfile.ZipFile(assets_zip) as z:
            z.extractall(ud)
    AS = _svc("assetservice").AssetService
    AS.update_all_asset_lists()
    return AS


def list_assets():
    AS = _svc("assetservice").AssetService
    out = {}
    for sub, kind in (("skins", "mhmat"), ("hair", "mhclo"), ("eyebrows", "mhclo"), ("eyelashes", "mhclo"),
                      ("eyes", "mhclo"), ("clothes", "mhclo"), ("teeth", "mhclo"), ("proxymeshes", "proxy")):
        try:
            if kind == "mhmat":
                out[sub] = [str(p) for p in AS.list_mhmat_assets(sub)]
            elif kind == "proxy":
                out[sub] = [str(p) for p in AS.list_proxy_assets(sub)]
            else:
                out[sub] = [str(p) for p in AS.list_mhclo_assets(sub)]
        except Exception as e:
            out[sub] = [f"error {e}"]
    return out


def _pick(paths, key):
    if not key:
        return None
    key = key.lower().replace(" ", "_")
    hits = [p for p in paths if key in os.path.basename(p).lower() or key in p.lower()]
    return sorted(hits, key=len)[0] if hits else None


def make_person(spec, name="Person"):
    HS = _svc("humanservice").HumanService
    TS = _svc("targetservice").TargetService
    macro = TS.get_default_macro_info_dict()
    for k_spec, k_macro in (("gender", "gender"), ("age", "age"), ("muscle", "muscle"), ("weight", "weight"),
                            ("height", "height"), ("proportions", "proportions")):
        if k_spec in spec and k_macro in macro:
            macro[k_macro] = spec[k_spec]
    if "race" in spec and "race" in macro:
        macro["race"].update(spec["race"])
    base = HS.create_human(macro_detail_dict=macro)
    base.name = name
    for t, v in (spec.get("targets") or {}).items():
        try:
            TS.set_target_value(base, t, v)
        except Exception as e:
            print("target fail", t, e)
    rig = None
    try:
        HS.add_builtin_rig(base, spec.get("rig", "default"))
        rig = base.parent
    except Exception as e:
        print("rig fail", e)
    A = list_assets()
    skin = _pick(A["skins"], spec.get("skin", "young caucasian male"))
    print("skin pick", skin, flush=True)
    if skin:
        try:
            HS.set_character_skin(skin, base, skin_type=spec.get("skin_type", "ENHANCED_SSS"))
        except Exception as e:
            print("skin fail", skin, e)
    for sub in ("eyes", "eyebrows", "eyelashes", "teeth", "hair"):
        p = _pick(A[sub], spec.get(sub, {"eyes": "high-poly", "eyebrows": "eyebrow001", "eyelashes": "eyelashes01",
                                         "teeth": "teeth", "hair": None}[sub]))
        if p:
            try:
                HS.add_mhclo_asset(p, base, asset_type={"eyes": "Eyes", "eyebrows": "Eyebrows", "eyelashes": "Eyelashes",
                                                              "teeth": "Teeth", "hair": "Hair"}[sub],
                                   subdiv_levels=1)
            except Exception as e:
                print("asset fail", sub, p, e)
    for c in spec.get("clothes", []):
        p = _pick(A["clothes"], c)
        if p:
            try:
                HS.add_mhclo_asset(p, base, asset_type="Clothes", subdiv_levels=1)
            except Exception as e:
                print("clothes fail", p, e)
    return base, rig
