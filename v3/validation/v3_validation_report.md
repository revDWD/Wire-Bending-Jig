# v3 all-printed set: independent validation report

Date: 2026-12-20. Tools: Python 3 with numpy 2.5.3. Nothing was installed.
I did not read any `generate_*.py` file. The checks are my own scripts, in `/tmp/validate_v3/`. They are adapted from scripts I wrote earlier for v2: `mesh.py`, `selfx.py`, `slice.py`, `base.py`, `pins.py`, `sleeves.py`, `formers.py`, `notch.py` and `tear.py`.
Method: I welded the binary STL vertices at 1e-5 mm. I checked the edges, both directed and undirected. I checked vertex fans for non-manifold vertices. I found bodies with union-find over shared edges. I computed signed volume. I ran an edge-through-triangle self-intersection test on every edge against every nearby triangle, using a 1 mm grid. I sliced the meshes along Z, or along Y for the pins, and checked that each slice gave closed loops with no crossing segments. All dimensions below come from those slices.

## Verdict

| File | Result |
|---|---|
| v3_base_holes_3p25_2p25.stl | **PASS** |
| v3_pins_3mm_x24.stl | **PASS** |
| v3_pins_2mm_x24.stl | **PASS** |
| v3_sleeves_and_rings.stl | **PASS**, with one printability note: the OD 6 sleeve's first-layer ring is 0.475 mm wide |
| v3_shape_formers.stl | **PASS** (geometry). The spec's teardrop names don't match the actual widths; see the formers section |
| wire_jig_v3.scad | **No syntax errors found.** Base, pins and sleeves match the STLs. There is **one real mismatch**: the formers layout differs from the STL. There is also one 0.02 mm notch-width nit. Fixes are below |

## 1. Mesh integrity (all files)

| File | Tris | Verts | Bodies | Euler χ (expected) | Dup directed edges | Undirected ≠ 2 | Non-manifold verts | Degenerate | Normals flipped / disagree | Volume mm³ | Self-intersections |
|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 99 120 | 49 176 | 1 | −384 (1 body, genus 193 → 2−2·193 = −384) ✓ | 0 | 0 | 0 | 0 (min area 0.0031) | 0 / 0 | 30 566.15 | 0 (557 390 pairs tested) |
| pins 3 mm | 9 408 | 4 752 | 24 | 48 (24 spheres) ✓ | 0 | 0 | 0 | 0 | 0 / 0 | 3 039.91 | 0 |
| pins 2 mm | 9 408 | 4 752 | 24 | 48 ✓ | 0 | 0 | 0 | 0 | 0 / 0 | 886.32 | 0 |
| sleeves+rings | 19 968 | 9 984 | 13 | 0 (13 tori) ✓ | 0 | 0 | 0 | 0 | 0 / 0 | 14 201.34 | 0 |
| formers | 10 624 | 5 298 | 7 | −14 (7 × genus 2) ✓ | 0 | 0 | 0 | 0 (min area 0.0056) | 0 / 0 | 6 726.87 | 0 |

- Every directed edge appears once and has its reverse, so the winding is consistent. All volumes are positive. A stored normal is "disagreeing" if its dot product with the winding normal is below 0.9; no file has any.
- In every Z or Y slice I took, the loops were all closed and had no segment crossings.
- Bounding boxes, in mm:
  - base: 0..32 × 0..140 × 0..9.5
  - pins 3 mm: 0..68.999 × 0..45 × 0..2.55
  - pins 2 mm: 0..57.000 × 0..33 × 0..1.60
  - sleeves+rings: 0..125 × 0..46 × 0..8
  - formers: 0..87 × 0..44 × 0..6
- Every part sits on z = 0.

## 2. Base: v3_base_holes_3p25_2p25.stl

I sliced at z = 0.005, 0.15, 0.299, 0.31, 4.75, 9.345 and 9.495. Each slice had 1 outline and 193 holes.

- **Holes:** 108 at Ø3.25 (18 rows × 6) and 85 at Ø2.25 (17 rows × 5). That is 193 in total ✓. Every hole centre is within 0.0000 of its expected position:
  - Rows are at y = 6.25 + 3.75·k for k = 0..34. Even k are 3 mm rows, so the first and last rows are 3 mm ✓.
  - 3 mm rows have holes at x = 3.5..28.5 in steps of 5. 2 mm rows have holes at x = 6..26 ✓.
