"""Builds the ten BLACKOUT props in Blender from the ChatGPT reference photos (SourceAssets/Props/Reference/*.jpg).

Every prop = detailed parts (prop_kit.py) + worn materials baked into D / ORM / N / E textures + FBX.
Run: blender.exe -b --factory-startup --python blender_props.py -- [name ...]      (previews: Saved/props)
"""
import sys, math
sys.path.insert(0, "D:/Projects/UnrealProjects/UniProjects/Task0/Scripts/endterm")
from prop_kit import *

R = math.radians
RUSTY = (0.36, 0.25, 0.165)    # worn edges with a hint of rust
BARE = (0.45, 0.43, 0.40)       # bare steel


def palette():
    """painted and bare metals shared by all props (created again for every prop)"""
    p = type("P", (), {})()
    p.dark = surface("Dark", (0.066, 0.063, 0.060), 0.35, 0.52, wear=0.55, dirt=0.6, wear_color=RUSTY, rust=0.12)
    p.gun = surface("Gun", (0.105, 0.096, 0.088), 0.8, 0.48, wear=0.5, dirt=0.7, wear_color=(0.36, 0.29, 0.22))
    p.steel = surface("Steel", (0.20, 0.182, 0.163), 0.9, 0.42, wear=0.5, dirt=0.8, wear_color=(0.46, 0.41, 0.34))
    p.bolt = surface("Bolt", (0.22, 0.20, 0.175), 0.95, 0.38, wear=0.4, dirt=0.5, wear_color=(0.55, 0.5, 0.42), scratches=0)
    p.black = surface("Black", (0.012, 0.012, 0.013), 0.1, 0.62, wear=0.0, dirt=0.3, scratches=0)
    p.yellow = surface("Yellow", (0.72, 0.36, 0.022), 0.1, 0.48, wear=0.5, dirt=0.7, wear_color=(0.17, 0.14, 0.12), rust=0.12)
    p.hazard = lambda pitch=0.16: surface("Hazard", (0.72, 0.36, 0.022), 0.1, 0.5, wear=0.45, dirt=0.5, wear_color=(0.15, 0.13, 0.11), edge=0, stripes=(pitch, (0.018, 0.018, 0.02)))
    p.red = surface("Red", (0.42, 0.028, 0.02), 0.1, 0.45, wear=0.45, dirt=0.5, wear_color=(0.5, 0.33, 0.26))
    p.white = surface("White", (0.62, 0.60, 0.55), 0.0, 0.55, edge=0, wear=0.35, dirt=0.4, wear_color=(0.25, 0.23, 0.2), wear_metal=0.2)
    return p


def lamp(name, color):
    return surface(name, color, 0, 0.3, wear=0, dirt=0, scratches=0, grain=0, variation=0, emit=color)


