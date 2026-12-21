#!/usr/bin/env python3
"""
Cloisonne wire-forming jig -- STL generator (pure Python 3 + numpy, no CAD kernel).

This script is the source that produced every STL in ../stl.  The companion
file wire_jig.scad describes the same parts parametrically for OpenSCAD.

Geometry approach: every plate-like part is a 2-D region split into convex
"cells", each holding at most one round hole.  The top face of each cell is
triangulated as a strip between its outline and its hole, shared cell edges
carry identical vertices (no T-junctions), and the part is closed with a
bottom face, outer walls and chamfered hole walls.  The result is a closed,
2-manifold, consistently-wound triangle mesh.

Usage:  python3 generate_jig.py [output_dir]
All dimensions are millimetres.
"""
import math
import os
import struct
import sys

import numpy as np

# ---------------------------------------------------------------- parameters
P = dict(
    # base plate (about 5 1/2 x 1 1/4 x 3/8 in)
    base_L=140.0, base_W=32.0, base_T=9.5, base_corner_r=3.0,
    rows_3mm=18, rows_2mm=17,        # rows alternate 3,2,3,...,3 along the length
    row_pitch=3.75,                  # centre-to-centre between adjacent rows (mm)
    col_pitch=5.0,                   # centre-to-centre within a row (mm)
    holes_per_3mm_row=6, holes_per_2mm_row=5,   # 2 mm rows sit staggered between
    band_3mm=4.4,                    # internal meshing band heights (sum = 2*row_pitch)
    hole_chamfer=0.3,                # 45 deg chamfer, top and bottom of every hole
    seg_3=48, seg_2=40,              # polygon segments for 3 mm / 2 mm holes
    # clearance variants: modelled hole diameter = rod diameter + clearance
    base_clearances=(0.15, 0.25, 0.35),
    default_clearance=0.25,
    # accessories
    sleeve_bore=3.35,                # bore for sleeves, rings, formers (3 mm rod)
    sleeve_h=8.0,
    sleeve_ods=(6, 7, 8, 9, 10, 11, 12, 14, 16),   # 5 mm dropped: 0.8 mm wall too fragile
    ring_h=6.0,
    ring_ods=(18, 20, 22, 25),
    former_h=6.0,
    former_bore_spacing=5.0,         # = col_pitch, two 3 mm holes in one row
    pin3_d=3.0, pin3_len=20.0, pin3_count=12,
    pin2_d=2.0, pin2_len=18.0, pin2_count=12,
    pin_flat=0.3,                    # depth of the flat that the pin lies on
    pin_tip_chamfer=0.3,
)

EPS = 1e-6


# ---------------------------------------------------------------- mesh core
class Mesh:
    def __init__(self):
        self.v = []
        self.idx = {}
        self.f = []

    def vid(self, p):
        key = (round(float(p[0]), 6), round(float(p[1]), 6), round(float(p[2]), 6))
        i = self.idx.get(key)
        if i is None:
            i = len(self.v)
            self.idx[key] = i
            self.v.append(key)
        return i

    def tri(self, a, b, c):
        ia, ib, ic = self.vid(a), self.vid(b), self.vid(c)
        if ia != ib and ib != ic and ia != ic:
            self.f.append((ia, ib, ic))

    def quad(self, a, b, c, d):          # a b c d counter-clockwise seen from outside
        self.tri(a, b, c)
        self.tri(a, c, d)

    def arrays(self):
        return np.array(self.v, dtype=float), np.array(self.f, dtype=np.int64)

    def add(self, other, offset=(0, 0, 0), rot_x90=False):
        V, F = other.arrays()
        if rot_x90:                       # proper rotation +90 deg about X
            V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], axis=1)
        V = V + np.array(offset, dtype=float)
        for a, b, c in F:
            self.tri(V[a], V[b], V[c])

    def bounds(self):
        V, _ = self.arrays()
        return V.min(axis=0), V.max(axis=0)

    def write_stl(self, path, name):
        V, F = self.arrays()
        tris = V[F]
        n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        ln = np.linalg.norm(n, axis=1, keepdims=True)
        ln[ln == 0] = 1
        n = n / ln
        with open(path, 'wb') as fh:
            hdr = name.encode('ascii')[:80].ljust(80, b' ')
            fh.write(hdr)
            fh.write(struct.pack('<I', len(F)))
            rec = np.zeros(len(F), dtype=[('n', '<f4', 3), ('v', '<f4', 9), ('a', '<u2')])
            rec['n'] = n
            rec['v'] = tris.reshape(-1, 9)
            fh.write(rec.tobytes())


