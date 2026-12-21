# v4 enhancement set: independent validation report

Date: 2026-12-21. Tools: Python 3 and numpy. Nothing was installed.
I did not read any `generate_*.py` file. The checks are my own scripts, in `/tmp/validate_v4/`: `mesh.py`, `selfx.py`, `slice.py`, `common.py`, `base.py`, `strip.py`, `shapes.py`, `formers.py`, `heart.py`, `mandrel.py` and `overhang.py`. Some are adapted from my v3 scripts.

**Method**
- I welded the STL vertices at 1e-5 mm.
- I checked directed and undirected edges, and vertex fans for non-manifold vertices.
- I counted bodies with union-find over shared edges, and computed the signed volume and the Euler characteristic.
- I tested every edge against every nearby triangle for self-intersection, using a 1 mm grid.
- I sliced each mesh in Z near the bed, in the chamfers, at mid-height and near the top. I checked that every slice gave closed loops with no crossing segments.
- For the formers, I compared each slice outline with an analytic model of the stated shape. The model uses signed distance from the outline vertices, plus the distance from the analytic boundary to the mesh outline.
- I checked overhangs from the facet normals.

## Verdict

| File | Result |
|---|---|
| v4_base_holes_3p25_2p35.stl | **PASS** |
| v4_2mm_check_strip.stl | **PASS** |
| v4_more_shape_formers.stl | **PASS** |
| v4_stepped_mandrels.stl | **PASS**. Note: the top-face ring of the OD 6 step is 0.68 mm wide, but only at the 0.3 mm chamfers |
| wire_jig_v4.scad | **No bugs found.** All v4 shapes match the STLs. The more_formers layout differs from the STL, which is allowed, and has no overlapping parts. There is one optional robustness tweak |

## 1. Mesh integrity

| File | Tris | Verts | Bodies | Euler χ (expected) | Dup directed / undirected ≠ 2 / unpaired | Non-manifold verts | Degenerate (min area mm²) | Normals flipped / disagree | Volume mm³ | Self-intersections (pairs tested) |
|---|---|---|---|---|---|---|---|---|---|---|
| base | 99 120 | 49 176 | 1 | −384 (genus 193) ✓ | 0 / 0 / 0 | 0 | 0 (0.0024) | 0 / 0 | 30 271.41 | 0 (557 786) |
| check strip | 2 192 | 1 090 | 1 | −6 (genus 4) ✓ | 0 / 0 / 0 | 0 | 0 (0.038) | 0 / 0 | 6 318.25 | 0 (23 850) |
| more formers | 14 740 | 7 344 | 9 | −26 (9 bodies, 22 bores) ✓ | 0 / 0 / 0 | 0 | 0 (0.0007) | 0 / 0 | 8 917.82 | 0 (117 662) |
| mandrels | 10 752 | 5 376 | 2 | 0 (2 tori) ✓ | 0 / 0 / 0 | 0 | 0 (0.018) | 0 / 0 | 5 155.50 | 0 (58 081) |

- Every directed edge occurs once and has its reverse, so all four files are watertight with consistent winding. A stored normal counts as "disagreeing" if its dot product with the winding normal is below 0.9. No file has any, and all volumes are positive.
- Bounding boxes, in mm:
  - base: 0..32 × 0..140 × 0..9.5 ✓
  - check strip: 0..46 × 0..15 × 0..9.5 ✓
  - formers: 0..119 × 0..39.5 × 0..6 ✓
  - mandrels: 0..45 × 0..20 × 0..20 ✓
- Every part has its minimum z at 0.
- Every slice I took gave closed loops with no crossings. The one exception is a base slice taken exactly at z = 9.2, the plane where the chamfers start; it produced degenerate slicer loops. Slices at 9.19 and 9.21 are clean, with 194 loops, so this comes from my slicer, not the mesh. v3 showed the same thing.

## 2. Base: v4_base_holes_3p25_2p35.stl

I sliced at z = 0.005, 0.15, 0.299, 0.31, 4.75, 9.19, 9.21, 9.345 and 9.495. Each slice had 1 outline and 193 holes.

