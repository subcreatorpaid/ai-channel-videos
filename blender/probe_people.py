"""Probe 2: list MPFB assets and build three test people (Alexander 25, Philip 45, Olympias 30), lit like a film.
blender -b --factory-startup -P blender/probe_people.py -- <assets_dir> <out_dir>"""
import bpy, sys, os, json, math, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import humans
argv = sys.argv[sys.argv.index("--") + 1:]
A, OUT = argv
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
humans.setup_mpfb(os.path.join(A, "mpfb.zip"), os.path.join(A, "mh_system_cc0.zip"))
TS = humans._svc("targetservice").TargetService
info = {"macro_default": TS.get_default_macro_info_dict(), "assets": {k: [os.path.relpath(p, "/home/runner/.config/blender/4.2/extensions/.user/user_default/mpfb/data") for p in v] for k, v in humans.list_assets().items()}}
json.dump(info, open(os.path.join(OUT, "mpfb_assets.json"), "w"), indent=1, default=str)

PEOPLE = {
    "alexander": dict(gender=1.0, age=0.5, muscle=0.7, weight=0.45, height=0.45, skin="young caucasian male", hair="short02", eyes="high-poly"),
    "philip": dict(gender=1.0, age=0.72, muscle=0.75, weight=0.65, height=0.55, skin="middleage caucasian male", hair="short04", eyes="high-poly", skin_type="MAKESKIN"),
    "olympias": dict(gender=0.0, age=0.55, muscle=0.45, weight=0.4, height=0.5, skin="young caucasian female", hair="long01", eyes="high-poly"),
}
sc = bpy.context.scene
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.045, 0.04, 1)
bpy.ops.object.light_add(type="AREA", location=(1.6, -2.0, 2.4)); k = bpy.context.object
k.data.energy = 250; k.data.size = 1.5; k.data.color = (1.0, 0.85, 0.7)
k.rotation_euler = (math.radians(50), 0, math.radians(38))
bpy.ops.object.light_add(type="AREA", location=(-2.0, -1.0, 1.8)); f = bpy.context.object
f.data.energy = 40; f.data.size = 3; f.data.color = (0.7, 0.8, 1.0); f.rotation_euler = (math.radians(70), 0, math.radians(-60))
bpy.ops.object.light_add(type="AREA", location=(0, 1.8, 2.3)); r = bpy.context.object
r.data.energy = 150; r.data.size = 1; r.rotation_euler = (math.radians(-50), 0, 0)
bpy.ops.object.camera_add(location=(0, -1.25, 1.62), rotation=(math.radians(90), 0, 0)); sc.camera = bpy.context.object
sc.camera.data.lens = 85; sc.camera.data.dof.use_dof = True; sc.camera.data.dof.aperture_fstop = 2.0; sc.camera.data.dof.focus_distance = 1.2
sc.render.engine = "CYCLES"; sc.cycles.samples = 32; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1080
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.image_settings.file_format = "JPEG"
last = []
for name, spec in PEOPLE.items():
    for o in last:
        o.hide_render = True
    try:
        base, rig = humans.make_person(spec, name)
        objs = [base] + list(base.children) + ([rig] + list(rig.children) if rig else [])
        last = objs
        hd = max(v.co.z for v in base.data.vertices) * base.matrix_world.to_scale().z
        sc.camera.location.z = hd - 0.12
        sc.render.filepath = os.path.join(OUT, f"person_{name}.jpg")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", name, "height", round(hd, 2), flush=True)
        for o in objs:
            if o.type != "MESH":
                continue
            for ms in o.material_slots:
                m = ms.material
                if not m or not m.use_nodes:
                    print("MAT", o.name, m and m.name, "no nodes"); continue
                imgs = [(n.image.filepath, n.image.has_data, tuple(n.image.size)) for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
                groups = [n.node_tree.name for n in m.node_tree.nodes if n.type == "GROUP" and n.node_tree]
                print("MAT", o.name, m.name, "imgs", imgs, "groups", groups, flush=True)
    except Exception:
        print("FAIL", name, traceback.format_exc(), flush=True)
