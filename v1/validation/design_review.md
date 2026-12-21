# Design review: cloisonné wire jig (source/wire_jig.scad, source/generate_jig.py, stl/)

Reviewer: independent validation subagent. Tools: Python 3 + numpy only. OpenSCAD was **not** run; the .scad was checked by reading it line by line. Nothing has been printed.

## 1. Measured from the STLs (numpy)
| file | tris | open edges | dup. directed edges | bbox (mm) | volume (mm³) |
|---|---|---|---|---|---|
| base_holes_plus015 | 99 024 | 0 | 0 | 32 × 140 × 9.5 | 31 382 |
| base_holes_plus025 | 99 024 | 0 | 0 | 32 × 140 × 9.5 | 30 580 |
| base_holes_plus035 | 99 024 | 0 | 0 | 32 × 140 × 9.5 | 29 750 |
| fit_test | 12 472 | 0 | 0 | 60 × 30.4 × 9.5 | 9 828 |
| sleeves_and_rings | 10 752 | 0 | 0 | 117 × 43 × 8 | 14 430 |
| shape_formers | 10 640 | 0 | 0 | 87 × 44 × 6 | 6 573 |
| pins_3mm_printed | 4 704 | 0 | 0 | 69 × 20 × 2.7 | 1 597 |
| pins_2mm_printed | 4 704 | 0 | 0 | 57 × 18 × 1.7 | 608 |

All meshes: closed, consistently wound (positive volume), no degenerate triangles, sitting on z = 0.
Base hole grid checked against the intended layout: 193 holes (18 rows × 6 = 108 at 3 mm, 17 rows × 5 = 85 at 2 mm), row pitch 3.75, rows 6.25…133.75 mm, 2 mm rows offset half a pitch (x = 6/11/16/21/26 vs 3.5…28.5). Bore radii match rod + clearance exactly (polygon flats at the nominal radius, i.e. circumscribed), 45° × 0.3 mm chamfers at both ends.

Wall thickness in the base (bore / at the chamfered face):
| variant | hole-to-hole | side edge | end edge |
|---|---|---|---|
| +0.15 | 1.85 / 1.25 | 1.93 / 1.63 | 4.68 |
| +0.25 | 1.75 / 1.15 | 1.88 / 1.58 | 4.63 |
| +0.35 | 1.65 / 1.05 | 1.83 / 1.53 | 4.58 |
Hole-to-hole minimum occurs both within a 3 mm row (5 mm pitch) and 3 mm↔2 mm diagonally (4.51 mm centres). ≈1.65–1.85 mm is 3.5–4 extrusion lines at 0.45 mm: printable and adequate for soft fine-silver wire loads.

## 2. OpenSCAD source – line-by-line result
No syntax errors found. Checked: `cr()` circumscribing, `chamfered_hole` cone directions/heights (45°, overlap 0.01 at both faces), `rounded_plate` (X = width, Y = length; called with L, W in the right order), block-scoped assignments inside `for` (valid), `concat` + list comprehensions, recursive `sum_to` (defined after use – fine, functions are hoisted), `if / else if` chain in `former_outline` (valid braces), leaf radius `R = ((b/2)²+(a/2)²)/a` = generator's `(hl²+hw²)/(2hw)`, teardrop hull length = b, `linear_extrude(h)` positional height, final `part` dispatch.
Pin orientation verified: `rotate([-90,0,0])` maps local +Z→+Y (axis along Y) and local +Y→−Z, so the cube at local y ≥ r−flat removes the bottom; `translate([0,0,r-pin_flat])` puts the flat exactly on z = 0. Correct, matches the comment.
Layouts: formers (SCAD positions) bboxes x 0–14, 19–37, 44–66, 73–91 / −2–22, 29.5–46.5, 54–76 – no overlaps; sleeves row 0 (y −8…8) and rings row (y 12.5…37.5) – no overlap; fit test coupon x 0–36, sleeves 42–49, pins 52–55 and 58–60 – no overlap.
Using `len` as a parameter name in `pin`/`pins` is legal (separate namespaces) but confusing.

Semantic issues / fixes:
- **S1 (minor, fragility):** `sleeves()` hard-codes 10. Editing `sleeve_ods` breaks the layout. Replace lines 81–83 with:
  ```
  n0 = len(sleeve_ods);
  row = i < n0 ? 0 : 1;
  x = row == 0 ? sum_to(sleeve_ods, i) + 4 * i : sum_to(ring_ods, i - n0) + 4 * (i - n0);
  translate([x + all[i][0] / 2, row == 0 ? 0 : max(sleeve_ods) / 2 + 4 + max(ring_ods) / 2, 0]) ring(all[i][0], all[i][1]);
  ```
- **S2 (minor, robustness):** add after the parameters: `assert(col_pitch - (3 + clearance + 2 * hole_chamfer) >= 0.8, "clearance too large for col_pitch");`
- **S3 (suggested, imperial rods):** rod sizes are literal `3`/`2`. Add `rod_big = 3; rod_small = 2;` and use `(is3 ? rod_big : rod_small) + clearance` on line 65 and `sleeve_bore = rod_big + 0.35;` so a 1/8-in build is one edit (`rod_big = 3.175`).
- Rendering 193 × 3 cylinders with the old CGAL backend may be slow (minutes); not tested.