# ------------------------------------------------------------------------------------------------ 1
def generator():
    reset(1.2); p = palette()
    # skid: legs, rails, deck
    for x in (-0.72, 0.72):
        for y in (-0.36, 0.36):
            box((0.21, 0.21, 0.2), (x, y, 0.12), p.gun, 0.014, taper=(0.82, 0.82)); box((0.23, 0.23, 0.04), (x, y, 0.02), p.gun, 0.008)
            bolts([(x + s * 0.045, y + (-0.102 if y < 0 else 0.102), 0.13) for s in (-1, 1)], p.bolt, "-y" if y < 0 else "+y", 0.013)
    for y in (-0.41, 0.41):
        box((1.74, 0.09, 0.10), (0, y, 0.265), p.gun, 0.01)
        bolts([(x, y * 1.115, 0.265) for x in (-0.8, -0.45, -0.1, 0.25, 0.6, 0.82)], p.bolt, "-y" if y < 0 else "+y", 0.014)
    for x in (-0.825, 0.825):
        box((0.09, 0.80, 0.10), (x, 0, 0.265), p.gun, 0.01)
    box((1.60, 0.76, 0.03), (0, 0, 0.29), p.dark, 0.004)
    for y in (-0.41, 0.41):        # braces between the legs
        for s in (-1, 1):
            hull([(s * x, y + b, z) for b in (-0.025, 0.025) for x, z in ((0.64, 0.06), (0.64, 0.12), (0.40, 0.23), (0.30, 0.23))], p.gun, 0.006)
    # radiator housing (yellow) with the grille on the -X end
    prof = [(-0.45, 0), (0.45, 0), (0.45, 0.72), (0.30, 0.92), (-0.30, 0.92), (-0.45, 0.72)]
    prism(prof, 0.40, (-0.62, 0, 0.315), p.yellow, 0.022, (0, 0, PI / 2), 3)
    prism([(x * 0.90, 0.045 + z * 0.90) for x, z in prof], 0.05, (-0.40, 0, 0.315), p.dark, 0.006, (0, 0, PI / 2))
    frame((-0.832, 0, 0.70), 0.70, 0.56, 0.055, 0.05, p.gun, 0.008, (0, 0, -PI / 2))
    louvers((-0.822, 0, 0.70), 0.60, 0.46, 7, p.gun, p.black, "-x", 0.055, 32)
    bolts([(-0.86, y, z) for y in (-0.322, 0.322) for z in (0.45, 0.70, 0.95)], p.bolt, "-x", 0.016)
    bolts([(-0.825, y, z) for y, z in ((-0.40, 0.40), (0.40, 0.40), (-0.27, 1.12), (0.27, 1.12), (-0.40, 0.98), (0.40, 0.98))], p.bolt, "-x", 0.024, 0.016)
    bolts([(x, -0.455, z) for x in (-0.77, -0.47) for z in (0.40, 0.68, 0.97)], p.bolt, "-y", 0.024, 0.016)
    bolts([(x, 0.455, z) for x in (-0.77, -0.47) for z in (0.40, 0.68, 0.97)], p.bolt, "+y", 0.024, 0.016)
    cyl(0.055, 0.05, (-0.62, 0.12, 1.25), p.gun, verts=8, bev=0.006); cyl(0.035, 0.03, (-0.62, 0.12, 1.285), p.bolt, verts=6)
    # engine block with ribs, heads, filters and hoses
    box((0.62, 0.50, 0.40), (-0.07, 0.04, 0.52), p.gun, 0.02)
    box((0.54, 0.36, 0.22), (-0.07, 0.06, 0.82), p.dark, 0.02)
    box((0.58, 0.40, 0.035), (-0.07, 0.06, 0.715), p.steel, 0.006)
    for i in range(7):
        box((0.028, 0.42, 0.14), (-0.31 + i * 0.08, 0.06, 0.90), p.gun, 0.004)
    box((0.60, 0.24, 0.07), (-0.07, 0.07, 1.00), p.gun, 0.016); bolts([(x, 0.07, 1.04) for x in (-0.31, -0.07, 0.17)], p.bolt, "+z", 0.018)
    box((0.30, 0.10, 0.26), (0.0, -0.25, 0.50), p.dark, 0.014); frame((0.0, -0.305, 0.50), 0.30, 0.26, 0.035, 0.02, p.gun, 0.004)
    bolts([(x, -0.32, z) for x in (-0.13, 0.13) for z in (0.39, 0.61)], p.bolt, "-y", 0.011)
    lathe([(0, -0.15), (0.075, -0.15), (0.085, -0.135), (0.085, -0.05), (0.095, -0.045), (0.095, -0.015), (0.085, -0.01), (0.085, 0.10), (0.06, 0.13), (0.03, 0.15), (0, 0.15)], (0.05, -0.28, 0.80), p.steel, "x", 28)
    tube([(-0.10, -0.28, 0.80), (-0.23, -0.28, 0.80), (-0.23, -0.28, 0.42), (-0.23, -0.12, 0.40)], 0.052, p.gun, 14, 0.09)
    tube([(0.18, -0.28, 0.80), (0.235, -0.28, 0.80), (0.235, -0.28, 0.46), (0.235, -0.10, 0.44)], 0.044, p.gun, 14, 0.07)
    for q in ((-0.23, -0.28, 0.66), (-0.23, -0.28, 0.52), (0.235, -0.28, 0.62)):
        cyl(0.062 if q[0] < 0 else 0.054, 0.035, q, p.steel, verts=24)
    cyl(0.085, 0.09, (-0.26, 0.31, 0.55), p.gun, "y", 28); cyl(0.05, 0.12, (-0.26, 0.32, 0.55), p.steel, "y", 20)
    cyl(0.055, 0.22, (0.14, 0.34, 0.50), p.yellow, "z", 24, 0.008); cyl(0.03, 0.05, (0.14, 0.34, 0.63), p.gun, verts=16)
    tube([(-0.2, 0.30, 0.82), (-0.2, 0.36, 0.82), (0.14, 0.36, 0.82), (0.14, 0.34, 0.64)], 0.016, p.black, 10, 0.05)
    tube([(-0.38, -0.20, 0.36), (0.05, -0.36, 0.34), (0.30, -0.30, 0.36)], 0.014, p.black, 10, 0.08)
    for x in (-0.05, 0.05):
        cyl(0.018, 0.05, (x, -0.33, 0.345), surface("Brass", (0.55, 0.36, 0.10), 1.0, 0.35, wear=0.2, dirt=0.5), verts=8)
    # control cabinet
    box((0.54, 0.84, 0.90), (0.57, 0, 0.765), p.dark, 0.022, seg=3)
    box((0.58, 0.88, 0.05), (0.57, 0, 0.335), p.gun, 0.008)
    box((0.58, 0.88, 0.04), (0.57, 0, 1.225), p.gun, 0.01)
    box((0.44, 0.60, 0.05), (0.57, 0.10, 1.262), p.yellow, 0.014); bolts([(x, y, 1.288) for x in (0.39, 0.75) for y in (-0.14, 0.34)], p.bolt, "+z", 0.015)
    box((0.44, 0.02, 0.74), (0.57, -0.425, 0.79), p.gun, 0.008)
    box((0.38, 0.012, 0.34), (0.57, -0.438, 0.96), p.dark, 0.004); box((0.38, 0.012, 0.28), (0.57, -0.438, 0.60), p.dark, 0.004)
    bolts([(x, -0.44, z) for x in (0.367, 0.773) for z in (0.44, 0.79, 1.14)], p.bolt, "-y", 0.017)
    face = surface("Dial", (0.72, 0.69, 0.60), 0, 0.4, wear=0, dirt=0.35, scratches=0)
    for x in (0.475, 0.665):
        z = 1.03
        cyl(0.078, 0.035, (x, -0.452, z), p.steel, "y", 32, 0.006); cyl(0.062, 0.006, (x, -0.470, z), face, "y", 32, 0)
        for k in range(9):
            a = R(-120 + 30 * k); box((0.004, 0.004, 0.014), (x + 0.05 * math.sin(a), -0.474, z + 0.05 * math.cos(a)), p.black, 0, (0, a, 0))
        a = R(38 if x < 0.57 else 52); box((0.006, 0.005, 0.052), (x + 0.018 * math.sin(a), -0.476, z + 0.018 * math.cos(a)), p.red, 0, (0, a, 0))
        cyl(0.009, 0.01, (x, -0.476, z), p.black, "y", 12, 0.002)
    cyl(0.045, 0.03, (0.57, -0.45, 0.865), p.steel, "y", 28, 0.005)            # socket of the status lamp (the lamp is a component)
    for x, m in ((0.50, p.steel), (0.64, p.red)):
        box((0.10, 0.02, 0.10), (x, -0.448, 0.62), p.gun, 0.006); box((0.068, 0.03, 0.068), (x, -0.462, 0.62), m, 0.008)
    louvers((0.845, 0, 0.78), 0.50, 0.40, 6, p.gun, p.black, "+x", 0.035, 32); frame((0.848, 0, 0.78), 0.58, 0.48, 0.045, 0.03, p.gun, 0.006, (0, 0, PI / 2))
    louvers((0.57, 0.425, 0.78), 0.34, 0.40, 6, p.gun, p.black, "+y", 0.03, 32)
    # muffler and exhaust stack
    q = 0.138
    lathe([(0, -0.32), (0.06, -0.32), (q - 0.015, -0.29), (q, -0.27), (q, -0.20), (q + 0.010, -0.195), (q + 0.010, -0.145), (q, -0.14), (q, 0.14), (q + 0.010, 0.145), (q + 0.010, 0.195), (q, 0.20), (q, 0.27), (q - 0.015, 0.29), (0.06, 0.32), (0, 0.32)],
          (0.02, 0.12, 1.31), p.gun, "x", 40)
    for x in (-0.15, 0.19):
        box((0.055, 0.035, 0.05), (x, -0.03, 1.31), p.steel, 0.006); bolt((x, -0.05, 1.31), p.bolt, "-y", 0.014)
    tube([(-0.28, 0.12, 1.31), (-0.42, 0.12, 1.31), (-0.42, 0.12, 1.02), (-0.30, 0.12, 0.98)], 0.058, p.gun, 16, 0.11)
    tube([(0.32, 0.12, 1.31), (0.50, 0.12, 1.32), (0.50, 0.12, 1.56), (0.62, 0.12, 1.60)], 0.055, p.gun, 16, 0.10)
    cyl(0.070, 0.035, (0.36, 0.12, 1.312), p.steel, "x", 28); cyl(0.072, 0.035, (-0.325, 0.12, 1.31), p.steel, "x", 28); cyl(0.062, 0.03, (0.50, 0.12, 1.43), p.steel, "z", 28)
    cyl(0.044, 0.01, (0.622, 0.12, 1.601), p.black, rot=(0, R(72), 0), verts=20, bev=0)
    for x in (-0.13, 0.17):
        box((0.035, 0.05, 0.16), (x, 0.12, 1.12), p.steel, 0.005)
    finish("SM_Generator", 2048, glow=False, view=(-38, 20), sizes={"N": 2048, "ORM": 1024})