- **Holes:** 108 at Ø3.25 and 85 at Ø2.35, so 193 in total ✓. Every centre is within 0.0000 of its expected position.
  - Rows are at y = 6.25 + 3.75·k for k = 0..34. Even k are 3 mm rows, with holes at x = 3.5..28.5 in steps of 5. Odd k are 2 mm rows, with holes at x = 6..26 ✓.
- **Bore polygons:** both have flats at the stated radius ✓.
  - 3 mm holes: 48 sides, flat Ø3.2500, vertex Ø3.2570.
  - 2 mm holes: 40 sides, flat Ø**2.3500**, vertex Ø2.3573.
- **Chamfers:** the flat diameters at z = 0.005 are 3.840 and 2.940, which is nominal + 2 × 0.295. At z = 0.299 they are 3.252 and 2.352, and at z = 0.31 they are back to nominal. The top mirrors this (9.345 → 3.54 and 2.64; 9.495 → 3.84 and 2.94). So both ends have a 0.3 mm 45° chamfer ✓.
- **Outline:** 32 × 140 with R3 corners. The slice area is 4470.694 mm², the same as v3 ✓.
- **V-notches:** there are six, on x = 0 and x = 32, at y = 36.25, 73.75 and 111.25.
  - The mouth runs from y − 0.5 to y + 0.5, so it is 1.000 wide. The tip is at x = 0.5 or 31.5, so it is 0.500 deep ✓.
  - The notch flanks are vertical through the full height.
- **Minimum walls (mid-height / at the chamfered face):**

| Pair | Mid-height | At face |
|---|---|---|
| Notch tip → end hole of its 3 mm row | 1.372 | **1.076** (base minimum) |
| 3.25 ↔ 3.25 within a row | 1.743 | 1.152 |
| 3.25 ↔ 2.35 diagonal | 1.704 | 1.114 |
| 2.35 ↔ 2.35 within a row | 2.643 | 2.051 |

- The larger 2 mm hole reduces the diagonal 3–2 web by only 0.04 mm compared with v3 (1.754/1.164). Nothing on the base is under 0.8 mm, apart from the intentional 0.5 mm notch depth.
- **Fit (nominal):** a Ø2.0 printed pin in the Ø2.35 hole has 0.35 mm diametral clearance, against 0.25 in v3. The 3 mm fit is unchanged at 0.25.

## 3. 2 mm check strip: v4_2mm_check_strip.stl

- **Body:** one body, 46 × 15 × 9.5, with square corners and no outer chamfer. The slice area is 686.760, which equals 690 minus six notches of 0.54 mm² each ✓.
- **Holes at y = 8:**

| x | Flat Ø | Vertex Ø | Sides | At face (0.3 chamfer) | Front-edge notches |
|---|---|---|---|---|---|
| 8 | 2.3000 | 2.3071 | 40 | 2.89 | 1 |
| 18 | 2.3500 | 2.3573 | 40 | 2.94 | 2 |
| 28 | 2.4000 | 2.4074 | 40 | 2.99 | 3 |
| 38 | 3.2500 | 3.2570 | 48 | 3.84 | none ✓ |

- All centres are within 0.0000 of nominal. Both ends of every hole have the 0.3 mm 45° chamfer ✓.
- **Notches** (outline vertices at y = 0, full height):
  - x = 8: one notch, from 7.55 to 8.45, with its tip at (8, 1.2).
  - x = 18: two notches, with tips at 17.2 and 18.8, so 1.6 apart and centred on 18.
  - x = 28: three notches, with tips at 26.4, 28.0 and 29.6.
  - Each notch is 0.900 wide and 1.200 deep ✓. The front edge around x = 38 is plain ✓.
- **Walls:**
  - Hole to outline: at least 5.30 at the face and 5.37 at mid-height.
  - Hole to hole: at least 6.58.
- **Under 0.8 mm:** between adjacent notches, the strip of front face is **0.70 mm** wide (1.6 − 0.9). It is the mouth of a tooth that widens to 1.6 mm at the notch tips, so it is solid and printable. Elephant's foot may soften the first layer or two of these notches. That is cosmetic, because the notches are counted, not measured.

