"""Hair, beards and ancient clothing for MPFB people (all procedural, CC0-safe).

add_hair(base, kind, colour): strand hair as a particle system on the scalp ("curly", "short", "long"); Cycles renders real strands.
add_beard(base, length, colour): strand beard on jaw, chin and upper lip.
add_chiton(base, colour, length): a wool tunic draped by cloth simulation, then frozen.
add_cloak(base, colour): a chlamys cloak over the left shoulder, also cloth-simulated.
Vertex regions are found from the body's own shape, so they work for any age or build."""
import bpy, bmesh, math
from mathutils import Vector


def _bounds(base):
    mw = base.matrix_world
    pts = [mw @ v.co for v in base.data.vertices]
    zs = [p.z for p in pts]
    return pts, min(zs), max(zs)


def _group(base, name, test, falloff=None):
    g = base.vertex_groups.get(name) or base.vertex_groups.new(name=name)
    pts, z0, z1 = _bounds(base)
    for i, p in enumerate(pts):
        w = test(p, z0, z1)
        if w > 0:
            g.add([i], min(1.0, w), "REPLACE")
    return g


def _head_frame(base):
    pts, z0, z1 = _bounds(base)
    H = z1 - z0
    head = [p for p in pts if p.z > z1 - 0.13 * H]
    cx = sum(p.x for p in head) / len(head)
    cy = sum(p.y for p in head) / len(head)
    front = min(p.y for p in head)  # MPFB faces -Y
    return H, z0, z1, cx, cy, front


def _hair_material(colour, melanin=None):
    m = bpy.data.materials.new("hair")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    if melanin is not None:
        h.parametrization = "MELANIN"
        h.inputs["Melanin"].default_value = melanin[0]
        h.inputs["Melanin Redness"].default_value = melanin[1]
    else:
        h.parametrization = "COLOR"
        h.inputs["Color"].default_value = colour
    h.inputs["Roughness"].default_value = 0.35
    nt.links.new(h.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def _strands(base, group, name, count, length, kink, mat, children=40, clump=0.4, rough=0.02, kink_amp=0.006):
    mod = base.modifiers.new(name, "PARTICLE_SYSTEM")
    ps = mod.particle_system
    s = ps.settings
    s.type = "HAIR"
    s.use_advanced_hair = True
    s.count = count
    s.hair_length = length
    s.emit_from = "FACE"
    s.use_hair_bspline = True
    s.display_step = 3
    s.render_step = 5
    s.child_type = "INTERPOLATED"
    s.child_percent = 10
    s.rendered_child_count = children
    s.clump_factor = clump
    s.roughness_1 = rough
    s.roughness_endpoint = rough * 2
    s.root_radius = 0.6
    s.tip_radius = 0.2
    s.radius_scale = 0.0035 * 2
    s.use_close_tip = True
    if kink:
        s.kink = kink
        s.kink_amplitude = kink_amp
        s.kink_frequency = 6 if kink == "CURL" else 3
        s.kink_shape = 0.2
    ps.vertex_group_density = group.name
    ps.vertex_group_length = group.name
    base.data.materials.append(mat)
    s.material = len(base.data.materials)
    # point roots outward from the head and let gravity comb them down a little
    s.normal_factor = 0.02
    s.tangent_factor = 0.0
    s.use_rotations = True
    return ps


def add_hair(base, kind="curly", colour=(0.25, 0.15, 0.07, 1), melanin=(0.55, 0.6)):
    H, z0, z1, cx, cy, front = _head_frame(base)
    hairline = z1 - 0.055 * H  # forehead line
    ear = z1 - 0.085 * H

    def scalp(p, z0_, z1_):
        if p.z < ear - 0.02 * H:
            return 0
        if p.y < front + 0.035 and p.z < hairline:  # keep the face clear
            return 0
        if p.y < front + 0.02 and p.z < hairline + 0.01:
            return 0
        d = (p.z - (ear - 0.02 * H)) / (0.04 * H)
        return max(0.0, min(1.0, d))

    g = _group(base, "scalp", scalp)
    mat = _hair_material(colour, melanin)
    if kind == "curly":
        return _strands(base, g, "hair", 3500, 0.075, "CURL", mat, children=60, clump=0.55, kink_amp=0.012)
    if kind == "long":
        return _strands(base, g, "hair", 4000, 0.28, "WAVE", mat, children=60, clump=0.3, kink_amp=0.01)
    return _strands(base, g, "hair", 4000, 0.035, None, mat, children=40, clump=0.2)


def add_beard(base, length=0.025, colour=(0.08, 0.06, 0.05, 1), melanin=(0.9, 0.3)):
    H, z0, z1, cx, cy, front = _head_frame(base)
    mouth = z1 - 0.105 * H
    chin = z1 - 0.13 * H

    def jaw(p, z0_, z1_):
        if p.z > mouth + 0.015 * H or p.z < chin - 0.01 * H:
            return 0
        if p.y > cy + 0.02:  # front and sides of the jaw only
            return 0
        lip = abs(p.x - cx) < 0.018 and mouth - 0.008 * H < p.z < mouth + 0.004 * H and p.y < front + 0.02
        return 0 if lip else 1

    g = _group(base, "beard", jaw)
    mat = _hair_material(colour, melanin)
    return _strands(base, g, "beard", 2500, length, "CURL", mat, children=30, clump=0.5, kink_amp=0.004)


def _cloth_mat(name, colour, rough=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = colour
    b.inputs["Roughness"].default_value = rough
    b.inputs["Sheen Weight"].default_value = 0.6
    b.inputs["Sheen Roughness"].default_value = 0.5
    # woven texture: fine noise bump so the fabric reads as wool or linen
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 400
    n.inputs["Detail"].default_value = 4
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def _collide(base):
    if not any(m.type == "COLLISION" for m in base.modifiers):
        base.modifiers.new("collision", "COLLISION")
        base.collision.thickness_outer = 0.004


def _simulate(obj, frames=40, pin=None):
    cl = obj.modifiers.new("cloth", "CLOTH")
    s = cl.settings
    s.quality = 6
    s.mass = 0.25
    s.tension_stiffness = 12
    s.compression_stiffness = 12
    s.bending_stiffness = 0.6
    s.air_damping = 1.5
    if pin:
        s.vertex_group_mass = pin
    cl.collision_settings.collision_quality = 4
    cl.collision_settings.distance_min = 0.004
    cl.collision_settings.use_self_collision = True
    cl.collision_settings.self_distance_min = 0.003
    cl.point_cache.frame_start = 1
    cl.point_cache.frame_end = frames
    sc = bpy.context.scene
    for f in range(1, frames + 1):
        sc.frame_set(f)
    # freeze the draped shape so later frames and poses keep it
    bpy.context.view_layer.objects.active = obj
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    obj.modifiers.clear()
    old = obj.data
    obj.data = me
    bpy.data.meshes.remove(old)
    sc.frame_set(1)


def add_chiton(base, colour=(0.85, 0.82, 0.74, 1), length=0.62, border=(0.35, 0.05, 0.1, 1)):
    """Knee-length tunic. length is the hem height as a fraction of body height."""
    pts, z0, z1 = _bounds(base)
    H = z1 - z0
    sh = z0 + 0.82 * H
    hem = z0 + length * H * 0.45
    torso = [p for p in pts if hem < p.z < sh and abs(p.x) < 0.22 * H]
    rx = max(abs(p.x) for p in torso if p.z > z0 + 0.5 * H) * 1.25
    ry = max(abs(p.y) for p in torso if p.z > z0 + 0.5 * H) * 1.6
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1, depth=sh - hem, end_fill_type="NOTHING",
                                        location=(0, 0, (sh + hem) / 2))
    t = bpy.context.object
    t.name = base.name + ".chiton"
    t.scale = (rx, ry, 1)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=18)
    bpy.ops.object.mode_set(mode="OBJECT")
    pin = t.vertex_groups.new(name="pin")
    top = max(v.co.z for v in t.data.vertices) + t.location.z
    for v in t.data.vertices:
        z = v.co.z + t.location.z
        if z > top - 0.01:
            # pin the shoulder seams (fibulae), let the rest fall
            w = (v.co.x ** 2 / rx ** 2)
            pin.add([v.index], 1.0 if w < 0.6 else 0.0, "REPLACE")
    # gather the top in towards the neck so it hangs from the shoulders
    for v in t.data.vertices:
        z = v.co.z + t.location.z
        if z > top - 0.06:
            k = (z - (top - 0.06)) / 0.06
            v.co.y *= 1 - 0.45 * k
    _collide(base)
    mat = _cloth_mat("chiton", colour)
    t.data.materials.append(mat)
    _simulate(t, 40, "pin")
    sol = t.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.003
    t.modifiers.new("smooth", "SUBSURF").levels = 1
    try:
        _bind(t, base)
    except Exception as e:
        print("bind fail", e, flush=True)
    return t


