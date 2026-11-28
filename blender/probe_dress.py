"""Probe 3: Alexander (curly hair, tunic, cloak) and Philip (beard, tunic) with arms lowered, film lighting.
blender -b --factory-startup -P blender/probe_dress.py -- <assets_dir> <out_dir>"""
import bpy, sys, os, math, traceback
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import humans, dress
argv = sys.argv[sys.argv.index("--") + 1:]
A, OUT = argv
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
humans.setup_mpfb(os.path.join(A, "mpfb.zip"), os.path.join(A, "mh_system_cc0.zip"))


def arms_down(rig, angle=-72):
    """Rotate each upper arm so it hangs close to the body."""
    if not rig:
        return
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    names = [b.name for b in rig.pose.bones]
    print("BONES", names[:80], flush=True)
    for side in ("L", "R"):
        cand = [n for n in names if "upperarm" in n.lower() and n.endswith(side)]
        if not cand:
            cand = [n for n in names if "upper_arm" in n.lower() and n.lower().endswith(side.lower())]
        if not cand:
            continue
        pb = rig.pose.bones[sorted(cand)[0]]
        head = pb.head.copy()
        d = (pb.tail - pb.head).normalized()
        target = Vector((0.18 * (1 if d.x > 0 else -1), 0.05, -1)).normalized()
        rot = d.rotation_difference(target).to_matrix().to_4x4()
        pb.matrix = Matrix.Translation(head) @ rot @ Matrix.Translation(-head) @ pb.matrix
        bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode="OBJECT")


PEOPLE = {
    "alexander": (dict(gender=1.0, age=0.5, muscle=0.7, weight=0.45, skin="young caucasian male", hair=None),
                  dict(hair="curly", hair_mel=(0.45, 0.75), beard=None, chiton=(0.86, 0.83, 0.75, 1), cloak=(0.42, 0.06, 0.16, 1))),
    "philip": (dict(gender=1.0, age=0.72, muscle=0.75, weight=0.65, skin="middleage caucasian male", hair=None),
               dict(hair="short", hair_mel=(0.9, 0.2), beard=0.03, chiton=(0.55, 0.12, 0.08, 1), cloak=None)),
}
sc = bpy.context.scene
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.04, 0.035, 0.03, 1)


def area(loc, rot, e, size, col):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object
    l.data.energy, l.data.size, l.data.color = e, size, col
    l.rotation_euler = [math.radians(a) for a in rot]
    return l


area((1.8, -2.2, 2.6), (50, 0, 38), 400, 1.5, (1.0, 0.82, 0.62))   # warm key (window/fire)
area((-2.4, -1.2, 1.8), (70, 0, -62), 50, 3, (0.65, 0.75, 1.0))    # cool fill
area((-0.6, 2.0, 2.6), (-55, 0, -15), 300, 1, (1.0, 0.9, 0.8))     # rim
bpy.ops.mesh.primitive_plane_add(size=20)
fl = bpy.context.object
m = bpy.data.materials.new("floor"); m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.1, 0.08, 1)
fl.data.materials.append(m)
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.dof.use_dof = True
sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.image_settings.file_format = "JPEG"
done = []
for name, (body, look) in PEOPLE.items():
    for o in done:
        o.hide_render = True
    try:
        base, rig = humans.make_person(body, name)
        arms_down(rig)
        sub = base.modifiers.new("subd", "SUBSURF"); sub.levels = 0; sub.render_levels = 2
        if look["hair"]:
            dress.add_hair(base, look["hair"], melanin=look["hair_mel"])
        if look["beard"]:
            dress.add_beard(base, look["beard"])
        made = []
        try:
            made.append(dress.add_chiton(base, look["chiton"]))
        except Exception:
            print("CHITON FAIL", traceback.format_exc(), flush=True)
        if look["cloak"]:
            try:
                made.append(dress.add_cloak(base, look["cloak"]))
            except Exception:
                print("CLOAK FAIL", traceback.format_exc(), flush=True)
        done = [base] + list(base.children) + ([rig] + list(rig.children) if rig else []) + made
        H = max((base.matrix_world @ v.co).z for v in base.data.vertices)
        # portrait
        cam.location = (0.35, -1.3, H - 0.1); cam.data.lens = 85
        cam.rotation_euler = (math.radians(90), 0, math.radians(15))
        cam.data.dof.focus_distance = 1.35; cam.data.dof.aperture_fstop = 2.2
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
        sc.render.filepath = os.path.join(OUT, f"dress_{name}_face.jpg")
        bpy.ops.render.render(write_still=True)
        # full body
        cam.location = (1.2, -4.2, 1.0); cam.data.lens = 50
        cam.rotation_euler = (math.radians(90), 0, math.radians(16))
        cam.data.dof.focus_distance = 4.4; cam.data.dof.aperture_fstop = 4
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
        sc.render.filepath = os.path.join(OUT, f"dress_{name}_body.jpg")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", name, flush=True)
    except Exception:
        print("FAIL", name, traceback.format_exc(), flush=True)
