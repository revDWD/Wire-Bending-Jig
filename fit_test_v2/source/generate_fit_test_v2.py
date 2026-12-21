#!/usr/bin/env python3
"""
Fit test v2 for the cloisonne wire-forming jig (pure Python 3 + numpy).

Changes from v1 (v1 files are kept unchanged in ../../stl and ../../source):
  * Larger coupon (66 x 46.4 x 9.5 mm), holes 10 mm apart, six clearances
    per size (+0.05 ... +0.55), each column labelled by 1-6 V-notches in
    the front edge (1 notch = tightest).
  * Larger real-grid sample (5 rows) at the loosest base clearance (+0.35),
    i.e. the thinnest walls the full base can have.
  * Sleeves: OD 10 x 10 mm, made by revolving a profile, with a 0.5 mm 45-deg
    chamfer on the bottom outer edge (elephant-foot relief) and 1-4 grooves
    near the top as labels (bores 3.25 / 3.35 / 3.45 / 3.55).  Meant to print
    without a brim.
  * Pins: 24 mm long, bigger flat (0.45 mm on 3 mm, 0.4 mm on 2 mm) for a
    wider bed contact strip, and tip chamfers that keep the flat on the bed.
    Meant to print without a brim.
  * Coupon, sleeves and pins are separate STLs so each can use its own
    adhesion settings.

Usage: python3 generate_fit_test_v2.py [output_dir]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'source'))   # v1 mesh engine, unchanged
import generate_jig as G  # noqa: E402

V2 = dict(
    T=9.5,                       # same thickness as the base, so grip is representative
    col_pitch=10.0,
    clearances=(0.05, 0.15, 0.25, 0.35, 0.45, 0.55),
    edge=3.0,                    # side strips
    notch_band=4.0, notch_w=0.9, notch_depth=1.2, notch_step=1.6,
    band_A=9.0, band_B=8.0, spacer=2.0, end_band=4.0,
    grid_clearance=0.35,         # loosest base variant = thinnest walls
    chamfer=0.3,
    sleeve_od=10.0, sleeve_h=10.0, sleeve_bores=(3.25, 3.35, 3.45, 3.55),
    sleeve_bottom_chamfer=0.5, sleeve_top_chamfer=0.3, bore_chamfer=0.3,
    groove_depth=0.4, groove_w=0.8, groove_step=1.3,
    pins=((3.0, 24.0, 0.45), (3.0, 24.0, 0.45), (2.0, 24.0, 0.40), (2.0, 24.0, 0.40)),
    pin_tip=0.4,
)


# ---------------------------------------------------------------- coupon
def notch_pieces(x0, x1, k, band_h):
    """Convex pieces of the cell [x0,x1]x[0,band_h] with k V-notches cut into y=0."""
    w, d, step = V2['notch_w'], V2['notch_depth'], V2['notch_step']
    xm = (x0 + x1) / 2
    apex = [xm + (i - (k - 1) / 2) * step for i in range(k)]
    pieces = []
    left_x = x0
    prev = None                                  # previous apex x
    for a in apex:
        nl, nr = a - w / 2, a + w / 2
        if prev is None:
            pieces.append([(x0, 0), (nl, 0), (a, d), (a, band_h), (x0, band_h)])
        else:
            pieces.append([(prev, d), (prev + w / 2, 0), (nl, 0), (a, d), (a, band_h), (prev, band_h)])
        prev = a
    pieces.append([(prev, d), (prev + w / 2, 0), (x1, 0), (x1, band_h), (prev, band_h)])
    return [dict(poly=p) for p in pieces]


def coupon_cells():
    p = V2
    cp = p['col_pitch']
    n = len(p['clearances'])
    xs = [(-(n - 1) / 2 + i) * cp for i in range(n)]
    xl, xr = xs[0] - cp / 2, xs[-1] + cp / 2
    hw = xr + p['edge']
    cells = []
    y = 0.0
    # front band with notch labels
    nb = p['notch_band']
    cells.append(dict(poly=G.rect(-hw, 0, xl, nb)))
    for i, x in enumerate(xs):
        cells += notch_pieces(x - cp / 2, x + cp / 2, i + 1, nb)
    cells.append(dict(poly=G.rect(xr, 0, hw, nb)))
    y = nb
    holes = []
    for nom, bh, seg in ((3.0, p['band_A'], G.P['seg_3']), (2.0, p['band_B'], G.P['seg_2'])):
        cells.append(dict(poly=G.rect(-hw, y, xl, y + bh)))
        for x, c in zip(xs, p['clearances']):
            h = dict(cx=x, cy=y + bh / 2, r=(nom + c) / 2, c=p['chamfer'], n=seg)
            holes.append((x, y + bh / 2, nom + c))
            cells.append(dict(poly=G.rect(x - cp / 2, y, x + cp / 2, y + bh), hole=h))
        cells.append(dict(poly=G.rect(xr, y, hw, y + bh)))
        y += bh
    cells.append(dict(poly=G.rect(-hw, y, hw, y + p['spacer'])))
    y += p['spacer']
    # real-grid sample: rows 3-2-3-2-3 at the base's pitch and spacing
    pitch = G.P['row_pitch']; b3 = G.P['band_3mm']; b2 = 2 * pitch - b3
    cpb = G.P['col_pitch']
    for k in range(5):
        is3 = k % 2 == 0
        bh = b3 if is3 else b2
        nh = 5 if is3 else 4
        gx = [(-(nh - 1) / 2 + i) * cpb for i in range(nh)]
        cells.append(dict(poly=G.rect(-hw, y, gx[0] - cpb / 2, y + bh)))
        for x in gx:
            d = (3.0 if is3 else 2.0) + p['grid_clearance']
            holes.append((x, y + bh / 2, d))
            cells.append(dict(poly=G.rect(x - cpb / 2, y, x + cpb / 2, y + bh),
                              hole=dict(cx=x, cy=y + bh / 2, r=d / 2, c=p['chamfer'],
                                        n=G.P['seg_3'] if is3 else G.P['seg_2'])))
        cells.append(dict(poly=G.rect(gx[-1] + cpb / 2, y, hw, y + bh)))
        y += bh
    cells.append(dict(poly=G.rect(-hw, y, hw, y + p['end_band'])))
    y += p['end_band']
    return cells, holes, 2 * hw, y


def make_coupon():
    cells, holes, W, L = coupon_cells()
    m = G.build_plate(cells, V2['T'])
    return G.placed(m, W / 2, 0, 0), holes, (W, L)


# ---------------------------------------------------------------- revolved sleeves
def revolve(profile, n=96, bore_index=None):
    """Closed solid from a closed (r, z) profile loop (all r > 0).
    Profile vertices listed in `bore_index` are scaled 1/cos(pi/n) so the faceted
    bore has its flats at the nominal radius (never undersized)."""
    k = 1 / math.cos(math.pi / n)
    pts = []
    for i, (r, z) in enumerate(profile):
        if bore_index and i in bore_index:
            r = r * k
        pts.append((r, z))
    m = G.Mesh()
    ang = [2 * math.pi * j / n for j in range(n)]
    def P(i, j):
        r, z = pts[i % len(pts)]
        return (r * math.cos(ang[j % n]), r * math.sin(ang[j % n]), z)
    for i in range(len(pts)):
        for j in range(n):
            m.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1))
    V, F = m.arrays()
    t = V[F]
    vol = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6
    if vol < 0:
        m.f = [(a, c, b) for a, b, c in m.f]
    return m


def sleeve_profile(bore, grooves):
    p = V2
    R, h = p['sleeve_od'] / 2, p['sleeve_h']
    rb = bore / 2
    cb = p['bore_chamfer']
    eb, et = p['sleeve_bottom_chamfer'], p['sleeve_top_chamfer']
    gd, gw, gs = p['groove_depth'], p['groove_w'], p['groove_step']
    prof = [(rb + cb, 0.0), (R - eb, 0.0), (R, eb)]
    # grooves: V-grooves on the outside, the top one 1.5 mm below the top
    zc = [h - 1.5 - i * gs for i in range(grooves)][::-1]     # ascending
    for z in zc:
        prof += [(R, z - gw / 2), (R - gd, z), (R, z + gw / 2)]
    prof += [(R, h - et), (R - et, h), (rb + cb, h), (rb, h - cb), (rb, cb)]
    bore_idx = {0, len(prof) - 3, len(prof) - 2, len(prof) - 1}
    return prof, bore_idx


def make_sleeves():
    out = G.Mesh()
    for i, b in enumerate(V2['sleeve_bores']):
        prof, bi = sleeve_profile(b, i + 1)
        s = revolve(prof, 96, bi)
        out.add(s, (V2['sleeve_od'] / 2 + i * (V2['sleeve_od'] + 6), V2['sleeve_od'] / 2, 0))
    return out


# ---------------------------------------------------------------- pins
def pin_v2(d, length, flat):
    """D-section pin lying on its flat (axis along Y).  Tip chamfers scale the
    section about the middle of the flat, so the flat stays on the bed for the
    whole length (v1 lifted the ends ~0.24 mm)."""
    r = d / 2
    yflat = -(r - flat)
    a0 = math.asin(yflat / r)
    a1 = math.pi - a0
    n = 48
    poly = [(r * math.cos(a0 + (a1 - a0) * k / n), r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    c = V2['pin_tip']
    s = (r - c) / r
    cx, cy = 0.0, yflat
    rings = []
    for z, sc in ((0, s), (c, 1), (length - c, 1), (length, s)):
        rings.append([(cx + sc * (x - cx), cy + sc * (y - cy), z) for x, y in poly])
    m = G.Mesh()
    ce = G.poly_centroid(poly)
    N = len(poly)
    for i in range(N):
        i1 = (i + 1) % N
        ct = (cx + s * (ce[0] - cx), cy + s * (ce[1] - cy))
        m.tri(rings[-1][i], rings[-1][i1], (*ct, length))
        m.tri(rings[0][i], (*ct, 0), rings[0][i1])
    for lo, up in zip(rings[:-1], rings[1:]):
        for i in range(N):
            i1 = (i + 1) % N
            m.quad(lo[i], lo[i1], up[i1], up[i])
    flat_m = G.Mesh()
    flat_m.add(m, rot_x90=True)
    return G.drop_to_bed(flat_m)


def make_pins():
    out = G.Mesh()
    x = 0.0
    for d, L, f in V2['pins']:
        pm = pin_v2(d, L, f)
        lo, hi = pm.bounds()
        out.add(pm, (x - lo[0], -lo[1], 0))
        x += (hi[0] - lo[0]) + 5
    return out


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'stl')
    os.makedirs(out, exist_ok=True)
    coupon, holes, (W, L) = make_coupon()
    parts = [(coupon, 'fit_test_v2_coupon.stl', 'fit test v2 coupon'),
             (make_sleeves(), 'fit_test_v2_sleeves.stl', 'fit test v2 sleeves'),
             (make_pins(), 'fit_test_v2_pins.stl', 'fit test v2 pins')]
    for m, fn, label in parts:
        m = G.drop_to_bed(m)
        m.write_stl(os.path.join(out, fn), label)
        c = G.check(m)
        lo, hi = m.bounds()
        c['size'] = tuple(round(float(v), 3) for v in hi - lo)
        print(fn, c)


if __name__ == '__main__':
    main()
