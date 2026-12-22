"""Blender toolkit for the BLACKOUT props: bevelled parts, worn procedural materials, texture baking, preview, FBX export.

Used by blender_props.py. Front of every prop looks along -Y (it becomes +Y in Unreal), units are metres.
"""
import bpy, bmesh, math, os, time
import numpy as np
from mathutils import Vector, Matrix, Euler

ROOT = "D:/Projects/UnrealProjects/UniProjects/Task0"
OUT = ROOT + "/SourceAssets/Props"
TEX = OUT + "/Textures"
PREVIEW = ROOT + "/Saved/props"
for d in (OUT, TEX, PREVIEW):
    os.makedirs(d, exist_ok=True)
MATS = {}
PI = math.pi
SC = 1.0


# ---------------------------------------------------------------- scene
def reset(scale=1.0):
    """scale: size of the wear pattern, about the longest side of the prop in metres"""
    global SC
    SC = scale
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    s.cycles.device = "GPU"
    s.world = bpy.data.worlds.new("W")


# ---------------------------------------------------------------- parts
def _finish(o, m, bev, seg):
    if bev:
        md = o.modifiers.new("Bevel", "BEVEL")
        md.width, md.segments, md.limit_method, md.angle_limit = bev, seg, "ANGLE", math.radians(35)
        md.harden_normals = False
    if m:
        o.data.materials.append(m)
    return o