def placed(mesh, dx=0, dy=0, dz=0):
    m = Mesh()
    m.add(mesh, (dx, dy, dz))
    return m


def drop_to_bed(mesh):
    lo, hi = mesh.bounds()
    return placed(mesh, 0, 0, -lo[2])


# ---------------------------------------------------------------- 2-D helpers
def circle_pts(cx, cy, r, n, circumscribed):
    """n-gon about (cx,cy). circumscribed=True puts the flats at r (holes never undersize)."""
    rr = r / math.cos(math.pi / n) if circumscribed else r
    return [(cx + rr * math.cos(2 * math.pi * k / n), cy + rr * math.sin(2 * math.pi * k / n))
            for k in range(n)]


def poly_area(poly):
    a = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        a += x0 * y1 - x1 * y0
    return a / 2


def poly_centroid(poly):
    a = poly_area(poly)
    cx = cy = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        cr = x0 * y1 - x1 * y0
        cx += (x0 + x1) * cr
        cy += (y0 + y1) * cr
    return (cx / (6 * a), cy / (6 * a))


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rounded_rect_end(x0, y0, x1, y1, r, corners, n=12):
    """Rectangle (CCW) whose listed corners ('bl','br','tr','tl') are rounded with radius r."""
    out = []
    spec = [('bl', x0, y0, x0 + r, y0 + r, 180), ('br', x1, y0, x1 - r, y0 + r, 270),
            ('tr', x1, y1, x1 - r, y1 - r, 0), ('tl', x0, y1, x0 + r, y1 - r, 90)]
    for name, px, py, cx, cy, a0 in spec:
        if name in corners:
            for k in range(n + 1):
                a = math.radians(a0 + 90.0 * k / n)
                out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        else:
            out.append((px, py))
    return out


def ray_hits(poly, c, angles):
    """Points where rays from c at the given angles leave the star-shaped polygon."""
    pts = []
    for a in angles:
        dx, dy = math.cos(a), math.sin(a)
        best = None
        for i in range(len(poly)):
            ax, ay = poly[i]
            bx, by = poly[(i + 1) % len(poly)]
            ex, ey = bx - ax, by - ay
            den = dx * ey - dy * ex
            if abs(den) < 1e-12:
                continue
            t = ((ax - c[0]) * ey - (ay - c[1]) * ex) / den
            u = ((ax - c[0]) * dy - (ay - c[1]) * dx) / den
            if t > EPS and -1e-9 <= u <= 1 + 1e-9 and (best is None or t < best):
                best = t
        pts.append((c[0] + best * dx, c[1] + best * dy))
    return pts


def insert_on_edges(poly, pts):
    """Return poly with every point of pts that lies inside one of its edges inserted in order."""
    P2 = np.asarray(pts, dtype=float)
    out = []
    for i in range(len(poly)):
        a = np.array(poly[i]); b = np.array(poly[(i + 1) % len(poly)])
        out.append(tuple(a))
        e = b - a
        L2 = e @ e
        if L2 < 1e-18:
            continue
        rel = P2 - a
        t = rel @ e / L2
        d = np.abs(rel[:, 0] * e[1] - rel[:, 1] * e[0]) / math.sqrt(L2)
        m = (t > 1e-7) & (t < 1 - 1e-7) & (d < 1e-6)
        if m.any():
            ts = t[m]
            order = np.argsort(ts)
            prev = None
            for q in P2[m][order]:
                tq = tuple(q)
                if prev is None or abs(q[0] - prev[0]) + abs(q[1] - prev[1]) > 1e-7:
                    out.append(tq)
                prev = q
    # drop near-duplicates (rounded keys must be unique around the loop)
    clean = []
    for p in out:
        if not clean or abs(p[0] - clean[-1][0]) + abs(p[1] - clean[-1][1]) > 1e-6:
            clean.append(p)
    if abs(clean[0][0] - clean[-1][0]) + abs(clean[0][1] - clean[-1][1]) <= 1e-6:
        clean.pop()
    return clean


