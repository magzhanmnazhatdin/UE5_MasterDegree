"""Step 2 of the inventory icons: tiny software rasterizer (plain Python), shaded models on a transparent background.

usage: python icon_render.py   (reads Saved/icons/*.json, writes SourceAssets/Icons/T_Icon_*.png)
"""
import json, math, struct, zlib
from pathlib import Path
ROOT = Path("D:/Projects/UnrealProjects/UniProjects/Task0")
OUT = ROOT / "SourceAssets/Icons"; OUT.mkdir(parents=True, exist_ok=True)
SIZE, SS = 128, 3
# yaw around Z, pitch towards the viewer, roll in the picture plane (degrees); the viewer looks along +Y
VIEW = {"Axe": (90, 0, -35), "Pistol": (90, 0, 0), "Rifle": (90, 0, 28), "Medkit": (208, -18, 0), "AmmoBox": (32, -24, 0), "Fuse": (20, -14, 28)}
COLOR = {"M_PaintGreen": (70, 175, 105), "M_White": (255, 255, 255), "M_DarkMetal": (95, 100, 110), "M_Olive": (140, 150, 80),
         "M_HazardYellow": (255, 195, 40), "M_GlowAmber": (255, 175, 50), "M_Steel": (215, 220, 225)}


def rot(p, yaw, pitch, roll):
    x, y, z = p
    a, b, c = (math.radians(v) for v in (yaw, pitch, roll))
    x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    y, z = y * math.cos(b) + z * math.sin(b), -y * math.sin(b) + z * math.cos(b)
    x, z = x * math.cos(c) - z * math.sin(c), x * math.sin(c) + z * math.cos(c)
    return x, y, z


def png(path, w, h, rows):
    raw = b"".join(b"\0" + bytes(r) for r in rows)
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 9)) + ch(b"IEND", b""))


for name, view in VIEW.items():
    m = json.load(open(ROOT / f"Saved/icons/{name}.json"))
    v = [rot(p, *view) for p in m["v"]]
    x0, x1 = min(p[0] for p in v), max(p[0] for p in v)
    z0, z1 = min(p[2] for p in v), max(p[2] for p in v)
    n = SIZE * SS
    k = n * 0.86 / max(x1 - x0, z1 - z0)
    v = [((p[0] - (x0 + x1) / 2) * k + n / 2, p[1] * k, n / 2 - (p[2] - (z0 + z1) / 2) * k) for p in v]
    zb = [1e9] * (n * n); sh = [(0, 0, 0)] * (n * n)
    for (a, b, c), mid in zip(m["t"], m["m"]):
        col = COLOR.get(m["mats"][mid] if mid < len(m["mats"]) else "", (235, 238, 242))
        A, B, C = v[a], v[b], v[c]
        ux, uy, uz = (B[i] - A[i] for i in range(3)); wx, wy, wz = (C[i] - A[i] for i in range(3))
        nx, ny, nz = uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx
        ln = math.sqrt(nx * nx + ny * ny + nz * nz)
        det = ux * wz - uz * wx
        if ln < 1e-9 or abs(det) < 1e-9:
            continue
        up = nz / ln * (1 if ny * (1 if ny < 0 else -1) < 0 and ny < 0 else -1)  # normal turned towards the viewer
        s = 0.55 + 0.3 * abs(ny) / ln - 0.3 * up
        for py in range(max(0, int(min(A[2], B[2], C[2]))), min(n - 1, int(max(A[2], B[2], C[2])) + 1) + 1):
            for px in range(max(0, int(min(A[0], B[0], C[0]))), min(n - 1, int(max(A[0], B[0], C[0])) + 1) + 1):
                dx, dz = px + 0.5 - A[0], py + 0.5 - A[2]
                s1 = (dx * wz - dz * wx) / det; t1 = (ux * dz - uz * dx) / det
                if s1 < -1e-6 or t1 < -1e-6 or s1 + t1 > 1 + 1e-6:
                    continue
                d = A[1] + s1 * uy + t1 * wy
                i = py * n + px
                if d < zb[i]:
                    zb[i] = d; sh[i] = tuple(min(255.0, max(0.0, s * q)) for q in col)
    rows = []
    for y in range(SIZE):
        r = []
        for x in range(SIZE):
            c = 0; q = [0.0, 0.0, 0.0]
            for j in range(SS):
                for i in range(SS):
                    o = (y * SS + j) * n + x * SS + i
                    if zb[o] < 1e8:
                        c += 1; q = [q[e] + sh[o][e] for e in range(3)]
            r += [int(e / c) if c else 200 for e in q] + [int(255 * c / (SS * SS))]
        rows.append(r)
    png(OUT / f"T_Icon_{name}.png", SIZE, SIZE, rows)
    print(name, "ok")