## 4. More shape formers: v4_more_shape_formers.stl

There are 9 bodies, each 0..6 tall. The outline is the same at every z, so the sides are vertical with no outer chamfer.

**Outline check against the analytic shapes.** I placed each analytic shape so that its stated bore positions landed on the measured bores. The bore position error was 0.0000 for every piece. Then I measured how far the mesh outline is from the analytic shape:
- Outline vertices sit on the analytic boundary or up to 0.004 inside it. The outlines are inscribed polygons.
- The analytic boundary is at most 0.0043 from the mesh outline, on every piece.

| Piece | Measured size | Bed position (frame origin) | Bores (frame) | Centre distances | Min wall, bore → outline (mid / face) | Min web, bore ↔ bore (mid / face) |
|---|---|---|---|---|---|---|
| heart 14×13.5 (R4.5 lobes at ±2.5, tip 9 below) | 14 × 13.5 ✓ | (7, 9) | (±2.5, 0) | 5.0 | 2.770 / 2.474 | 1.543 / 0.951 |
| heart 20×18 (R6 lobes at ±4, tip 12 below) | 20 × 18 ✓ | (29, 12) | (±5, 0) | 10.0 | 3.270 / 2.974 | 6.543 / 5.951 |
| rounded square 12, R2.5 | 12 × 12 ✓ | (50, 6) | (±2.5, 0) | 5.0 | **1.771 / 1.476** | 1.543 / 0.951 |
| rounded square 16, R3 | 16 × 16 ✓ | (69, 8) | (±2.5, 0) | 5.0 | 3.771 / 3.476 | 1.543 / 0.951 |
| egg (R6 at −2, R4 at +4) | 16 × 12 ✓ | (90, 6) | (±2.5, 0) | 5.0 | 2.773 / 2.478 | 1.543 / 0.951 |
| half-moon (R8, flat 2 below centre) | 16 × 10 ✓ | (111, 2); flat on y = 0 | (±2.5, +2.5) | 5.0 | 2.734 / 2.439 | 1.543 / 0.951 |
| 3-pin triangle (hull R4.5) | 19 × 16.5 ✓ | (9.5, 27.5) | (±5, 0), (0, 7.5) | 10.0, 9.014, 9.014 | 2.770 / 2.474 | 5.564 / 4.974 |
| 3-pin long oval (stadium R5 at ±7) | 24 × 10 ✓ | (36, 28) | (−5, 0), (0, 0), (5, 0) | 5.0, 5.0, 10.0 | 3.271 / 2.976 | 1.543 / 0.951 |
| 4-pin rounded rect (hull R4.5) | 14 × 16.5 ✓ | (60, 27.5) | (±2.5, 0), (±2.5, 7.5) | 5.0, 7.5, 9.014 | 2.770 / 2.474 | 1.543 / 0.951 |

- **Grid:** every across-row spacing is 5 or 10, so a multiple of 5 ✓. Every between-row spacing is 7.5 ✓. The 9.014 distances are the diagonals √(5² + 7.5²) = 9.014 ✓. These map onto the base's 3 mm holes, which sit 5 apart along a row, with 3 mm rows 7.5 apart.
- **Bores:** all 22 are 48-gons, with flat Ø3.4500 at mid-height and Ø4.04 at both faces, which is a 0.3 mm 45° chamfer ✓.
- **Thinnest web:** 0.951 at the chamfered faces between bores 5 apart. This is the same as the v3 formers and is at least 0.8 ✓.
- **Thinnest bore-to-outline wall:** the 12 mm rounded square, 1.48 at the face.

**Heart details**

| | Heart 14×13.5 | Heart 20×18 |
|---|---|---|
| Top cusp: depth below the lobe tops | 0.758 | 1.530 |
| Top cusp: flank angle from horizontal | 31.9° (a 116° open V) | 43.1° (a 94° open V) |
| Wall from cusp point to nearest bore (mid / face) | 2.775 / 2.480 | 4.981 / 4.686 |
| Bottom tip: included angle | 88.6° | 93.5° |
| Tip width 0.25 / 0.5 / 0.8 / 1.0 mm above the point | 0.49 / 0.98 / 1.56 / 1.95 | 0.53 / 1.06 / 1.70 / 2.13 |
| Tip to nearest bore | 7.61 | 11.27 |