def zipper(outer, inner, c):
    """Triangulate between star-shaped CCW outer loop and CCW inner loop around c."""
    def ang(p):
        return math.atan2(p[1] - c[1], p[0] - c[0]) % (2 * math.pi)
    oi = min(range(len(outer)), key=lambda i: ang(outer[i]))
    ii = min(range(len(inner)), key=lambda i: ang(inner[i]))
    o = outer[oi:] + outer[:oi]
    n = inner[ii:] + inner[:ii]
    ao = [ang(p) for p in o]
    an = [ang(p) for p in n]
    for arr in (ao, an):                     # unwrap to strictly increasing
        for k in range(1, len(arr)):
            while arr[k] < arr[k - 1]:
                arr[k] += 2 * math.pi
        arr.append(arr[0] + 2 * math.pi)
    tris = []
    i = j = 0
    no, nn = len(o), len(n)
    while i < no or j < nn:
        if j >= nn or (i < no and ao[i + 1] <= an[j + 1] + 1e-12):
            tris.append((o[i % no], o[(i + 1) % no], n[j % nn]))
            i += 1
        else:
            tris.append((o[i % no], n[(j + 1) % nn], n[j % nn]))
            j += 1
    return tris


# ---------------------------------------------------------------- plate builder
def build_plate(cells, T):
    """
    cells: list of dict(poly=[(x,y)...] CCW convex/star-shaped,
                        hole=None | dict(cx, cy, r, c, n))
    Holes are through-holes with 45-degree chamfer c at top and bottom; the
    straight bore has flats at radius r.
    """
    # 1. densify outlines of hole cells along the hole's rays
    work = []
    for cell in cells:
        poly = list(cell['poly'])
        h = cell.get('hole')
        if h:
            angs = [2 * math.pi * k / h['n'] for k in range(h['n'])]
            hits = ray_hits(poly, (h['cx'], h['cy']), angs)
            poly = insert_on_edges(poly, hits)
        work.append((poly, h))
    # 2. share vertices across cell borders
    allpts = [p for poly, _ in work for p in poly]
    work = [(insert_on_edges(poly, allpts), h) for poly, h in work]

    mesh = Mesh()
    top2d = []
    hole_keys = set()
    for poly, h in work:
        if h:
            ring = circle_pts(h['cx'], h['cy'], h['r'] + h['c'], h['n'], True)
            for p in ring:
                hole_keys.add((round(p[0], 6), round(p[1], 6)))
            top2d += zipper(poly, ring, (h['cx'], h['cy']))
        else:
            ce = poly_centroid(poly)
            for i in range(len(poly)):
                top2d.append((poly[i], poly[(i + 1) % len(poly)], ce))
    # top (z=T) and bottom (z=0, reversed)
    for a, b, c in top2d:
        mesh.tri((*a, T), (*b, T), (*c, T))
        mesh.tri((*a, 0), (*c, 0), (*b, 0))
    # outer walls: boundary edges of the top face that are not hole edges
    def k2(p):
        return (round(p[0], 6), round(p[1], 6))
    directed = {}
    for a, b, c in top2d:
        for p, q in ((a, b), (b, c), (c, a)):
            directed[(k2(p), k2(q))] = (p, q)
    for (kp, kq), (p, q) in directed.items():
        if (kq, kp) in directed:
            continue
        if kp in hole_keys and kq in hole_keys:
            continue
        mesh.quad((*p, T), (*p, 0), (*q, 0), (*q, T))
    # hole walls
    for poly, h in work:
        if not h:
            continue
        r, c, n = h['r'], h['c'], h['n']
        prof = [(T, r + c), (T - c, r), (c, r), (0.0, r + c)] if c > 0 else [(T, r), (0.0, r)]
        rings = [[(*p, z) for p in circle_pts(h['cx'], h['cy'], rad, n, True)] for z, rad in prof]
        for up, lo in zip(rings[:-1], rings[1:]):
            for j in range(n):
                j1 = (j + 1) % n
                mesh.tri(up[j], lo[j1], lo[j])
                mesh.tri(up[j], up[j1], lo[j1])
    return mesh


def loft_convex(poly, levels):
    """Closed solid from a CCW convex polygon; levels = [(z, scale), ...] ascending z."""
    ce = poly_centroid(poly)
    rings = []
    for z, s in levels:
        rings.append([(ce[0] + s * (x - ce[0]), ce[1] + s * (y - ce[1]), z) for x, y in poly])
    m = Mesh()
    n = len(poly)
    zt, zb = levels[-1][0], levels[0][0]
    for i in range(n):
        i1 = (i + 1) % n
        m.tri(rings[-1][i], rings[-1][i1], (ce[0], ce[1], zt))
        m.tri(rings[0][i], (ce[0], ce[1], zb), rings[0][i1])
    for lo, up in zip(rings[:-1], rings[1:]):
        for i in range(n):
            i1 = (i + 1) % n
            m.quad(lo[i], lo[i1], up[i1], up[i])
    return m


