# Fit test v2: independent validation report

Date: 2026-12-20. Validator: an independent subagent. It used Python 3 and numpy only and installed nothing. It did **not** read `generate_fit_test_v2.py`. The check scripts were written from scratch and are in `/tmp/validate_v2/`: `mesh.py`, `slice.py`, `coupon.py`, `walls.py`, `sleeves.py`, `pins.py`, `xyslice.py` and `selfx.py`. That folder is temporary and is not a deliverable.

Scope: all checks are geometric checks of the STL files and a desk review of the SCAD file. Nothing here has been printed, sliced or fitted. OpenSCAD was not available, so the SCAD file has not been rendered.

## Summary

| File | Result |
|---|---|
| fit_test_v2_coupon.stl | **PASS** |
| fit_test_v2_sleeves.stl | **PASS** |
| fit_test_v2_pins.stl | **PASS**, with one wording note: the bed strip tapers over the last 0.4 mm at each end |
| fit_test_v2.scad | **PASS with one discrepancy**: the pin plate X layout differs from the STL. The model geometry is the same. No syntax errors were found. |

## Mesh integrity (all three files)

| Check | coupon | sleeves | pins |
|---|---|---|---|
| Triangles / welded vertices | 18520 / 9192 | 11904 / 5952 | 1568 / 792 |
| Binary size matches 84 + 50·n | yes | yes | yes |
| Degenerate triangles (area < 1e-9, or a repeated index) | 0 (min area 0.0018) | 0 (min area 0.023) | 0 (min area 0.013) |
| Each directed edge appears once; each has its reverse | yes | yes | yes |
| Each undirected edge shared by exactly 2 triangles | yes | yes | yes |
| Non-manifold vertices (vertex link must be one cycle) | 0 | 0 | 0 |
| Stored normal vs winding normal (dot < 0.9 / flipped) | 0 / 0 | 0 / 0 | 0 / 0 |
| Signed volume | +24010.90 mm³ | +2701.99 mm³ | +432.17 mm³ |
| Bodies | 1 | 4 (vol 690.8, 680.7, 670.4, 660.0) | 4 (152.24 ×2, 63.84 ×2) |
| Bounding box | 0..60 × 0..46.4 × 0..9.5 | 0..58 × 0..10 × 0..10 | 0..25.0 × 0..24 × 0..2.55 |
| Self-intersection: edge-through-triangle test, grid-accelerated, every edge against every non-adjacent triangle | 0 / 153186 pairs | 0 / 53675 | 0 / 9430 |
| Cross-section slices: loops closed, no crossing segments, correct nesting signs | 12 Z, 8 X, 8 Y slices: all OK | 200 Z, 7 X, 5 Y: all OK | 9 Y, 5 X, 5 Z: all OK |

The volumes decrease from sleeve 1 to sleeve 4 as expected: the bores get larger and the sleeves have more grooves.

## Coupon: dimensions measured from slices

- **Body:** at mid height the outline area is 2774.550 mm². That equals 60 × 46.4 minus 21 notches × 0.45 mm² exactly.
- **Notch counts.** Notch tips are at y = 1.000, so the notches are 1.0 deep. The tip x positions show:
  - 1 notch at 7.5
  - 2 notches at 15.85 and 17.15
  - 3 notches at 24.2, 25.5 and 26.8
  - 4 notches from 32.55 to 36.45
  - 5 notches from 40.9 to 46.1
  - 6 notches from 49.25 to 55.75

  The spacing is 1.3 and each group is centred on its column. The notch width at y = 0 is 0.900, for example 7.05 to 7.95. The notches run the full height: the outline is the same at every Z slice.
