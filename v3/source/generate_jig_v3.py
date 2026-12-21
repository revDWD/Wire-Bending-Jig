#!/usr/bin/env python3
"""
Cloisonne wire-forming jig, v3: the all-printed final set (pure Python 3 + numpy).

Builds on the v1 mesh engine (../../source/generate_jig.py) and the v2 fit-test
parts (../../fit_test_v2/source/generate_fit_test_v2.py); both are unchanged.

What v3 is:
  * Base 140 x 32 x 9.5 mm, 18 rows of 3 mm holes and 17 rows of 2 mm holes, as v1,
    with hole sizes set directly (HOLE_3, HOLE_2 below) from the v2 fit test,
    plus row-index notches on both long edges at every 5th 3 mm row.
  * Printed pins sized for those holes, printed lying on a flat (v2 style).
  * Sleeves and rings as revolved parts with an elephant-foot chamfer (v2 style).
  * Two-pin shape formers (v1 shapes) with the v3 bore.

Edit the numbers in the PARAMETERS block and rerun:
    python3 generate_jig_v3.py [output_dir]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'source'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'fit_test_v2', 'source'))
import generate_jig as G            # noqa: E402  v1 engine (unchanged)
import generate_fit_test_v2 as F2   # noqa: E402  revolve() and pin_v2() (unchanged)

# ================================================================ PARAMETERS
# Hole sizes: modelled diameter across the flats (the printed hole will be a bit smaller).
HOLE_3 = 3.25        # v2 fit test: hole above 3 notches (tentative pick; 4 notches = 3.35)
HOLE_2 = 2.25        # v2 fit test: hole above 3 notches (tentative pick)
# Printed pins (nominal diameters; they print the same way as the v2 test pins).
PIN_3 = dict(d=3.0, length=20.0, flat=0.45, count=24)   # 10.5 mm stands above the base
PIN_2 = dict(d=2.0, length=14.0, flat=0.40, count=24)   # short: 4.5 mm above the base, less leverage
# Bore for sleeves, rings and formers that slide over a printed 3 mm pin.
BORE = 3.45          # assumption: one step looser than v1 for a printed D-flat pin; check with v2 sleeves
SLEEVE_ODS = (6, 7, 8, 9, 10, 11, 12, 14, 16)
SLEEVE_H = 8.0
RING_ODS = (18, 20, 22, 25)
RING_H = 6.0
FORMER_H = 6.0
FORMERS = G.FORMERS   # ovals 9x14, 12x18, 15x22 and leaves 10x18, 14x24 (width x length);
                      # teardrops (bulb radius, length): R6 x 18 and R6.5 x 22, i.e. 12 and 13 mm wide
# Row-index notches on the long edges, at these 3 mm rows (1 = first row)
INDEX_ROWS = (5, 10, 15)
INDEX_NOTCH_W, INDEX_NOTCH_D = 1.0, 0.5
# ===========================================================================

B = G.P   # base layout from v1: 140 x 32 x 9.5, pitch 3.75 / 5, band heights


def side_strip(x_in, x_out, ya, yb, notch_y=None):
    """Edge strip between x_in (towards the holes) and x_out (plate edge).
    Optional V-notch cut into the outer edge at notch_y. Returns convex cells (CCW)."""
    right = x_out > x_in
    if notch_y is None:
        return [dict(poly=G.rect(min(x_in, x_out), ya, max(x_in, x_out), yb))]
    w, d = INDEX_NOTCH_W, INDEX_NOTCH_D
    tip = x_out - d if right else x_out + d
    lo = [(x_in, ya), (x_out, ya), (x_out, notch_y - w / 2), (tip, notch_y), (x_in, notch_y)]
    hi = [(x_in, notch_y), (tip, notch_y), (x_out, notch_y + w / 2), (x_out, yb), (x_in, yb)]
    cells = []
    for p in (lo, hi):
        if G.poly_area(p) < 0:
            p = p[::-1]
        cells.append(dict(poly=p))
    return cells


def base_cells():
    L, W = B['base_L'], B['base_W']
    nrows = B['rows_3mm'] + B['rows_2mm']
    pitch, b3 = B['row_pitch'], B['band_3mm']
    b2 = 2 * pitch - b3
    y_first = (L - (nrows - 1) * pitch) / 2
    hw = W / 2
    ch = B['hole_chamfer']
    cells, holes = [], []
    cells.append(dict(poly=G.rounded_rect_end(-hw, 0, hw, y_first - b3 / 2, B['base_corner_r'], ('bl', 'br'))))
    marks = []
    for k in range(nrows):
        yc = y_first + k * pitch
        is3 = k % 2 == 0
        bh = b3 if is3 else b2
        ya, yb = yc - bh / 2, yc + bh / 2
        cp = B['col_pitch']
        nh = B['holes_per_3mm_row'] if is3 else B['holes_per_2mm_row']
        xs = [(-(nh - 1) / 2 + i) * cp for i in range(nh)]
        notch = yc if (is3 and (k // 2 + 1) in INDEX_ROWS) else None
        if notch is not None:
            marks.append(yc)
        cells += side_strip(xs[0] - cp / 2, -hw, ya, yb, notch)
        d = HOLE_3 if is3 else HOLE_2
        for x in xs:
            holes.append((x + hw, yc, d))
            cells.append(dict(poly=G.rect(x - cp / 2, ya, x + cp / 2, yb),
                              hole=dict(cx=x, cy=yc, r=d / 2, c=ch, n=B['seg_3'] if is3 else B['seg_2'])))
        cells += side_strip(xs[-1] + cp / 2, hw, ya, yb, notch)
    y1 = y_first + (nrows - 1) * pitch + b3 / 2
    cells.append(dict(poly=G.rounded_rect_end(-hw, y1, hw, L, B['base_corner_r'], ('tr', 'tl'))))
    return cells, holes, marks


def make_base():
    cells, holes, marks = base_cells()
    m = G.build_plate(cells, B['base_T'])
    return G.placed(m, B['base_W'] / 2, 0, 0), holes, marks


def make_pins(spec, per_row=12):
    pin = F2.pin_v2(spec['d'], spec['length'], spec['flat'])
    lo, hi = pin.bounds()
    w = hi[0] - lo[0]
    out = G.Mesh()
    for i in range(spec['count']):
        r, c = divmod(i, per_row)
        out.add(pin, (c * (w + 3) - lo[0], r * (spec['length'] + 5) - lo[1], 0))
    return out


def sleeve_v3(od, h):
    """Plain revolved sleeve: bore BORE, 0.3 bore chamfers, 0.5 bottom outer chamfer (0.3 on OD <= 7), 0.3 top."""
    R, rb, cb = od / 2, BORE / 2, 0.3
    eb = 0.5 if od > 7 else 0.3     # keep the bottom ring >= ~0.7 mm on the smallest sleeves
    prof = [(rb + cb, 0.0), (R - eb, 0.0), (R, eb), (R, h - 0.3), (R - 0.3, h),
            (rb + cb, h), (rb, h - cb), (rb, cb)]
    return F2.revolve(prof, 96, {0, 5, 6, 7})


def make_sleeves():
    out = G.Mesh()
    x = 0.0
    for od in SLEEVE_ODS:
        out.add(sleeve_v3(od, SLEEVE_H), (x + od / 2, max(SLEEVE_ODS) / 2, 0))
        x += od + 4
    x = 0.0
    y = max(SLEEVE_ODS) + 5
    for od in RING_ODS:
        out.add(sleeve_v3(od, RING_H), (x + od / 2, y + max(RING_ODS) / 2, 0))
        x += od + 4
    return out


def make_formers():
    old = G.P['sleeve_bore']
    G.P['sleeve_bore'] = BORE          # former_cells reads the bore from G.P
    G.P['former_h'] = FORMER_H
    try:
        return G.make_former_plate()
    finally:
        G.P['sleeve_bore'] = old


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'stl')
    os.makedirs(out, exist_ok=True)
    base, holes, marks = make_base()
    t3 = f"{HOLE_3:.2f}".replace('.', 'p'); t2 = f"{HOLE_2:.2f}".replace('.', 'p')
    parts = [
        (base, f"v3_base_holes_{t3}_{t2}.stl", f"v3 base, holes {HOLE_3}/{HOLE_2}"),
        (make_pins(PIN_3), "v3_pins_3mm_x24.stl", "v3 printed pins 3.0 x 20"),
        (make_pins(PIN_2), "v3_pins_2mm_x24.stl", "v3 printed pins 2.0 x 14"),
        (make_sleeves(), "v3_sleeves_and_rings.stl", f"v3 sleeves and rings, bore {BORE}"),
        (make_formers(), "v3_shape_formers.stl", f"v3 shape formers, bore {BORE}"),
    ]
    for m, fn, label in parts:
        m = G.drop_to_bed(m)
        m.write_stl(os.path.join(out, fn), label)
        c = G.check(m)
        lo, hi = m.bounds()
        c['size'] = tuple(round(float(v), 3) for v in hi - lo)
        print(fn, c, flush=True)
    print('index notches at y =', [round(y, 3) for y in marks])


if __name__ == '__main__':
    main()