def _bind(t, base):
    if base.parent and base.parent.type == "ARMATURE":
        t.parent = base.parent
        arm = t.modifiers.new("rig", "ARMATURE")
        arm.object = base.parent
        bpy.context.view_layer.objects.active = base
        t.select_set(True)
        base.select_set(True)
        # copy body weights to the tunic so it follows poses
        dt = t.modifiers.new("weights", "DATA_TRANSFER")
        dt.object = base
        dt.use_vert_data = True
        dt.data_types_verts = {"VGROUP_WEIGHTS"}
        dt.layers_vgroup_select_src = "ALL"
        dt.layers_vgroup_select_dst = "NAME"
        bpy.context.view_layer.objects.active = t
        bpy.ops.object.datalayout_transfer(modifier="weights")
        bpy.ops.object.modifier_apply(modifier="weights")
        bpy.ops.object.modifier_move_to_index(modifier="rig", index=0)


def add_cloak(base, colour=(0.42, 0.06, 0.12, 1)):
    pts, z0, z1 = _bounds(base)
    H = z1 - z0
    sh = z0 + 0.82 * H
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.16 * H * 0.6, sh - 0.25 * H))
    c = bpy.context.object
    c.name = base.name + ".cloak"
    c.scale = (0.32 * H, 1, 0.5 * H)
    c.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=40)
    bpy.ops.object.mode_set(mode="OBJECT")
    pin = c.vertex_groups.new(name="pin")
    top = max(v.co.z for v in c.data.vertices)
    for v in c.data.vertices:
        if v.co.z > top - 0.005:
            pin.add([v.index], 1.0, "REPLACE")
            v.co.y -= 0.06 * H  # drape the top edge over the shoulders
            v.co.z += 0.02
    _collide(base)
    c.data.materials.append(_cloth_mat("cloak", colour, 0.9))
    _simulate(c, 45, "pin")
    c.modifiers.new("thick", "SOLIDIFY").thickness = 0.004
    c.modifiers.new("smooth", "SUBSURF").levels = 1
    return c
