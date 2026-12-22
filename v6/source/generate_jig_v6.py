#!/usr/bin/env python3
"""
Cloisonne wire jig, v6 test set: pattern-building tools (pure Python 3 + numpy).

Repeat units for real cloisonne patterns, made identical every time. Every
tool sits on the printed 3 mm pins (bores 3.45 mm), so the square base, hex
plate and rosette plate act as the workbench.

  1. Wave press pair: a fixed bar on two pins and a sliding bar on two pins
     in slots; squeezing a wire between them forms three 25 mm scallops.
  2. Nested arc former: stepped half-discs R12 / R9 / R6 for seigaiha fans.
  3. Scroll formers, left and right: one-turn spiral cams, R4 -> R9.

Wire is 1 mm tall (David). Thickness is assumed (WIRE_T) and sets the press gap.

Usage: python3 generate_jig_v6.py [output_dir]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'v5', 'source'))
import svg_former as SF               # noqa: E402  (polygon tools, ear clipping; puts v1 on the path)
import generate_jig as G              # noqa: E402

# ================================================================ PARAMETERS
BORE = 3.45            # slides over a printed 3 mm pin, like every accessory
CH = 0.3               # bore / slot chamfer, top and bottom
WALL = 1.2             # minimum material round a bore
WIRE_T = 0.25          # ASSUMED wire thickness (mm); wire height is 1 mm
TOOL_H = 6.0

# 1. wave press
PITCH = 25.0           # one scallop
DEPTH = 6.25           # scallop depth (cusp below crest)
N_SCALLOPS = 3
LEAD = 4.0             # flat lead-in at each end
GAP = WIRE_T + 0.10    # between the two die faces
PIN_SPAN = 30.0        # fixed-bar pins: 6 holes on the hex plate, 4 rows on the square base
FIXED_DEPTH = 10.0     # fixed bar body below the cusps
SLOT_Y = (3.0, 15.0)   # pin centre range in the sliding bar's slots (from the crest line):
                       # closed, the pins sit near the top end (hex plate 6 rows back: 14.7;
                       # square base 25 mm across: 13.75), leaving 10-11 mm to open for loading
SLIDE_TOP = 20.0       # sliding bar body above the crest line

# 2. nested arc former
ARC_R = (12.0, 9.0, 6.0)      # bottom to top
ARC_STEP = 2.5
ARC_BACK = (8.5, 7.5, 6.5)    # depth of the back block behind each half-disc
ARC_BACK_W = (12.0, 9.0, 6.0)  # half-width of the back block (= radius, so the flat sides run straight back)
ARC_BORES = ((-2.5, -3.0), (2.5, -3.0))

# 3. scroll formers
SCROLL_R0, SCROLL_R1 = 4.0, 9.0   # spiral radius at start / after one turn
SCROLL_FIX_ANGLE = 300.0          # direction of the second (fixing) bore, degrees
# ===========================================================================


# ---------------------------------------------------------------- generic solid
def hole_ring(h, grow, n):
    """Polygon (CCW, n points) of hole h grown by `grow`: ('c', cx, cy) circle of BORE,
    ('s', cx, y0, y1) slot of width BORE with pin centres from y0 to y1."""
    r = BORE / 2 + grow
    if h[0] == 'c':
        return G.circle_pts(h[1], h[2], r, n, True)
    _, cx, y0, y1 = h
    half = n // 2
    rr = r / math.cos(math.pi / n)                  # flats at r, as for round bores
    pts = []
    for k in range(half):                           # bottom semicircle, centre (cx, y0)
        a = math.pi + math.pi * (k + 0.5) / half
        pts.append((cx + rr * math.cos(a), y0 + rr * math.sin(a)))
    for k in range(half):                           # top semicircle, centre (cx, y1)
        a = math.pi * (k + 0.5) / half
        pts.append((cx + rr * math.cos(a), y1 + rr * math.sin(a)))
    return pts


def stepped_solid(outlines, heights, holes, n=48):
    """Stack of prisms: outline k (CCW) from z = sum(heights[:k]) to sum(heights[:k+1]);
    each outline must lie strictly inside the one below. Holes go through everything,
    chamfered CH at the bottom and top faces."""
    zs = np.concatenate([[0.0], np.cumsum(heights)])
    H = float(zs[-1])
    m = G.Mesh()
    ring_face = [hole_ring(h, CH, n) for h in holes]
    # bottom face (z = 0, facing down)
    for a, b, c in SF.ear_clip(SF.bridge_holes(outlines[0], [r[::-1] for r in ring_face])):
        m.tri((*a, 0.0), (*c, 0.0), (*b, 0.0))
    # ledges between steps (facing up)
    for k in range(len(outlines) - 1):
        z = float(zs[k + 1])
        for a, b, c in SF.ear_clip(SF.bridge_holes(outlines[k], [outlines[k + 1][::-1]])):
            m.tri((*a, z), (*b, z), (*c, z))
    # top face
    for a, b, c in SF.ear_clip(SF.bridge_holes(outlines[-1], [r[::-1] for r in ring_face])):
        m.tri((*a, H), (*b, H), (*c, H))
    # outer walls
    for k, ol in enumerate(outlines):
        z0, z1 = float(zs[k]), float(zs[k + 1])
        for i in range(len(ol)):
            p, q = ol[i], ol[(i + 1) % len(ol)]
            m.quad((*p, z1), (*p, z0), (*q, z0), (*q, z1))
    # hole walls
    prof = [(H, CH), (H - CH, 0.0), (CH, 0.0), (0.0, CH)]
    for h in holes:
        rings = [[(*p, z) for p in hole_ring(h, g, n)] for z, g in prof]
        for up, lo in zip(rings[:-1], rings[1:]):
            for j in range(n):
                j1 = (j + 1) % n
                m.tri(up[j], lo[j1], lo[j])
                m.tri(up[j], up[j1], lo[j1])
    return m


def check_walls(outline, holes, label):
    """Minimum distance from each hole edge (at its chamfer-free radius) to the outline."""
    worst = 1e9
    for h in holes:
        ring = hole_ring(h, 0.0, 96)
        d = float(np.min(SF.edge_distance(outline, ring)))
        worst = min(worst, d)
        assert SF.inside(outline, ring).all(), f'{label}: hole outside the outline'
    assert worst >= WALL - 1e-6, f'{label}: wall {worst:.2f} < {WALL}'
    return worst


# ---------------------------------------------------------------- 1. wave press
R_ARC = (PITCH ** 2 / 4 + DEPTH ** 2) / (2 * DEPTH)     # 15.625 for 25 / 6.25
CENTRES = [(k - (N_SCALLOPS - 1) / 2) * PITCH for k in range(N_SCALLOPS)]
X_END = CENTRES[-1] + PITCH / 2


def die_edge(radius, xs):
    """Upper envelope of the scallop arcs (centres at y = -R_ARC) with the given radius."""
    y = np.full(len(xs), -np.inf)
    for c in CENTRES:
        d = radius ** 2 - (xs - c) ** 2
        ok = d >= 0
        y[ok] = np.maximum(y[ok], -R_ARC + np.sqrt(d[ok]))
    return y


def edge_points(radius):
    """Die face from x = -X_END to X_END, exact cusps, plus the flat lead-ins."""
    pts = []
    for i, c in enumerate(CENTRES):
        # this arc's span: between its cusps with the neighbours (or the bar end)
        lo, hi = c - PITCH / 2, c + PITCH / 2
        xs = np.linspace(lo, hi, 61)
        ys = -R_ARC + np.sqrt(radius ** 2 - (xs - c) ** 2)
        start = 0 if i == 0 else 1
        pts += list(zip(xs[start:], ys[start:]))
    y_end = pts[-1][1]
    return [(-X_END - LEAD, pts[0][1])] + pts + [(X_END + LEAD, y_end)]


def press_pair():
    # wire centre line = arcs of radius R_ARC; fixed die face R_ARC - GAP/2, sliding die R_ARC + GAP/2
    fixed_face = edge_points(R_ARC - GAP / 2)
    slide_face = edge_points(R_ARC + GAP / 2)
    y_bot = -DEPTH - FIXED_DEPTH
    fixed = [(-X_END - LEAD, y_bot), (X_END + LEAD, y_bot)] + fixed_face[::-1]
    fixed = SF.clean_loop(fixed, 0.05)
    fixed_holes = [('c', -PIN_SPAN / 2, y_bot + FIXED_DEPTH / 2), ('c', PIN_SPAN / 2, y_bot + FIXED_DEPTH / 2)]
    slide = slide_face + [(X_END + LEAD, SLIDE_TOP), (-X_END - LEAD, SLIDE_TOP)]
    slide = SF.clean_loop(slide, 0.05)
    slide_holes = [('s', -PIN_SPAN / 2, SLOT_Y[0], SLOT_Y[1]), ('s', PIN_SPAN / 2, SLOT_Y[0], SLOT_Y[1])]
    w1 = check_walls(fixed, fixed_holes, 'fixed bar')
    w2 = check_walls(slide, slide_holes, 'sliding bar')
    mf = stepped_solid([fixed], [TOOL_H], fixed_holes)
    ms = stepped_solid([slide], [TOOL_H], slide_holes)
    return mf, ms, fixed, slide, (w1, w2)


# ---------------------------------------------------------------- 2. nested arc former
def arc_outline(R, back, half_w, n=96):
    pts = [(R * math.cos(math.pi * k / n), R * math.sin(math.pi * k / n)) for k in range(n + 1)]   # (R,0) .. (-R,0)
    pts += [(-half_w, -back), (half_w, -back)]
    return SF.clean_loop(pts, 0.01)


def nested_arc_former():
    outlines = [arc_outline(R, b, w) for R, b, w in zip(ARC_R, ARC_BACK, ARC_BACK_W)]
    holes = [('c', x, y) for x, y in ARC_BORES]
    w = check_walls(outlines[-1], holes, 'arc former (top step)')
    m = stepped_solid(outlines, [ARC_STEP] * len(ARC_R), holes)
    return m, outlines, w


# ---------------------------------------------------------------- 3. scroll formers
def scroll_outline(hand):
    """One turn of an Archimedean spiral R0 -> R1, closed by a radial shoulder at angle 0.
    hand = +1 winds counter-clockwise (left), -1 clockwise (right, the mirror)."""
    n = 240
    pts = []
    for k in range(n + 1):
        t = 2 * math.pi * k / n
        r = SCROLL_R0 + (SCROLL_R1 - SCROLL_R0) * k / n
        pts.append((r * math.cos(t), r * math.sin(t)))
    pts = SF.clean_loop(pts[:-1] + [pts[-1]], 0.01)
    pts = SF.round_tips(pts, 0.5)                   # soften the outer shoulder corner
    if hand < 0:
        pts = [(x, -y) for x, y in pts][::-1]
    return SF.clean_loop(pts, 0.01)


def scroll_former(hand):
    ol = scroll_outline(hand)
    a = math.radians(SCROLL_FIX_ANGLE) * hand
    holes = [('c', 0.0, 0.0), ('c', 5.0 * math.cos(a), 5.0 * math.sin(a))]
    w = check_walls(ol, holes, 'scroll')
    return stepped_solid([ol], [TOOL_H], holes), ol, w


# ---------------------------------------------------------------- output
def place_row(parts, gap=6.0):
    out = G.Mesh()
    x = 0.0
    for m in parts:
        lo, hi = m.bounds()
        out.add(m, (x - lo[0], -lo[1], -lo[2]))
        x += hi[0] - lo[0] + gap
    return out


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'stl')
    os.makedirs(out, exist_ok=True)
    mf, ms, fixed, slide, wp = press_pair()
    press = G.Mesh()
    lo, hi = mf.bounds()
    press.add(mf, (0, -lo[1], 0))
    lo2, hi2 = ms.bounds()
    press.add(ms, (0, (hi[1] - lo[1]) + 8 - lo2[1], 0))       # sliding bar printed 8 mm behind
    arc, arc_ol, wa = nested_arc_former()
    sl, _, ws1 = scroll_former(+1)
    sr, _, ws2 = scroll_former(-1)
    parts = [
        (press, 'v6_test_wave_press_25mm.stl', 'wave press pair 25 mm scallops, gap %.2f' % GAP),
        (arc, 'v6_test_nested_arc_former.stl', 'nested arc former R12/R9/R6, bores 3.45'),
        (place_row([sl, sr]), 'v6_test_scroll_formers_LR.stl', 'scroll formers left and right R4-R9'),
    ]
    for m, fn, label in parts:
        m = G.drop_to_bed(m)
        m.write_stl(os.path.join(out, fn), label)
        c = G.check(m)
        lo, hi = m.bounds()
        c['size'] = tuple(round(float(v), 2) for v in hi - lo)
        print(fn, c, flush=True)
    print(f'scallop arc radius {R_ARC:.3f}, press gap {GAP:.2f}')
    print('min bore/slot walls: fixed %.2f sliding %.2f arc %.2f scroll %.2f/%.2f' % (wp[0], wp[1], wa, ws1, ws2))


if __name__ == '__main__':
    main()