- **Hole diameters at z = 4.75** (inscribed diameter is the distance across flats):
  - Row A, y = 8.500, x = 7.5 to 52.5: inscribed 3.0500, 3.1500, 3.2500, 3.3500, 3.4500, 3.5500. Notch count 1 to 6 matches 3.05 to 3.55.
  - Row B, y = 17.000: inscribed 2.0500 to 2.5500 in steps of 0.1.
  - Grid sample: rows at y = 25.200, 28.950, 32.700, 36.450, 40.200. The 3 mm rows have holes at x = 20, 25, 30, 35, 40 with inscribed 3.3500. The 2 mm rows have holes at x = 22.5, 27.5, 32.5, 37.5 with inscribed 2.3500.
  - All holes are centred to better than 0.001. Total: 35 holes.
- **Polygon sides.** The ratio of inscribed to circumscribed diameter gives cos(180°/n) = 0.99787 for 3 mm-class holes, so n = 48. For 2 mm-class holes it gives n = 40. A slice of each wall shows 96 or 80 vertices because every side quad is split into two triangles. Flats are at the nominal radius, so no hole is undersized.
- **Hole chamfers.** The extra diameter over the mid-height value is:
  - +0.598 at z = 0.001
  - +0.300 at z = 0.15
  - +0.020 at z = 0.29
  - 0 from z = 0.31 to 9.19

  The top is symmetric. Every hole has the same 0.3 mm 45° chamfer at both ends.
- **Minimum walls.** Values are polygon-to-polygon distances. The first value is at mid height; the second is at the chamfered face.
  - Between grid-sample 3 mm holes 5 mm apart: **1.643** / **1.044**. This is the global minimum.
  - Diagonal grid wall, 3 mm hole to 2 mm hole: about 1.66 / 1.06.
  - Between columns in rows A and B: at least 5.4.
  - Row A to row B: 5.45.
  - Hole to outer edge: last grid row to the back edge 4.521 / 4.222. Columns to the side edges at least 5.7.
  - Row A hole to the front notch tips: 5.721 / 5.422.

## Sleeves: measured

- **Bores.** Bodies are centred at x = 5, 21, 37, 53 and y = 5. The mid-height inscribed bore is exactly 3.2500, 3.3500, 3.4500 and 3.5500. Each bore is a 96-gon with no centre offset.
- **Bore chamfers.** Diameter at z = 0.01 is bore + 0.58. At z = 9.96 it is bore + 0.52. That is a 0.3 mm 45° chamfer at both ends.
- **Outside.** The vertex radius is 5.000; the 96-gon has OD 9.9946 across flats.
  - Bottom chamfer: r = 4.51 at z = 0.01, which is 0.5 mm at 45°.
  - Top chamfer: r = 4.85 at z = 9.85 and 4.74 at z = 9.96, which is 0.3 mm at 45°.
- **Grooves.** The groove count is 1, 2, 3, 4 from left to right in X. Groove centres are at z = 8.5, 7.2, 5.9, 4.6, so the top groove is 1.5 below the top and the step is 1.3. Each groove is a V with r = 4.6 at the centre and r = 5.0 at ±0.4. That is 0.4 deep and 0.8 wide with 45° flanks.
- **Walls.** The minimum radial wall over the whole height is 2.44 on sleeve 4, at the chamfered ends. Under a groove the wall is about 2.8. The land between adjacent grooves is **0.5 mm**.

## Pins: measured

- **Bodies.** X spans are 0–3, 8–11, 16–18 and 23–25, and every pin runs from y = 0 to 24.
- **Cross-sections.** Away from the tips (y = 0.41 to 23.6) the sections are constant:
  - Ø3 pins: 3.000 wide, 2.550 tall, area 6.395.
  - Ø2 pins: 2.000 wide, 1.600 tall, area 2.691.

  These areas match the analytic D-section values of 6.404 and 2.694, less the 96-gon faceting. The flat is at z = 0.
