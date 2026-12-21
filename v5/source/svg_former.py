#!/usr/bin/env python3
"""
Make a shape former for the wire jig from your own drawing (pure Python 3 + numpy).

Draw a closed outline in Inkscape, Illustrator, Affinity, etc. and save it as
plain SVG. This script turns the largest closed outline into a printable
former: the outline is extruded to the former height and two bores for 3 mm
pins are placed 5 mm apart (one pair of neighbouring holes on the square, hex
and rosette plates), where the shape has the most material around them.

    python3 svg_former.py my_shape.svg --size 20
    python3 svg_former.py my_shape.svg --size 20 --height 6 -o my_shape.stl
    python3 svg_former.py my_shape.svg --size 20 --bores "-2.5,0 2.5,0"
    python3 svg_former.py my_shape.svg --size 12 --bores single

--size      longest side of the finished former, in mm. Without it the SVG's
            own units are used (mm if the document is set up in mm).
--height    former height in mm (default 6, like the other formers).
--tip-radius  round outside corners sharper than 100 degrees to this
            radius (default 0.5 mm; 0 keeps them sharp). A printed point
            narrower than about one nozzle width does not print cleanly.
--bores     auto (default): best pair 5 mm apart, side by side;
            single: one bore (the former can turn on its pin);
            "x,y x,y ...": your own bore centres in mm, in the finished
            former's frame (the script prints that frame).

Supported SVG: path (all commands, including arcs), polygon, polyline, rect,
circle, ellipse, and transform attributes on them and their groups. Only the
outline matters: wire is wrapped around the outside, so inner cut-outs are
ignored. Fills, strokes and text are ignored (convert text to a path first).
"""
import argparse
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'source'))
import generate_jig as G              # noqa: E402  v1 engine: Mesh, circle_pts, check

BORE = 3.45            # same bore as every other accessory (3 mm printed pin)
BORE_WALL = 1.2        # minimum material between a bore and the outline
BORE_PAIR = 5.0        # hole pitch along a row, on every plate
BORE_CHAMFER = 0.3
BORE_SEG = 48
MIN_SPACING = 0.15     # outline points closer than this (mm) are merged
TIP_RADIUS = 0.5       # sharp outside corners are rounded to this radius (mm)
TIP_ANGLE = 100.0      # ... when their angle is below this (degrees)


# ================================================================ SVG reading
def _floats(s):
    return [float(v) for v in re.findall(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', s)]


def _mat_mul(a, b):
    return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1],
            a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])


IDENT = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def parse_transform(s):
    m = IDENT
    for name, args in re.findall(r'(\w+)\s*\(([^)]*)\)', s or ''):
        v = _floats(args)
        if name == 'matrix' and len(v) == 6:
            t = tuple(v)
        elif name == 'translate':
            t = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0.0)
        elif name == 'scale':
            t = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == 'rotate':
            a = math.radians(v[0])
            c, s_ = math.cos(a), math.sin(a)
            t = (c, s_, -s_, c, 0, 0)
            if len(v) == 3:
                t = _mat_mul(_mat_mul((1, 0, 0, 1, v[1], v[2]), t), (1, 0, 0, 1, -v[1], -v[2]))
        elif name == 'skewX':
            t = (1, 0, math.tan(math.radians(v[0])), 1, 0, 0)
        elif name == 'skewY':
            t = (1, math.tan(math.radians(v[0])), 0, 1, 0, 0)
        else:
            continue
        m = _mat_mul(m, t)
    return m


def _apply(m, pts):
    return [(m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]) for x, y in pts]


def _cubic(p0, p1, p2, p3, n=32):
    out = []
    for k in range(1, n + 1):
        t = k / n
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def _quad(p0, p1, p2, n=24):
    out = []
    for k in range(1, n + 1):
        t = k / n
        u = 1 - t
        out.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))
    return out


