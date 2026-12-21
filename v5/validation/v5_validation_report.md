# v5 STL validation report

Date: 2026-12-21. Tools: Python 3 and numpy (nothing installed). The generator sources were **not** read; only the four STLs in `v5/stl/` were judged.
Scripts (written fresh; no earlier validator scripts existed on disk, only reports): `v5/validation/scripts/` — `mesh.py` (integrity), `selfx.py` (self-intersection), `slice.py` (Z-slicer, circle fit, polygon distances), `plates.py`, `grid.py`, `rosette.py`, `parts.py`, `blocks.py`, `formers.py`.

## Verdict

| File | Result |
|---|---|
| v5_hex_plate_3p25.stl | **PASS** |
| v5_rosette_plate_3p25.stl | **PASS** |
| v5_angle_blocks_and_wall_bars.stl | **PASS** (note: walls dip to 0.94–0.97 mm only in the outermost ~0.03 mm of the bore chamfers) |
| v5_svg_former_examples.stl | **PASS** for geometry/integrity; **print-quality note**: unrounded sharp tips on the star (5) and paisley (1) |

## 1. Mesh integrity

Method: vertices welded at 1e-5 mm; every directed edge checked for duplicates and for exactly one opposite; duplicate faces by sorted vertex triple; shells by union-find over shared edges; signed volume per shell; stored normals vs. winding; degenerate = zero area, repeated index, or height < 1e-5 mm. Self-intersection: **exhaustive (not sampled)** — every unique edge tested (Möller–Trumbore, strict interior) against every triangle whose AABB overlaps it (1 mm grid), skipping triangles that share a vertex; coplanar pairs additionally tested for 2D overlap at 5 points along the edge.

| File | Tris | Verts | Shells | Euler χ (expected) | Dup directed / opposite≠1 / dup faces | Degenerate (min area, min height) | Normals disagree | Volume mm³ (neg shells) | Self-x: pairs tested / crossings / coplanar overlaps |
|---|---|---|---|---|---|---|---|---|---|
| hex plate | 123 512 | 61 250 | 1 | −506 (genus 254) ✓ | 0 / 0 / 0 | 0 (0.0143 mm², 0.0062 mm) | 0 | 43 414.74 (0) | 428 832 / 0 / 0 |
| rosette plate | 70 992 | 35 244 | 1 | −252 (genus 127) ✓ | 0 / 0 / 0 | 0 (0.0036 mm², 0.0030 mm) | 0 | 24 347.59 (0) | 319 768 / 0 / 0 |
| angle blocks + bars | 18 096 | 9 014 | 11 | −34 (11 shells, 28 bores) ✓ | 0 / 0 / 0 | 0 (0.0053 mm², 0.0061 mm) | 0 | 5 076.57 (0; shells 278–605) | 125 602 / 0 / 0 |
| SVG formers | 3 476 | 1 732 | 3 | −6 (3 shells, 6 bores) ✓ | 0 / 0 / 0 | 0 (0.0011 mm², 0.00024 mm sliver – harmless) | 0 | 3 976.47 (0; shells 989–1545) | 105 791 / 0 / 0 |

Bounding boxes (mm): hex 0..105 × 0..64 × 0..9.5 ✓; rosette 0..68 × 0..68 × 0..9.5 ✓; blocks/bars 0..121 × 0..28 × 0..6 ✓; formers 0..81.43 × 0..28.53 × 0..6 ✓. Every shell has min z = 0 with large flat bottom faces on z = 0 (sits flat). All slices produced closed, correctly oriented loops (outer CCW, holes CW).

## 2. Hex plate (v5_hex_plate_3p25.stl)

Slices at z = 0.05, 0.2, 4.75, 9.3, 9.45 (and 0.001 / 9.499 for the face): 1 outline + **254 holes** at every level ✓.
- Outline 105 × 64; corner fit R = 3.999 ✓; slice area 6706.23 mm² (ideal 6706.27).
- Holes: 48-sided, flat Ø **3.2500**, vertex Ø 3.2570 at mid-height ✓. Chamfer: flat Ø 3.75 at z = 0.05, 3.45 at 0.2, 3.848 at the face (= 3.25 + 2 × 0.3) — symmetric top/bottom, 0.3 mm 45° ✓.
- Grid: **13 rows** at y = 6.019 … 57.981, pitch 4.330 (5·√3/2) ✓, rows alternate **20 / 19** holes (x = 5…100 and 7.5…97.5, dx = 5.000), each row centred at x = 52.5, rows centred at y = 32.0 ✓. Every interior hole has 6 neighbours at exactly 5.000.
- Walls: hole–hole **1.743** mid-height, 1.542 at z = 0.2, **1.15** at the face (min). Hole–edge **3.37** mid-height (x side), 3.12 at the chamfer ✓. Nothing under 1.0.