# ---------------------------------------------------------------- parts
def base_cells(clr):
    L, W = P['base_L'], P['base_W']
    nrows = P['rows_3mm'] + P['rows_2mm']
    pitch = P['row_pitch']
    b3 = P['band_3mm']
    b2 = 2 * pitch - b3
    y_first = (L - (nrows - 1) * pitch) / 2
    hw = W / 2
    cells = []
    holes = []
    r3, r2 = (3.0 + clr) / 2, (2.0 + clr) / 2
    ch = P['hole_chamfer']
    # end band 1
    y0 = y_first - b3 / 2
    cells.append(dict(poly=rounded_rect_end(-hw, 0, hw, y0, P['base_corner_r'], ('bl', 'br'))))
    for k in range(nrows):
        yc = y_first + k * pitch
        is3 = (k % 2 == 0)
        bh = b3 if is3 else b2
        ya, yb = yc - bh / 2, yc + bh / 2
        cp = P['col_pitch']
        nh = P['holes_per_3mm_row'] if is3 else P['holes_per_2mm_row']
        xs = [(-(nh - 1) / 2 + i) * cp for i in range(nh)]
        xl, xr = xs[0] - cp / 2, xs[-1] + cp / 2
        cells.append(dict(poly=rect(-hw, ya, xl, yb)))
        for x in xs:
            h = dict(cx=x, cy=yc, r=r3 if is3 else r2, c=ch, n=P['seg_3'] if is3 else P['seg_2'])
            holes.append((x, yc, 2 * h['r'], '3' if is3 else '2'))
            cells.append(dict(poly=rect(x - cp / 2, ya, x + cp / 2, yb), hole=h))
        cells.append(dict(poly=rect(xr, ya, hw, yb)))
    y1 = y_first + (nrows - 1) * pitch + b3 / 2
    cells.append(dict(poly=rounded_rect_end(-hw, y1, hw, L, P['base_corner_r'], ('tr', 'tl'))))
    return cells, holes


def make_base(clr):
    cells, holes = base_cells(clr)
    m = build_plate(cells, P['base_T'])
    # centre on X, keep Y from 0..L; shift so the part sits at x 0..W
    return placed(m, P['base_W'] / 2, 0, 0), holes


def ring_cells(od, bore, n_out=96, n_bore=48):
    return [dict(poly=circle_pts(0, 0, od / 2, n_out, False),
                 hole=dict(cx=0, cy=0, r=bore / 2, c=0.3, n=n_bore))]


def make_sleeve_plate():
    out = Mesh()
    items = [(od, P['sleeve_h']) for od in P['sleeve_ods']] + [(od, P['ring_h']) for od in P['ring_ods']]
    x = y = 0.0
    row_h = 0
    for od, h in items:
        if x + od > 120:
            x = 0; y += row_h + 4; row_h = 0
        m = build_plate(ring_cells(od, P['sleeve_bore']), h)
        out.add(m, (x + od / 2, y + od / 2, 0))
        x += od + 4
        row_h = max(row_h, od)
    return out