# ------------------------------------------------------------------------------------------------ 2
def fuse():
    reset(0.35); p = palette()
    copper = surface("Copper", (0.45, 0.20, 0.075), 1.0, 0.34, wear=0.2, dirt=0.4, scratches=0)
    core = surface("Core", (1.0, 0.42, 0.03), 0, 0.4, wear=0, dirt=0, scratches=0, grain=0, emit=(1.0, 0.32, 0.015), variation=0)
    gl = glass()
    for z0, d in ((0.036, -1), (0.304, 1)):
        cyl(0.075, 0.102, (0, 0, z0), p.gun, verts=8, bev=0.010, seg=2)
        cyl(0.060, 0.012, (0, 0, z0 - d * 0.055), p.steel, verts=32, bev=0.002)
        cyl(0.036, 0.030, (0, 0, z0 - d * 0.070), copper, verts=28, bev=0.003); cyl(0.027, 0.02, (0, 0, z0 - d * 0.090), copper, verts=24, bev=0.003)
        for i in range(8):
            a = 2 * PI * i / 8; q = 0.075 * math.cos(PI / 8)
            cyl(0.0075, 0.006, (q * math.cos(a), q * math.sin(a), z0), p.bolt, rot=(0, PI / 2, a), verts=10, bev=0.002, seg=1)
        bolts([(0.05 * math.cos(2 * PI * (i + .5) / 4), 0.05 * math.sin(2 * PI * (i + .5) / 4), z0 + d * 0.053) for i in range(4)], p.bolt, "+z" if d > 0 else "-z", 0.0075, 0.006, 10)
    cyl(0.0155, 0.115, (0, 0, 0.17), core, verts=20, bev=0.003)
    for i in range(3):
        a = 2 * PI * i / 3; cyl(0.0035, 0.17, (0.046 * math.cos(a), 0.046 * math.sin(a), 0.17), p.steel, verts=8, bev=0)
    lathe([(0.053, 0.088), (0.053, 0.252)], (0, 0, 0), gl, verts=40)
    finish("SM_Fuse", 512, extra=(gl,), view=(30, 12))


# ------------------------------------------------------------------------------------------------ 3
def lever_box():
    reset(0.8); p = palette()
    box((0.40, 0.34, 0.03), (0, 0, 0.015), p.gun, 0.008); bolts([(x, y, 0.034) for x in (-0.16, 0.16) for y in (-0.13, 0.13)], p.bolt, "+z", 0.02, 0.016)
    box((0.13, 0.11, 0.86), (0, 0.02, 0.46), p.dark, 0.012); box((0.20, 0.18, 0.06), (0, 0.02, 0.06), p.gun, 0.012, taper=(0.75, 0.75))
    for x in (-0.10, 0.10):
        prism([(0, 0), (0.09, 0), (0, 0.16)] if x > 0 else [(0, 0), (0, 0.16), (-0.09, 0)], 0.02, (0.06 if x > 0 else -0.06, 0.02, 0.03), p.gun, 0.003)
    tube([(0.05, 0.09, 0.03), (0.05, 0.09, 0.80), (0.05, 0.05, 0.92)], 0.018, p.black, 10, 0.05)
    for z in (0.25, 0.55):
        box((0.06, 0.03, 0.03), (0.05, 0.085, z), p.steel, 0.004)
    # plate
    prism(chamfer(0.58, 0.66, 0.055), 0.12, (0, 0.0, 1.17), p.dark, 0.016, seg=3)
    prism(chamfer(0.50, 0.58, 0.045), 0.03, (0, 0.068, 1.17), p.gun, 0.006)
    bolts([(x, -0.066, z) for x in (-0.225, 0.225) for z in (0.915, 1.425)], p.bolt, "-y", 0.036, 0.030)
    cy = [(x, -0.061, z) for x in (-0.225, 0.225) for z in (0.915, 1.425)]
    for c in cy:
        cyl(0.047, 0.008, c, p.gun, "y", 24, 0.002)
    prism([(-0.25, -0.05), (0.25, -0.05), (0.25, 0.05), (-0.25, 0.05)], 0.008, (0, -0.062, 0.945), p.hazard(0.13), 0.001)
    # lever bracket: two cheeks, base, axle, drum
    cheek = [(0.0, -0.17), (-0.07, -0.17), (-0.150, -0.09), (-0.150, 0.07), (-0.085, 0.17), (0.0, 0.17)]
    for x in (-0.110, 0.110):
        prism(cheek, 0.050, (x, -0.055, 1.215), p.steel, 0.008, (0, 0, PI / 2), 2)
    box((0.33, 0.03, 0.38), (0, -0.062, 1.215), p.gun, 0.01); box((0.18, 0.08, 0.045), (0, -0.100, 1.075), p.steel, 0.008)
    cyl(0.056, 0.18, (0, -0.125, 1.215), p.gun, "x", 28, 0.004); cyl(0.028, 0.31, (0, -0.125, 1.215), p.steel, "x", 20, 0.004)
    for s in (-1, 1):
        bolt((s * 0.155, -0.125, 1.215), p.bolt, "+x" if s > 0 else "-x", 0.034, 0.028)
    for i in range(3):
        cyl(0.060, 0.008, (-0.045 + i * 0.045, -0.125, 1.215), p.steel, "x", 28, 0.001)
    cyl(0.036, 0.03, (0.222, -0.07, 1.22), p.steel, "y", 28, 0.005)             # socket of the status lamp
    finish("SM_LeverBox", 1024, glow=False, view=(-28, 14))


