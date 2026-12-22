#!/usr/bin/env python3
"""Preview render of the v6 test set in use on the v5 hex plate.
Usage: python3 render_v6_preview.py [output_dir]"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_jig_v6 as V6          # noqa: E402  (puts v5 and v1 sources on the path)
import generate_jig as G              # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', '..', 'v5', 'source'))
import generate_jig_v5 as V5          # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', '..', 'source'))
import render_preview as R            # noqa: E402

BASE_C, PIN_C, ACC_C, ACC2 = (0.20, 0.50, 0.72), (0.90, 0.90, 0.92), (0.93, 0.62, 0.20), (0.85, 0.45, 0.25)
T = V5.PLATE_T


def wire_along(pts, z0, h=1.0, t=0.25):
    """Flat wire standing on edge along an open polyline."""
    P = np.asarray(pts, float)
    m = G.Mesh()
    nrm = []
    for i in range(len(P)):
        a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]
        d = b - a; d /= np.linalg.norm(d)
        nrm.append(np.array([-d[1], d[0]]))
    L = [P[i] + nrm[i] * t / 2 for i in range(len(P))]
    Rr = [P[i] - nrm[i] * t / 2 for i in range(len(P))]
    z1 = z0 + h
    for i in range(len(P) - 1):
        for (p, q) in ((L[i], L[i + 1]), (Rr[i + 1], Rr[i])):       # sides, facing out
            m.quad((*p, z1), (*q, z1), (*q, z0), (*p, z0))
        m.quad((*Rr[i], z1), (*Rr[i + 1], z1), (*L[i + 1], z1), (*L[i], z1))   # top, facing up
        m.quad((*L[i], z0), (*L[i + 1], z0), (*Rr[i + 1], z0), (*Rr[i], z0))   # bottom, facing down
    return m


def nearest(pts, x, y):
    return min(pts, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)


def main(out):
    hexm, hp = V5.make_hex_plate()
    objs = [R.obj(hexm, BASE_C, 0.08)]
    pins = []
    # press: fixed bar pins 30 apart on one row; sliding bar pins 6 rows (26 mm) further back, same columns
    mf, ms, _, _, _ = V6.press_pair()
    a = nearest(hp, 37.5, 10.0)
    b = (a[0] + 30, a[1])
    cx, cy = a[0] + 15, a[1]
    by = cy - (-V6.DEPTH - V6.FIXED_DEPTH / 2)          # crest line y on the plate
    objs.append(R.obj(mf, ACC_C, 0.1, (cx, by, T)))
    s0 = nearest(hp, a[0], a[1] + 6 * 4.33)
    open_by = 3.0                                      # shown slightly open (travel about 11 mm)
    objs.append(R.obj(ms, ACC2, 0.1, (cx, by + open_by, T)))
    pins += [a, b, s0, (s0[0] + 30, s0[1])]
    # a pressed scallop strip lying in front of the press
    xs = np.linspace(-V6.X_END, V6.X_END, 181)
    ys = V6.die_edge(V6.R_ARC, xs)
    objs.append(R.obj(wire_along(list(zip(xs + cx, ys + by - 26)), 0.0), R.SILVER, 0.6))
    # nested arc former on two pins, with three nested wire arcs beside it
    f0 = nearest(hp, 15, 50)
    pins += [f0, (f0[0] + 5, f0[1])]
    arc, _, _ = V6.nested_arc_former()
    objs.append(R.obj(arc, ACC_C, 0.1, (f0[0] + 2.5, f0[1] + 3.0, T)))
    for k, r in enumerate(V6.ARC_R):
        pts = [(36 + (r + 0.15) * math.cos(math.pi * i / 60), 47 + (r + 0.15) * math.sin(math.pi * i / 60)) for i in range(61)]
        objs.append(R.obj(wire_along(pts, T), R.SILVER, 0.6))
    # scrolls: left on one pin with a wound curl, right fixed on two pins
    sl, ol, _ = V6.scroll_former(+1)
    p = nearest(hp, 75, 50)
    pins.append(p)
    objs.append(R.obj(sl, ACC_C, 0.1, (p[0], p[1], T)))
    curl = [(p[0] + x * 1.03, p[1] + y * 1.03) for x, y in ol[5:-5]]
    objs.append(R.obj(wire_along(curl, T), R.SILVER, 0.6))
    sr, _, _ = V6.scroll_former(-1)
    q = nearest(hp, 95, 50)
    a2 = math.radians(-V6.SCROLL_FIX_ANGLE)
    pins += [q, nearest(hp, q[0] + 5 * math.cos(a2), q[1] + 5 * math.sin(a2))]
    objs.append(R.obj(sr, ACC_C, 0.1, (q[0], q[1], T)))
    rod = R.cyl(1.5, 20.0)
    for pp in set(pins):
        objs.append(R.obj(rod, PIN_C, 0.15, (pp[0], pp[1], 0)))
    img = R.render(objs, eye=(52, -95, 125), target=(52, 30, 6), W=1600, H=1100, fov=36)
    R.write_png(os.path.join(out, 'v6_preview_test_set.png'), img)


if __name__ == '__main__':
    o = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'images')
    os.makedirs(o, exist_ok=True)
    main(o)
