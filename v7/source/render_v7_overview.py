#!/usr/bin/env python3
"""Overview picture of every v7 part, laid out by folder.
Usage: python3 render_v7_overview.py [output_dir]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import generate_jig_v7 as V7      # noqa: E402  (puts every earlier source on the path)
import generate_jig as G          # noqa: E402
import render_preview as R        # noqa: E402

COL = {'1_bases': (0.20, 0.50, 0.72), '2_pins': (0.90, 0.90, 0.92), '3_circles': (0.93, 0.62, 0.20),
       '4_formers': (0.85, 0.45, 0.25), '5_angles': (0.55, 0.70, 0.35), '6_patterns': (0.75, 0.40, 0.55)}


def main(out):
    objs = []
    x = y = 0.0
    row_h = 0.0
    last = None
    for folder, stem, m, _ in V7.parts():
        if stem.endswith('_x24_optional') or stem == 'pins_3mm_x24':
            continue
        m = G.drop_to_bed(m)
        lo, hi = m.bounds()
        w, h = hi[0] - lo[0], hi[1] - lo[1]
        if folder != last and last is not None or x + w > 270:
            x = 0.0; y -= row_h + 8; row_h = 0.0
        last = folder
        objs.append(R.obj(m, COL[folder], 0.1, (x - lo[0], y - hi[1], 0)))
        x += w + 6
        row_h = max(row_h, h)
    img = R.render(objs, eye=(135, y - 120, 400), target=(135, y / 2 - 15, 0), W=1600, H=1400, fov=40)
    R.write_png(os.path.join(out, 'v7_all_parts_overview.png'), img)


if __name__ == '__main__':
    o = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'images')
    os.makedirs(o, exist_ok=True)
    main(o)