- The tips are near 90°, much blunter than the v3 teardrops at about 60°. Only the last ~0.4 mm of each tip is under 0.8 mm wide, which is inherent to a point; the slicer will round it off.
- The cusps are shallow, open V's with a lot of material behind them, so they are not a weak point.
- One usage note, not a defect: wire wrapped around the heart will bridge the cusp unless it is pressed in by hand or with a pin.

## 5. Stepped mandrels: v4_stepped_mandrels.stl

There are two bodies, centred at (10, 10) and (35.5, 9.5), with a 6 mm gap between them. I read each profile from the vertex rings at every z level, then confirmed it with slices just above and below each step.

| | Body A | Body B |
|---|---|---|
| Steps, bottom to top (OD at the vertices) | 20, 18, 16, 14, 12, 10, 8, 6 ✓ | 19, 17, 15, 13, 11, 9, 7 ✓ |
| Step boundaries (z) | 2.5, 5, …, 17.5 (each step 2.5) ✓ | 2.5, …, 15 ✓ |
| Height | 20.0 ✓ | 17.5 ✓ |
| Bottom outer chamfer | r 9.5 at z = 0 → 10.0 at z = 0.5: 0.5 mm, 45° ✓ | 9.0 → 9.5: 0.5 mm, 45° ✓ |
| Top outer chamfer | r 3.0 at z = 19.7 → 2.7 at z = 20: 0.3 mm ✓ | 3.5 at z = 17.2 → 3.2 at z = 17.5: 0.3 mm ✓ |
| Bore | 128-gon, flat Ø3.4500, vertex Ø3.4510, through the full height ✓ | same ✓ |
| Bore chamfers | Ø4.05 at both faces, back to 3.45 by 0.3 ✓ | same ✓ |
| Wall at the smallest step (mid-step) | **1.274** (OD 6) | 1.774 (OD 7) |
| Top face ring (chamfer to chamfer) | **0.68** | 1.18 |
| Bed contact ring | 7.48 wide | 6.98 wide |

- The outer surface is a 128-gon inscribed in the circle, with its vertices on the stated OD. Its flats are at most 0.006 mm undersize, at OD 20, so a ring formed on a step comes out at the nominal size or smaller by a few microns. That is negligible.
- **Under 0.8 mm:** the top face ring of body A is 0.68 mm wide, between its 0.3 outer chamfer and its 0.3 bore chamfer. It is only the top 0.3 mm. The OD 6 step itself has a 1.27 mm wall. This is the same as the v3 OD 6 sleeve top (0.675), and it is fine. If a stronger top edge is wanted, the optional change is to drop the top bore chamfer on the mandrels, or to make it 0.2, which gives a ring of about 0.88.
- Each step face is a horizontal ledge facing up. The ODs only shrink going up, so nothing overhangs and no supports are needed ✓.
- **Usage note:** a 20 mm pin in the 9.5 mm base sticks up 10.5 mm. That pin locates the lower half of mandrel A, which covers steps 20 to 12. The mandrels also work handheld, with a pin pushed through the bore as a handle.

## 6. Printability: all files

- I looked at every facet whose normal points downward and that is not on the bed. Every one has n_z = −0.7071, so it is exactly 45°: hole and bore chamfers, and the mandrels' bottom outer chamfers. No facet points downward more steeply than 45°, in any file ✓.
- Each file has upward horizontal faces only at the part tops, and for the mandrels at the step ledges z = 2.5, 5, …, 17.5 and 20. There are no internal ceilings or bridges.
- Bed contact areas:
  - base: 2629 mm²
  - check strip: 655 mm²
  - formers: 1412 mm² in total
  - mandrels: 512 mm² in total
- Everything prints flat, as exported, with no supports.

