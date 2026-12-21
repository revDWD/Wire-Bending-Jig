#!/usr/bin/env python3
"""Preview renders for the v3 all-printed jig (uses ../../source/render_preview.py).
Usage: python3 render_v3_preview.py [output_dir]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'source'))
import generate_jig_v3 as V3      # noqa: E402
import generate_jig as G          # noqa: E402
import render_preview as R        # noqa: E402

BASE_C = (0.20, 0.50, 0.72)
PIN_C = (0.90, 0.90, 0.92)        # printed pins: white PLA
ACC_C = (0.93, 0.62, 0.20)


def hero(out):
    base, holes, _ = V3.make_base()
    T = G.P['base_T']
    h3 = [(x, y) for x, y, d in holes if d == V3.HOLE_3]
    h2 = [(x, y) for x, y, d in holes if d == V3.HOLE_2]
    def near(lst, x, y):
        return min(lst, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
    objs = [R.obj(base, BASE_C, 0.08)]
    pins3, pins2 = [], []
    # teardrop former on two pins, wire around it
    a = near(h3, 8.5, 21.25); b = near(h3, 13.5, 21.25)
    pins3 += [a, b]
    V3.G.P['sleeve_bore'] = V3.BORE
    cells, outline = G.former_cells('teardrop', (6.5, 22))
    former = G.build_plate(cells, V3.FORMER_H)
    cx, cy = (a[0] + b[0]) / 2, a[1]
    objs.append(R.obj(former, ACC_C, 0.1, (cx, cy, T)))
    objs.append(R.obj(R.wire_band([(cx + x, cy + y, 0.0) for x, y in outline[::2]], T, 1.3), R.SILVER, 0.6))
    # two sleeves and a 2 mm pin with a wire loop
    p1 = near(h3, 8.5, 62.5); p2 = near(h3, 23.5, 62.5); p3 = near(h2, 16, 73.75)
    pins3 += [p1, p2]; pins2 += [p3]
    for p, od in ((p1, 10), (p2, 8)):
        objs.append(R.obj(V3.sleeve_v3(od, V3.SLEEVE_H), ACC_C, 0.1, (p[0], p[1], T)))
    objs.append(R.obj(R.wire_band([(p1[0], p1[1], 5.0), (p2[0], p2[1], 4.0), (p3[0], p3[1], 1.0)], T, 1.3), R.SILVER, 0.6))
    # ring with a wire circle
    q = near(h3, 16, 100)
    pins3.append(q)
    objs.append(R.obj(V3.sleeve_v3(20, V3.RING_H), ACC_C, 0.1, (q[0], q[1], T)))
    objs.append(R.obj(R.wire_band([(q[0], q[1], 10.0)], T, 1.3), R.SILVER, 0.6))
    # a scroll of bare pins
    for p in [near(h3, 3.5, 118.75), near(h3, 28.5, 118.75), near(h3, 16, 126.25)]:
        pins3.append(p)
    for p in [near(h2, 6, 115), near(h2, 26, 115), near(h2, 16, 122.5)]:
        pins2.append(p)
    rod3 = R.cyl(1.5, V3.PIN_3['length']); rod2 = R.cyl(1.0, V3.PIN_2['length'])
    for p in pins3:
        objs.append(R.obj(rod3, PIN_C, 0.15, (p[0], p[1], 0)))
    for p in pins2:
        objs.append(R.obj(rod2, PIN_C, 0.15, (p[0], p[1], 0)))
    img = R.render(objs, eye=(135, -70, 120), target=(16, 66, 6), W=1600, H=1200, fov=30)
    R.write_png(os.path.join(out, 'v3_preview_in_use.png'), img)


def parts(out):
    import numpy as np
    base, _, _ = V3.make_base()
    V, F = base.arrays()
    V = np.stack([V[:, 1], -V[:, 0] + 32, V[:, 2]], 1)
    objs = [(V + np.array([0, 62, 0]), F, np.array(BASE_C), 0.08)]
    objs.append(R.obj(V3.make_sleeves(), ACC_C, 0.1, (0, 0, 0)))
    objs.append(R.obj(V3.make_formers(), ACC_C, 0.1, (132, 0, 0)))
    objs.append(R.obj(V3.make_pins(V3.PIN_3), PIN_C, 0.15, (150, 56, 0)))
    objs.append(R.obj(V3.make_pins(V3.PIN_2), PIN_C, 0.15, (226, 56, 0)))
    allV = np.concatenate([o[0] for o in objs])
    c = (allV.min(0) + allV.max(0)) / 2
    img = R.render(objs, eye=(c[0] + 40, c[1] - 230, 280), target=(c[0], c[1] + 5, 0), W=1600, H=1000, fov=40)
    R.write_png(os.path.join(out, 'v3_preview_parts.png'), img)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'images')
    os.makedirs(out, exist_ok=True)
    hero(out)
    parts(out)