- **Bore polygons:**
  - 3 mm: 48 sides, flat diameter 3.2500, vertex diameter 3.2570.
  - 2 mm: 40 sides, flat diameter 2.2500, vertex diameter 2.2570.
  - The flats are at the stated radius, so no hole is undersized ✓.
- **Chamfers:** at z = 0.005 the flat diameters are 3.840 and 2.840, which is nominal + 2 × 0.295. At z = 0.299 they are 3.252 and 2.252. At z = 0.31 they are back to nominal. The top is mirrored (9.345 → 3.54; 9.495 → 3.84). So both ends have a 0.3 mm 45° chamfer ✓.
- **Outline:** 32 × 140. The slice area is 4470.694 mm². That equals the rectangle with four 48-segment R3 corners (4472.19) minus six notches of 0.25 mm² each, so the corner radius is 3 mm ✓.
- **V-notches:** these are clean planar V-grooves through the full height, with no chamfer on the notch itself. I checked the 3D vertices directly.
  - There are six: on x = 0 and on x = 32, at y = 36.25, 73.75 and 111.25. Those are k = 8, 18 and 28, the 5th, 10th and 15th 3 mm rows ✓.
  - The mouth on each edge runs from y−0.5 to y+0.5 (1.000 wide). The tip is at x = 0.500 or x = 31.500 (0.500 deep). The flanks are at 45° ✓.
- **Notch tip to nearest hole wall.** In each case the nearest hole is the end hole of that same 3 mm row, at x = 3.5 or 28.5:
  - Mid-height: **1.372 mm.** The polygon vertex faces the tip, so this is 3.0 − 1.6285.
  - At the bottom and top chamfer faces (z = 0 / 9.5): **1.076 mm.** This is the minimum wall on the base.
  - Elsewhere: 1.22 at z = 0.15 and 9.345.
- **Other walls (mid-height / at chamfered face):**
  - 3 mm to 3 mm within a row: 1.743 / 1.152.
  - 3 mm to 2 mm diagonal: 1.754 / 1.164.
  - 2 mm to 2 mm: 2.743 / 2.151.
  - End hole to the plain long edge: 1.875 / 1.575 (nominal).
  - First or last row to the short edge: about 4.6 / 4.3.
- **Features under 0.8 mm:** none, apart from the intentional 0.5 mm notch depth.

## 3. Pins

| | 3 mm file | 2 mm file |
|---|---|---|
| Count / layout | 24, as 2 rows of 12. X pitch 6.0 (centres 1.5, 7.5, …). Rows at y 0..20 and 25..45 | 24, as 2 rows of 12. X pitch 5.0 (centres 1.0, 6.0, …). Rows at y 0..14 and 19..33 |
| Mid section | width 2.9999, height 2.5500, bed flat 2.1424 | width 2.0000, height 1.6000, bed flat 1.6000 |
| Round part | vertex radius 1.5000; facets inscribed, min 1.4982, so Ø2.996–3.000 | vertex radius 1.0000, min 0.9989, so Ø1.998–2.000 |
| Flat depth | 3.0 − 2.55 = 0.45 ✓ | 2.0 − 1.6 = 0.40 ✓ |
| Length | 20.000 ✓ | 14.000 ✓ |
| Tip chamfer | ends at y = 0.40 / L−0.40. End-face width and height ratio 0.734 against (r−0.4)/r = 0.733. The end face's z-min stays at 0.0000, so it is scaled about the middle of the flat ✓ | ratio 0.601 against 0.600 ✓; end-face z-min 0.0000 ✓ |
| End face | 2.20 × 1.87 | 1.20 × 0.96 |
| Bed contact per pin | 42.6 mm² | 22.1 mm² |
| Gap between pins | 3.0 mm | 3.0 mm |

There are no features under 0.8 mm. The pins are inscribed polygons, so the printed pin can never be oversized by the mesh.

## 4. Sleeves and rings