def _arc(p0, rx, ry, phi, large, sweep, p1):
    """SVG elliptical arc (endpoint form) as points after p0 (SVG spec F.6.5)."""
    if rx == 0 or ry == 0 or p0 == p1:
        return [p1]
    rx, ry = abs(rx), abs(ry)
    ph = math.radians(phi)
    cp, sp = math.cos(ph), math.sin(ph)
    dx, dy = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
    x1 = cp * dx + sp * dy
    y1 = -sp * dx + cp * dy
    lam = x1 * x1 / (rx * rx) + y1 * y1 / (ry * ry)
    if lam > 1:
        rx *= math.sqrt(lam); ry *= math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1
    den = rx * rx * y1 * y1 + ry * ry * x1 * x1
    co = math.sqrt(max(0.0, num / den)) if den else 0.0
    if large == sweep:
        co = -co
    cxp, cyp = co * rx * y1 / ry, -co * ry * x1 / rx
    cx = cp * cxp - sp * cyp + (p0[0] + p1[0]) / 2
    cy = sp * cxp + cp * cyp + (p0[1] + p1[1]) / 2

    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a
    t1 = ang(1, 0, (x1 - cxp) / rx, (y1 - cyp) / ry)
    dt = ang((x1 - cxp) / rx, (y1 - cyp) / ry, (-x1 - cxp) / rx, (-y1 - cyp) / ry)
    if not sweep and dt > 0:
        dt -= 2 * math.pi
    elif sweep and dt < 0:
        dt += 2 * math.pi
    n = max(4, int(abs(dt) / (2 * math.pi) * 96))
    out = []
    for k in range(1, n + 1):
        t = t1 + dt * k / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + cp * x - sp * y, cy + sp * x + cp * y))
    out[-1] = p1
    return out


def path_loops(d):
    """Flatten an SVG path 'd' into a list of point loops (each subpath one loop)."""
    toks = re.findall(r'[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', d)
    loops, cur = [], []
    pos = (0.0, 0.0)
    start = pos
    last_c = last_q = None
    cmd = None
    i = 0

    def num():
        nonlocal i
        v = float(toks[i]); i += 1
        return v
    while i < len(toks):
        if re.match(r'[A-Za-z]', toks[i]):
            cmd = toks[i]; i += 1
        elif cmd is None:
            raise ValueError('SVG path must start with a command')
        rel = cmd.islower()
        C = cmd.upper()
        ox, oy = pos if rel else (0.0, 0.0)
        if C == 'Z':
            if cur:
                loops.append(cur)
            cur = []
            pos = start
            last_c = last_q = None
            if i < len(toks) and not re.match(r'[A-Za-z]', toks[i]):
                cmd = 'l' if rel else 'L'
            continue
        if C == 'M':
            if len(cur) > 1:
                loops.append(cur)
            pos = (ox + num(), oy + num())
            start = pos
            cur = [pos]
            cmd = 'l' if rel else 'L'          # further pairs are line-tos
            last_c = last_q = None
            continue
        if C == 'L':
            pos = (ox + num(), oy + num()); cur.append(pos); last_c = last_q = None
        elif C == 'H':
            pos = ((pos[0] if rel else 0.0) + num(), pos[1]); cur.append(pos); last_c = last_q = None
        elif C == 'V':
            pos = (pos[0], (pos[1] if rel else 0.0) + num()); cur.append(pos); last_c = last_q = None
        elif C == 'C':
            p1 = (ox + num(), oy + num()); p2 = (ox + num(), oy + num()); p3 = (ox + num(), oy + num())
            cur += _cubic(pos, p1, p2, p3); pos = p3; last_c = p2; last_q = None
        elif C == 'S':
            p1 = (2 * pos[0] - last_c[0], 2 * pos[1] - last_c[1]) if last_c else pos
            p2 = (ox + num(), oy + num()); p3 = (ox + num(), oy + num())
            cur += _cubic(pos, p1, p2, p3); pos = p3; last_c = p2; last_q = None
        elif C == 'Q':
            p1 = (ox + num(), oy + num()); p2 = (ox + num(), oy + num())
            cur += _quad(pos, p1, p2); pos = p2; last_q = p1; last_c = None
        elif C == 'T':
            p1 = (2 * pos[0] - last_q[0], 2 * pos[1] - last_q[1]) if last_q else pos
            p2 = (ox + num(), oy + num())
            cur += _quad(pos, p1, p2); pos = p2; last_q = p1; last_c = None
        elif C == 'A':
            rx, ry, phi, la, sw = num(), num(), num(), num(), num()
            p1 = (ox + num(), oy + num())
            cur += _arc(pos, rx, ry, phi, int(la), int(sw), p1); pos = p1; last_c = last_q = None
    if len(cur) > 2:
        loops.append(cur)
    return loops