## 3. Rosette plate (v5_rosette_plate_3p25.stl)

- Disc: outline radius 33.996–34.000 (1104-segment polygon), Ø68 ✓.
- **127 holes**: centre (1) + rings r = 5,10,15,20,25,30 with 6/12/18/24/30/36 holes ✓; radial error 0.00000; angular steps 60/30/20/15/12/10°; first hole of every ring at 0.000° ✓.
- Hole spec identical to the hex plate (flat Ø 3.2500, 48 sides, 0.3 chamfers both ends) ✓.
- Walls: min hole–hole **1.743** mid-height (radial neighbours at 5.000; in-ring chord 5.229–5.236), 1.15 at the face. Hole–edge (ring 30) **2.369** mid-height, 2.12 at z = 0.05 ✓.

## 4. Angle blocks and wall bars (v5_angle_blocks_and_wall_bars.stl)

Sliced at z = 3.0, 0.15, 0.001, 5.999. Tip angle measured from the two straight side faces (lines fitted from merged collinear outline edges; side faces are vertical, identical at all z).

| Block | Tip angle measured | Tip arc R | Side length | Bores (flat Ø, spacing) | Bores on tip axis | Bore–outline wall mid / face | Bore–bore wall mid / face |
|---|---|---|---|---|---|---|---|
| 30° | 29.9998° | 0.600 | 17.79 | 3.450, 5.000 | yes (y = 5.1829) | 1.296 / 0.996 | 1.543 / 0.944 |
| 45° | 44.9997° | 0.600 | 14.58 | 3.450, 5.000 | yes | 1.296 / 0.996 | 1.543 / 0.944 |
| 60° | 59.9998° | 0.600 | 13.49 | 3.450, 5.000 | yes | 1.296 / 0.996 | 1.543 / 0.944 |
| 90° | 89.9998° | 0.600 | 11.93 | 3.450, 5.000 | yes | 1.296 / 0.996 | 1.543 / 0.944 |
| 120° | 120.0001° | 0.601 | 11.18 | 3.450, 5.000 | yes | 1.296 / 0.996 | 1.543 / 0.944 |

Wall bars: six bars, 6.000 wide, lengths 11 / 16 / 21 (two each) with 2 / 3 / 4 bores, flat Ø 3.450, spacing 5.000, area matches R0.8 corners (65.449 vs ideal 65.451 for 11 × 6) ✓. Bore–edge wall **1.271** mid-height; bore–bore **1.543**.

Bore chamfers: Ø 3.75 at z = 0.15 and 4.048 at the faces (3.45 + 2 × 0.3) ✓.