def former_cells(shape, s=None):
    """Convex outline split on its short axis into two cells, one bore each (bores on X axis)."""
    d = P['former_bore_spacing'] / 2
    bore = P['sleeve_bore'] / 2
    n = 64
    if shape == 'oval':          # stadium, width w, length l
        w, l = s
        r = w / 2
        cx = l / 2 - r
        outline = []
        for k in range(n + 1):
            a = -math.pi / 2 + math.pi * k / n
            outline.append((cx + r * math.cos(a), r * math.sin(a)))
        for k in range(n + 1):
            a = math.pi / 2 + math.pi * k / n
            outline.append((-cx + r * math.cos(a), r * math.sin(a)))
    elif shape == 'leaf':        # vesica: two arcs, width w, length l
        w, l = s
        hw, hl = w / 2, l / 2
        R = (hl * hl + hw * hw) / (2 * hw)
        a0 = math.asin(hl / R)
        outline = []
        for k in range(n + 1):    # lower arc, centre (0, R-hw), from (-hl,0) to (hl,0)
            a = -math.pi / 2 - a0 + 2 * a0 * k / n
            outline.append((R * math.cos(a), (R - hw) + R * math.sin(a)))
        for k in range(1, n):     # upper arc, centre (0, -(R-hw))
            a = math.pi / 2 - a0 + 2 * a0 * k / n
            outline.append((R * math.cos(a), -(R - hw) + R * math.sin(a)))
    elif shape == 'teardrop':    # round end radius r on -X side, point at +X, total length l
        r, l = s
        cxr = -l / 2 + r
        tip = (l / 2, 0.0)
        dist = tip[0] - cxr
        t = math.acos(r / dist)               # tangent angle
        outline = [tip]
        for k in range(n + 1):
            a = t + (2 * math.pi - 2 * t) * k / n
            outline.append((cxr + r * math.cos(a), r * math.sin(a)))
    else:
        raise ValueError(shape)
    # ensure CCW
    if poly_area(outline) < 0:
        outline = outline[::-1]
    # split by the line x = 0 (convex polygon clip)
    def clip(poly, keep_left):
        res = []
        for i in range(len(poly)):
            p = poly[i]; q = poly[(i + 1) % len(poly)]
            fp = (p[0] <= 0) if keep_left else (p[0] >= 0)
            fq = (q[0] <= 0) if keep_left else (q[0] >= 0)
            if fp:
                res.append(p)
            if fp != fq:
                tt = p[0] / (p[0] - q[0])
                res.append((0.0, p[1] + tt * (q[1] - p[1])))
        out = []
        for p in res:
            if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-7:
                out.append(p)
        if abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= 1e-7:
            out.pop()
        return out
    left, right = clip(outline, True), clip(outline, False)
    return [dict(poly=left, hole=dict(cx=-d, cy=0, r=bore, c=0.3, n=48)),
            dict(poly=right, hole=dict(cx=d, cy=0, r=bore, c=0.3, n=48))], outline


FORMERS = [('oval', (9, 14)), ('oval', (12, 18)), ('oval', (15, 22)),
           ('leaf', (10, 18)), ('leaf', (14, 24)),
           ('teardrop', (6, 18)), ('teardrop', (6.5, 22))]


def make_former_plate():
    out = Mesh()
    x, y = 0.0, 0.0
    for shape, s in FORMERS:
        cells, outline = former_cells(shape, s)
        m = build_plate(cells, P['former_h'])
        xs = [p[0] for p in outline]; ys = [p[1] for p in outline]
        w = max(xs) - min(xs); h = max(ys) - min(ys)
        if x + w > 110:
            x = 0; y += 30
        out.add(m, (x - min(xs), y - min(ys), 0))
        x += w + 5
    return out


def pin_mesh(d, length):
    r = d / 2
    f = P['pin_flat']
    n = 48
    yflat = -(r - f)
    a_f = math.asin(yflat / r)                # negative
    poly = []
    # CCW from the right end of the flat, over the top, to the left end of the flat
    a0 = a_f                                    # angle of right flat end
    a1 = math.pi - a_f                          # angle of left flat end
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        poly.append((r * math.cos(a), r * math.sin(a)))
    c = P['pin_tip_chamfer']
    s = (r - c) / r
    m = loft_convex(poly, [(0, s), (c, 1), (length - c, 1), (length, s)])
    return m


def make_pin_plate(d, length, count):
    out = Mesh()
    pin = pin_mesh(d, length)
    flat = Mesh(); flat.add(pin, rot_x90=True)
    flat = drop_to_bed(flat)
    lo, hi = flat.bounds()
    for i in range(count):
        out.add(flat, (i * (d + 3) - lo[0], -lo[1], 0))
    return out