def _local(tag):
    return tag.rsplit('}', 1)[-1]


def _length_mm(s):
    m = re.match(r'\s*([-+]?[\d.]+(?:[eE][-+]?\d+)?)\s*([a-z%]*)', s or '')
    if not m:
        return None
    v, u = float(m.group(1)), m.group(2)
    return v * {'mm': 1, 'cm': 10, 'in': 25.4, 'pt': 25.4 / 72, 'pc': 25.4 / 6, 'px': 25.4 / 96,
                '': 25.4 / 96}.get(u, None) if u != '%' else None


def svg_loops(path):
    """All closed loops in the file, in millimetres, y pointing up."""
    root = ET.parse(path).getroot()
    # document units -> mm
    unit = 25.4 / 96
    vb = _floats(root.get('viewBox', ''))
    w_mm = _length_mm(root.get('width'))
    if len(vb) == 4 and vb[2] > 0 and w_mm:
        unit = w_mm / vb[2]
    elif len(vb) == 4 and not root.get('width'):
        unit = 1.0                                  # bare viewBox: treat user units as mm
    loops = []

    def walk(el, m):
        tag = _local(el.tag)
        if tag in ('defs', 'clipPath', 'mask', 'symbol', 'metadata', 'title', 'desc', 'style', 'text'):
            return
        m = _mat_mul(m, parse_transform(el.get('transform')))
        def g(k, dflt=0.0):
            """Attribute length in user units; absolute units (mm, in, ...) are converted."""
            raw = el.get(k)
            if raw is None or not _floats(raw):
                return dflt
            if re.search(r'(mm|cm|in|pt|pc|px)\s*$', raw):
                return _length_mm(raw) * 96 / 25.4      # to user units (px); document scale applies later
            return _floats(raw)[0]
        L = []
        if tag == 'path':
            L = path_loops(el.get('d', ''))
        elif tag in ('polygon', 'polyline'):
            v = _floats(el.get('points', ''))
            L = [list(zip(v[0::2], v[1::2]))]
        elif tag == 'rect':
            x, y, w, h = g('x'), g('y'), g('width'), g('height')
            rx = g('rx', -1); ry = g('ry', -1)
            if rx < 0: rx = ry if ry > 0 else 0.0
            if ry < 0: ry = rx
            rx, ry = min(rx, w / 2), min(ry, h / 2)
            if rx > 0:
                pts = []
                for cx, cy, a0 in ((x + w - rx, y + ry, -90), (x + w - rx, y + h - ry, 0),
                                   (x + rx, y + h - ry, 90), (x + rx, y + ry, 180)):
                    for k in range(17):
                        a = math.radians(a0 + 90 * k / 16)
                        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
                L = [pts]
            else:
                L = [[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]]
        elif tag in ('circle', 'ellipse'):
            cx, cy = g('cx'), g('cy')
            rx = g('r') if tag == 'circle' else g('rx')
            ry = g('r') if tag == 'circle' else g('ry')
            L = [[(cx + rx * math.cos(2 * math.pi * k / 128), cy + ry * math.sin(2 * math.pi * k / 128))
                  for k in range(128)]]
        for lp in L:
            if len(lp) >= 3:
                loops.append([(x * unit, -y * unit) for x, y in _apply(m, lp)])
        for ch in el:
            walk(ch, m)
    walk(root, IDENT)
    return loops