**Note (minor):** at the very top/bottom faces the chamfers thin the webs below 1.0 mm: bore–bore **0.944** (all parts), bar bore–side **0.972**, block bore–outline **0.996**. The wall recovers to 1.0 by z ≈ 0.028 mm (and 5.972), i.e. inside the first/last layer only; at z = 0.15 walls are 1.12–1.24. Not a structural issue, but the first-layer ring between bores will be a sub-1 mm sliver (and elephant's foot may close it). Reducing the chamfer to 0.25 or spacing would clear it.

## 5. SVG formers (v5_svg_former_examples.stl)

| Former | Size (mm) | Bores (flat Ø, spacing, y-equal) | Bore–outline wall mid / face | Bore–bore mid / face |
|---|---|---|---|---|
| Star | 30.00 × 28.53 | 3.450, 5.000, same y ✓ | 2.590 / 2.290 | 1.543 / 0.944 |
| Paisley | 19.43 × **22.00** tall | 3.450, 5.000, same y ✓ | 3.437 / 3.138 | 1.543 / 0.944 |
| Cloud | **22.00** wide × 11.69 | 3.450, 5.000, same y ✓ | 2.945 / 2.645 | 1.543 / 0.944 |

All bore–outline walls ≥ 2.29 mm ✓. Same face-level bore–bore web 0.944 as in §4.

**Narrow-feature check (< 1.2 mm)** — morphological opening of the mid-height outline with a Ø1.2 disc (0.025 mm raster), plus vertex interior angles:
- **Star**: 20-vertex polygon with 5 **unrounded sharp tips** (radius 0). Tip angles 36.0° (top), 38.8° (left/right), 31.3° (bottom two) — not a regular star. Material narrower than 1.2 mm over the last **1.85 / 1.70 / 2.14 mm** of each tip (0.55–0.80 mm² per tip, 3.33 mm² total). These tips will print as rounded/under-extruded stubs and are fragile.
- **Paisley**: one sharp tail tip, interior angle 45.5°, at (54.43, 22.0); narrower than 1.2 mm over ~1.4 mm (0.34 mm²).
- **Cloud**: no feature under 1.2 mm (sharpest convex corner 149.5°).
- Suggestion: round star and paisley tips (e.g. R ≥ 0.4–0.6) or accept a blunted tip; the wire bend at those points will follow the printed blunt tip anyway.

## Issues summary
1. (minor, all bored parts with 3.45 bores) Chamfer webs at the faces: bore–bore 0.944, bar bore–side 0.972, block 0.996 mm — under 1.0 only in the outer ~0.03 mm.
2. (print quality) Star: 5 sharp tips, < 1.2 mm over 1.7–2.1 mm each. Paisley: 1 sharp tip, < 1.2 mm over ~1.4 mm.
3. No integrity issues in any file.

## Changes after this review (re-checked)

- **Sharp former tips:** `svg_former.py` now rounds outside corners sharper than 100° to R 0.5 (`--tip-radius`, 0 turns it off), then rescales to the requested size. The examples file was regenerated: star 30.00 × 28.19, paisley 19.82 × 22.00, cloud unchanged. Re-run with this folder's `mesh.py`, `selfx.py` and `formers.py`:
  - watertight, 3 shells, Euler −6, every shell has positive volume, 0 normal disagreements;
  - 0 crossings (111,297 pairs);
  - area unreachable by a 1.2 mm disc: star 0.66 mm² in total over its five tips (each tip is now R 0.5, i.e. 1.0 mm across, which is by design: a 0.4 mm nozzle prints it as a rounded point; was 3.33 mm² of knife-edge), paisley 0.06 mm² (0.8 mm long, at the tail tip; was 0.34 mm²), cloud 0.
- **0.94 mm bore-to-bore web at the faces:** left as is. It is only within the 0.3 mm chamfer at the top and bottom faces (inside the first and last layer), and the v3/v4 formers, which David has printed, have the same 5 mm bore spacing and chamfer.

## Review follow-up (PR 2)

- `selfx.py`: the coplanar-overlap test is now exact (each edge clipped against the coplanar triangle's three open half-planes, in 2D on the plane's dominant axes); it used to sample five points. Re-run on all four STLs: 0 crossings and 0 coplanar overlaps in each (hex 214,012 coplanar pairs, rosette 210,964, blocks 80,990, formers 39,800).
- `slice.py`: section segments are now oriented by the triangle normal, so loops close however a triangle's vertices are listed.
- `svg_former.py`:
  - converts absolute lengths (mm, in, …) in attributes;
  - rejects outlines that collapse to a line instead of hanging;
  - scales the outline before simplifying it;
  - builds all tip arcs from the unchanged outline;
  - rejects heights of 0.8 mm or less;
  - accepts non-ASCII file names.

  The generated STLs are unchanged byte for byte.

## Second review follow-up (PR 3)

- Absolute lengths in attributes are converted to user units at 96 px/in, then the document scale is applied. `20px` and `20` now match under any viewBox.
- The raw largest outline is chosen and scaled before any simplification. A 0.01 mm circle with `--size 20` now works.
- An outline that collapses later (too small without `--size`) is now reported as a clear error.
- Tip rounding now checks overlap by actual trimmed length along the outline, so neighbouring corners can all round. A 20 mm square rounds all 4 corners and a triangle all 3.
- The examples STL was regenerated. Its volume per former is identical (1752.107 / 1526.731 / 989.349 mm³), with only last-digit vertex differences. On re-check it is watertight, with 0 crossings and 0 coplanar overlaps. The other three STLs are unchanged byte for byte.