- **Sleeves:** 9 sleeves, OD 6, 7, 8, 9, 10, 11, 12, 14 and 16, each 8 tall. They are centred at y = 8, at x = 3, 13.5, 25, 37.5, 51, 65.5, 81, 98 and 117, with 4 mm gaps ✓.
- **Rings:** 4 rings, OD 18, 20, 22 and 25, each 6 tall. They are centred at y = 33.5, at x = 9, 32, 57 and 84.5 ✓.
- **Bore:** 96 facets. Flat diameter 3.4500 and vertex diameter 3.4519 on every part ✓.
- **Bore chamfer:** the flat diameter is 4.048 at both end faces, which is 3.45 + 2 × 0.299. It returns to 3.45 by z = 0.3, and the top mirrors this. So the bore has a 0.3 mm 45° chamfer at both ends ✓.
- **Outer edge:** the bottom face is at OD−1.0 (for example 5.0 on OD 6) and reaches the full OD at z = 0.5, so the bottom chamfer is 0.5 mm at 45° ✓. The top face is at OD−0.6, from h−0.3, so the top chamfer is 0.3 mm ✓.
- **Walls:**
  - Radial wall at mid-height: 1.275 on OD 6, 1.775 on OD 7, and growing from there.
  - Bottom contact annulus: **0.475 mm on OD 6 (under 0.8).** It is 0.975 on OD 7.
  - Top annulus: 0.675 on OD 6.
  - The OD 6 sleeve stands on a 0.48 mm-wide ring, about one extrusion line. Adhesion of that one small part is the weak point. Optional fix: use a 0.3 bottom chamfer on OD ≤ 7, which gives OD 6 a 0.675 annulus.

## 5. Shape formers

There are 7 bodies, each 6 tall. Measured outlines and centres:

| Piece | Outline size (X×Y) | Centre | Min wall, bore→edge (mid / face) |
|---|---|---|---|
| oval 9×14 | 14 × 9 | (7, 4.5) | 2.77 / 2.47 |
| oval 12×18 | 18 × 12 | (28, 6) | 4.27 / 3.97 |
| oval 15×22 | 22 × 15 | (53, 7.5) | 5.77 / 5.47 |
| leaf 10×18 | 18 × 10 | (78, 5) | 2.74 / 2.44 |
| leaf 14×24 | 24 × 14 | (12, 37) | 4.83 / 4.53 |
| teardrop "6×18" | **18 × 12** | (38, 36) | 1.52 / 1.22 |
| teardrop "6.5×22" | **22 × 13** | (63, 36.5) | 1.84 / 1.54 |

- **Bores:** each piece has two bores, 5.000 apart along X and at ±2.5 from the outline's bounding-box centre. That matches the base's 5 mm hole pitch within a 3 mm row ✓. They are 48 facets, flat diameter 3.450, and the face diameter is 4.048 (0.3 chamfer) ✓.
- **Web between the two bores:** 1.543 mid-height, **0.943 at the chamfered faces.** This is the thinnest web on the formers, but it is still at least 0.8 ✓.
- **Ovals and leaves:** the outline matches "width × length" ✓.
- **Teardrops:** the first number is the *bulb radius*, not the width. The bulb circle is R6 / R6.5 and sits at the −X end; the point is at +X with an included angle of about 60°. The parts are actually 12 and 13 mm wide.
  - If a 6 mm or 6.5 mm *wide* teardrop was intended, this is a design error. Otherwise only the labels need fixing ("R6 × 18", "R6.5 × 22").
  - For reference: a 6-wide teardrop with two Ø3.45 bores 5 mm apart would not leave a usable wall.
- **Tips:** the leaf tips (about 116° included) and teardrop points (about 60°) taper to zero width, so the last few tenths of a millimetre fall under 0.8. This is inherent to a pointed shape, and the slicer will simply round it.

## 6. Fit checks (nominal, from mesh dimensions; diametral clearance)

| Pair | Hole/bore (flats) | Pin (max) | Nominal clearance | Polygon range |
|---|---|---|---|---|
| Ø3.0 pin in Ø3.25 hole | 3.250 | 3.000 | **0.25 mm** (0.125 radial) | 0.250–0.261 |
| Ø2.0 pin in Ø2.25 hole | 2.250 | 2.000 | **0.25 mm** (0.125 radial) | 0.250–0.259 |
| 3.45 sleeve/ring/former bore over Ø3.0 pin | 3.450 | 3.000 | **0.45 mm** (0.225 radial) | 0.450–0.456 |

All three pairs pass nominally.

Caveats on the fit numbers. These are observations about the geometry, not predictions of the printed fit:

- **Across the D-flat the gap is larger.** The 3 mm pin is 2.55 deep in that direction, so the gap is 3.25 − 2.55 = 0.70. The 2 mm pin is 1.60 deep, so the gap is 0.65. A pin can therefore shift about 0.35 mm toward its flat side. Suggest telling the user to turn the flat away from the wire's pull.
- **Printed size will differ from the mesh.** Things that change it include elephant's foot on the pin's flat edges, stepping on the pin's top, and holes printed vertically coming out undersized.
- **The hole sizes rest on tentative v2 feedback.** v3's 3.25 and 2.25 come from the user's v2 notch readings, which they called tentative. For the 3 mm hole the user first said 3 notches, then leaned toward "maybe 4 notches", and the SCAD comment says 4 notches = 3.35. v3 uses 3.25.
- **The v2 test may not have used printed pins.** If the v2 readings were taken with rods or pins other than these printed D-pins, the v3 clearance is untested.
- **Recommended test:** print a pin or two and the base, and check the fit before printing the full set.
- **Height and spacing:**
  - Pins standing in the 9.5 mm base protrude 10.5 mm (3 mm pin) and 4.5 mm (2 mm pin). So 8 mm sleeves and 6 mm rings and formers fit on a 3 mm pin with room to spare ✓.
  - An OD ≥ 7 sleeve on a 3 mm pin will touch or block the neighbouring pin in the same row (5 mm pitch). An OD ≥ 8 sleeve blocks the diagonal 2 mm-row neighbours (4.51 mm). This is a usage note, not a defect.

## 7. OpenSCAD source: wire_jig_v3.scad (read line by line; not rendered)

**Syntax.** I found no syntax errors.
- The constructs used are all valid in OpenSCAD 2019.05+: `assert` (line 48), local assignments inside `for` bodies (lines 53–54), the nested `module section` inside `pin` (which reads `r` and `flat` from the enclosing scope), `scale(s)` with a scalar, and `linear_extrude(h)` with a positional height.
- The multi-variable `for (n = index_rows, side = [0, 1])` (line 60) is valid. It iterates the Cartesian product, which gives 6 notches.
- The parameter name `len` (lines 68 and 86) does not shadow the built-in `len()`, because OpenSCAD keeps functions and variables in separate namespaces. The `len(sleeve_ods)` call at line 102 is in a different module anyway. Renaming it would make the code clearer but is optional.

**Base (lines 45–65).**
- `y_first` = (140 − 34 × 3.75)/2 = 6.25 ✓.
- Even k gives the 3 mm rows ✓. The x formula gives 3.5..28.5 and 6..26 ✓. The 4 × r3 hull gives the R3 corners ✓.
- The assert margin is 5 − 3.85 = 1.15 ✓.
- The chamfer cones go from `cr(r)` to `cr(r + c + 0.01)` over a height of c + 0.01, which is exactly 45° and gives r + c at the face ✓.

**Notches.**
- `y_first + 2*(n−1)*row_pitch` gives 36.25, 73.75 and 111.25 for n = 5, 10 and 15 ✓.
- `side == 0`: the notch is placed at x = 0 and the triangle points +X into the part ✓.
- `side == 1`: the notch is placed at x = 32, and `scale([-1, 1, 1])` mirrors it so it points −X into the part ✓. OpenSCAD handles transforms with a negative determinant, flipping the face orientation, so this is valid. `mirror([1,0,0])` would be the more idiomatic equivalent; this is optional.
- Z runs from −1 to 10.5 through the full height ✓.
- **Nit (not a bug in the STL):** the polygon's outer points are at x = −0.01 with y = ±index_w/2. That means the mouth *at the part edge* (x = 0) is only 0.980 wide, against 1.000 in the STL, and the flanks are 44.4° rather than 45°. Exact fix for line 63, which keeps 45° flanks and a 1.000 mouth at x = 0:
  ```
  polygon([[-0.01, -index_w/2 * (1 + 0.01/index_d)], [index_d, 0], [-0.01, index_w/2 * (1 + 0.01/index_d)]]);
  ```

**Pins (lines 67–90).**
- I traced the transforms. The section's flat is at y = −(r − flat). `mirror([0,1,0])` followed by `rotate([-90,0,0])` maps (x, y, z) to (x, z, −y). The axis therefore runs along +Y from 0 to len. The flat ends up at Z = −(r − flat), and the translate by r − flat brings it to z = 0. The top is at 2r − flat (2.55 / 1.60) ✓.
- The tip sections are scaled about the middle of the flat, (0, −(r − flat)), so the flat stays on the bed ✓. The scale factor and the 0.4 offset match the STL's 0.734 / 0.601 ratios ✓.
- **Pin plate vs STL:** x = (i % 12)·(d + 3) + d/2 and y = floor(i/12)·(len + 5). For 3 mm that gives pitch 6 with rows at 0 and 25; for 2 mm, pitch 5 with rows at 0 and 19. This matches the STL exactly ✓.
- The STL pin's widest vertex is 0.0001 under r, against exactly r in SCAD at `$fn = 96`. That difference is negligible.