def lever_handle():
    """moving part of the lever, the origin is the axle"""
    reset(0.5); p = palette()
    cyl(0.064, 0.085, (0, 0, 0), p.steel, "x", 28, 0.005)
    hull([(sx * w, sy * d, z) for sx in (-1, 1) for sy in (-1, 1) for w, d, z in ((0.036, 0.022, 0.02), (0.030, 0.018, 0.27))], p.steel, 0.005)
    prism(chamfer(0.250, 0.105, 0.028), 0.100, (0, 0, 0.305), p.red, 0.010, seg=3)
    finish("SM_LeverHandle", 512, glow=False, view=(-28, 14))


# ------------------------------------------------------------------------------------------------ 4
def screen_picture():
    def draw(a):
        h, w, _ = a.shape; y, x = np.mgrid[0:h, 0:w]; u, v = x / w, y / h
        cy = np.array((0.02, 0.75, 0.85)); a[:] = np.array((0.002, 0.03, 0.04))
        def rect(x0, x1, y0, y1, c=1.0):
            a[(u > x0) & (u < x1) & (v > y0) & (v < y1)] = cy * c
        def ring(x0, x1, y0, y1, t=0.008):
            rect(x0, x1, y0, y1); a[(u > x0 + t) & (u < x1 - t) & (v > y0 + t * 1.4) & (v < y1 - t * 1.4)] = np.array((0.002, 0.045, 0.06))
        ring(0.07, 0.68, 0.36, 0.90)
        for g in np.linspace(0.07, 0.68, 9)[1:-1]:
            rect(g - 0.0015, g + 0.0015, 0.38, 0.885, 0.18)
        for g in np.linspace(0.36, 0.90, 6)[1:-1]:
            rect(0.08, 0.67, g - 0.002, g + 0.002, 0.18)
        px = np.array([0.08, 0.17, 0.22, 0.27, 0.31, 0.36, 0.41, 0.46, 0.50, 0.55, 0.60, 0.67]); py = np.array([0.50, 0.52, 0.66, 0.47, 0.74, 0.55, 0.80, 0.46, 0.68, 0.52, 0.60, 0.54])
        line = np.interp(u, px, py); slope = np.abs(np.gradient(line, axis=1)) * w
        a[(np.abs(v - line) < 0.012 * np.sqrt(1 + (slope * 0.8) ** 2)) & (u > 0.08) & (u < 0.67)] = cy * 1.25
        for i in range(8):
            rect(0.74, 0.74 + (0.19, 0.15, 0.19, 0.11, 0.17, 0.19, 0.13, 0.16)[i], 0.86 - i * 0.068, 0.895 - i * 0.068, 0.9 if i % 3 else 1.2)
        rect(0.07, 0.62, 0.24, 0.29); rect(0.07, 0.24, 0.13, 0.18); rect(0.28, 0.42, 0.13, 0.18, 0.6); rect(0.74, 0.93, 0.13, 0.29, 0.35)
        a *= (0.86 + 0.14 * (np.sin(v * h * PI / 2) > 0))[..., None]
    return picture("T_Screen", 512, 340, draw)


