#!/usr/bin/env python3
"""
Preview renderer for the wire jig (pure Python + numpy, no external renderer).
Software z-buffer rasterizer with a shadow map, writes PNG with zlib.

Usage: python3 render_preview.py [output_dir]
Produces preview_hero.png (assembled jig with rods, accessories and a formed
wire) and preview_parts.png (every printable part laid out).
"""
import math
import os
import struct
import sys
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_jig as G  # noqa: E402


# ---------------------------------------------------------------- scene parts
def cyl(r, h, n=40):
    poly = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    return G.loft_convex(poly, [(0, 0.92), (0.15, 1), (h - 0.15, 1), (h, 0.92)])


def hull2d(pts):
    pts = sorted(set(pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def wire_band(circles, z0, height=1.2, thick=0.3):
    """Flat cloisonne wire standing on edge, wrapped tightly around circles (cx, cy, r)."""
    def loop(off):
        pts = []
        for cx, cy, r in circles:
            for k in range(72):
                a = 2 * math.pi * k / 72
                pts.append((round(cx + (r + off) * math.cos(a), 6), round(cy + (r + off) * math.sin(a), 6)))
        return hull2d(pts)
    inner, outer = loop(0.02), loop(0.02 + thick)
    c = G.poly_centroid(inner)
    m = G.Mesh()
    top = G.zipper(outer, inner, c)
    z1 = z0 + height
    for a, b, cc in top:
        m.tri((*a, z1), (*b, z1), (*cc, z1))
        m.tri((*a, z0), (*cc, z0), (*b, z0))
    for lp, sign in ((outer, 1), (inner, -1)):
        n = len(lp)
        for i in range(n):
            p, q = lp[i], lp[(i + 1) % n]
            if sign > 0:
                m.quad((*p, z0), (*q, z0), (*q, z1), (*p, z1))
            else:
                m.quad((*q, z0), (*p, z0), (*p, z1), (*q, z1))
    return m


# ---------------------------------------------------------------- rendering
def look_at(eye, target, up=(0, 0, 1)):
    eye, target, up = map(lambda v: np.array(v, float), (eye, target, up))
    f = target - eye; f /= np.linalg.norm(f)
    s = np.cross(f, up); s /= np.linalg.norm(s)
    u = np.cross(s, f)
    R = np.stack([s, u, -f])
    return R, eye


def raster(tri_xy, tri_z, W, H, cull=True):
    """tri_xy: (n,3,2) pixel coords, tri_z: (n,3) depth (smaller = nearer).
    Returns depth buffer and triangle-id buffer."""
    depth = np.full((H, W), np.inf)
    tid = np.full((H, W), -1, dtype=np.int64)
    x0 = np.floor(tri_xy[:, :, 0].min(1)).astype(int); x1 = np.ceil(tri_xy[:, :, 0].max(1)).astype(int)
    y0 = np.floor(tri_xy[:, :, 1].min(1)).astype(int); y1 = np.ceil(tri_xy[:, :, 1].max(1)).astype(int)
    a = tri_xy[:, 0]; b = tri_xy[:, 1]; c = tri_xy[:, 2]
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    ok = (x1 >= 0) & (x0 < W) & (y1 >= 0) & (y0 < H) & (np.abs(area) > 1e-12)
    if cull:
        ok &= area < 0          # screen y points down: CCW-in-world front faces have area < 0
    for i in np.nonzero(ok)[0]:
        xa, xb = max(x0[i], 0), min(x1[i], W - 1)
        ya, yb = max(y0[i], 0), min(y1[i], H - 1)
        if xa > xb or ya > yb:
            continue
        xs = np.arange(xa, xb + 1) + 0.5
        ys = np.arange(ya, yb + 1) + 0.5
        X, Y = np.meshgrid(xs, ys)
        A, B, C = a[i], b[i], c[i]
        ar = area[i]
        w0 = ((B[0] - X) * (C[1] - Y) - (B[1] - Y) * (C[0] - X)) / ar
        w1 = ((C[0] - X) * (A[1] - Y) - (C[1] - Y) * (A[0] - X)) / ar
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9)
        if not inside.any():
            continue
        z = w0 * tri_z[i, 0] + w1 * tri_z[i, 1] + w2 * tri_z[i, 2]
        sub = depth[ya:yb + 1, xa:xb + 1]
        upd = inside & (z < sub)
        sub[upd] = z[upd]
        tid[ya:yb + 1, xa:xb + 1][upd] = i
    return depth, tid


def render(objects, eye, target, W, H, fov=30, light=(0.35, -0.75, 0.95), ss=2,
           ground=True, bg_top=(240, 241, 243), bg_bot=(240, 241, 243)):
    # gather triangles
    tris, cols, spec = [], [], []
    for V, F, col, sp in objects:
        t = V[F]
        tris.append(t); cols.append(np.repeat([col], len(F), 0)); spec.append(np.full(len(F), sp))
    allV = np.concatenate([t.reshape(-1, 3) for t in tris])
    lo, hi = allV.min(0), allV.max(0)
    if ground:
        pad = 3000
        g = np.array([[lo[0] - pad, lo[1] - pad, -0.01], [hi[0] + pad, lo[1] - pad, -0.01],
                      [hi[0] + pad, hi[1] + pad, -0.01], [lo[0] - pad, hi[1] + pad, -0.01]])
        tris.append(np.array([[g[0], g[1], g[2]], [g[0], g[2], g[3]]]))
        cols.append(np.array([[1, 1, 1], [1, 1, 1]]) * -1.0)   # marker for ground
        spec.append(np.zeros(2))
    T = np.concatenate(tris); COL = np.concatenate(cols); SP = np.concatenate(spec)
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)

    Wp, Hp = W * ss, H * ss
    R, E = look_at(eye, target)
    cam = (T - E) @ R.T                          # camera space, looking down -z
    fpx = 0.5 * Hp / math.tan(math.radians(fov) / 2)
    zc = -cam[:, :, 2]
    xy = np.stack([Wp / 2 + fpx * cam[:, :, 0] / zc, Hp / 2 - fpx * cam[:, :, 1] / zc], -1)
    vis = (zc > 1).all(1)
    idx = np.nonzero(vis)[0]
    depth, tid = raster(xy[idx], zc[idx], Wp, Hp, cull=True)
    tid = np.where(tid >= 0, idx[np.maximum(tid, 0)], -1)

    # world position per pixel from depth
    py, px = np.mgrid[0:Hp, 0:Wp] + 0.5
    zz = np.where(np.isfinite(depth), depth, 1e9)
    camx = (px - Wp / 2) * zz / fpx
    camy = -(py - Hp / 2) * zz / fpx
    P = np.stack([camx, camy, -zz], -1) @ R + E

    # shadow map (orthographic along light)
    L = np.array(light, float); L /= np.linalg.norm(L)
    Rl, _ = look_at(np.zeros(3) + L, np.zeros(3), up=(0, 1, 0) if abs(L[2]) < 0.99 else (1, 0, 0))
    objT = T[:-2] if ground else T
    lsp = objT @ Rl.T
    smin = lsp[:, :, :2].reshape(-1, 2).min(0) - 2; smax = lsp[:, :, :2].reshape(-1, 2).max(0) + 2
    SM = 3000
    scale = (SM - 1) / (smax - smin).max()
    sxy = (lsp[:, :, :2] - smin) * scale
    sdepth, _ = raster(sxy, -lsp[:, :, 2], SM, SM, cull=False)
    ns = N[np.maximum(tid, 0)]
    vd = E - P
    ns = np.where((np.sum(ns * vd, -1) < 0)[..., None], -ns, ns)
    Pl = (P + 0.35 * ns + 0.1 * L) @ Rl.T          # normal-offset lookup avoids shadow acne
    u = (Pl[..., 0] - smin[0]) * scale; v = (Pl[..., 1] - smin[1]) * scale
    pd = -Pl[..., 2]
    lit = np.zeros((Hp, Wp))
    for dx in (-1.5, 0, 1.5):
        for dy in (-1.5, 0, 1.5):
            ui = np.clip((u + dx).astype(int), 0, SM - 1); vi = np.clip((v + dy).astype(int), 0, SM - 1)
            inmap = (u + dx >= 0) & (u + dx < SM) & (v + dy >= 0) & (v + dy < SM)
            sd = sdepth[vi, ui]
            lit += np.where(inmap & np.isfinite(sd) & (pd > sd + 0.08), 0.0, 1.0)
    lit /= 9

    # shading
    hitmask = tid >= 0
    t = np.maximum(tid, 0)
    n = N[t]
    viewdir = E - P; viewdir /= np.maximum(np.linalg.norm(viewdir, axis=-1, keepdims=True), 1e-9)
    n = np.where((np.sum(n * viewdir, -1) < 0)[..., None], -n, n)
    col = COL[t]
    is_ground = col[..., 0] < 0
    base_col = np.where(is_ground[..., None], np.array([0.86, 0.87, 0.89]), col)
    diff = np.clip(np.sum(n * L, -1), 0, 1)
    fill = np.clip(np.sum(n * np.array([0.6, 0.3, 0.45]) / np.linalg.norm([0.6, 0.3, 0.45]), -1), 0, 1)
    H_ = L + viewdir; H_ /= np.linalg.norm(H_, axis=-1, keepdims=True)
    specv = SP[t] * np.clip(np.sum(n * H_, -1), 0, 1) ** 40
    shade = 0.34 + 0.62 * diff * lit + 0.16 * fill
    rgb = base_col * shade[..., None] + (specv * lit)[..., None]
    # ground: only show shadow softly, fade out with distance
    if ground:
        gd = np.linalg.norm(P[..., :2] - (lo[:2] + hi[:2]) / 2, axis=-1)
        fade = np.clip((gd - 110) / 200, 0, 1)
        gfar = np.array(bg_top) / 255.0
        gcol = gfar * (0.80 + 0.20 * lit)[..., None]
        rgb = np.where(is_ground[..., None], gcol * (1 - fade[..., None]) + fade[..., None] * gfar, rgb)
    # background
    grad = np.linspace(0, 1, Hp)[:, None, None]
    bg = (np.array(bg_top) * (1 - grad) + np.array(bg_bot) * grad) / 255.0
    bg = np.broadcast_to(bg, (Hp, Wp, 3))
    rgb = np.where(hitmask[..., None], rgb, bg)
    # silhouette / crease lines from depth and normal discontinuities
    dz = np.zeros((Hp, Wp))
    lz = np.log(np.where(np.isfinite(depth), depth, 1e6))
    dz[1:-1, 1:-1] = np.maximum.reduce([np.abs(lz[1:-1, 2:] - lz[1:-1, :-2]), np.abs(lz[2:, 1:-1] - lz[:-2, 1:-1])])
    edge = np.clip((dz - 0.004) / 0.01, 0, 1) * hitmask * (~is_ground)
    rgb = rgb * (1 - 0.45 * edge[..., None])
    rgb = np.clip(rgb, 0, 1)
    # downsample
    img = rgb.reshape(H, ss, W, ss, 3).mean((1, 3))
    return (img * 255 + 0.5).astype(np.uint8)