**All features under about 0.8 mm**
- Base notch depth: 0.5, which is intentional.
- Check-strip front-face strip between adjacent notches: 0.70. It is a solid tooth that widens inward.
- Former tips: the last ~0.4 mm of each heart point. This is inherent.
- Mandrel A top-face ring: 0.68, only at the top chamfer.

There are no walls, webs or bores under 0.8 at mid-height anywhere. The thinnest is 0.951, the former webs at the chamfered faces.

## 7. OpenSCAD source: wire_jig_v4.scad (read line by line; not rendered)

**Syntax.** I found no syntax errors. `each` (line 185) and `assert` (line 49) need OpenSCAD 2019.05 or newer, which is what the header states.

**Base (lines 28–66).**
- `hole_2 = 2.35` with `seg2 = 40` ✓.
- `y_first = (140 − 34·3.75)/2 = 6.25` ✓.
- The notch y values are `6.25 + 2(n − 1)·3.75` = 36.25, 73.75 and 111.25 ✓.
- The notch polygon's half-width at x = −0.01 is 0.5·(1 + 0.01/0.5) = 0.51, so the mouth at x = 0 is exactly 1.0. The 0.02 mm nit from v3 is fixed ✓.
- The assert gives 5 − (3.25 + 0.6) = 1.15 ≥ 0.8 ✓.

**`chamfered_hole` (lines 39–44).** This is unchanged from v3. The flats are at r through `cr()`, and the two 45° cones give r + c at each face. That matches the STL bores ✓.

**`bored(cells_h, bores)` (lines 149–154).**
- `linear_extrude(cells_h) children();` extrudes the 2D child; several children are implicitly unioned ✓.
- `for (b = bores) translate([b[0], b[1], 0]) chamfered_hole(bore, cells_h, 0.3, 48)` gives 48-gon Ø3.45 bores with 0.3 chamfers, which matches the STL ✓.
- The call form `bored(h, [...]) shape2d(...)` passes the shape as `children()` ✓.

**`heart2d(a, r, tip)` (lines 156–158).** This is `for (s = [−1, 1]) hull() { circle at (s·a, 0); 0.001 square at (0, −tip) }`. That makes two lobe-to-point hulls, implicitly unioned, which matches my analytic model exactly.
- `heart2d(2.5, 4.5, 9)` → 14 × 13.5 ✓.
- `heart2d(4, 6, 12)` → 20 × 18 ✓.
- The 0.001 square adds 0.0005 to the height, which is negligible.

**`rrect2d(w, h, rc)` (lines 159–161).** This hulls four circles of radius rc at (±(w/2 − rc), ±(h/2 − rc)), which is correct. The calls (12, 12, 2.5) and (16, 16, 3) match the STL ✓.

**`hull_circles2d(pts, r)` (line 162).** This is correct; `translate(p)` with a 2-vector is valid in 2D.
- `tri`, `line3` and `quad` use `grid_x = 5` and `grid_y = 7.5`: (±5, 0), (0, 7.5); (−5, 0), (0, 0), (5, 0); and (±2.5, 0), (±2.5, 7.5). These match the STL bores and hulls ✓.
- The long oval hulls R5 circles at ±7, so it is 24 × 10 ✓.

**Egg and half-moon (lines 175–176).**
- The egg is the hull of R6 at x = −2 and R4 at x = +4 ✓.
- The half-moon is `intersection(circle(8), translate([−8, −2]) square([16, 10]))`, which keeps −2 ≤ y ≤ 8: 16 × 10, with bores at (±2.5, 2.5) ✓.

**`more_formers()` layout (lines 169–180).** The layout differs from the STL plate, which is allowed. I worked out each part's extent in the SCAD layout:

| Part | Placed at | x range | y range |
|---|---|---|---|
| heart 14 | (0, 0) | −7..7 | −9..4.5 |
| heart 20 | (22, 0) | 12..32 | −12..6 |
| rounded square 12 | (44, 0) | 38..50 | −6..6 |
| rounded square 16 | (63, 0) | 55..71 | −8..8 |
| egg | (86, 0) | 78..94 | −6..6 |
| half-moon | (0, 26) | −8..8 | 24..34 |
| triangle | (22, 22) | 12.5..31.5 | 17.5..34 |
| long oval | (52, 26) | 40..64 | 21..31 |
| 4-pin rectangle | (80, 22) | 73..87 | 17.5..34 |

