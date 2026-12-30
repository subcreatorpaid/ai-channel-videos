"""Probe: install MPFB (MakeHuman for Blender), create one human, print the API we need, render a portrait.
blender -b --factory-startup -P blender/probe_mpfb.py -- <mpfb_zip> <mh_assets_zip> <out_dir>"""
import bpy, sys, os, json, inspect, traceback, zipfile, math
argv = sys.argv[sys.argv.index("--") + 1:]
ZIP, ASSETS, OUT = argv
log = open(os.path.join(OUT, "mpfb_probe.txt"), "w")
def P(*a):
    print(*a, flush=True); print(*a, file=log, flush=True)
try:
    bpy.ops.extensions.package_install_files(filepath=ZIP, repo="user_default", enable_on_install=True)
    P("installed", [m for m in bpy.context.preferences.addons.keys() if "mpfb" in m])
except Exception:
    P("install failed", traceback.format_exc())
mod = None
for k in list(sys.modules):
    if k.endswith(".mpfb") or k == "mpfb":
        mod = k
P("module", mod)
try:
    from importlib import import_module
    LS = import_module(mod + ".services.locationservice").LocationService
    P("user data", LS.get_user_data(""), "home", LS.get_user_home(""))
    ud = LS.get_user_data("")
    os.makedirs(ud, exist_ok=True)
    with zipfile.ZipFile(ASSETS) as z:
        names = z.namelist()
        P("asset zip top", sorted(set(n.split("/")[0] for n in names))[:20], len(names))
        z.extractall(ud)
    P("user data now", os.listdir(ud))
    for s in ("humanservice", "targetservice", "assetservice", "rigservice", "animationservice", "materialservice"):
        try:
            m = import_module(mod + ".services." + s)
            for cn, c in inspect.getmembers(m, inspect.isclass):
                if cn.lower().startswith(s[:4]):
                    P(f"== {s}.{cn}")
                    for fn, f in inspect.getmembers(c, predicate=lambda x: inspect.isfunction(x) or inspect.ismethod(x)):
                        if not fn.startswith("_"):
                            try: P("  ", fn, inspect.signature(f))
                            except Exception: P("  ", fn)
        except Exception as e:
            P("no", s, e)
    HS = import_module(mod + ".services.humanservice").HumanService
    base = HS.create_human()
    P("created", base.name, len(base.data.vertices))
    try:
        HS.add_builtin_rig(base, "default")
        P("rig ok")
    except Exception as e:
        P("rig fail", e)
except Exception:
    P("FAIL", traceback.format_exc())
# portrait render
sc = bpy.context.scene
bpy.ops.object.light_add(type="AREA", location=(1.5, -2, 2.2)); L = bpy.context.object; L.data.energy = 400; L.data.size = 2
L.rotation_euler = (math.radians(55), 0, math.radians(35))
bpy.ops.object.camera_add(location=(0, -3.2, 1.6), rotation=(math.radians(88), 0, 0)); sc.camera = bpy.context.object
sc.camera.data.lens = 70
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1080
sc.view_settings.view_transform = "AgX"
sc.render.filepath = os.path.join(OUT, "human.jpg"); sc.render.image_settings.file_format = "JPEG"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.3, 0.32, 0.35, 1)
try:
    bpy.ops.render.render(write_still=True); P("rendered human")
except Exception as e:
    P("render fail", e)