def make_fit_test():
    T = P['base_T']
    clrs = (0.05, 0.15, 0.25, 0.35, 0.45)
    W = 36.0
    hw = W / 2
    cells = []
    # band A: 3 mm series, band B: 2 mm series (6 mm columns)
    y = 0.0
    endb = 3.0
    # end band with one 45-degree clipped corner: marks the +0.05 (smallest) end
    cells.append(dict(poly=[(-hw + endb, 0), (hw, 0), (hw, endb), (-hw, endb)]))
    y = endb
    for nom, bh, n in ((3.0, 6.0, P['seg_3']), (2.0, 5.0, P['seg_2'])):
        xs = [(-2 + i) * 6.0 for i in range(5)]
        cells.append(dict(poly=rect(-hw, y, xs[0] - 3, y + bh)))
        for x, c in zip(xs, clrs):
            cells.append(dict(poly=rect(x - 3, y, x + 3, y + bh),
                              hole=dict(cx=x, cy=y + bh / 2, r=(nom + c) / 2, c=P['hole_chamfer'], n=n)))
        cells.append(dict(poly=rect(xs[-1] + 3, y, hw, y + bh)))
        y += bh
    # spacer band
    cells.append(dict(poly=rect(-hw, y, hw, y + 1.5)))
    y += 1.5
    # bands C/D/C: real grid sample at default clearance
    pitch = P['row_pitch']; b3 = P['band_3mm']; b2 = 2 * pitch - b3
    clr = P['default_clearance']
    for k, is3 in enumerate((True, False, True)):
        bh = b3 if is3 else b2
        yc = y + bh / 2
        xs = [-5.0, 0.0, 5.0] if is3 else [-2.5, 2.5]
        cells.append(dict(poly=rect(-hw, y, xs[0] - 2.5, y + bh)))
        for x in xs:
            cells.append(dict(poly=rect(x - 2.5, y, x + 2.5, y + bh),
                              hole=dict(cx=x, cy=yc, r=((3.0 if is3 else 2.0) + clr) / 2,
                                        c=P['hole_chamfer'], n=P['seg_3'] if is3 else P['seg_2'])))
        cells.append(dict(poly=rect(xs[-1] + 2.5, y, hw, y + bh)))
        y += bh
    cells.append(dict(poly=rect(-hw, y, hw, y + endb)))
    y += endb
    coupon = build_plate(cells, T)
    out = Mesh()
    out.add(coupon, (hw, 0, 0))
    # three test sleeves: bore +0.25/+0.35/+0.45 over 3 mm, heights 4/5/6 mm (taller = looser)
    for i, (b, h) in enumerate(((3.25, 4.0), (3.35, 5.0), (3.45, 6.0))):
        s = build_plate(ring_cells(7.0, b), h)
        out.add(s, (W + 6 + 3.5, 3.5 + i * 10, 0))
    # one printed pin of each size
    for i, (d, l) in enumerate(((3.0, 20.0), (2.0, 18.0))):
        pm = Mesh(); pm.add(pin_mesh(d, l), rot_x90=True)
        pm = drop_to_bed(pm)
        lo, hi = pm.bounds()
        out.add(pm, (W + 16 + i * 6 - lo[0], -lo[1], 0))
    return out, y


# ---------------------------------------------------------------- self check
def check(mesh):
    V, F = mesh.arrays()
    edges = {}
    for a, b, c in F:
        for p, q in ((a, b), (b, c), (c, a)):
            edges[(p, q)] = edges.get((p, q), 0) + 1
    bad_dup = sum(1 for v in edges.values() if v > 1)
    open_e = sum(1 for (p, q) in edges if (q, p) not in edges)
    tris = V[F]
    vol = np.einsum('ij,ij->i', tris[:, 0], np.cross(tris[:, 1], tris[:, 2])).sum() / 6
    return dict(tris=len(F), open_edges=open_e, dup_directed_edges=bad_dup, volume=vol)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'stl')
    os.makedirs(out, exist_ok=True)
    report = []
    def save(m, fname, label):
        m = drop_to_bed(m)
        m.write_stl(os.path.join(out, fname), label)
        c = check(m)
        lo, hi = m.bounds()
        c['size'] = tuple(round(float(v), 3) for v in hi - lo)
        report.append((fname, c))
        print(fname, c, flush=True)
    for clr in P['base_clearances']:
        m, holes = make_base(clr)
        tag = f"{int(round(clr * 100)):03d}"
        save(m, f"base_holes_plus{tag}.stl", f"wire jig base, holes +{clr:.2f} mm")
    save(make_sleeve_plate(), "sleeves_and_rings.stl", "forming sleeves and rings, bore 3.35")
    save(make_former_plate(), "shape_formers.stl", "two-pin shape formers, bore 3.35")
    save(make_pin_plate(P['pin3_d'], P['pin3_len'], P['pin3_count']), "pins_3mm_printed.stl", "printed pins 3.0 x 20")
    save(make_pin_plate(P['pin2_d'], P['pin2_len'], P['pin2_count']), "pins_2mm_printed.stl", "printed pins 2.0 x 18")
    ft, _ = make_fit_test()
    save(ft, "fit_test.stl", "fit test coupon, sleeves, pins")
    return report


if __name__ == '__main__':
    main()