# ================================================================ polygon tools
def area(poly):
    return G.poly_area(poly)


def clean_loop(poly, min_d=MIN_SPACING):
    """Drop repeated and nearly collinear points; return CCW."""
    pts = []
    for p in poly:
        if not pts or math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) >= min_d:
            pts.append(p)
    while len(pts) > 3 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < min_d:
        pts.pop()
    changed = True
    while changed and len(pts) > 3:
        changed = False
        out = []
        n = len(pts)
        for k in range(n):
            a, b, c = pts[k - 1], pts[k], pts[(k + 1) % n]
            cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            ln = math.hypot(c[0] - a[0], c[1] - a[1])
            if ln > 0 and abs(cr) / ln < 1e-4:         # b within 0.1 um of the chord a-c
                changed = True
                continue
            out.append(b)
        if len(out) < 3:
            return []                                  # degenerate (all points on a line)
        pts = out
    if len(pts) < 3:
        return []
    if area(pts) < 0:
        pts = pts[::-1]
    return pts


def _walk(poly, k, step, dist):
    """Point at path distance dist from vertex k, walking in direction step (+1/-1),
    and how many whole vertices were passed."""
    n = len(poly)
    cur = poly[k]
    passed = 0
    while True:
        nxt = poly[(k + step * (passed + 1)) % n]
        seg = math.hypot(nxt[0] - cur[0], nxt[1] - cur[1])
        if seg >= dist or passed > n // 4:
            t = dist / seg if seg else 0.0
            return (cur[0] + t * (nxt[0] - cur[0]), cur[1] + t * (nxt[1] - cur[1])), passed
        dist -= seg
        cur = nxt
        passed += 1