- There are **no overlaps**. The smallest gaps are 5 mm, between the two hearts and between rounded square 12 and rounded square 16. The two rows are at least 9.5 mm apart in y.
- Parts reach negative y, which is harmless in OpenSCAD.

**`mandrel(ods, step)` (lines 183–192).**
- The `steps` comprehension `[for (i = [0 : n−1]) each (i < n−1 ? [[ods[i]/2, (i+1)·step], [ods[i+1]/2, (i+1)·step]] : [[ods[i]/2, H − 0.3], [ods[i]/2 − 0.3, H]])]` is valid: `each` flattens the two-point list that the ternary chooses.
- The full polygon is (rb + c, 0) → (R0 − 0.5, 0) → (R0, 0.5) → steps → (rb + c, H) → (rb, H − c) → (rb, c). It runs counter-clockwise in (r, z), every x is > 0, and nothing self-intersects ✓.
- `rb = cr(1.725, 128)` puts the bore flats at Ø3.45. `rotate_extrude` puts the outer vertices on the OD. Both match the STL ✓.
- The `mandrels()` placement, (10, 10) and (35.5, 9.5), is identical to the STL ✓.

**`check_strip()` (lines 201–213).**
- The notch x values are `xs[i] + (k − i/2)·1.6`: {8}, {17.2, 18.8} and {26.4, 28, 29.6} ✓.
- The triangle has its apex at y = 1.2. Its base half-width at y = −0.01 is 0.45·(1 + 0.01/1.2), so the mouth at y = 0 is exactly 0.9 ✓.
- The holes are 2.30, 2.35 and 2.40 on seg2 (40), and hole_3 on seg3 (48), at y = 8 ✓.
- `cube([46, 15, 9.5])` has square corners, which matches the STL ✓.

**Part selector (lines 6 and 215–222).** All eight values in the customizer list (`base, pins3, pins2, sleeves, formers, more_formers, mandrels, check_strip`) have a branch, and every branch calls an existing module ✓.

**Fixes.** There are no required fixes. Two optional ones:
1. A mistyped `part` value renders nothing silently. To make it fail loudly, append this to line 222:
   `else assert(false, str("unknown part: ", part));`
2. Optional, and only if the 0.68 mm top ring on mandrel A is a concern: in `mandrel()` line 191, change `[[rb + c, H], [rb, H - c], [rb, c]]` to `[[rb + 0.2, H], [rb, H - 0.2], [rb, c]]`. This gives a 0.2 top bore chamfer and a ring of about 0.88. Make the same change to the generator if this is wanted.

**Out of scope but noted.** I compared the file with `v3/source/wire_jig_v3.scad`. Everything above line 146 matches v3, apart from comments and `hole_2 = 2.35`. The sleeve `eb` rule on line 95 was already in v3. The comment on line 136 says "same layout as shape_formers.stl", but there is no such file in `v4/stl/`; it refers to the v3 formers file. I did not re-validate the v3 parts.

---
## Changes after this report (made by the main session)

1. **Small heart:**
   - **Change:** the cusp was only 0.76 mm deep, so the shape barely read as a heart. Lobes changed from R4.5 at ±2.5 to **R4 at ±3**. Bores stay at ±2.5 and the tip stays 9 below the lobe centres.
   - **Size:** now 14 × 13.
   - **Re-checked with this report's heart.py, adjusted for the new size:** cusp 1.35 deep; cusp-to-bore wall 1.91 mid-height and 1.62 at the chamfered face.
   - **Rest of the plate:** mesh.py found 9 bodies, 0 open, duplicate or non-manifold edges, and 0 degenerate triangles. selfx.py found 0 edge-through-triangle intersections.
2. **SCAD:**
   - Added the suggested `else assert(false, ...)` for unknown part names.
   - Fixed the comment on line 136.
   - `heart2d(3, 4, 9)` now matches the STL.

The other v4 STLs are unchanged.
