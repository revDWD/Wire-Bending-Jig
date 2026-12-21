#!/usr/bin/env python3
"""Preview renders of the v5 parts (uses ../../source/render_preview.py).
Usage: python3 render_v5_preview.py [output_dir]"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_jig_v5 as V5          # noqa: E402  (puts v1-v4 sources on the path)
import generate_jig as G              # noqa: E402
import svg_former as SF               # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', '..', 'source'))
import render_preview as R            # noqa: E402

BASE_C, PIN_C, ACC_C = (0.20, 0.50, 0.72), (0.90, 0.90, 0.92), (0.93, 0.62, 0.20)
T = V5.PLATE_T


def nearest(pts, x, y):
    return min(pts, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)


def rod():
    return R.cyl(1.5, 20.0)


def in_use(out):
    hexm, hp = V5.make_hex_plate()
    ros, rp = V5.make_rosette_plate()
    rx = V5.HEX_W + 12                                   # rosette to the right of the hex plate
    rp = [(x + rx, y) for x, y in rp]
    objs = [R.obj(hexm, BASE_C, 0.08), R.obj(ros, BASE_C, 0.08, (rx, 0, 0))]
    pins = []
    # hex plate: six pins on a hexagon round a centre pin, wire wrapped as a hexagon
    c = nearest(hp, 24, 32)
    ring = [nearest(hp, c[0] + 5 * math.cos(math.radians(60 * k)), c[1] + 5 * math.sin(math.radians(60 * k)))
            for k in range(6)]
    pins += ring
    objs.append(R.obj(R.wire_band([(x, y, 1.5) for x, y in ring], T, 1.3), R.SILVER, 0.6))
    # hex plate: 60-degree angle block on two pins, pointing left
    a, b = nearest(hp, 55, 32), nearest(hp, 60, 32)
    pins += [a, b]
    blk, _ = V5.angle_block(60)
    objs.append(R.obj(blk, (0.93, 0.62, 0.20), 0.1, ((a[0] + b[0]) / 2, a[1], T)))
    # hex plate: wall bar on three pins
    w = [nearest(hp, 77.5 + 5 * k, 48) for k in range(3)]
    pins += w
    objs.append(R.obj(V5.wall_bar(3), ACC_C, 0.1, (w[1][0], w[1][1], T)))
    # hex plate: star former from the SVG example, on two pins
    sm, so, sb, _ = SF.former_from_svg(os.path.join(HERE, '..', 'examples', 'star.svg'), 30.0, V5.TOOL_H)
    s0 = nearest(hp, 80, 18)
    s1 = (s0[0] + 5, s0[1])
    pins += [s0, s1]
    objs.append(R.obj(sm, ACC_C, 0.1, (s0[0] + 2.5, s0[1], T)))
    # rosette: six wire petals, each wrapped round a ring-1 pin and a ring-3 pin on one spoke
    cx, cy = nearest(rp, rx + 34, 34)
    for k in range(6):
        a = math.radians(60 * k)
        p = nearest(rp, cx + 15 * math.cos(a), cy + 15 * math.sin(a))
        q = nearest(rp, cx + 5 * math.cos(a), cy + 5 * math.sin(a))
        pins += [p, q]
        objs.append(R.obj(R.wire_band([(q[0], q[1], 1.5), (p[0], p[1], 1.5)], T, 1.3), R.SILVER, 0.6))
    for p in set(pins):
        objs.append(R.obj(rod(), PIN_C, 0.15, (p[0], p[1], 0)))
    img = R.render(objs, eye=(92, -120, 175), target=(90, 30, 4), W=1600, H=1000, fov=34)
    R.write_png(os.path.join(out, 'v5_preview_in_use.png'), img)


def parts(out):
    tools, _ = V5.make_tools()
    ex, _ = V5.make_examples()
    objs = [R.obj(tools, ACC_C, 0.1, (0, 0, 0)), R.obj(ex, ACC_C, 0.1, (0, 40, 0))]
    img = R.render(objs, eye=(60, -75, 105), target=(60, 30, 2), W=1600, H=1000, fov=36)
    R.write_png(os.path.join(out, 'v5_preview_tools_and_formers.png'), img)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'images')
    os.makedirs(out, exist_ok=True)
    in_use(out)
    parts(out)