def round_tips(poly, r=TIP_RADIUS, max_angle=TIP_ANGLE):
    """Replace each sharp convex corner of a CCW outline with an arc of radius r.
    The corner angle is measured between the outline directions about 1 mm either side,
    so curves sampled into short segments are handled too."""
    if r <= 0:
        return poly
    n = len(poly)
    cuts = []
    for k in range(n):
        a, b, c = poly[k - 1], poly[k], poly[(k + 1) % n]
        if _cross(a, b, c) <= 0:
            continue                                   # concave or straight
        pa, _ = _walk(poly, k, -1, 1.0)
        pc, _ = _walk(poly, k, +1, 1.0)
        u = (pa[0] - b[0], pa[1] - b[1]); v = (pc[0] - b[0], pc[1] - b[1])
        lu, lv = math.hypot(*u), math.hypot(*v)
        if lu == 0 or lv == 0:
            continue
        ang = math.acos(max(-1, min(1, (u[0] * v[0] + u[1] * v[1]) / (lu * lv))))
        # only true corners: the turn at this vertex itself must carry at least half
        # of the direction change (a tight but smooth curve spreads it over many vertices)
        turn = math.acos(max(-1, min(1, ((b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]))
                                              / (math.hypot(b[0] - a[0], b[1] - a[1]) * math.hypot(c[0] - b[0], c[1] - b[1]) or 1))))
        if math.degrees(ang) >= max_angle or turn < 0.5 * (math.pi - ang):
            continue
        cuts.append((k, ang))
    if not cuts:
        return poly
    # Every arc is built from the unchanged outline. Each corner trims a stretch of
    # +/- t along the outline (path positions); a corner whose stretch would overlap
    # one already accepted is left sharp.
    pos = [0.0]
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        pos.append(pos[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    L = pos[-1]

    def at(sv):
        sv %= L
        i = max(0, min(n - 1, int(np.searchsorted(pos, sv, side='right')) - 1))
        p, q = poly[i], poly[(i + 1) % n]
        seg = pos[i + 1] - pos[i]
        f = (sv - pos[i]) / seg if seg else 0.0
        return (p[0] + f * (q[0] - p[0]), p[1] + f * (q[1] - p[1]))

    def cdist(a, b):
        d = abs(a - b) % L
        return min(d, L - d)
    accepted = []                                     # (k, t, arc points)
    for k, ang in cuts:
        t = r / math.tan(ang / 2)                     # tangent length along each side
        if 2 * t >= L or any(cdist(pos[k], pos[k2]) < t + t2 + 1e-6 for k2, t2, _ in accepted):
            continue
        p1, p2, b = at(pos[k] - t), at(pos[k] + t), poly[k]
        u = (p1[0] - b[0], p1[1] - b[1]); v = (p2[0] - b[0], p2[1] - b[1])
        lu, lv = math.hypot(*u), math.hypot(*v)
        bis = (u[0] / lu + v[0] / lv, u[1] / lu + v[1] / lv)
        lb = math.hypot(*bis)
        cd = r / math.sin(ang / 2)
        ctr = (b[0] + bis[0] / lb * cd, b[1] + bis[1] / lb * cd)
        a1 = math.atan2(p1[1] - ctr[1], p1[0] - ctr[0])
        a2 = math.atan2(p2[1] - ctr[1], p2[0] - ctr[0])
        while a2 < a1:
            a2 += 2 * math.pi                         # CCW outline: arc runs CCW from p1 to p2
        m = max(4, int((a2 - a1) / math.radians(10)))
        accepted.append((k, t, [(ctr[0] + r * math.cos(a1 + (a2 - a1) * j / m),
                                 ctr[1] + r * math.sin(a1 + (a2 - a1) * j / m)) for j in range(m + 1)]))
    # walk the outline by path position: vertices inside a trimmed stretch are dropped,
    # and each arc goes in where its stretch starts
    events = []
    for i in range(n):
        if all(cdist(pos[i], pos[k]) > t + 1e-9 for k, t, _ in accepted):
            events.append(((pos[i]) % L, 1, [poly[i]]))
    for k, t, arc in accepted:
        events.append(((pos[k] - t) % L, 0, arc))
    events.sort(key=lambda e: (e[0], e[1]))
    out = [p for _, _, pts in events for p in pts]
    if self_intersects(out):
        print('note: tips are too close together to round; outline left as drawn')
        return poly
    return out


def self_intersects(poly):
    P = np.asarray(poly)
    A, B = P, np.roll(P, -1, axis=0)
    n = len(P)
    for i in range(n):
        a, b = A[i], B[i]
        j = np.arange(n)
        m = (j != i) & (j != (i + 1) % n) & (j != (i - 1) % n)
        c, d = A[m], B[m]
        def orient(p, q, r):
            return (q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0])
        o1 = orient(a, b, c); o2 = orient(a, b, d)
        o3 = (d[:, 0] - c[:, 0]) * (a[1] - c[:, 1]) - (d[:, 1] - c[:, 1]) * (a[0] - c[:, 0])
        o4 = (d[:, 0] - c[:, 0]) * (b[1] - c[:, 1]) - (d[:, 1] - c[:, 1]) * (b[0] - c[:, 0])
        if np.any((o1 * o2 < 0) & (o3 * o4 < 0)):
            return True
    return False


def inside(poly, pts):
    P = np.asarray(poly); Q = np.asarray(pts, dtype=float)
    x, y = Q[:, 0:1], Q[:, 1:2]
    ax, ay = P[:, 0], P[:, 1]
    bx, by = np.roll(ax, -1), np.roll(ay, -1)
    cond = (ay > y) != (by > y)
    xi = ax + (y - ay) * (bx - ax) / np.where(by == ay, 1e-30, by - ay)
    return (np.sum(cond & (x < xi), axis=1) % 2) == 1


def edge_distance(poly, pts):
    P = np.asarray(poly); Q = np.asarray(pts, dtype=float)
    A = P[None, :, :]; B = np.roll(P, -1, axis=0)[None, :, :]
    E = B - A
    t = np.clip(np.sum((Q[:, None, :] - A) * E, axis=2) / np.maximum(np.sum(E * E, axis=2), 1e-30), 0, 1)
    C = A + t[..., None] * E
    return np.min(np.linalg.norm(Q[:, None, :] - C, axis=2), axis=1)


# ================================================================ triangulation
def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def bridge_holes(outer, holes):
    """Join CW holes into the CCW outer loop with zero-width bridges (Eberly's method)."""
    poly = list(outer)
    for hole in sorted(holes, key=lambda h: -max(p[0] for p in h)):
        mi = max(range(len(hole)), key=lambda k: (hole[k][0], -hole[k][1]))
        M = hole[mi]
        best = None
        n = len(poly)
        for k in range(n):
            a, b = poly[k], poly[(k + 1) % n]
            if (a[1] - M[1]) * (b[1] - M[1]) > 0 or a[1] == b[1]:
                continue
            t = (M[1] - a[1]) / (b[1] - a[1])
            if not (0 <= t <= 1):
                continue
            x = a[0] + t * (b[0] - a[0])
            if x >= M[0] and (best is None or x < best[0]):
                best = (x, k)
        if best is None:
            raise ValueError('a bore lies outside the outline')
        x, k = best
        I = (x, M[1])
        cand = k if poly[k][0] > poly[(k + 1) % n][0] else (k + 1) % n
        Pp = poly[cand]
        # reflex vertices inside triangle M, I, P block the bridge: take the one with least angle
        tri = (M, I, Pp) if _cross(M, I, Pp) > 0 else (M, Pp, I)
        bestang = None
        for j in range(n):
            q = poly[j]
            if j == cand:
                continue
            if _cross(poly[j - 1], q, poly[(j + 1) % n]) >= 0:
                continue                              # convex vertex
            if (_cross(tri[0], tri[1], q) >= 0 and _cross(tri[1], tri[2], q) >= 0
                    and _cross(tri[2], tri[0], q) >= 0):
                ang = abs(math.atan2(q[1] - M[1], q[0] - M[0]))
                if bestang is None or ang < bestang[0] - 1e-12 or (
                        abs(ang - bestang[0]) < 1e-12 and q[0] - M[0] < poly[bestang[1]][0] - M[0]):
                    bestang = (ang, j)
        if bestang is not None:
            cand = bestang[1]
        h = hole[mi:] + hole[:mi] + [hole[mi]]
        poly = poly[:cand + 1] + h + poly[cand:]
    return poly


def ear_clip(poly):
    """Triangulate a simple CCW polygon (bridged holes allowed). Returns point triples."""
    idx = list(range(len(poly)))
    P = poly
    tris = []

    def is_ear(i_prev, i, i_next, ring):
        a, b, c = P[i_prev], P[i], P[i_next]
        if _cross(a, b, c) <= 1e-12:
            return False
        for j in ring:
            q = P[j]
            if q == a or q == b or q == c:
                continue
            if (_cross(a, b, q) >= -1e-12 and _cross(b, c, q) >= -1e-12 and _cross(c, a, q) >= -1e-12):
                return False
        return True
    guard = 0
    while len(idx) > 3:
        n = len(idx)
        reflex = [idx[k] for k in range(n) if _cross(P[idx[k - 1]], P[idx[k]], P[idx[(k + 1) % n]]) <= 0]
        found = False
        # prefer the ear with the best-shaped triangle among the first few found
        for k in range(n):
            if is_ear(idx[k - 1], idx[k], idx[(k + 1) % n], reflex):
                tris.append((P[idx[k - 1]], P[idx[k]], P[idx[(k + 1) % n]]))
                del idx[k]
                found = True
                break
        if not found:
            guard += 1
            raise ValueError('could not triangulate the outline (is it self-intersecting?)')
    tris.append(tuple(P[i] for i in idx))
    return tris


def extrude_with_bores(outline, bores, T, bore_d=BORE, chamfer=BORE_CHAMFER, seg=BORE_SEG):
    """Solid of height T from CCW outline with through-bores (cx, cy) of diameter bore_d,
    chamfered top and bottom (same bore profile as G.build_plate)."""
    if T <= 2 * chamfer + 0.2:
        raise ValueError(f'height {T} mm is too low for the {chamfer} mm bore chamfers (need > {2 * chamfer + 0.2:.1f})')
    r = bore_d / 2
    rings = [G.circle_pts(cx, cy, r + chamfer, seg, True) for cx, cy in bores]
    poly = bridge_holes(outline, [ring[::-1] for ring in rings])
    top = ear_clip(poly)
    m = G.Mesh()
    for a, b, c in top:
        m.tri((*a, T), (*b, T), (*c, T))
        m.tri((*a, 0), (*c, 0), (*b, 0))
    n = len(outline)
    for k in range(n):
        p, q = outline[k], outline[(k + 1) % n]
        m.quad((*p, T), (*p, 0), (*q, 0), (*q, T))
    prof = [(T, r + chamfer), (T - chamfer, r), (chamfer, r), (0.0, r + chamfer)]
    for cx, cy in bores:
        rr = [[(*p, z) for p in G.circle_pts(cx, cy, rad, seg, True)] for z, rad in prof]
        for up, lo in zip(rr[:-1], rr[1:]):
            for j in range(seg):
                j1 = (j + 1) % seg
                m.tri(up[j], lo[j1], lo[j])
                m.tri(up[j], up[j1], lo[j1])
    return m


# ================================================================ bores
def place_bores(outline, mode='auto'):
    need = BORE / 2 + BORE_CHAMFER + BORE_WALL
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    step = 0.2
    gx = np.arange(min(xs), max(xs) + step, step)
    gy = np.arange(min(ys), max(ys) + step, step)
    X, Y = np.meshgrid(gx, gy)
    pts = np.column_stack([X.ravel(), Y.ravel()])
    pts = pts[inside(outline, pts)]
    if len(pts) == 0:
        raise SystemExit('shape too thin for a bore anywhere. Make it larger with --size.')
    d = edge_distance(outline, pts)
    cen = np.array(G.poly_centroid(outline))
    if mode == 'auto':
        # partner point 5 mm to the right must also be inside
        q = pts + np.array([BORE_PAIR, 0.0])
        ok = inside(outline, q)
        if ok.any():
            dq = np.full(len(pts), -1.0)
            dq[ok] = edge_distance(outline, q[ok])
            score = np.minimum(d, dq)
            mid = pts + np.array([BORE_PAIR / 2, 0.0])
            key = np.round(score / 0.1) * 1000 - np.linalg.norm(mid - cen, axis=1)
            k = int(np.argmax(key))
            if score[k] >= need:
                return [tuple(pts[k]), tuple(q[k])], float(score[k])
        mode = 'single'
        print('note: no room for two bores 5 mm apart; using one bore (the former can turn on its pin)')
    key = np.round(d / 0.1) * 1000 - np.linalg.norm(pts - cen, axis=1)
    k = int(np.argmax(key))
    if d[k] < need:
        raise SystemExit(f'shape too thin: the widest spot leaves only {d[k]:.2f} mm around a bore '
                         f'(need {need:.2f}). Make it larger with --size.')
    return [tuple(pts[k])], float(d[k])


# ================================================================ main entry
def former_from_svg(path, size=None, height=6.0, bores='auto', tip_radius=TIP_RADIUS):
    # choose and scale the raw outline first; simplify in finished millimetres afterwards
    loops = [lp for lp in svg_loops(path) if len(lp) >= 3 and abs(area(lp)) > 0]
    if not loops:
        raise SystemExit('no closed outline found in ' + path)
    outline = max(loops, key=lambda lp: abs(area(lp)))
    if area(outline) < 0:
        outline = outline[::-1]
    if len(loops) > 1:
        print(f'note: {len(loops) - 1} smaller outline(s) ignored; the largest one is used')
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    if size:
        s = size / max(max(xs) - min(xs), max(ys) - min(ys))
        outline = [(x * s, y * s) for x, y in outline]
    def must(lp):
        if len(lp) < 3 or abs(area(lp)) < 1e-6:
            raise SystemExit('the outline is too small to make a former (under about 0.5 mm); '
                             'draw it larger or use --size')
        return lp
    outline = must(clean_loop(outline))
    outline = must(clean_loop(round_tips(outline, tip_radius), 0.05))
    if size:                       # rounding trims the tips: scale back to the asked size
        xs, ys = [p[0] for p in outline], [p[1] for p in outline]
        s = size / max(max(xs) - min(xs), max(ys) - min(ys))
        outline = [(x * s, y * s) for x, y in outline]
    if self_intersects(outline):
        raise SystemExit('the outline crosses itself; fix it in your drawing program')
    if isinstance(bores, str) and bores in ('auto', 'single'):
        # bores are placed in the drawing's own frame, then everything is moved so
        # the bores are centred on the origin
        b, clear = place_bores(outline, bores)
        ox = sum(p[0] for p in b) / len(b); oy = sum(p[1] for p in b) / len(b)
        outline = [(x - ox, y - oy) for x, y in outline]
        b = [(x - ox, y - oy) for x, y in b]
    else:
        # user bores are given in the frame centred on the outline's bounding box
        xs, ys = [p[0] for p in outline], [p[1] for p in outline]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        outline = [(x - cx, y - cy) for x, y in outline]
        b = [tuple(float(v) for v in t.split(',')) for t in bores.split()]
        ins = inside(outline, b)
        clear = float(np.min(edge_distance(outline, b)))
        if not ins.all():
            raise SystemExit('a bore you gave is outside the outline')
        if clear < BORE / 2 + BORE_CHAMFER + BORE_WALL:
            print(f'warning: only {clear:.2f} mm from a bore centre to the outline (thin wall)')
    m = extrude_with_bores(outline, b, height)
    return m, outline, b, clear


def main():
    ap = argparse.ArgumentParser(description='SVG outline -> wire-jig shape former (STL)')
    ap.add_argument('svg')
    ap.add_argument('--size', type=float, default=None, help='longest side in mm')
    ap.add_argument('--height', type=float, default=6.0)
    ap.add_argument('--bores', default='auto', help='auto | single | "x,y x,y"')
    ap.add_argument('--tip-radius', type=float, default=TIP_RADIUS, help='round sharp tips (mm), 0 = off')
    ap.add_argument('-o', '--out', default=None)
    a = ap.parse_args()
    if a.height <= 2 * BORE_CHAMFER + 0.2:
        ap.error(f'--height must be more than {2 * BORE_CHAMFER + 0.2:.1f} mm')
    m, outline, b, clear = former_from_svg(a.svg, a.size, a.height, a.bores, a.tip_radius)
    out = a.out or os.path.splitext(a.svg)[0] + '_former.stl'
    label = os.path.basename(a.svg).encode('ascii', 'replace').decode('ascii')
    m.write_stl(out, 'wire jig shape former from ' + label)
    lo, hi = m.bounds()
    c = G.check(m)
    print(f'wrote {out}')
    print(f'  size {hi[0] - lo[0]:.1f} x {hi[1] - lo[1]:.1f} x {hi[2] - lo[2]:.1f} mm, '
          f'{len(b)} bore(s) at ' + ', '.join(f'({x:.2f}, {y:.2f})' for x, y in b) +
          f', closest outline {clear:.2f} mm from a bore centre')
    print(f'  mesh: {c["tris"]} triangles, open edges {c["open_edges"]}, '
          f'duplicate edges {c["dup_directed_edges"]}, volume {c["volume"]:.1f} mm3')


if __name__ == '__main__':
    main()