## 3. .scad vs generator consistency
Match: plate 140 × 32 × 9.5, r 3 corners (12 segments/quarter), 35 rows, y_first 6.25, x positions, seg 48/40, circumscribed bores, chamfer 0.3, sleeve/ring/former bores 3.35 with 0.3 chamfer, sleeve/ring/former ODs and heights, former shapes and formulas, bore spacing 5, pin d/len/flat/count, fit-test coupon (W 36, end bands 3, A/B bands at y 6 and 11.5, clearance series 0.05–0.45 at 6 mm pitch, grid sample at y 17.7/21.45/25.2, L 30.4, chamfered corner at the +0.05 end), fit-test sleeves (7 mm OD, 3.25/3.35/3.45, h 4/5/6, x 45.5) and pins (x 52–55, 58–60).
Differences (cosmetic only): .scad has one `clearance` (default 0.25) while the generator emits 0.15/0.25/0.35; sleeve layout differs (generator wraps the 16 mm sleeve into the ring row; SCAD centres row 0 on y = 0); former layout differs; pin tip chamfer: generator scales the D-profile about its centroid so the 0.3 mm end chamfer lifts ≈0.2 mm off the bed, SCAD uses a cone about the axis – both harmless. Generator has dead code (lines 533–534 `clip` / overwritten cell, line 433 no-op, unused `a_start`, `holes`, `h`) – harmless.

## 4. Printability / usability (0.4 nozzle, PLA/PETG)
- **Base:** print flat, holes vertical, no supports. Use ≥4 perimeters (walls between holes then print solid), 0.2 mm layers, 20–40 % infill. Bottom hole chamfer 0.3 absorbs typical elephant foot; outer bottom edge has none (cosmetic). Turn **off** slicer hole/XY compensation so the fit test is meaningful. 140 mm PLA/PETG: low warp risk.
- **Clearances:** FDM vertical holes usually print 0.1–0.2 mm under size, so +0.25 (default) should give a snug slide fit on 3.00/2.00 mm rods, +0.15 a press fit, +0.35 a loose fit. Sensible; the fit test decides. Note the coupon's real-grid sample uses only +0.25.
- **Sleeve bore 3.35** on a 3 mm rod: expected printed bore ≈3.15–3.25 → easy slide. Sensible.
- **Imperial rods:** 5/64 in (1.98 mm) fits the 2 mm holes as-is. 1/8 in (3.175 mm) is only 0.075 under the +0.25 hole and will likely be tight/not fit: use the +0.35 base (or rebuild with rod_big = 3.175), and the 3.45 fit-test sleeve tells whether the 3.35 sleeve bore is too tight. 3/32 in (2.38 mm) rods will not fit the 2 mm holes. Tip worth documenting: a hole can be finished with a drill bit of the rod size.
- **R1 – smallest teardrop former (5, 17) is too thin:** wall between the tip-side bore and the outline is **0.83 mm (0.53 mm at the chamfers)** – about two extrusion lines, will be fragile and may slice with gaps. All other formers ≥1.89 mm. Fix: change to `('teardrop', (6, 18))` in `FORMERS` and `former("teardrop", 6, 18)` on .scad line 119 (wall ≈1.58 mm; layout still clear in both files: SCAD x 29–47, generator 29–47 then 52–74).
- **R2 – 5 mm OD sleeve:** wall 0.83 mm, 0.53 mm at the bore chamfers, bed footprint only ≈7.4 mm² for an 8 mm-tall part. Risk of knock-off, poor walls, overheating. Options: print with a brim and enough minimum layer time (it shares the plate, which helps), reduce its bore chamfer to 0.15, or use the bare 3 mm rod + 6 mm sleeve. 6 mm sleeve wall 1.33 mm is fine.
- **R3 – elephant foot on sleeves/rings/formers:** the first-layer flare sits exactly where the wire touches the base plate, enlarging the shape slightly and catching the wire on lift-off. Fix: tell users to fit them first-layer-up (flip them), or add a 0.3 mm outer bottom chamfer in both sources.
- **Printed pins:** printed lying on a 0.3 mm D-flat is the right orientation (layers along the pin). Contact strip 1.43 mm (2 mm pin) / 1.8 mm (3 mm pin) – use a brim; 0.12–0.15 mm layers improve roundness. Strength is adequate for annealed fine-silver wire but they will wear and are not perfectly round; recommend steel drill blanks / dowel pins or brass rod as the primary option, printed pins as a stop-gap. Through-holes mean pins rest on the bench; 20 mm pins stand 10.5 mm proud, sleeves (8) and rings/formers (6) fit under that.
- **Hole spacing for use:** adjacent rods (3↔3 in a row or 3↔2 diagonal) leave a 2.0 mm gap – enough to pass 0.25 × 1 mm wire. Sleeves ≥5 mm block neighbouring holes (expected).

## 5. Not verified
No physical print, fit, or strength test; OpenSCAD not rendered; slicer behaviour (thin-wall detection on R1/R2) not simulated; mesh self-intersection between separate islands not exhaustively tested (checked via layout bounding boxes only).