**Sleeves (lines 92–108).**
- The profile points give a 0.5 bottom and 0.3 top outer chamfer and a 0.3 chamfer at each bore end ✓. `rb = cr(1.725, 96)` puts the flats at 1.725 ✓.
- The layout `sum_to(ods, i) + 4i + od/2` gives the sleeves at x = 3, 13.5, 25, 37.5, 51, 65.5, 81, 98 and 117 at y = 8, and the rings at x = 9, 32, 57 and 84.5 at y = 8 + 5 + 8 + 12.5 = 33.5. This matches the STL exactly ✓.
- `sum_to` recursion is correct.

**Formers: BUG (layout mismatch).** The shapes, bore spacing and 48-facet bores match the STL. However, the `translate()` positions in `module formers()` (lines 134–140) don't match the STL plate, even though the file header says it is "same geometry". The y offsets differ on every piece. Also, the 14×24 leaf at (10, 40) extends to x = −2, off the origin. The SCAD pieces don't overlap, so it still renders a valid plate, but it is not the STL plate. Exact fix: replace lines 134–140 with

```
    translate([ 7,  4.5, 0]) former("oval", 9, 14);
    translate([28,  6,   0]) former("oval", 12, 18);
    translate([53,  7.5, 0]) former("oval", 15, 22);
    translate([78,  5,   0]) former("leaf", 10, 18);
    translate([12, 37,   0]) former("leaf", 14, 24);
    translate([38, 36,   0]) former("teardrop", 6, 18);
    translate([63, 36.5, 0]) former("teardrop", 6.5, 22);
```

These are the measured STL centres. Each SCAD shape is centred on its bounding box at its origin, and the bores are at ±2.5 from it, which I confirmed in the STL. With these values the SCAD output will match the STL plate (0..87 × 0..44).

**Teardrop parameter.** `former("teardrop", a, b)` uses `a` as the bulb *radius*, which makes the part 2a wide. This is consistent with the STL. If the spec's "6×18" was meant to be width × length, both the SCAD and the STL are wrong. If not, rename it, for example to `former("teardrop", r_bulb, length)`.

**Comment, line 8:** `hole_3 = 3.25; // 3 notches (4 notches = 3.35)`. This records the user's first reading. The user later said "maybe 4 notches" and asked for both readings to be treated as tentative. That is a decision point, not a code bug.

## 8. Defects and notes, summarised

1. **SCAD formers layout ≠ STL.** Fix lines 134–140 as above. This is a source-consistency issue; the STL itself is fine.
2. **SCAD notch mouth is 0.98 at the edge, not 1.0.** Optional one-line fix at line 63. The STL is fine.
3. **Teardrop naming.** "6×18" and "6.5×22" are R6/R6.5 bulbs, 12/13 mm wide. Confirm the intent.
4. **OD 6 sleeve first-layer annulus is 0.475 mm.** Optional: use a 0.3 bottom chamfer on small sleeves.
5. **Fit caveat.** The D-flat gives 0.65–0.70 mm clearance across the flat. The hole sizes rest on tentative v2 readings. Fit-check printed pins in the printed base before printing the whole set.

There are no topology or watertightness defects in any v3 STL.

---
## Changes after this report (made by the main session)

1. **Formers layout in the SCAD file:** replaced with the exact positions given above, so it now matches the STL.
2. **SCAD notch width:** corrected so the opening at the part edge is 1.00 mm, as in the STL.
3. **Teardrop sizes:** the teardrops are bulb radius × length, so they are 12 and 13 mm wide. Their geometry is unchanged, but the comments and notes now say this.
4. **Smallest sleeves:**
   - Sleeves of OD 7 mm or less now have a 0.3 mm bottom chamfer (was 0.5), in both the generator and the SCAD file.
   - The OD 6 bottom ring is now 0.67 mm wide (was 0.475). OD 7 is 1.17 mm.
   - The revised v3_sleeves_and_rings.stl was re-checked with this report's mesh.py: 13 bodies, no duplicate or non-manifold edges, and no degenerate triangles.

The other STLs are unchanged.
