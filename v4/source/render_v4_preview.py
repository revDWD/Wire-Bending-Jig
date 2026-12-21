#!/usr/bin/env python3
"""Preview renders of the v4 additions (uses ../../source/render_preview.py).
Usage: python3 render_v4_preview.py [output_dir]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_jig_v4 as V4          # noqa: E402  (puts v1/v2/v3 sources on the path)
import generate_jig_v3 as V3          # noqa: E402
import generate_jig as G              # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', '..', 'source'))
import render_preview as R            # noqa: E402

BASE_C, PIN_C, ACC_C = (0.20, 0.50, 0.72), (0.90, 0.90, 0.92), (0.93, 0.62, 0.20)


def in_use(out):
    V3.HOLE_3, V3.HOLE_2 = V4.HOLE_3, V4.HOLE_2
    base, holes, _ = V3.make_base()
    T = G.P['base_T']
    h3 = [(x, y) for x, y, d in holes if abs(d - V4.HOLE_3) < 1e-6]
    def at(x, y):
        return min(h3, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
    objs = [R.obj(base, BASE_C, 0.08)]
    pins = []
    F = dict(V4.new_formers())
    # heart on two pins 5 apart (small heart bores at +/-2.5)
    a, b = at(8.5, 21.25), at(13.5, 21.25)
    pins += [a, b]
    objs.append(R.obj(G.build_plate(F['heart 14 x 13'], V4.FORMER_H), ACC_C, 0.1, ((a[0] + b[0]) / 2, a[1], T)))
    # 3-pin triangle: bores (-5,0),(5,0),(0,7.5)
    c0 = at(16, 51.25)
    tri = [(c0[0] - 5, c0[1]), (c0[0] + 5, c0[1]), (c0[0], c0[1] + 7.5)]
    pins += tri
    objs.append(R.obj(G.build_plate(F['3-pin triangle'], V4.FORMER_H), ACC_C, 0.1, (c0[0], c0[1], T)))
    # stepped mandrel (even sizes) on one pin, with a wire ring on the 14 mm step
    m = at(16, 96.25)
    pins.append(m)
    ods, step = V4.MANDRELS[0]
    objs.append(R.obj(V4.mandrel(ods, step), ACC_C, 0.1, (m[0], m[1], T)))
    k = ods.index(14)
    objs.append(R.obj(R.wire_band([(m[0], m[1], 7.0)], T + (k) * step, 1.3), R.SILVER, 0.6))
    # rounded square on two pins
    s0, s1 = at(8.5, 126.25), at(13.5, 126.25)
    pins += [s0, s1]
    objs.append(R.obj(G.build_plate(F['rounded square 12'], V4.FORMER_H), ACC_C, 0.1, ((s0[0] + s1[0]) / 2, s0[1], T)))
    rod = R.cyl(1.5, 20.0)
    for p in pins:
        objs.append(R.obj(rod, PIN_C, 0.15, (p[0], p[1], 0)))
    img = R.render(objs, eye=(135, -70, 120), target=(16, 70, 8), W=1600, H=1200, fov=30)
    R.write_png(os.path.join(out, 'v4_preview_in_use.png'), img)


def parts(out):
    fo, _ = V4.make_new_former_plate()
    objs = [R.obj(fo, ACC_C, 0.1, (0, 0, 0)), R.obj(V4.make_mandrels(), ACC_C, 0.1, (125, 0, 0)),
            R.obj(V4.check_strip(), BASE_C, 0.08, (125, 28, 0))]
    img = R.render(objs, eye=(95, -110, 130), target=(88, 22, 3), W=1600, H=1000, fov=36)
    R.write_png(os.path.join(out, 'v4_preview_new_parts.png'), img)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'images')
    os.makedirs(out, exist_ok=True)
    in_use(out)
    parts(out)