- **Tip chamfers.** Each section scales linearly over 0.4 mm about the middle of the flat, so the chamfer is 45°. The end-face section is 2.2 × 1.87 for the Ø3 pins and 1.2 × 0.96 for the Ø2 pins. zmin = 0 in every section.
- **Bed contact.** The bed contact consists of the 24 triangles at z = 0, all with normal −Z. Each strip runs the full 24 mm:
  - Ø3 pins: 2.1424 wide, area 51.19 mm².
  - Ø2 pins: 1.6000 wide, area 38.14 mm².

  **Wording note:** the strip is not a pure rectangle. It tapers over the last 0.4 mm at each end, to 1.571 wide (Ø3) and 0.960 wide (Ø2). The SCAD source does the same, because it uses a scaled hull. This is harmless: the flat is still on the bed for the full length. Describe it as "a full-length strip with tapered ends".
- **Overhangs.** On the Ø3 pin, the curved surface just above the flat edge overhangs at about 45.6° from horizontal. On the Ø2 pin it is about 53°. Both should print without support.
- **Polygon size.** The pin polygon has its vertices on the nominal radius, so the across-flats width is 0.0016 below nominal. This is negligible.

## Thin features (under about 0.8 mm, or at or under 0.4 mm)

These are observations about the geometry. Print behaviour has not been tested.

1. **Coupon notch ridges.** Between adjacent V-notches the ridge is only **0.40 mm** wide at the face, widening to 1.3 mm at the notch tip depth. Each notch is 0.9 × 1.0 mm, about two 0.4 mm extrusion widths. Expect the notches to print as soft, rounded dimples and the ridges as a wavy edge. The counts should still be readable at 1.3 mm spacing, but print a coupon to confirm.
2. **Sleeve grooves.** The land between grooves is **0.5 mm**, and each groove is 0.4 deep, which is about one perimeter. The grooves will be shallow, but they are probably countable.
3. **Coupon chamfered faces.** The thinnest coupon wall at a face is 1.044 between grid holes, which is above 0.8. All coupon walls are at least 1.04.
4. **Ø2 pin adhesion.** This is a risk, not a measurement. The 1.6 mm contact strip on a 1.6 mm-tall part is small. Curl or detachment is possible without a brim or mouse ears, depending on the filament and bed.

No other feature is under 0.8 mm.

## SCAD review (`source/fit_test_v2.scad`)

No syntax errors were found on a line-by-line reading. The file needs OpenSCAD 2019.05 or later because it uses `each` and nested `module`.

Each section of the file was traced by hand and compared with the measured STL:

- **Coupon (lines 31–68).**
  - W = 6·9 + 2·3 = 60 and L = 4 + 9 + 8 + 2 + 3·4.4 + 2·3.1 + 4 = 46.4.
  - `colx(i)` gives 7.5 to 52.5. Row A is at 4 + 4.5 = 8.5 and row B at 4 + 9 + 4 = 17.
  - Notches (lines 48–51): column i gets i + 1 notches at `colx(i) + (k − i/2)·1.3`. The triangle points into +Y from y = −0.01 to the tip at y = 1.0. It is extruded from z = −1 to T + 1, so it is full height. This matches the STL. The −0.01 overlap makes the face width 0.909 rather than 0.900, which is negligible.
  - Grid y formula (line 61): with y0 = 23 it gives 25.2, 28.95, 32.7, 36.45 and 40.2. This is correct. The x positions `W/2 + (i − (nh − 1)/2)·5` are correct.
  - `chamfered_hole`: the main cylinder overlaps ±0.01. Each cone changes radius by c + 0.01 over a height of c + 0.01, which is 45°. Using `cr()` puts the flats at the nominal radius. All cylinders share the same `$fn`, so the facets line up. This is correct.
