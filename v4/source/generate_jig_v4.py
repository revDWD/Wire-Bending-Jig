#!/usr/bin/env python3
"""
Cloisonne wire-forming jig, v4 enhancement round (pure Python 3 + numpy).

Builds on v3 (../../v3/source/generate_jig_v3.py), which is unchanged.
  1. Easier 2 mm fit: base with 2 mm holes at HOLE_2 = 2.35 (v3: 2.25, which
     needed pliers), plus a small check strip with 2.30 / 2.35 / 2.40 holes.
  2. More shape formers: hearts, rounded squares, egg, half-moon, and 3- and
     4-pin formers (triangle, long oval, rounded rectangle).
  3. Stepped cone mandrels: one piece per set of ring sizes; each step's
     shoulder supports the wire.

Usage: python3 generate_jig_v4.py [output_dir]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'v3', 'source'))
import generate_jig_v3 as V3          # noqa: E402  (also puts v1 and v2 sources on the path)
import generate_jig as G              # noqa: E402
import generate_fit_test_v2 as F2     # noqa: E402

# ================================================================ PARAMETERS
HOLE_3 = 3.25          # unchanged from v3: 3 mm pins fit well
HOLE_2 = 2.35          # v3 had 2.25 (pliers needed); +0.10
CHECK_STRIP_2 = (2.30, 2.35, 2.40)     # 1, 2, 3 notches
BORE = V3.BORE         # 3.45, sleeves/formers/mandrels over a 3 mm pin
FORMER_H = 6.0
# Stepped mandrels: (outer diameters bottom->top, step height)
MANDRELS = [((20, 18, 16, 14, 12, 10, 8, 6), 2.5),   # even sizes
            ((19, 17, 15, 13, 11, 9, 7), 2.5)]       # odd sizes
GRID_X, GRID_Y = 5.0, 7.5      # spacing of 3 mm holes: across a row / between 3 mm rows
# ===========================================================================


# ---------------------------------------------------------------- 2-D helpers
def circle(cx, cy, r, n=96):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def hull(pts):
    pts = sorted(set((round(x, 9), round(y, 9)) for x, y in pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 1e-12:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 1e-12:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]          # CCW


def clip(poly, nx, ny, c):
    """Keep the part of a convex CCW polygon where nx*x + ny*y <= c."""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp = nx * p[0] + ny * p[1] - c
        fq = nx * q[0] + ny * q[1] - c
        if fp <= 1e-12:
            out.append(p)
        if (fp < -1e-12 and fq > 1e-12) or (fp > 1e-12 and fq < -1e-12):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    clean = []
    for p in out:
        if not clean or abs(p[0] - clean[-1][0]) + abs(p[1] - clean[-1][1]) > 1e-7:
            clean.append(p)
    if len(clean) > 1 and abs(clean[0][0] - clean[-1][0]) + abs(clean[0][1] - clean[-1][1]) <= 1e-7:
        clean.pop()
    return clean


def voronoi_cells(outline, bores):
    """Split a convex outline into one convex cell per bore (perpendicular bisectors)."""
    cells = []
    for i, (bx, by) in enumerate(bores):
        poly = outline
        for j, (ox, oy) in enumerate(bores):
            if i == j:
                continue
            nx, ny = ox - bx, oy - by          # keep points closer to bore i
            c = (ox * ox + oy * oy - bx * bx - by * by) / 2
            poly = clip(poly, nx, ny, c)
        cells.append(dict(poly=poly, hole=dict(cx=bx, cy=by, r=BORE / 2, c=0.3, n=48)))
    return cells


# ---------------------------------------------------------------- new formers
def heart(a, r, tip, bore_x):
    """Two lobes (radius r, centres +/-a) and a point at (0, -tip); bores at (+/-bore_x, 0)."""
    right = clip(hull(circle(a, 0, r) + [(0, -tip)]), -1, 0, 0)    # x >= 0
    left = clip(hull(circle(-a, 0, r) + [(0, -tip)]), 1, 0, 0)     # x <= 0
    return [dict(poly=right, hole=dict(cx=bore_x, cy=0, r=BORE / 2, c=0.3, n=48)),
            dict(poly=left, hole=dict(cx=-bore_x, cy=0, r=BORE / 2, c=0.3, n=48))]


def rounded_rect(w, h, rc):
    return hull(circle(w / 2 - rc, h / 2 - rc, rc) + circle(-w / 2 + rc, h / 2 - rc, rc) +
                circle(-w / 2 + rc, -h / 2 + rc, rc) + circle(w / 2 - rc, -h / 2 + rc, rc))


def new_formers():
    gx, gy = GRID_X, GRID_Y
    two = [(-gx / 2, 0), (gx / 2, 0)]
    F = []
    F.append(('heart 14 x 13', heart(3.0, 4.0, 9.0, 2.5)))
    F.append(('heart 20 x 18', heart(4.0, 6.0, 12.0, 5.0)))
    F.append(('rounded square 12', voronoi_cells(rounded_rect(12, 12, 2.5), two)))
    F.append(('rounded square 16', voronoi_cells(rounded_rect(16, 16, 3.0), two)))
    F.append(('egg 12 x 16', voronoi_cells(hull(circle(-2, 0, 6) + circle(4, 0, 4)), two)))
    D = clip(circle(0, 0, 8), 0, -1, 2.0)                       # half-moon: flat at y = -2
    F.append(('half-moon 16 x 10', voronoi_cells(D, [(-gx / 2, 2.5), (gx / 2, 2.5)])))
    tri = [(-gx, 0), (gx, 0), (0, gy)]                          # three 3 mm holes
    F.append(('3-pin triangle', voronoi_cells(hull(sum((circle(x, y, 4.5) for x, y in tri), [])), tri)))
    line3 = [(-gx, 0), (0, 0), (gx, 0)]
    F.append(('3-pin long oval 24 x 10', voronoi_cells(hull(circle(-7, 0, 5) + circle(7, 0, 5)), line3)))
    quad = [(-gx / 2, 0), (gx / 2, 0), (gx / 2, gy), (-gx / 2, gy)]
    F.append(('4-pin rounded rectangle', voronoi_cells(hull(sum((circle(x, y, 4.5) for x, y in quad), [])), quad)))
    return F


def make_new_former_plate():
    out = G.Mesh()
    x = y = 0.0
    row_h = 0.0
    names = []
    for name, cells in new_formers():
        m = G.build_plate(cells, FORMER_H)
        lo, hi = m.bounds()
        w, h = hi[0] - lo[0], hi[1] - lo[1]
        if x + w > 120:
            x = 0.0; y += row_h + 5; row_h = 0.0
        out.add(m, (x - lo[0], y - lo[1], 0))
        names.append((name, round(w, 2), round(h, 2)))
        x += w + 5
        row_h = max(row_h, h)
    return out, names


# ---------------------------------------------------------------- stepped mandrels
def mandrel(ods, step):
    rb, cb = BORE / 2, 0.3
    prof = [(rb + cb, 0.0), (ods[0] / 2 - 0.5, 0.0), (ods[0] / 2, 0.5)]
    z = 0.0
    for i, od in enumerate(ods):
        z_top = z + step
        R = od / 2
        if i < len(ods) - 1:
            prof += [(R, z_top), (ods[i + 1] / 2, z_top)]
        else:
            prof += [(R, z_top - 0.3), (R - 0.3, z_top)]
        z = z_top
    prof += [(rb + cb, z), (rb, z - cb), (rb, cb)]
    n = len(prof)
    return F2.revolve(prof, 128, {0, n - 3, n - 2, n - 1})


def make_mandrels():
    out = G.Mesh()
    x = 0.0
    for ods, step in MANDRELS:
        out.add(mandrel(ods, step), (x + ods[0] / 2, ods[0] / 2, 0))
        x += ods[0] + 6
    return out


# ---------------------------------------------------------------- 2 mm check strip
def check_strip():
    """3 holes for 2 mm pins (CHECK_STRIP_2), labelled by 1-3 front-edge notches,
    plus one 3 mm hole at HOLE_3 for comparison. Same 9.5 mm thickness as the base."""
    cp, edge, nb, band, endb = 10.0, 3.0, 4.0, 8.0, 3.0
    xs = [-15.0, -5.0, 5.0, 15.0]
    hw = xs[-1] + cp / 2 + edge
    cells = [dict(poly=G.rect(-hw, 0, xs[0] - cp / 2, nb))]
    for i, x in enumerate(xs):
        k = i + 1 if i < 3 else 0
        if k:
            cells += F2.notch_pieces(x - cp / 2, x + cp / 2, k, nb)
        else:
            cells.append(dict(poly=G.rect(x - cp / 2, 0, x + cp / 2, nb)))
    cells.append(dict(poly=G.rect(xs[-1] + cp / 2, 0, hw, nb)))
    y = nb
    cells.append(dict(poly=G.rect(-hw, y, xs[0] - cp / 2, y + band)))
    for i, x in enumerate(xs):
        d, seg = (CHECK_STRIP_2[i], G.P['seg_2']) if i < 3 else (HOLE_3, G.P['seg_3'])
        cells.append(dict(poly=G.rect(x - cp / 2, y, x + cp / 2, y + band),
                          hole=dict(cx=x, cy=y + band / 2, r=d / 2, c=0.3, n=seg)))
    cells.append(dict(poly=G.rect(xs[-1] + cp / 2, y, hw, y + band)))
    y += band
    cells.append(dict(poly=G.rect(-hw, y, hw, y + endb)))
    return G.placed(G.build_plate(cells, 9.5), hw, 0, 0)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'stl')
    os.makedirs(out, exist_ok=True)
    V3.HOLE_3, V3.HOLE_2 = HOLE_3, HOLE_2
    base, holes, marks = V3.make_base()
    formers, names = make_new_former_plate()
    parts = [
        (base, f"v4_base_holes_{HOLE_3:.2f}_{HOLE_2:.2f}.stl".replace('.', 'p').replace('pstl', '.stl'),
         f"wire jig base, holes {HOLE_3} / {HOLE_2} mm"),
        (check_strip(), "v4_2mm_check_strip.stl", "2 mm pin check strip: 2.30 / 2.35 / 2.40, ref 3.25"),
        (formers, "v4_more_shape_formers.stl", "more shape formers, bore 3.45"),
        (make_mandrels(), "v4_stepped_mandrels.stl", "stepped ring mandrels 6-20 mm, bore 3.45"),
    ]
    for m, fn, label in parts:
        m = G.drop_to_bed(m)
        m.write_stl(os.path.join(out, fn), label)
        c = G.check(m)
        lo, hi = m.bounds()
        c['size'] = tuple(round(float(v), 3) for v in hi - lo)
        print(fn, c, flush=True)
    for n in names:
        print('former', n)


if __name__ == '__main__':
    main()