def write_png(path, img):
    H, W, _ = img.shape
    raw = b''.join(b'\x00' + img[y].tobytes() for y in range(H))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n')
        f.write(chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)))
        f.write(chunk(b'IDAT', zlib.compress(raw, 6)))
        f.write(chunk(b'IEND', b''))


# ---------------------------------------------------------------- scenes
PLA = (0.20, 0.50, 0.72)        # printed parts: blue
PLA2 = (0.93, 0.62, 0.20)       # accessories: orange
STEEL = (0.62, 0.64, 0.67)
SILVER = (0.86, 0.86, 0.88)


def obj(m, col, sp, off=(0, 0, 0)):
    V, F = m.arrays()
    return (V + np.array(off), F, np.array(col), sp)


def hero(out):
    base, holes = G.make_base(0.25)
    objs = [obj(base, PLA, 0.08)]
    T = G.P['base_T']
    W = G.P['base_W']
    # hole coordinates in base frame (make_base shifts x by W/2)
    h3 = [(x + W / 2, y) for x, y, d, k in holes if k == '3']
    h2 = [(x + W / 2, y) for x, y, d, k in holes if k == '2']
    def near(lst, x, y):
        return min(lst, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
    rods3, rods2 = [], []
    sleeves = []
    # cluster 1: a teardrop former on two rods + wire around it
    a = near(h3, 8.5, 21.25); b = near(h3, 13.5, 21.25)
    rods3 += [a, b]
    cells, outline = G.former_cells('teardrop', (6.5, 22))
    former = G.build_plate(cells, G.P['former_h'])
    cx = (a[0] + b[0]) / 2; cy = a[1]
    objs.append(obj(former, PLA2, 0.1, (cx, cy, T)))
    shifted = [(cx + x, cy + y) for x, y in outline]
    # wire wrapped round the teardrop outline (treat outline vertices as tiny circles)
    wire1 = wire_band([(x, y, 0.0) for x, y in shifted[::2]], T, 1.3)
    objs.append(obj(wire1, SILVER, 0.6))
    # cluster 2: three rods + two sleeves, wire wrapped round (a scroll-like loop)
    p1 = near(h3, 8.5, 62.5); p2 = near(h3, 23.5, 62.5); p3 = near(h2, 16, 73.75)
    rods3 += [p1, p2]; rods2 += [p3]
    sleeves += [(p1, 10), (p2, 8)]
    objs.append(obj(wire_band([(p1[0], p1[1], 5.0), (p2[0], p2[1], 4.0), (p3[0], p3[1], 1.0)], T + 0.0, 1.3),
                    SILVER, 0.6))
    # cluster 3: a ring on one rod with a wire circle, and loose rods
    q = near(h3, 16, 100)
    # place ring centred on a rod; rods in 3 mm holes nearby
    rods3 += [q]
    sleeves += [(q, 20)]
    objs.append(obj(wire_band([(q[0], q[1], 10.0)], T + 0.0, 1.3), SILVER, 0.6))
    for p in [near(h3, 3.5, 118.75), near(h3, 28.5, 118.75), near(h3, 16, 126.25)]:
        rods3.append(p)
    for p in [near(h2, 6, 115), near(h2, 26, 115), near(h2, 16, 122.5)]:
        rods2.append(p)
    rod3 = cyl(1.5, 20.0); rod2 = cyl(1.0, 16.0)
    for p in rods3:
        objs.append(obj(rod3, STEEL, 0.5, (p[0], p[1], 0)))
    for p in rods2:
        objs.append(obj(rod2, STEEL, 0.5, (p[0], p[1], 0)))
    for p, od in sleeves:
        h = G.P['sleeve_h'] if od <= 16 else G.P['ring_h']
        s = G.build_plate(G.ring_cells(od, G.P['sleeve_bore']), h)
        objs.append(obj(s, PLA2, 0.1, (p[0], p[1], T)))
    img = render(objs, eye=(135, -70, 120), target=(16, 66, 6), W=1600, H=1200, fov=30)
    write_png(os.path.join(out, 'preview_hero.png'), img)


def parts(out):
    objs = []
    base, _ = G.make_base(0.25)
    # lay base along X for a wide image
    V, F = base.arrays()
    V = np.stack([V[:, 1], -V[:, 0] + 32, V[:, 2]], 1)
    objs.append((V + np.array([0, 60, 0]), F, np.array(PLA), 0.08))
    sl = G.make_sleeve_plate(); objs.append(obj(sl, PLA2, 0.1, (0, 0, 0)))
    fo = G.make_former_plate(); objs.append(obj(fo, PLA2, 0.1, (125, 0, 0)))
    ft, _ = G.make_fit_test(); objs.append(obj(ft, PLA, 0.08, (152, 55, 0)))
    p3 = G.make_pin_plate(3, 20, 12); objs.append(obj(p3, PLA, 0.08, (220, 0, 0)))
    p2 = G.make_pin_plate(2, 18, 12); objs.append(obj(p2, PLA, 0.08, (220, 28, 0)))
    allV = np.concatenate([o[0] for o in objs])
    c = (allV.min(0) + allV.max(0)) / 2
    img = render(objs, eye=(c[0] + 40, c[1] - 210, 260), target=(c[0], c[1] + 5, 0), W=1600, H=1000, fov=40)
    write_png(os.path.join(out, 'preview_parts.png'), img)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'images')
    os.makedirs(out, exist_ok=True)
    which = sys.argv[2] if len(sys.argv) > 2 else 'both'
    if which in ('both', 'hero'):
        hero(out)
    if which in ('both', 'parts'):
        parts(out)
