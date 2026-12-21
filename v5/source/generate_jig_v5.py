#!/usr/bin/env python3
"""
Cloisonne wire-forming jig, v5: new hole layouts and forming tools (pure Python 3 + numpy).

Builds on v1-v4, which are unchanged. Every v5 part takes the same printed
3 mm pins (holes 3.25 mm) and every accessory has the same 3.45 mm bore, so
sleeves, rings, formers and mandrels from earlier versions work on the new
plates, and the new tools work on the original base.

  1. Hex plate: 3 mm holes on a 60-degree (triangular) grid, 5 mm apart in
     three directions, for stars, hexagons, chevrons and honeycomb patterns.
  2. Rosette plate: a centre hole and rings of holes every 5 mm out to
     30 mm radius (6, 12, 18 ... 36 holes); holes line up on spokes every
     60 degrees, for flowers, mandalas and anything symmetrical.
  3. Angle blocks (30, 45, 60, 90 and 120 degrees) and straight wall bars,
     each on two pins 5 mm apart so they cannot turn.
  4. Example shape formers made from SVG drawings by svg_former.py.

Usage: python3 generate_jig_v5.py [output_dir]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'v4', 'source'))
import generate_jig_v4 as V4          # noqa: E402  (puts v1-v3 sources on the path)
import generate_jig as G              # noqa: E402
import svg_former as SF               # noqa: E402

# ================================================================ PARAMETERS
HOLE_3 = 3.25          # same as v3/v4: printed 3 mm pins push in firmly
PLATE_T = 9.5          # same thickness as the base, so pins stand at the same height
PITCH = 5.0            # hole spacing on every plate (= base row pitch for 3 mm holes)
HOLE_CH, HOLE_SEG = 0.3, 48
BORE = V4.BORE         # 3.45
TOOL_H = 6.0           # angle blocks and wall bars, same as formers

HEX_W, HEX_H = 105.0, 64.0     # hex plate outline (mm), corner radius 4
HEX_COLS, HEX_ROWS = 20, 13    # holes in the long rows / number of rows
ROSETTE_RINGS = 6              # rings at 5, 10 ... 30 mm radius; ring k has 6k holes
ROSETTE_D = 68.0

ANGLES = (30, 45, 60, 90, 120)  # angle-block tip angles (degrees)
TIP_R = 0.6                     # tip rounding, about one wire thickness
WALL_BARS = (2, 3, 4, 2, 3, 4)  # pins per wall bar (two of each)
WALL_W = 6.0

EXAMPLES = (('star', 30.0), ('paisley', 22.0), ('cloud', 22.0))   # SVG name, longest side (mm)
# ===========================================================================

NEED = BORE / 2 + 0.3 + 1.0    # bore radius + chamfer + 1 mm wall: minimum bore-to-edge distance


def hole(cx, cy):
    return dict(cx=cx, cy=cy, r=HOLE_3 / 2, c=HOLE_CH, n=HOLE_SEG)


def plate_cells(outline, centres, reach=2.2 * PITCH):
    """One convex cell per hole (Voronoi cells clipped to a convex outline)."""
    cells = []
    for i, (x, y) in enumerate(centres):
        poly = outline
        for j, (ox, oy) in enumerate(centres):
            if i == j or abs(ox - x) > reach or abs(oy - y) > reach:
                continue
            poly = V4.clip(poly, ox - x, oy - y, (ox * ox + oy * oy - x * x - y * y) / 2)
        cells.append(dict(poly=poly, hole=hole(x, y)))
    return cells


# ---------------------------------------------------------------- 1. hex plate
def hex_centres():
    dy = PITCH * math.sqrt(3) / 2
    pts = []
    for r in range(HEX_ROWS):
        y = (r - (HEX_ROWS - 1) / 2) * dy
        n = HEX_COLS if r % 2 == 0 else HEX_COLS - 1
        for c in range(n):
            pts.append(((c - (n - 1) / 2) * PITCH, y))
    return pts


def make_hex_plate():
    outline = V4.rounded_rect(HEX_W, HEX_H, 4.0)
    pts = hex_centres()
    m = G.build_plate(plate_cells(outline, pts), PLATE_T)
    return G.placed(m, HEX_W / 2, HEX_H / 2, 0), [(x + HEX_W / 2, y + HEX_H / 2) for x, y in pts]


# ---------------------------------------------------------------- 2. rosette plate
def rosette_centres():
    pts = [(0.0, 0.0)]
    for k in range(1, ROSETTE_RINGS + 1):
        n = 6 * k
        for j in range(n):
            a = 2 * math.pi * j / n
            pts.append((PITCH * k * math.cos(a), PITCH * k * math.sin(a)))
    return pts


def make_rosette_plate():
    outline = V4.circle(0, 0, ROSETTE_D / 2, 192)
    pts = rosette_centres()
    m = G.build_plate(plate_cells(outline, pts, reach=3 * PITCH), PLATE_T)
    R = ROSETTE_D / 2
    return G.placed(m, R, R, 0), [(x + R, y + R) for x, y in pts]


# ---------------------------------------------------------------- 3. angle blocks, wall bars
def angle_block(deg):
    """Tip at the origin pointing to -x; two bores on the +x axis, PITCH apart.
    Both sides run straight from the tip at +/-deg/2 until they meet the round back."""
    h = math.radians(deg) / 2
    d1 = math.ceil(NEED / math.sin(h) * 2) / 2         # first bore far enough from both sides
    d2 = d1 + PITCH
    tipc = TIP_R / math.sin(h)                          # tip circle touches both sides
    s = d2 + NEED
    pts = V4.circle(tipc, 0, TIP_R, 48)
    pts += [(s * math.cos(h), s * math.sin(h)), (s * math.cos(h), -s * math.sin(h))]
    pts += V4.circle(d2, 0, NEED, 96)
    outline = V4.hull(pts)
    # keep only material that the straight sides allow (the side points can poke past the back)
    outline = V4.clip(outline, 1, 0, d2 + NEED)
    cells = V4.voronoi_cells(outline, [(d1, 0.0), (d2, 0.0)])
    m = G.build_plate(cells, TOOL_H)
    return G.placed(m, -(d1 + d2) / 2, 0, 0), (d1, d2)


def wall_bar(n):
    L = PITCH * (n - 1) + WALL_W
    outline = V4.rounded_rect(L, WALL_W, 0.8)
    bores = [((k - (n - 1) / 2) * PITCH, 0.0) for k in range(n)]
    return G.build_plate(V4.voronoi_cells(outline, bores), TOOL_H)


def make_tools():
    out = G.Mesh()
    x = 0.0
    info = []
    for a in ANGLES:
        m, (d1, d2) = angle_block(a)
        lo, hi = m.bounds()
        out.add(m, (x - lo[0], -lo[1], 0))
        info.append((f'angle {a}', round(hi[0] - lo[0], 2), round(hi[1] - lo[1], 2), f'bores {d1}/{d2} from tip'))
        x += hi[0] - lo[0] + 5
    y = 22.0
    x = 0.0
    for n in WALL_BARS:
        m = wall_bar(n)
        lo, hi = m.bounds()
        out.add(m, (x - lo[0], y - lo[1], 0))
        info.append((f'wall bar {n} pins', round(hi[0] - lo[0], 2), round(hi[1] - lo[1], 2), ''))
        x += hi[0] - lo[0] + 5
    return out, info


# ---------------------------------------------------------------- 4. example SVG formers
def make_examples():
    out = G.Mesh()
    x = 0.0
    info = []
    for name, size in EXAMPLES:
        m, outline, b, clear = SF.former_from_svg(os.path.join(HERE, '..', 'examples', name + '.svg'), size, TOOL_H)
        lo, hi = m.bounds()
        out.add(m, (x - lo[0], -lo[1], 0))
        info.append((name, round(hi[0] - lo[0], 2), round(hi[1] - lo[1], 2), f'{len(b)} bores, clearance {clear:.2f}'))
        x += hi[0] - lo[0] + 5
    return out, info


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'stl')
    os.makedirs(out, exist_ok=True)
    tools, tinfo = make_tools()
    ex, einfo = make_examples()
    parts = [
        (make_hex_plate()[0], 'v5_hex_plate_3p25.stl', 'hex (60 deg) plate, 3 mm holes 3.25'),
        (make_rosette_plate()[0], 'v5_rosette_plate_3p25.stl', 'rosette plate, 3 mm holes 3.25'),
        (tools, 'v5_angle_blocks_and_wall_bars.stl', 'angle blocks 30-120 deg and wall bars, bore 3.45'),
        (ex, 'v5_svg_former_examples.stl', 'shape formers from SVG: star, paisley, cloud'),
    ]
    for m, fn, label in parts:
        m = G.drop_to_bed(m)
        m.write_stl(os.path.join(out, fn), label)
        c = G.check(m)
        lo, hi = m.bounds()
        c['size'] = tuple(round(float(v), 3) for v in hi - lo)
        print(fn, c, flush=True)
    for i in tinfo + einfo:
        print('  ', i)
    print('hex holes', len(hex_centres()), 'rosette holes', len(rosette_centres()))


if __name__ == '__main__':
    main()
