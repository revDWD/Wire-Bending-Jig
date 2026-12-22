#!/usr/bin/env python3
"""
Cloisonne wire jig, v7: the complete set, one STL per part.

Collects the parts worth keeping from v3-v6 and writes each one as its own
file, so any part can be picked and printed on its own:

  1_bases/     hex plate, rosette plate, and the square base (optional)
  2_pins/      3 mm pins (single and a set of 24); 2 mm pins for the square base
  3_circles/   sleeves 6-16 mm, rings 18-25 mm, stepped mandrels
  4_formers/   ovals, leaves, teardrops, hearts, squares, egg, half-moon, multi-pin shapes
  5_angles/    angle blocks 30-120 degrees and wall bars
  6_patterns/  wave press bars, nested arc former, scroll formers left and right

No geometry changes: each part comes from the generator of the version that
introduced it (validated there). Pure Python 3 + numpy.

Usage: python3 generate_jig_v7.py [output_dir]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
for sub in ('source', 'v3/source', 'v4/source', 'v5/source', 'v6/source'):
    sys.path.insert(0, os.path.join(ROOT, sub))

import generate_jig as G          # noqa: E402  v1 mesh engine, v1 formers
import generate_jig_v3 as V3      # noqa: E402  square base, pins, sleeves and rings
import generate_jig_v4 as V4      # noqa: E402  more formers, mandrels, 2.35 holes
import generate_jig_v5 as V5      # noqa: E402  hex and rosette plates, angle blocks, wall bars
import generate_jig_v6 as V6      # noqa: E402  pattern tools


def pin_set(spec, count, per_row=12):
    return V3.make_pins(dict(spec, count=count), per_row)


def v1_formers():
    """v3 shape formers (v1 outlines with the 3.45 bore), one mesh each."""
    old = G.P['sleeve_bore'], G.P.get('former_h')
    G.P['sleeve_bore'], G.P['former_h'] = V3.BORE, V3.FORMER_H
    try:
        out = []
        for shape, s in G.FORMERS:
            cells, _ = G.former_cells(shape, s)
            w, l = s
            out.append((f'{shape}_{w:g}x{l:g}'.replace('.', 'p'), f'{shape} {w:g} x {l:g}',
                        G.build_plate(cells, V3.FORMER_H)))
        return out
    finally:
        G.P['sleeve_bore'] = old[0]
        if old[1] is not None:
            G.P['former_h'] = old[1]


def slug(name):
    return (name.replace(' x ', 'x').replace(' ', '_').replace('-', '').lower())


def parts():
    P = []   # (folder, file stem, mesh, description)
    # 1. bases
    P.append(('1_bases', 'hex_plate_105x64', V5.make_hex_plate()[0], 'Hex (60 deg) plate, 254 holes for 3 mm pins'))
    P.append(('1_bases', 'rosette_plate_68', V5.make_rosette_plate()[0], 'Radial rosette plate, 127 holes for 3 mm pins'))
    V3.HOLE_3, V3.HOLE_2 = V4.HOLE_3, V4.HOLE_2
    P.append(('1_bases', 'square_base_140x32_optional', V3.make_base()[0],
              'Square base (optional): 3 mm and 2 mm holes; needs 2 mm pins for the 2 mm rows'))
    # 2. pins
    P.append(('2_pins', 'pin_3mm_single', pin_set(V3.PIN_3, 1), 'One 3 mm pin, 20 mm long'))
    P.append(('2_pins', 'pins_3mm_x24', pin_set(V3.PIN_3, 24), '24 x 3 mm pins'))
    P.append(('2_pins', 'pin_2mm_single_optional', pin_set(V3.PIN_2, 1), 'One 2 mm pin (square base only)'))
    P.append(('2_pins', 'pins_2mm_x24_optional', pin_set(V3.PIN_2, 24), '24 x 2 mm pins (square base only)'))
    # 3. circles
    for od in V3.SLEEVE_ODS:
        P.append(('3_circles', f'sleeve_{od:02d}mm', V3.sleeve_v3(od, V3.SLEEVE_H), f'Sleeve {od} mm'))
    for od in V3.RING_ODS:
        P.append(('3_circles', f'ring_{od:02d}mm', V3.sleeve_v3(od, V3.RING_H), f'Ring {od} mm'))
    for ods, step in V4.MANDRELS:
        kind = 'even' if ods[0] % 2 == 0 else 'odd'
        P.append(('3_circles', f'mandrel_{min(ods)}-{max(ods)}mm_{kind}', V4.mandrel(ods, step),
                  f'Stepped mandrel {", ".join(str(o) for o in ods[::-1])} mm'))
    # 4. formers
    for stem, desc, m in v1_formers():
        P.append(('4_formers', stem, m, desc))
    for name, cells in V4.new_formers():
        P.append(('4_formers', slug(name), G.build_plate(cells, V4.FORMER_H), name))
    # 5. angles
    for a in V5.ANGLES:
        P.append(('5_angles', f'angle_block_{a:03d}deg', V5.angle_block(a)[0], f'Angle block {a} deg'))
    for n in sorted(set(V5.WALL_BARS)):
        P.append(('5_angles', f'wall_bar_{n}pin', V5.wall_bar(n), f'Wall bar, {n} pins'))
    # 6. pattern tools
    mf, ms, _, _, _ = V6.press_pair()
    P.append(('6_patterns', 'wave_press_25mm_fixed_bar', mf, 'Wave press, fixed bar (three 25 mm scallops)'))
    P.append(('6_patterns', 'wave_press_25mm_sliding_bar', ms, 'Wave press, sliding bar (print with the fixed bar)'))
    P.append(('6_patterns', 'nested_arc_former_R12_R9_R6', V6.nested_arc_former()[0], 'Nested arc former R12 / R9 / R6'))
    P.append(('6_patterns', 'scroll_former_left', V6.scroll_former(+1)[0], 'Scroll former, left'))
    P.append(('6_patterns', 'scroll_former_right', V6.scroll_former(-1)[0], 'Scroll former, right'))
    return P


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'stl')
    rows = []
    for folder, stem, m, desc in parts():
        os.makedirs(os.path.join(out, folder), exist_ok=True)
        m = G.drop_to_bed(m)
        fn = os.path.join(folder, stem + '.stl')
        m.write_stl(os.path.join(out, fn), desc)
        c = G.check(m)
        lo, hi = m.bounds()
        size = 'x'.join(f'{float(v):.1f}' for v in hi - lo)
        ok = c['open_edges'] == 0 and c['dup_directed_edges'] == 0 and c['volume'] > 0
        rows.append((fn, desc, size, float(c['volume']), ok))
        print(f"{'OK ' if ok else 'BAD'} {fn:55s} {size:>18s} {c['volume']:9.0f} mm3", flush=True)
    failed = sum(not r[4] for r in rows)
    print(len(rows), 'parts,', failed, 'failed checks')
    if failed:
        raise SystemExit(1)
    return rows


if __name__ == '__main__':
    main()