def mesh(name, verts, faces, m, bev=0.0, seg=2, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    return _finish(o, m, bev, seg)


def box(size, loc, m, bev=0.008, rot=(0, 0, 0), seg=2, taper=(1, 1)):
    """taper: scale of the top face in x and y"""
    x, y, z = (s / 2 for s in size)
    tx, ty = taper
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x * tx, -y * ty, z), (x * tx, -y * ty, z), (x * tx, y * ty, z), (-x * tx, y * ty, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh("box", v, f, m, min(bev, min(size) * 0.45), seg, loc, rot)


def prism(profile, depth, loc, m, bev=0.006, rot=(0, 0, 0), seg=2):
    """2D profile (x, z) extruded along y, centred"""
    n = len(profile); h = depth / 2
    v = [(p[0], -h, p[1]) for p in profile] + [(p[0], h, p[1]) for p in profile]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return mesh("prism", v, f, m, bev, seg, loc, rot)


def chamfer(w, h, c):
    """rectangle profile with cut corners"""
    x, z = w / 2, h / 2
    return [(-x + c, -z), (x - c, -z), (x, -z + c), (x, z - c), (x - c, z), (-x + c, z), (-x, z - c), (-x, -z + c)]


def cyl(r, depth, loc, m, axis="z", verts=24, bev=0.003, r2=None, rot=None, seg=2):
    rots = {"z": (0, 0, 0), "x": (0, PI / 2, 0), "y": (PI / 2, 0, 0)}
    r2 = r if r2 is None else r2
    a = [(2 * PI * (i + 0.5) / verts) for i in range(verts)]
    v = [(r * math.cos(t), r * math.sin(t), -depth / 2) for t in a] + [(r2 * math.cos(t), r2 * math.sin(t), depth / 2) for t in a]
    f = [tuple(range(verts - 1, -1, -1)), tuple(range(verts, 2 * verts))] + [(i, (i + 1) % verts, verts + (i + 1) % verts, verts + i) for i in range(verts)]
    return mesh("cyl", v, f, m, bev, seg, loc, rot or rots[axis])


def lathe(profile, loc, m, axis="z", verts=48):
    """profile: list of (radius, height); open ends are closed when the radius is 0"""
    v, f = [], []
    for r, z in profile:
        for i in range(verts):
            t = 2 * PI * i / verts
            v.append((r * math.cos(t), r * math.sin(t), z))
    for k in range(len(profile) - 1):
        for i in range(verts):
            j = (i + 1) % verts
            f.append((k * verts + i, k * verts + j, (k + 1) * verts + j, (k + 1) * verts + i))
    rots = {"z": (0, 0, 0), "x": (0, PI / 2, 0), "y": (PI / 2, 0, 0)}
    o = mesh("lathe", v, f, m, 0, 2, loc, rots[axis])
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o


def tube(points, r, m, res=10, fillet=0.04, cyclic=False):
    """pipe through points with rounded corners"""
    pts = [Vector(p) for p in points]; path = []
    n = len(pts)
    for i, p in enumerate(pts):
        if not cyclic and i in (0, n - 1):
            path.append(p); continue
        a, b = pts[i - 1] - p, pts[(i + 1) % n] - p
        k = min(fillet, a.length * 0.49, b.length * 0.49)
        s, e = p + a.normalized() * k, p + b.normalized() * k
        for t in (0, 0.2, 0.4, 0.6, 0.8, 1):
            path.append((1 - t) ** 2 * s + 2 * t * (1 - t) * p + t * t * e)
    cu = bpy.data.curves.new("tube", "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("POLY"); sp.points.add(len(path) - 1); sp.use_cyclic_u = cyclic
    for q, p in zip(sp.points, path):
        q.co = (*p, 1)
    cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = r, max(1, res // 4), True
    o = bpy.data.objects.new("tube", cu); bpy.context.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    q = bpy.data.objects.new("tube", me); bpy.context.collection.objects.link(q)
    me.materials.clear(); me.materials.append(m)
    return q


NORMALS = {"-y": (PI / 2, 0, 0), "+y": (-PI / 2, 0, 0), "+z": (0, 0, 0), "-z": (PI, 0, 0), "+x": (0, PI / 2, 0), "-x": (0, -PI / 2, 0)}


def bolt(loc, m, face="-y", r=0.014, h=0.01, verts=6):
    return cyl(r, h, loc, m, rot=NORMALS[face], verts=verts, bev=r * 0.18, r2=r * 0.92, seg=1)


def bolts(pts, m, face="-y", r=0.014, h=0.01, verts=6):
    for p in pts:
        bolt(p, m, face, r, h, verts)


def louvers(center, w, h, n, m_slat, m_back, face="-y", depth=0.03, tilt=35):
    """vent: dark recess with tilted slats. face -y, +x or -x"""
    x, y, z = center
    yaw = {"-y": 0, "+x": PI / 2, "-x": -PI / 2, "+y": PI}[face]
    R = Matrix.Rotation(yaw, 4, "Z")
    put = lambda p: tuple(Vector(center) + (R @ Vector(p)))
    box((w, 0.006, h), put((0, 0.0, 0)), m_back, 0, (0, 0, yaw))
    for i in range(n):
        box((w * 0.97, depth, h / n * 0.28), put((0, -depth * 0.35, -h / 2 + h * (i + 0.5) / n)), m_slat, 0.002, tuple(Euler((math.radians(tilt), 0, yaw))), 1)


def move(objs, loc=(0, 0, 0), rot=(0, 0, 0)):
    M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
    bpy.context.view_layer.update()
    for o in objs:
        o.matrix_world = M @ o.matrix_world
    return objs


class group:
    """collects parts created inside a with block"""
    def __enter__(self):
        self.old = set(bpy.data.objects); return self

    def __exit__(self, *a):
        self.objs = [o for o in bpy.data.objects if o not in self.old]


# ---------------------------------------------------------------- materials
class G:
    """tiny helper to write node graphs"""
    def __init__(self, m):
        self.t = m.node_tree; self.t.nodes.clear()

    def n(self, kind, inputs=None, **props):
        x = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(x, k, v)
        for k, v in (inputs or {}).items():
            s = x.inputs[k]
            if hasattr(v, "is_output") or isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, s)
            else:
                s.default_value = v
        return x

    def math(self, op, a, b=0.0, c=0.0, clamp=False):
        return self.n("ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]

    def mix(self, f, a, b, blend="MIX"):
        x = self.t.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = blend; x.clamp_factor = True
        for s, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, s)
            else:
                s.default_value = v if not isinstance(v, tuple) or len(v) == 4 else (*v, 1)
        return x.outputs[2]

    def step(self, v, lo, hi):
        return self.n("ShaderNodeMapRange", {"Value": v, "From Min": lo, "From Max": hi}, interpolation_type="SMOOTHSTEP").outputs[0]

    def noise(self, scale, detail=4, stretch=(1, 1, 1), offset=0.0, rough=0.55):
        c = self.n("ShaderNodeTexCoord").outputs["Object"]
        mp = self.n("ShaderNodeMapping", {"Vector": c, "Scale": stretch, "Location": (offset * SC, offset * 1.7 * SC, offset * 0.6 * SC)}).outputs[0]
        return self.n("ShaderNodeTexNoise", {"Vector": mp, "Scale": scale / SC, "Detail": detail, "Roughness": rough}).outputs[0]


def surface(name, color, metal=0.0, rough=0.55, wear=0.5, dirt=0.5, wear_color=(0.42, 0.40, 0.37), wear_metal=0.9, rust=0.0, scratches=0.4,
            grain=0.35, edge=0.013, emit=None, stripes=None, image=None, variation=0.18, patch=0.0):
    """Worn surface: paint or metal, bare edges, scratches, grime in the corners, optional rust, hazard stripes, picture or glow."""
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    g = G(m); seed = (sum(map(ord, name)) % 97) * 0.37
    col = (*color, 1)
    if stripes:
        c = g.n("ShaderNodeSeparateXYZ", {0: g.n("ShaderNodeTexCoord").outputs["Object"]})
        k = g.math("FRACT", g.math("DIVIDE", g.math("ADD", g.math("ADD", c.outputs[0], c.outputs[1]), c.outputs[2]), stripes[0]))
        col = g.mix(g.math("GREATER_THAN", k, 0.5), col, (*stripes[1], 1))
    if image:
        img, (x0, x1), (z0, z1) = image
        c = g.n("ShaderNodeSeparateXYZ", {0: g.n("ShaderNodeTexCoord").outputs["Object"]})
        uv = g.n("ShaderNodeCombineXYZ", {0: g.math("DIVIDE", g.math("SUBTRACT", c.outputs[0], x0), x1 - x0), 1: g.math("DIVIDE", g.math("SUBTRACT", c.outputs[2], z0), z1 - z0)}).outputs[0]
        col = g.n("ShaderNodeTexImage", {"Vector": uv}, image=img, extension="EXTEND").outputs[0]
    # large soft variation of the tone
    var = g.math("ADD", g.math("MULTIPLY_ADD", g.step(g.noise(4.0, 8, offset=seed, rough=0.65), 0.3, 0.7), 2 * variation, 1 - variation), g.math("MULTIPLY_ADD", g.noise(60, 5, offset=seed + 2, rough=0.7), variation * 1.6, -variation * 0.8))
    base = g.mix(1.0, col, g.n("ShaderNodeCombineColor", {0: var, 1: var, 2: var}).outputs[0], "MULTIPLY")
    n_mid, n_fine = g.noise(14, 6, offset=seed + 3, rough=0.65), g.noise(70, 4, offset=seed + 5)
    # convex edges: rays inside the mesh are short there
    e = g.math("SUBTRACT", 1.0, g.n("ShaderNodeAmbientOcclusion", {"Distance": g.math("MULTIPLY", g.n("ShaderNodeAttribute", attribute_name="edged").outputs["Fac"], edge * SC)}, inside=True, samples=16).outputs["AO"]) if edge else 0.0
    w = g.step(g.math("ADD", g.math("MULTIPLY", e, 4.6), g.math("MULTIPLY_ADD", n_mid, 3.0, -1.5)), 0.80 - 0.6 * wear, 1.0 - 0.6 * wear) if wear else 0.0
    if wear:  # stray chips on flat areas
        w = g.math("MAXIMUM", w, g.step(g.noise(26, 5, offset=seed + 9, rough=0.7), 0.72 - 0.10 * wear, 0.735 - 0.10 * wear))
    if patch:  # large areas where the paint has come off
        w = g.math("MAXIMUM", w, g.step(g.noise(4.2, 7, (1, 1, 0.6), seed + 31, 0.62), 0.70 - 0.13 * patch, 0.715 - 0.13 * patch))
    if scratches:
        ln = 0.0        # thin diagonal lines: rotate first, then stretch the noise
        for k, (ang, th) in enumerate((((0.5, 0.62, 0.4), 0.755), ((-0.3, -0.75, 0.9), 0.76), ((0.9, 0.35, -0.7), 0.755))):
            c = g.n("ShaderNodeMapping", {"Vector": g.n("ShaderNodeTexCoord").outputs["Object"], "Rotation": ang}).outputs[0]
            c = g.n("ShaderNodeMapping", {"Vector": c, "Scale": (1.6, 60, 60), "Location": (seed, k * 3.1, seed * 2)}).outputs[0]
            f = g.n("ShaderNodeTexNoise", {"Vector": c, "Scale": 1.7 / SC, "Detail": 1.0, "Roughness": 0.4}).outputs[0]
            ln = g.math("MAXIMUM", ln, g.step(f, th - 0.03 * scratches, th + 0.015 - 0.03 * scratches))
        w = g.math("MAXIMUM", w, g.math("MULTIPLY", ln, 0.7))
    wc = g.mix(n_fine, tuple(c * 0.75 for c in wear_color), tuple(min(1, c * 1.2) for c in wear_color))
    base = g.mix(w, base, wc)
    met = g.math("ADD", g.math("MULTIPLY", g.math("SUBTRACT", 1.0, w), metal), g.math("MULTIPLY", w, wear_metal), clamp=True)
    rgh = g.math("ADD", g.math("MULTIPLY_ADD", n_mid, 0.22, rough - 0.11), g.math("MULTIPLY", w, 0.38 - rough), clamp=True)
    # grime gathers where the surface is occluded and runs down in streaks
    ao = g.n("ShaderNodeAmbientOcclusion", {"Distance": 0.12 * SC}, samples=32).outputs["AO"]
    d = g.math("MULTIPLY", g.step(g.math("ADD", g.math("SUBTRACT", 1.0, ao), g.math("MULTIPLY_ADD", g.noise(6, 6, (3, 3, 0.7), seed + 17), 0.9, -0.5)), 0.12, 0.75), dirt)
    if rust:
        r = g.step(g.math("ADD", g.math("ADD", g.noise(5, 9, offset=seed + 21, rough=0.7), g.math("MULTIPLY", e, 0.5)), g.math("MULTIPLY", d, 0.25)), 0.72 - 0.25 * rust, 0.84 - 0.25 * rust)
        rc = g.mix(g.noise(45, 6, offset=seed + 23), (0.055, 0.022, 0.012), (0.30, 0.115, 0.045))
        base = g.mix(r, base, rc); met = g.math("MULTIPLY", met, g.math("SUBTRACT", 1.0, r)); rgh = g.math("ADD", rgh, g.math("MULTIPLY", r, 0.35), clamp=True)
    else:
        r = 0.0
    base = g.mix(g.math("MULTIPLY", d, 0.85), base, (0.018, 0.015, 0.012, 1))
    rgh = g.math("ADD", rgh, g.math("MULTIPLY", d, 0.25), clamp=True)
    met = g.math("MULTIPLY", met, g.math("SUBTRACT", 1.0, g.math("MULTIPLY", d, 0.6)))
    h = g.math("ADD", g.math("MULTIPLY", n_fine, grain * 0.35), g.math("MULTIPLY", w, -0.6))
    if rust:
        h = g.math("ADD", h, g.math("MULTIPLY", g.math("MULTIPLY", r, g.noise(90, 5, offset=seed + 25)), 0.9))
    bv = g.n("ShaderNodeBevel", {"Radius": 0.004 * SC}, samples=8).outputs[0]
    nrm = g.n("ShaderNodeBump", {"Height": h, "Strength": 0.55, "Distance": 0.0016 * SC, "Normal": bv}).outputs[0]
    em = (0, 0, 0, 1)
    if emit:
        em = col if image else (*emit, 1)
    ps = g.n("ShaderNodeBsdfPrincipled", {"Base Color": base, "Metallic": met, "Roughness": rgh, "Normal": nrm})
    if emit:
        k = ps.inputs["Emission Color"]
        g.t.links.new(em, k) if isinstance(em, bpy.types.NodeSocket) else setattr(k, "default_value", em)
        ps.inputs["Emission Strength"].default_value = 3.0
    out = g.n("ShaderNodeOutputMaterial", {"Surface": ps.outputs[0]})
    # sources for the bake passes
    occ = g.n("ShaderNodeAmbientOcclusion", {"Distance": 0.25 * SC}, samples=32).outputs["AO"]
    orm = g.n("ShaderNodeCombineColor", {0: occ, 1: rgh, 2: met}).outputs[0]
    m["ready"] = True
    MATS[name] = m
    GLOWING.add(name) if emit else None
    PASSES[name] = dict(D=base, ORM=orm, E=em, out=out, ps=ps)
    return m


PASSES, GLOWING = {}, set()     # GLOWING: materials whose faces shine (stored in the vertex colour, so nothing bleeds in small mips)


def glass(name="Glass"):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1.0, 0.75, 0.45, 1); b.inputs["Roughness"].default_value = 0.05
    b.inputs["Transmission Weight"].default_value = 1.0
    MATS[name] = m
    return m


def picture(name, w, h, draw):
    """image drawn by draw(array[h, w, 3]) with row 0 at the bottom"""
    a = np.zeros((h, w, 4), np.float32); a[..., 3] = 1
    draw(a[..., :3])
    img = bpy.data.images.new(name, w, h, float_buffer=True); img.colorspace_settings.name = "Linear Rec.709"
    img.pixels.foreach_set(a.ravel()); img.pack()
    return img


# ---------------------------------------------------------------- finishing
def assemble(name, extra=()):
    """joins all parts; faces with materials from `extra` keep their own slot, the rest shares the baked atlas"""
    t0 = time.time()
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    dg = bpy.context.evaluated_depsgraph_get()  # all modifiers at once, much faster than one operator call per part
    for o, me in [(o, bpy.data.meshes.new_from_object(o.evaluated_get(dg))) for o in objs]:
        o.modifiers.clear(); o.data = me
        d = [max(v.co[i] for v in me.vertices) - min(v.co[i] for v in me.vertices) for i in range(3)]
        a = me.attributes.new("edged", "FLOAT", "POINT"); a.data.foreach_set("value", [min(1.0, 0.42 * min(d) / (0.013 * SC))] * len(me.vertices))
    print("APPLY", len(objs), "parts", round(time.time() - t0, 1), "s", flush=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.object; o.name = o.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
    md = o.modifiers.new("W", "WEIGHTED_NORMAL"); md.keep_sharp = True; md.weight = 80
    bpy.ops.object.modifier_apply(modifier="W")
    md = o.modifiers.new("T", "TRIANGULATE"); bpy.ops.object.modifier_apply(modifier="T")
    print("JOIN", round(time.time() - t0, 1), "s", flush=True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, area_weight=0.2, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin=0.006, margin_method="FRACTION", shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")
    print("UV", round(time.time() - t0, 1), "s", flush=True)
    return o


def bake(o, size, passes=("D", "ORM", "N"), sizes=None):
    s = bpy.context.scene; name = o.name.replace("SM_", "T_"); res = {}
    s.render.bake.margin = 5
    for p in passes:
        px = (sizes or {}).get(p, size); t0 = time.time()
        img = bpy.data.images.new(f"{name}_{p}", px, px, alpha=False, float_buffer=False)
        img.colorspace_settings.name = "sRGB" if p in "DE" else "Non-Color"
        for m in o.data.materials:
            t = m.node_tree; nd = t.nodes.get("BAKE") or t.nodes.new("ShaderNodeTexImage"); nd.name = "BAKE"
            nd.image = img; t.nodes.active = nd
            q = PASSES.get(m.name)
            if not q:
                continue
            if p == "N":
                t.links.new(q["ps"].outputs[0], q["out"].inputs[0]); continue
            em = t.nodes.get("EMIT") or t.nodes.new("ShaderNodeEmission"); em.name = "EMIT"
            for l in list(em.inputs[0].links):
                t.links.remove(l)
            v = q[p]
            t.links.new(v, em.inputs[0]) if isinstance(v, bpy.types.NodeSocket) else setattr(em.inputs[0], "default_value", v)
            t.links.new(em.outputs[0], q["out"].inputs[0])
        s.cycles.samples = {"N": 48, "E": 4}.get(p, 32)
        if p == "N":
            bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", normal_g="NEG_Y")
        else:
            bpy.ops.object.bake(type="EMIT")
        print("BAKE", p, px, round(time.time() - t0, 1), "s", flush=True)
        img.filepath_raw = f"{TEX}/{name}_{p}.png"; img.file_format = "PNG"; img.save()
        res[p] = img
    return res


def finish(name, size=1024, extra=(), glow=True, view=(35, 18), sizes=None, preview=True):
    """join, unwrap, bake, put the baked material on the mesh, export and render a preview of the final result"""
    o = assemble(name)
    ex = [m.name for m in extra]
    im = bake(o, size, sizes=sizes)
    ca = o.data.color_attributes.new(name="Glow", type="BYTE_COLOR", domain="CORNER")
    ca.data.foreach_set("color", [c for f in o.data.polygons for k in [1.0 if o.data.materials[f.material_index].name in GLOWING else 0.0] for _ in f.loop_indices for c in (k, k, k, 1.0)])
    short = name.replace("SM_", "")
    fm = bpy.data.materials.new("MI_" + short); fm.use_nodes = True
    g = G(fm)
    tex = lambda p: g.n("ShaderNodeTexImage", image=im[p]).outputs[0]
    orm = g.n("ShaderNodeSeparateColor", {0: tex("ORM")})
    nc = g.n("ShaderNodeSeparateColor", {0: tex("N")})
    n2 = g.n("ShaderNodeCombineColor", {0: nc.outputs[0], 1: g.math("SUBTRACT", 1.0, nc.outputs[1]), 2: nc.outputs[2]}).outputs[0]
    b = g.n("ShaderNodeBsdfPrincipled", {"Base Color": tex("D"), "Roughness": orm.outputs[1], "Metallic": orm.outputs[2], "Normal": g.n("ShaderNodeNormalMap", {"Color": n2}).outputs[0]})
    if glow:
        gl = g.n("ShaderNodeSeparateColor", {0: g.n("ShaderNodeVertexColor", layer_name="Glow").outputs[0]}).outputs[0]
        g.t.links.new(tex("D"), b.inputs["Emission Color"]); g.t.links.new(g.math("MULTIPLY", gl, 1.5), b.inputs["Emission Strength"])
    g.n("ShaderNodeOutputMaterial", {"Surface": b.outputs[0]})
    # slot 0 = atlas, then the extra materials in the given order
    old = [m.name for m in o.data.materials]
    idx = [1 + ex.index(old[p.material_index]) if old[p.material_index] in ex else 0 for p in o.data.polygons]
    o.data.materials.clear(); o.data.materials.append(fm)
    for m in extra:
        o.data.materials.append(m)
    o.data.polygons.foreach_set("material_index", idx)
    for k, m in enumerate(extra):
        if m.get("full_uv"):
            uv = o.data.uv_layers.active.data; ps = [q for q in o.data.polygons if q.material_index == k + 1]
            co = [o.data.vertices[o.data.loops[l].vertex_index].co for q in ps for l in q.loop_indices]
            x0, x1, z0, z1 = min(c.x for c in co), max(c.x for c in co), min(c.z for c in co), max(c.z for c in co)
            for q in ps:
                for l in q.loop_indices:
                    c = o.data.vertices[o.data.loops[l].vertex_index].co; uv[l].uv = ((c.x - x0) / (x1 - x0), (c.z - z0) / (z1 - z0))
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/{name}.fbx", use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                             mesh_smooth_type="FACE", axis_forward="-Y", axis_up="Z", use_tspace=False, colors_type="LINEAR")
    c = [Vector(v) for v in o.bound_box]; lo = [min(p[i] for p in c) for i in range(3)]; hi = [max(p[i] for p in c) for i in range(3)]
    print("PROP", name, "tris", len(o.data.polygons), "min", [round(v, 3) for v in lo], "max", [round(v, 3) for v in hi], flush=True)
    if preview:
        render(name, lo, hi, view)


def render(name, lo, hi, view=(35, 18), px=900):
    s = bpy.context.scene
    c = Vector([(a + b) / 2 for a, b in zip(lo, hi)]); r = (Vector(hi) - Vector(lo)).length / 2
    s.world.use_nodes = True; s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.63, 0.65, 1); s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.5
    yaw, pitch = (math.radians(v) for v in view)
    d = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); s.collection.objects.link(cam)
    cam.data.lens = 70; cam.location = c + d * r * 4.3; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); s.camera = cam
    side = Vector((math.cos(yaw), math.sin(yaw), 0))
    for off, e, size in ((d * 3 - side * 3 + Vector((0, 0, 3)), 90, 2.5), (d * 2 + side * 4 + Vector((0, 0, 1)), 40, 2), (-d * 3 + Vector((0, 0, 3)), 60, 2)):
        l = bpy.data.objects.new("L", bpy.data.lights.new("L", "AREA")); s.collection.objects.link(l)
        l.data.energy = e * r * r * 2.6; l.data.size = size * r; l.location = c + off * r
        l.rotation_euler = (c - l.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x = s.render.resolution_y = px; s.cycles.samples = 48; s.cycles.use_denoising = True
    t0 = time.time()
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
    s.render.filepath = f"{PREVIEW}/{name}.png"
    bpy.ops.render.render(write_still=True)
    print("RENDER", round(time.time() - t0, 1), "s", flush=True)


def hull(points, m, bev=0.006, seg=2, loc=(0, 0, 0), rot=(0, 0, 0)):
    """convex solid around a point cloud"""
    bm = bmesh.new()
    for p in points:
        bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[g for g in r["geom_interior"] if isinstance(g, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("hull"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("hull", me); bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    return _finish(o, m, bev, seg)


def corner(c, sgn, size, cut, m, bolt_m=None, bev=0.006, bolt_r=0.016):
    """armoured corner of a case; c = outer corner, sgn = outward direction per axis"""
    pts = []
    for ix in (0, 1):
        for iy in (0, 1):
            for iz in (0, 1):
                if ix and iy and iz:
                    pts += [(size - cut, size, size), (size, size - cut, size), (size, size, size - cut)]
                else:
                    pts.append((ix * size, iy * size, iz * size))
    f = lambda p: tuple(c[i] + sgn[i] * (p[i] - size) for i in range(3))
    hull([f(p) for p in pts], m, bev)
    if bolt_m:
        k = size * 0.42
        bolt(f((size - k, size + 0.003, size - k)), bolt_m, "+y" if sgn[1] > 0 else "-y", bolt_r, 0.012)
        bolt(f((size + 0.003, size - k, size - k)), bolt_m, "+x" if sgn[0] > 0 else "-x", bolt_r, 0.012)


def frame(center, w, h, t, d, m, bev=0.004, rot=(0, 0, 0)):
    """rectangular frame in the XZ plane"""
    with group() as g:
        box((w, d, t), (0, 0, h / 2 - t / 2), m, bev); box((w, d, t), (0, 0, -h / 2 + t / 2), m, bev)
        box((t, d, h - 2 * t + 0.002), (-w / 2 + t / 2, 0, 0), m, bev); box((t, d, h - 2 * t + 0.002), (w / 2 - t / 2, 0, 0), m, bev)
    return move(g.objs, center, rot)


def picture_mat(name, img):
    """glowing screen: the slot gets full 0-1 UVs in finish()"""
    m = bpy.data.materials.new(name); m.use_nodes = True; g = G(m)
    t = g.n("ShaderNodeTexImage", image=img).outputs[0]
    g.n("ShaderNodeOutputMaterial", {"Surface": g.n("ShaderNodeEmission", {"Color": t, "Strength": 1.2}).outputs[0]})
    m["full_uv"] = True; MATS[name] = m
    return m


def handle(z, span, r, h, m, steel, bolt_m, y=0.0):
    """chunky carry handle on two hinged brackets; z = top of the case, h = height of the grip above it"""
    for s in (-1, 1):
        x = s * span / 2
        box((r * 4.6, r * 4.2, r * 0.7), (x, y, z + r * 0.3), steel, r * 0.18); bolts([(x + a * r * 1.75, y + b * r * 1.5, z + r * 0.68) for a in (-1, 1) for b in (-1, 1)], bolt_m, "+z", r * 0.42, r * 0.35)
        for b in (-1, 1):
            prism([(-r * 1.05, 0), (r * 1.05, 0), (r * 1.05, r * 1.1), (r * 0.55, r * 2.0), (-r * 0.55, r * 2.0), (-r * 1.05, r * 1.1)], r * 0.5, (x, y + b * r * 1.05, z + r * 0.6), steel, r * 0.15)
            bolt((x, y + b * r * 1.32, z + r * 1.6), bolt_m, "+y" if b > 0 else "-y", r * 0.5, r * 0.4)
        hull([(x + a, y + b * r * 0.72, c) for b in (-1, 1) for a, c in ((-r * 0.75, z + r * 1.0), (r * 0.75, z + r * 1.0), (-s * r * 0.4 - r * 0.75, z + h - r * 1.3), (-s * r * 0.4 + r * 0.75, z + h - r * 1.3))], m, r * 0.22)
        hull([(q[0], y + b * r * 0.72, q[1]) for b in (-1, 1) for q in ((x - s * r * 0.4 - r * 0.75, z + h - r * 1.4), (x - s * r * 0.4 + r * 0.75, z + h - r * 1.4), (x - s * r * 2.1, z + h), (x - s * r * 2.1, z + h - r * 1.5))], m, r * 0.22)
    box((span - r * 4.0, r * 1.55, r * 1.55), (0, y, z + h - r * 0.76), m, r * 0.32)


def latch(loc, w, m, bolt_m, face="-y"):
    """over-centre latch: bolted plate, bail and lever"""
    with group() as g:
        prism(chamfer(w, w * 1.0, w * 0.16), w * 0.12, (0, -w * 0.06, 0), m, w * 0.03)
        bolts([(a * w * 0.37, -w * 0.125, b * w * 0.36) for a in (-1, 1) for b in (-1, 1)], bolt_m, "-y", w * 0.075, w * 0.06)
        for a in (-1, 1):
            box((w * 0.10, w * 0.20, w * 0.34), (a * w * 0.26, -w * 0.18, w * 0.12), m, w * 0.03)
        cyl(w * 0.055, w * 0.66, (0, -w * 0.22, w * 0.20), bolt_m, "x", 14, w * 0.012)
        tube([(-w * 0.17, -w * 0.24, -w * 0.05), (-w * 0.17, -w * 0.27, w * 0.36), (w * 0.17, -w * 0.27, w * 0.36), (w * 0.17, -w * 0.24, -w * 0.05)], w * 0.045, bolt_m, 8, w * 0.08)
        box((w * 0.40, w * 0.10, w * 0.62), (0, -w * 0.27, -w * 0.18), m, w * 0.035, (R5, 0, 0)); box((w * 0.42, w * 0.14, w * 0.14), (0, -w * 0.33, -w * 0.52), m, w * 0.04, (R5 * 4, 0, 0))
    return move(g.objs, loc, (0, 0, {"-y": 0, "+x": PI / 2, "+y": PI, "-x": -PI / 2}[face]))


R5 = math.radians(5)
