"""Realistic-route probe: a Pella palace courtyard lit by a real sky, rendered with Cycles on CPU.
Usage: blender -b --factory-startup -P blender/test_scene.py -- <asset_dir> <out_dir>
Measures seconds per 1080p frame so the render-farm plan can be sized."""
import bpy, json, math, os, sys, time

argv = sys.argv[sys.argv.index("--") + 1:]
A, OUT = argv[0], argv[1]
ENGINE = argv[2] if len(argv) > 2 else "CYCLES"
man = json.load(open(os.path.join(A, "manifest.json")))
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def pbr(name, tex, scale=4.0, tint=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    if not tex:
        b.inputs["Base Color"].default_value = tint or (0.6, 0.55, 0.5, 1)
        return m
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    def img(path, colour):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(path)
        if not colour:
            n.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    if "Diffuse" in tex:
        d = img(tex["Diffuse"], True)
        if tint:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 0.5
            nt.links.new(d.outputs["Color"], mix.inputs[6])
            mix.inputs[7].default_value = tint
            nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        else:
            nt.links.new(d.outputs["Color"], b.inputs["Base Color"])
    if "Rough" in tex:
        nt.links.new(img(tex["Rough"], False).outputs["Color"], b.inputs["Roughness"])
    if "nor_gl" in tex:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(img(tex["nor_gl"], False).outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def add(obj, mat):
    obj.data.materials.append(mat)
    return obj


stone = pbr("stone", man.get("stone"), 3)
ground = pbr("ground", man.get("ground"), 6)
plaster = pbr("plaster", man.get("plaster"), 2, (0.95, 0.85, 0.7, 1))
marble = pbr("marble", None, tint=(0.85, 0.82, 0.76, 1))
marble.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
red = pbr("red", None, tint=(0.45, 0.06, 0.04, 1))

# ground and courtyard floor
bpy.ops.mesh.primitive_plane_add(size=200)
add(bpy.context.object, ground)
bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, 0.02))
add(bpy.context.object, stone)

# colonnade: fluted Doric columns around the court
for side in range(4):
    for i in range(-5, 6, 2):
        x, y = (i, -10) if side == 0 else (i, 10) if side == 1 else (-10, i) if side == 2 else (10, i)
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.42, depth=5.2, location=(x, y, 2.6))
        c = bpy.context.object
        add(c, marble)
        bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 5.35))
        cap = bpy.context.object
        cap.scale = (1.1, 1.1, 0.3)
        add(cap, marble)
# architrave and roof walkways
for s, (x, y, sx, sy) in enumerate([(0, -10, 22, 1.2), (0, 10, 22, 1.2), (-10, 0, 1.2, 22), (10, 0, 1.2, 22)]):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 5.8))
    b = bpy.context.object
    b.scale = (sx, sy, 0.6)
    add(b, plaster)
# back walls with painted red dado
for x, y, sx, sy in [(0, -13, 26, 0.4), (0, 13, 26, 0.4), (-13, 0, 0.4, 26), (13, 0, 0.4, 26)]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 3))
    w = bpy.context.object
    w.scale = (sx, sy, 6)
    add(w, plaster)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x * 0.985, y * 0.985, 0.8))
    d = bpy.context.object
    d.scale = (sx, sy, 1.6)
    add(d, red)
# a stand-in figure so scale reads (realistic people come next)
bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.7, location=(1.5, 2, 0.87))
add(bpy.context.object, red)

# light: real sky + sun, slight haze
w = bpy.data.worlds.new("sky")
sc.world = w
w.use_nodes = True
wn = w.node_tree
if man.get("hdri"):
    env = wn.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(man["hdri"]["hdri"])
    wn.links.new(env.outputs["Color"], wn.nodes["Background"].inputs["Color"])
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(35)))
sun = bpy.context.object
sun.data.energy = 4
sun.data.angle = math.radians(1.5)

# camera: slow push in, shallow depth of field
bpy.ops.object.camera_add(location=(-6, -8, 1.7))
cam = bpy.context.object
sc.camera = cam
cam.data.lens = 35
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 2.8
cam.data.dof.focus_distance = 9
cam.rotation_euler = (math.radians(86), 0, math.radians(-35))
cam.keyframe_insert("location", frame=1)
cam.location = (-4.5, -6, 1.65)
cam.keyframe_insert("location", frame=48)

if ENGINE == "EEVEE":
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 32
    sc.eevee.use_shadows = True
    sc.eevee.use_raytracing = True
    sc.eevee.ray_tracing_options.resolution_scale = "2"
    sc.eevee.use_volumetric_shadows = True
else:
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 4
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.denoising_prefilter = "ACCURATE"
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Punchy"
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 90
sc.frame_start, sc.frame_end = 1, 48

times = []
for f in (1, 24, 48):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, f"court_{ENGINE.lower()}_{f:03d}.jpg")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    times.append(round(time.time() - t, 1))
    print(f"RENDERED {ENGINE} frame {f} in {times[-1]} s", flush=True)
json.dump({"engine": ENGINE, "seconds_per_frame": times}, open(os.path.join(OUT, f"timing_{ENGINE.lower()}.json"), "w"))