- **Sleeve (lines 71–81).**
  - The profile starts on the inner bottom and runs bottom, outer wall upward, top, then inner wall downward. That is CCW in (r, z) and a simple polygon; OpenSCAD accepts either winding.
  - Every r is at least `rb`, which is over 1.6 > 0, so `rotate_extrude` is valid.
  - The `zs` list runs from i = n − 1 down to 0, so the groove points are in ascending z order and the polygon does not cross itself.
  - For n = 4 the lowest groove starts at z = 4.2, above the bottom chamfer at 0.5. The top groove ends at 8.9, below the top chamfer at 9.7.
  - Limitation, not a bug: more than 6 grooves would collide with the bottom chamfer, and so would changing `groove_step` too much.
  - `rotate_extrude($fn = 96)` puts the outer vertices at R, giving 9.9946 across flats. Using `cr` puts the bore flats at bore/2. Both match the STL.
- **Pin orientation (lines 89–106).**
  - The 2D section keeps y ≥ −(r − flat).
  - The extrusion runs along +Z, from 0 to `len`.
  - `mirror([0,1,0])` moves the flat to y = +(r − flat).
  - `rotate([-90,0,0])` maps (x, y, z) to (x, z, −y). The extrusion axis therefore becomes +Y, from 0 to 24, and the flat goes to z = −(r − flat).
  - `translate([0,0,r-flat])` lifts the flat to z = 0, and the crown ends at 2r − flat, which is 2.55 or 1.6.

  This is **correct**. Without the mirror the flat would end up on top. The `scale(s)` about the middle of the flat keeps the flat at z = 0 at the tips, and it produces the same tapered strip as the STL.
- **Namespaces.** The parameter `len` in `pin(d, len, flat)` shadows nothing. OpenSCAD keeps variables and functions in separate namespaces, so `len(pins)` in `pins_plate()` still works. Renaming it to `pin_len` would be cleaner, but this is optional.

### Discrepancy (the only defect found)

**Line 110, the pin plate layout.** The SCAD code places pin centres at x = 1.5 + 6.5·i, which gives 1.5, 8, 14.5 and 21. The STL has pin centres at 1.5, 9.5, 17 and 24, which is a 5 mm gap between every pin. The pin geometry is the same in both. Only the arrangement on the plate differs, so the line 2 claim "Same geometry as generate_fit_test_v2.py" is not strictly true for `part = "pins"`. The SCAD layout's gaps of 3.5 to 5 mm are still printable.

Exact fix, so that the SCAD output matches the STL. Replace lines 108–111 with:

```openscad
pin_gap = 5;
function pin_left(i) = i == 0 ? 0 : pin_left(i - 1) + pins[i - 1][0] + pin_gap;

module pins_plate() {
    for (i = [0 : len(pins) - 1])
        translate([pin_left(i) + pins[i][0] / 2, 0, 0]) pin(pins[i][0], pins[i][1], pins[i][2]);
}
```

With the default `pins` this gives centres at 1.5, 9.5, 17 and 24, and the bounding box runs from x = 0 to 25.

## Not verified

- OpenSCAD rendering of the SCAD file, and CGAL/Manifold validity of its output. These are desk-checked only.
- Slicing, actual printed dimensions, notch and groove legibility, bed adhesion of the Ø2 pins, and any fit or clearance. None of these can be inferred from this analysis.

---
## Changes after this report (made by the main session)

**Notch labels widened, because the 0.40 mm ridges between notches were flagged as likely to print mushy.**
- Column pitch 9 → 10 mm, so the coupon is now 66 × 46.4 × 9.5 mm. Column centres are x = 8, 18, 28, 38, 48, 58.
- Notch spacing 1.3 → 1.6 mm, so the ridges between notches are now 0.70 mm.
- Notch depth 1.0 → 1.2 mm.

**SCAD pin-plate layout:** fixed with the replacement suggested above.

**Re-checks of the revised coupon with this report's scripts:**
- mesh.py: 1 body, 0 open or duplicate edges, 0 non-manifold vertices, 0 degenerate triangles, normals consistent.
- selfx.py: 0 edge-through-triangle intersections in all three files.

**Unchanged:** the sleeves and pins are identical to the files checked above.