def console():
    reset(1.0); p = palette()
    img = screen_picture()
    img.filepath_raw = f"{TEX}/T_Screen_E.png"; img.file_format = "PNG"; img.save()
    # foot
    hull([(sx * x, sy * y, z) for sx in (-1, 1) for sy in (-1, 1) for x, y, z in ((0.33, 0.24, 0), (0.25, 0.31, 0), (0.33, 0.24, 0.07), (0.25, 0.31, 0.07), (0.21, 0.19, 0.16))], p.dark, 0.012)
    box((0.36, 0.32, 0.03), (0, 0, 0.17), p.gun, 0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bolt((sx * 0.225, sy * 0.20, 0.125), p.bolt, "+z", 0.030, 0.06)
    for x in (-0.15, 0.15):
        box((0.08, 0.02, 0.11), (x, -0.247, 0.108), surface("Sticker", (0.72, 0.36, 0.022), 0.1, 0.5, edge=0, wear=0.45, dirt=0.4, wear_color=(0.15, 0.13, 0.11)), 0.002, (R(-53), 0, 0))
    # column
    box((0.24, 0.22, 0.66), (0, 0, 0.50), p.dark, 0.014)
    for s in (-1, 1):
        box((0.05, 0.25, 0.64), (s * 0.11, 0, 0.50), p.gun, 0.010)
    box((0.13, 0.012, 0.44), (0, -0.112, 0.50), p.gun, 0.004); bolts([(x, -0.12, z) for x in (-0.05, 0.05) for z in (0.31, 0.69)], p.bolt, "-y", 0.010)
    tube([(0.06, 0.11, 0.18), (0.06, 0.15, 0.24), (0.06, 0.15, 0.74), (0.06, 0.11, 0.84)], 0.02, p.black, 10, 0.05)
    # body: side profile in (y, z), extruded along x
    prof = [(-0.42, 0.80), (-0.42, 0.875), (-0.12, 0.985), (-0.035, 1.37), (0.02, 1.425), (0.20, 1.425), (0.30, 1.33), (0.30, 1.02), (0.16, 0.80)]
    prism(prof, 0.70, (0, 0, 0), p.dark, 0.016, (0, 0, PI / 2), 3)
    c = (0.03, 1.10)
    for s in (-1, 1):      # heavier side frames
        prism([(c[0] + (y - c[0]) * 1.035, c[1] + (z - c[1]) * 1.035) for y, z in prof], 0.055, (s * 0.365, 0, 0), p.gun, 0.012, (0, 0, PI / 2), 2)
        f = "+x" if s > 0 else "-x"
        louvers((s * 0.394, 0.14, 1.20), 0.20, 0.24, 6, p.gun, p.black, f, 0.02, 32)
        bolts([(s * 0.395, y, z) for y, z in ((-0.36, 0.84), (0.25, 1.36), (0.02, 1.38), (0.25, 1.03), (-0.06, 1.0), (0.12, 0.85))], p.bolt, f, 0.012)
    louvers((0, 0.302, 1.17), 0.46, 0.22, 5, p.gun, p.black, "+y", 0.02, 32)
    # monitor, built upright and then leaned back
    scr = picture_mat("Screen", img)
    with group() as g:
        frame((0, -0.012, 0), 0.62, 0.37, 0.05, 0.04, p.gun, 0.010); box((0.54, 0.01, 0.29), (0, 0.004, 0), p.black, 0)
        frame((0, -0.018, 0), 0.535, 0.285, 0.014, 0.03, p.black, 0.003)
        bolts([(x, -0.034, z) for x in (-0.285, 0.285) for z in (-0.16, 0.16)], p.bolt, "-y", 0.009, 0.006)
    move(g.objs, (0, -0.082, 1.182), (R(-12.4), 0, 0))
    s = mesh("screen", [(-0.258, 0, -0.133), (0.258, 0, -0.133), (0.258, 0, 0.133), (-0.258, 0, 0.133)], [(0, 1, 2, 3)], scr, 0)
    move([s], (0, -0.091, 1.180), (R(-12.4), 0, 0))
    # keyboard deck
    lean = math.atan2(0.11, 0.30)
    key = surface("Key", (0.36, 0.34, 0.30), 0, 0.6, wear=0.25, dirt=0.6, wear_color=(0.16, 0.15, 0.13), wear_metal=0.1)
    g1, r1 = lamp("KeyGreen", (0.15, 1.0, 0.05)), lamp("KeyRed", (1.0, 0.05, 0.02))
    with group() as g:
        box((0.44, 0.22, 0.012), (-0.085, 0, 0), p.black, 0.003); frame((-0.085, 0, 0.004), 0.46, 0.24, 0.012, 0.014, p.gun, 0.003, (PI / 2, 0, 0))
        for r in range(4):
            n = 10 if r else 7; x = -0.295
            for k in range(n):
                w = 0.0385 if not (r == 0 and k == 3) else 0.155
                box((w, 0.043, 0.022), (x + w / 2, -0.078 + r * 0.051, 0.012), key, 0.005, seg=1); x += w + 0.0035
        box((0.15, 0.22, 0.010), (0.235, 0, 0), p.gun, 0.004)
        for x in (0.205, 0.265):
            box((0.042, 0.05, 0.022), (x, 0.06, 0.010), g1, 0.005)
        box((0.11, 0.05, 0.024), (0.235, -0.005, 0.010), r1, 0.006); box((0.11, 0.045, 0.02), (0.235, -0.07, 0.008), p.red, 0.005)
    move(g.objs, (0, -0.275, 0.934), (lean, 0, 0))
    finish("SM_Console", 1024, extra=(scr,), view=(28, 14), sizes={"D": 2048, "N": 2048})


# ------------------------------------------------------------------------------------------------ 5
def crate():
    reset(1.0); p = palette(); w = 0.49
    box((0.94, 0.94, 0.60), (0, 0, 0.36), p.dark, 0.02, seg=3)
    box((0.985, 0.985, 0.07), (0, 0, 0.085), p.dark, 0.014); box((0.985, 0.985, 0.045), (0, 0, 0.655), p.dark, 0.012)
    prism([(-w, 0), (w, 0), (w, 0.20), (w - 0.09, 0.315), (-w + 0.09, 0.315), (-w, 0.20)], 0.985, (0, 0, 0.695), p.dark, 0.018, seg=3)
    box((0.95, 0.95, 0.03), (0, 0, 0.685), p.black, 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            corner((sx * 0.515, sy * 0.515, 0.03), (sx, sy, -1), 0.17, 0.075, p.steel, p.bolt, 0.010, 0.027)
            corner((sx * 0.515, sy * 0.515, 1.00), (sx, sy, 1), 0.17, 0.095, p.steel, p.bolt, 0.010, 0.027)
            box((0.17, 0.17, 0.05), (sx * 0.40, sy * 0.40, 0.025), p.gun, 0.008)
    for x in (-0.22, 0.22):      # straps over the lid
        for s in (-1, 1):
            box((0.14, 0.06, 0.25), (x, s * 0.492, 0.80), p.dark, 0.010); bolt((x, s * 0.522, 0.90), p.bolt, "-y" if s < 0 else "+y", 0.018)
        box((0.14, 0.98, 0.05), (x, 0, 1.007), p.dark, 0.012); bolts([(x, y, 1.028) for y in (-0.40, 0.0, 0.40)], p.bolt, "+z", 0.027, 0.018)
    for s, f in ((-1, "-y"), (1, "+y")):
        Y = s * 0.47
        frame((0, Y, 0.375), 0.68, 0.46, 0.05, 0.045, p.dark, 0.010)
        bolts([(x, Y + s * 0.024, z) for x in (-0.315, 0.315) for z in (0.17, 0.375, 0.58)], p.bolt, f, 0.018)
        for x in (-0.20, 0.20):
            box((0.012, 0.03, 0.07), (x, s * 0.49, 0.085), p.black, 0)
        for x in (-0.22, 0.22):      # latches in front, hinges behind
            if s < 0:
                box((0.17, 0.035, 0.15), (x, -0.505, 0.665), p.steel, 0.008); bolts([(x + d, -0.525, z) for d in (-0.066, 0.066) for z in (0.61, 0.72)], p.bolt, f, 0.011)
                tube([(x - 0.040, -0.54, 0.60), (x - 0.040, -0.55, 0.725), (x + 0.040, -0.55, 0.725), (x + 0.040, -0.54, 0.60)], 0.010, p.bolt, 8, 0.02)
                box((0.095, 0.025, 0.19), (x, -0.548, 0.545), p.steel, 0.008, (R(5), 0, 0)); box((0.105, 0.035, 0.03), (x, -0.560, 0.455), p.steel, 0.008, (R(18), 0, 0))
            else:
                box((0.17, 0.03, 0.16), (x, 0.502, 0.67), p.steel, 0.008); cyl(0.024, 0.18, (x, 0.518, 0.685), p.bolt, "x", 18, 0.004)
    for s, f in ((-1, "-x"), (1, "+x")):
        frame((s * 0.47, 0, 0.375), 0.68, 0.46, 0.05, 0.045, p.dark, 0.010, (0, 0, PI / 2)); louvers((s * 0.474, 0, 0.375), 0.54, 0.33, 5, p.gun, p.black, f, 0.045, 32)
        bolts([(s * 0.494, y, z) for y in (-0.315, 0.315) for z in (0.17, 0.375, 0.58)], p.bolt, f, 0.018)
        tube([(s * 0.50, -0.12, 0.80), (s * 0.55, -0.11, 0.80), (s * 0.55, 0.11, 0.80), (s * 0.50, 0.12, 0.80)], 0.014, p.steel, 10, 0.03)
        for y in (-0.12, 0.12):
            box((0.02, 0.06, 0.07), (s * 0.496, y, 0.80), p.steel, 0.005)
    finish("SM_Crate", 2048, glow=False, view=(30, 22), sizes={"ORM": 1024})


# ------------------------------------------------------------------------------------------------ 6
def barrel():
    reset(0.8); p = palette()
    paint = surface("BarrelRed", (0.27, 0.024, 0.016), 0.1, 0.5, wear=0.7, dirt=0.85, wear_color=(0.20, 0.185, 0.17), rust=0.62, edge=0.024, patch=0.75)
    top = surface("BarrelTop", (0.10, 0.09, 0.085), 0.5, 0.6, wear=0.5, dirt=0.8, wear_color=(0.33, 0.06, 0.04), rust=0.6)
    r = 0.29
    pr = [(0, 0.012), (0.27, 0.012), (0.285, 0.0), (0.305, 0.003), (0.312, 0.02), (0.305, 0.045), (r, 0.055)]
    for z in (0.31, 0.60):
        pr += [(r, z - 0.035), (0.309, z - 0.026), (0.315, z - 0.012), (0.315, z + 0.012), (0.309, z + 0.026), (r, z + 0.035)]
    pr += [(r, 0.855), (0.305, 0.865), (0.312, 0.89), (0.305, 0.912), (0.288, 0.916), (0.276, 0.905), (0.272, 0.872)]
    lathe(pr, (0, 0, 0), paint, verts=64)
    lathe([(0.273, 0.878), (0.25, 0.872), (0.18, 0.872), (0.17, 0.878), (0, 0.878)], (0, 0, 0), top, verts=48)
    at = lambda a, q, z: (q * math.sin(a), -q * math.cos(a), z)
    for z in (0.31, 0.60):
        for i in range(8):
            a = R(22.5 + 45 * i); cyl(0.016, 0.016, at(a, 0.317, z), p.bolt, rot=(PI / 2, 0, a), verts=6, bev=0.003, seg=1)
    seam = R(18)
    for z0, z1 in ((0.065, 0.27), (0.35, 0.56), (0.64, 0.85)):       # riveted seam
        box((0.006, 0.010, z1 - z0), at(seam - 0.05, 0.2905, (z0 + z1) / 2), p.black, 0, (0, 0, seam - 0.05))
        for z in (z0 + 0.035, z1 - 0.035):
            cyl(0.012, 0.010, at(seam, 0.293, z), p.bolt, rot=(PI / 2, 0, seam), verts=10, bev=0.003, seg=1)
    cyl(0.062, 0.018, (0.12, -0.10, 0.883), p.gun, verts=32, bev=0.004); cyl(0.052, 0.045, (0.12, -0.10, 0.905), p.steel, verts=8, bev=0.006); cyl(0.036, 0.008, (0.12, -0.10, 0.929), paint, verts=20)
    cyl(0.030, 0.022, (-0.14, 0.12, 0.888), p.steel, verts=8, bev=0.004)
    for a in (35, 150, 215, 290):
        cyl(0.014, 0.010, at(R(a), 0.215, 0.878), p.bolt, verts=10, bev=0.003)
    finish("SM_Barrel", 1024, glow=False, view=(20, 24), sizes={"D": 2048})


# ------------------------------------------------------------------------------------------------ 7
def server_rack():
    reset(1.4); p = palette()
    gl, ga, gc = lamp("LedGreen", (0.12, 1.0, 0.10)), lamp("LedAmber", (1.0, 0.45, 0.03)), lamp("LedCyan", (0.05, 0.6, 1.0))
    with group() as g:
        W, D, H = 0.98, 0.58, 2.06
        for x in (-0.42, 0.42):
            for y in (-0.22, 0.22):
                box((0.11, 0.11, 0.06), (x, y, 0.03), p.gun, 0.010)
        box((W, D, 0.12), (0, 0, 0.12), p.dark, 0.016); box((W, D, 0.12), (0, 0, H - 0.02), p.dark, 0.020, seg=3)
        for s in (-1, 1):
            box((0.05, D - 0.02, H - 0.2), (s * (W / 2 - 0.048), 0, H / 2 + 0.05), p.dark, 0.010)
            box((0.085, 0.05, H - 0.22), (s * (W / 2 - 0.045), -D / 2 + 0.022, H / 2 + 0.05), p.gun, 0.010)
            f = "+x" if s > 0 else "-x"
            for z in (0.62, 1.62):
                louvers((s * (W / 2 - 0.020), 0.03, z), 0.36, 0.34, 7, p.gun, p.black, f, 0.02, 32)
            box((0.030, 0.44, 0.34), (s * (W / 2 - 0.026), 0.03, 1.12), p.gun, 0.004)
            bolts([(s * (W / 2 - 0.020), y, z) for y in (-0.22, 0.24) for z in (0.24, 0.90, 1.34, 1.94)], p.bolt, f, 0.014)
            bolts([(s * (W / 2 - 0.045), -D / 2 - 0.006, 0.30 + i * 0.226) for i in range(8)], p.bolt, "-y", 0.011)
        box((W - 0.06, 0.02, H - 0.2), (0, D / 2 - 0.03, H / 2 + 0.05), p.dark, 0.004)
        for z in (0.55, 1.15, 1.75):
            louvers((0, D / 2 - 0.018, z), 0.70, 0.40, 8, p.gun, p.black, "+y", 0.02, 32)
        box((W - 0.12, 0.02, H - 0.24), (0, -D / 2 + 0.17, H / 2 + 0.05), p.black, 0)
        box((0.40, 0.012, 0.05), (0, -D / 2 - 0.003, H - 0.02), p.gun, 0.004); bolts([(x, -D / 2 - 0.006, H - 0.02) for x in (-0.42, -0.24, 0.24, 0.42)], p.bolt, "-y", 0.013)
        for sx in (-1, 1):
            for sy in (-1, 1):
                corner((sx * 0.502, sy * 0.302, 0.055), (sx, sy, -1), 0.15, 0.06, p.steel, p.bolt, 0.008, 0.020); corner((sx * 0.502, sy * 0.302, 2.112), (sx, sy, 1), 0.15, 0.08, p.steel, p.bolt, 0.008, 0.020)
        n = 8; y0 = -D / 2 + 0.045; uw = 0.80
        for i in range(n):
            z = 0.305 + i * 0.226; h = 0.196
            box((uw, 0.20, h), (0, y0 + 0.10, z), p.gun if i % 3 else p.dark, 0.008)
            for s in (-1, 1):
                tube([(s * 0.372, y0 + 0.01, z - 0.06), (s * 0.372, y0 - 0.034, z - 0.06), (s * 0.372, y0 - 0.034, z + 0.06), (s * 0.372, y0 + 0.01, z + 0.06)], 0.007, p.steel, 8, 0.015)
            if i in (2, 5):          # storage: rows of drive trays
                for k in range(9):
                    x = -0.315 + k * 0.058
                    box((0.050, 0.016, 0.165), (x, y0 - 0.004, z), p.dark, 0.004); box((0.034, 0.010, 0.05), (x, y0 - 0.012, z - 0.045), p.steel, 0.003)
                    box((0.012, 0.006, 0.012), (x, y0 - 0.013, z + 0.062), (gl, gl, ga)[(k * 2 + i) % 3], 0)
            else:                    # server: vent slots
                box((0.47, 0.010, 0.13), (-0.09, y0 - 0.002, z), p.black, 0.002)
                for k in range(12):
                    box((0.014, 0.018, 0.125), (-0.31 + k * 0.040, y0 - 0.005, z), p.gun, 0.003, seg=1)
                bolts([(x, y0 - 0.002, z + d) for x in (-0.342,) for d in (-0.075, 0.075)], p.bolt, "-y", 0.007, 0.006)
            for a in range(3):
                for b in range(2):
                    m = (gl, gl, ga, gc, gl, ga)[(a * 5 + b * 3 + i * 7) % 6]
                    box((0.030, 0.010, 0.026), (0.222 + a * 0.044, y0 - 0.003, z + 0.052 - b * 0.040), m, 0.002, seg=1)
            box((0.115, 0.010, 0.036), (0.268, y0 - 0.002, z - 0.05), p.black, 0.002)
            for k in range(3):
                box((0.028, 0.008, 0.022), (0.23 + k * 0.038, y0 - 0.005, z - 0.05), p.steel, 0.002, seg=1)
    move(g.objs, (0, 0, 0), (0, 0, -PI / 2))      # the level expects the front along -X
    finish("SM_ServerRack", 1024, view=(-60, 12), sizes={"D": 2048, "N": 2048})


# ------------------------------------------------------------------------------------------------ 8
def medkit():
    reset(0.38); p = palette()
    green = surface("Green", (0.022, 0.088, 0.036), 0.05, 0.48, wear=0.55, dirt=0.6, wear_color=(0.38, 0.27, 0.17), rust=0.1)
    W, D, H = 0.36, 0.16, 0.262
    prism(chamfer(W, H, 0.022), D, (0, 0, H / 2), green, 0.008, seg=3)
    for y in (-0.012, 0.012):                                    # seam between the two shells
        prism(chamfer(W + 0.006, H + 0.006, 0.024), 0.012, (0, y, H / 2), green, 0.003)
    prism(chamfer(W + 0.002, H + 0.002, 0.022), 0.012, (0, 0, H / 2), p.black, 0)
    for s in (-1, 1):
        prism(chamfer(0.268, 0.206, 0.020), 0.020, (0, s * 0.077, H / 2), green, 0.005, seg=2)
        f = "-y" if s < 0 else "+y"
        bolts([(x, s * 0.088, H / 2 + z) for x in (-0.112, 0.112) for z in (-0.080, 0.080)], p.bolt, f, 0.0085, 0.007, 10)
        box((0.050, 0.020, 0.148), (0, s * 0.0795, H / 2), p.white, 0.0012, seg=1); box((0.148, 0.020, 0.050), (0, s * 0.0793, H / 2), p.white, 0.0012, seg=1)
        for sx in (-1, 1):
            corner((sx * 0.186, s * 0.086, -0.003), (sx, s, -1), 0.062, 0.026, p.steel, p.bolt, 0.004, 0.0095); corner((sx * 0.186, s * 0.086, H + 0.004), (sx, s, 1), 0.062, 0.026, p.steel, p.bolt, 0.004, 0.0095)
    for z in (0.092, 0.172):                                     # hinges left, latch right
        box((0.040, 0.012, 0.040), (-0.158, -0.083, z), p.steel, 0.003); cyl(0.009, 0.046, (-0.170, -0.088, z), p.bolt, "z", 16, 0.002); bolts([(-0.148, -0.090, z + d) for d in (-0.011, 0.011)], p.bolt, "-y", 0.004, 0.004, 10)
    latch((0.150, -0.080, H / 2), 0.062, p.steel, p.bolt)
    handle(H, 0.175, 0.0125, 0.078, green, p.steel, p.bolt)
    finish("SM_Medkit", 1024, glow=False, view=(28, 18), sizes={"ORM": 512})


# ------------------------------------------------------------------------------------------------ 9
def ammo_box():
    reset(0.45); p = palette()
    ol = surface("Olive", (0.080, 0.088, 0.026), 0.1, 0.52, wear=0.6, dirt=0.65, wear_color=(0.36, 0.25, 0.14), rust=0.14)
    W, D, H = 0.42, 0.25, 0.222
    box((W, D, 0.160), (0, 0, 0.080), ol, 0.010, seg=3); box((W + 0.012, D + 0.012, 0.012), (0, 0, 0.158), ol, 0.003); box((W - 0.01, D - 0.01, 0.016), (0, 0, 0.166), p.black, 0)
    box((W + 0.016, D + 0.016, 0.052), (0, 0, 0.196), ol, 0.010, seg=3); box((W - 0.07, D - 0.06, 0.012), (0, 0, H + 0.002), ol, 0.004)
    for s in (-1, 1):
        for q in (-1, 1):
            corner((s * (W / 2 + 0.008), q * (D / 2 + 0.008), -0.002), (s, q, -1), 0.058, 0.024, p.steel, p.bolt, 0.004, 0.0095); corner((s * (W / 2 + 0.012), q * (D / 2 + 0.012), H + 0.005), (s, q, 1), 0.056, 0.022, p.steel, p.bolt, 0.004, 0.0095)
        frame((s * W / 2, 0, 0.088), 0.150, 0.100, 0.012, 0.012, ol, 0.004, (0, 0, PI / 2))
        frame((s * 0.118, -D / 2, 0.080), 0.105, 0.096, 0.010, 0.012, ol, 0.004); frame((s * 0.095, D / 2, 0.080), 0.150, 0.096, 0.010, 0.012, ol, 0.004)
    for x in (-0.11, 0.11):                                      # hinges behind
        box((0.060, 0.012, 0.050), (x, D / 2 + 0.006, 0.170), p.steel, 0.003); cyl(0.008, 0.064, (x, D / 2 + 0.013, 0.170), p.bolt, "x", 14, 0.002)
    latch((0, -D / 2 - 0.002, 0.152), 0.092, p.steel, p.bolt)
    handle(H + 0.006, 0.185, 0.0125, 0.070, ol, p.steel, p.bolt)
    finish("SM_AmmoBox", 1024, glow=False, view=(30, 22), sizes={"ORM": 512})


# ------------------------------------------------------------------------------------------------ 10
def ceiling_lamp():
    """origin = ceiling plane, the lamp hangs below it; slot 1 = tubes"""
    reset(0.8); p = palette()
    refl = surface("Reflector", (0.42, 0.40, 0.35), 0.1, 0.45, wear=0.0, dirt=0.6)
    tubes = lamp("Tubes", (1.0, 0.94, 0.82))
    prism([(-0.15, -0.105), (0.15, -0.105), (0.15, -0.050), (0.105, 0.0), (-0.105, 0.0), (-0.15, -0.050)], 1.18, (0, 0, 0), p.dark, 0.008, (0, 0, PI / 2), 2)
    for s in (-1, 1):
        prism([(-0.165, -0.130), (0.165, -0.130), (0.165, -0.050), (0.112, 0.0), (-0.112, 0.0), (-0.165, -0.050)], 0.085, (s * 0.585, 0, 0), p.steel, 0.010, (0, 0, PI / 2), 3)
        bolts([(s * 0.627, y, -0.075) for y in (-0.10, 0.10)], p.bolt, "+x" if s > 0 else "-x", 0.018, 0.014); bolts([(s * 0.585, y, -0.130) for y in (-0.135, 0.135)], p.bolt, "-z", 0.015, 0.012)
        f = "+y" if s > 0 else "-y"
        bolts([(x, s * 0.151, -0.078) for x in (-0.12, 0.12)], p.bolt, f, 0.014); bolts([(x, s * 0.165, -0.09) for x in (-0.585, 0.585)], p.bolt, f, 0.016)
        for x in (-0.36, 0.36):
            louvers((x, s * 0.151, -0.078), 0.16, 0.040, 3, p.gun, p.black, f, 0.012, 30); frame((x, s * 0.152, -0.078), 0.19, 0.052, 0.010, 0.014, p.gun, 0.003)
    box((1.10, 0.27, 0.010), (0, 0, -0.108), refl, 0); prism([(-0.030, 0), (0.030, 0), (0.0, -0.034)], 1.10, (0, 0, -0.110), refl, 0.002, (0, 0, PI / 2))
    for y in (-0.072, 0.072):
        cyl(0.028, 1.00, (0, y, -0.146), tubes, "x", 24, 0.004)
        for s in (-1, 1):
            cyl(0.033, 0.05, (s * 0.52, y, -0.146), p.steel, "x", 24, 0.004)
    for x in (-0.48, -0.24, 0.0, 0.24, 0.48):                    # wire guard
        tube([(x, -0.156, -0.105), (x, -0.150, -0.196), (x, 0.150, -0.196), (x, 0.156, -0.105)], 0.0075, p.gun, 10, 0.05)
        for s in (-1, 1):
            box((0.036, 0.020, 0.034), (x, s * 0.153, -0.112), p.steel, 0.004); bolt((x, s * 0.163, -0.112), p.bolt, "+y" if s > 0 else "-y", 0.008, 0.007)
    for y in (-0.128, 0.0, 0.128):
        tube([(-0.575, y, -0.128), (-0.545, y, -0.200), (0.545, y, -0.200), (0.575, y, -0.128)], 0.0075, p.gun, 10, 0.05)
    finish("SM_CeilingLamp", 1024, glow=False, extra=(tubes,), view=(35, -32), sizes={"ORM": 512})


ALL = dict(generator=generator, fuse=fuse, lever_box=lever_box, lever_handle=lever_handle, console=console, crate=crate, barrel=barrel,
           server_rack=server_rack, medkit=medkit, ammo_box=ammo_box, ceiling_lamp=ceiling_lamp)
if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for n in names or ALL:
        t0 = time.time(); ALL[n](); print("DONE", n, round(time.time() - t0, 1), "s", flush=True)
