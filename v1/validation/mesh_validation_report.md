# Mesh validation report: cloisonné wire jig STLs

Independent check written from scratch in Python 3 + numpy (no mesh libraries, generator script not read). Scripts: `/tmp/validate/meshcheck.py`, `run1.py`–`run6.py` (scratch, not deliverables).
Method: parse binary STL (size/count consistency checked) → weld vertices (1e-4 mm grid) → edge/vertex topology → per-body signed volume and Euler genus → plane slices (exact edge-keyed loop chaining), fitting each loop's centroid, inscribed (min distance to edges) and circumscribed radius → segment-crossing test on every slice.

**Overall: all 8 files PASS for mesh integrity and match the stated geometry spec.** There are no topology defects. One count differs from the brief (the fit test's grid sample has 8 holes, not 7). There are a few thin-wall or sharp-tip printing risks, listed below.

## 1. Integrity (all files)

| File | Triangles | Bodies (exp.) | Genus per body | Boundary / non-manifold edges | Non-manifold verts | Unpaired/dup directed edges | Degenerate tris (min area mm²) | Stored normals vs winding | Volume mm³ (all bodies +) |
|---|---|---|---|---|---|---|---|---|---|
| base_holes_plus015 | 99 024 | 1 (1) | 193 | 0 / 0 | 0 | 0 / 0 | 0 (0.0036) | all agree | 31 381.96 |
| base_holes_plus025 | 99 024 | 1 (1) | 193 | 0 / 0 | 0 | 0 / 0 | 0 (0.0031) | all agree | 30 580.40 |
| base_holes_plus035 | 99 024 | 1 (1) | 193 | 0 / 0 | 0 | 0 / 0 | 0 (0.0024) | all agree | 29 750.00 |
| fit_test | 12 472 | 6 (6) | 18 / 1,1,1 / 0,0 | 0 / 0 | 0 | 0 / 0 | 0 (0.0005) | all agree | 9 827.92 |
| sleeves_and_rings | 10 752 | 14 (14) | 1 each | 0 / 0 | 0 | 0 / 0 | 0 (0.043) | all agree | 14 430.36 |
| shape_formers | 10 640 | 7 (7) | 2 each | 0 / 0 | 0 | 0 / 0 | 0 (0.0056) | all agree | 6 573.15 |
| pins_3mm_printed | 4 704 | 12 (12) | 0 | 0 / 0 | 0 | 0 / 0 | 0 (0.026) | all agree | 1 596.74 (133.06 each) |
| pins_2mm_printed | 4 704 | 12 (12) | 0 | 0 / 0 | 0 | 0 / 0 | 0 (0.014) | all agree | 608.42 (50.70 each) |

- Watertight: every undirected edge is used exactly twice, and every directed edge once with its reverse present, so winding is consistent. The vertex links are single cycles, so there are no bow-tie vertices.
- Every body has a positive signed volume, so the normals point outward. Genus equals the through-hole count of each body (193 / 18 / 1 / 2).
- Body bounding boxes are pairwise disjoint (gaps ≥ 3 mm), so there are no overlapping or nested shells. Every file sits on z = 0.
- Self-intersection (approximate): 15 slices per file (5 each normal to X, Y and Z), plus extra Z slices, gave closed loops with **0 segment crossings** everywhere. 14 of the 120 slices were skipped because the plane landed exactly on a vertex row (pins, regularly spaced bodies), and the rest of each file was covered. Base volumes match an analytic value (outline area × 9.5 − 48/40-gon bores − 45° chamfer frustums) to within 0.002 mm³.

## 2. Base plates (slice z = 4.75)

| Check | Spec | +0.15 | +0.25 | +0.35 |
|---|---|---|---|---|
| Bounding box | 32 × 140 × 9.5 | 32.000 × 140.000 × 9.500 | same | same |
| Plan corner radius (circle fit) | 3 | 2.993 (faceted arc) | same | same |
| Loops at mid-height | 1 outline + 193 | 194 | 194 | 194 |
| 3 mm-class holes | 108, 6/row, x = 3.5…28.5 | 108 ✔ | 108 ✔ | 108 ✔ |
| 2 mm-class holes | 85, 5/row, x = 6…26 | 85 ✔ | 85 ✔ | 85 ✔ |
| Max centre position error | ≤ 0.01 | 1.7e-7 | 3.9e-7 | 4.5e-7 |
| Row pitch (Y) / first row | 3.75 / 6.25 | 3.750 / 6.250 (rows 1 and 35 are 3 mm) | same | same |
| 3 mm bore inscribed / circumscribed Ø | 3.15 / 3.25 / 3.35 | 3.1500 / 3.1568 | 3.2500 / 3.2570 | 3.3500 / 3.3572 |
| 2 mm bore inscribed / circumscribed Ø | 2.15 / 2.25 / 2.35 | 2.1500 / 2.1566 | 2.2500 / 2.2570 | 2.3500 / 2.3573 |
| Polygon sides (from Din/Dout ratio) | 48 / 40 | 48 / 40 ✔ | ✔ | ✔ |
| Chamfer (bore Ø at z = 0.15 / 0.25) | +0.30 / +0.10 (0.3 × 45°) | +0.30 / +0.10 ✔ (top mirrored ✔) | ✔ | ✔ |
| Min wall hole–hole (mid-height) | – | 1.843 | 1.743 | 1.643 |
| Min wall hole–hole at chamfer mouth | – | ≈1.24 | ≈1.14 | ≈1.04 |
| Min wall hole–outer edge | – | 1.922 (long sides); 4.68 (ends) | 1.872 | 1.821 |

The tightest web is between adjacent 3 mm holes in a row (5 mm pitch). The 3 mm to diagonal 2 mm web is about 1.86 mm. All plates **PASS**.

## 3. Fit test (fit_test.stl)

- The bounding box is 60 × 30.4 × 9.5 over all bodies, and the coupon is **36.0 × 30.4 × 9.5**. The coupon corners are **3 mm straight 45° chamfers, not radii**. This is fine but differs from the base plates.
- 3 mm test row at y = 6, x = 6/12/18/24/30 (6 mm pitch): inscribed Ø **3.05, 3.15, 3.25, 3.35, 3.45** ✔
- 2 mm test row at y = 11.5, same x: inscribed Ø **2.05, 2.15, 2.25, 2.35, 2.45** ✔
- Grid sample (all at +0.25): **8 holes, not 7.** There are six 3.25 holes at x = 13/18/23, y = 17.7 and 25.2, and two 2.25 holes at (15.5, 21.45) and (20.5, 21.45). Pitch is 5 mm in X and 3.75 mm in Y with a 2.5 mm stagger, which matches the real grid. *Deviation from the brief only in count. It is harmless, but the docs should say 8.*
- Test sleeves: OD 7.000 (96-gon, inscribed 6.996), bores 3.25 / 3.35 / 3.45, heights 4 / 5 / 6 ✔
- Pins: one 3 mm (3.0 × 20 × 2.7) and one 2 mm (2.0 × 18 × 1.7), identical to the pin files ✔
- Min walls ≥ 1.74 mm (grid sample); test-row webs ≈ 2.5 mm; hole-to-edge ≥ 3.5 mm. **PASS.**

## 4. Sleeves & rings

| Body | OD (Dout) | Height | Bore Ø inscribed (mid) | Bore Ø at z = 0.05 / top | Wall (mid / at chamfer) |
|---|---|---|---|---|---|
| Sleeves | 5,6,7,8,9,10,11,12,14,16 ✔ | 8 ✔ | 3.3500 ✔ (48-gon) | 3.85 / 3.85 (0.3 × 45° ✔) | OD 5: **0.825 / 0.575** |
| Rings | 18,20,22,25 ✔ | 6 ✔ | 3.3500 ✔ | 3.85 | ≥ 7.3 |

ODs are 96-gons with vertices on the nominal OD (inscribed OD is ≤ 0.013 mm under). The outer edges are also chamfered 0.3. **PASS.** See the risk list for the OD 5 sleeve.

## 5. Shape formers (slice z = 3.0; 6 mm tall ✔; outer and bore edges chamfered 0.3)

| Piece (bbox) | Likely shape | Bores | Bore Ø | Centre spacing | Bore–bore web | Min bore–edge wall (mid / chamfer) | Tightest outline radius (mid) |
|---|---|---|---|---|---|---|---|
| 14 × 9 | oval | 2 | 3.3500 | 5.000 | 1.64 | 2.82 / 2.57 | 1.50 |
| 18 × 12 | oval | 2 | 3.3500 | 5.000 | 1.64 | 4.32 / 4.07 | 1.52 |
| 22 × 15 | oval | 2 | 3.3500 | 5.000 | 1.64 | 5.82 / 5.57 | 1.89 |
| 18 × 10 | leaf | 2 | 3.3500 | 5.000 | 1.64 | 2.79 / 2.54 | 0.16 (tip) |
| 24 × 14 | leaf | 2 | 3.3500 | 5.000 | 1.64 | 4.88 / 4.63 | 0.23 (tip) |
| 17 × 10 | teardrop | 2 | 3.3500 | 5.000 | 1.64 | **0.82 / 0.57** | 0.41 (tip) |
| 22 × 13 | teardrop | 2 | 3.3500 | 5.000 | 1.64 | 1.89 / 1.64 | 0.57 (tip) |

There are 7 separate bodies, each with two bores 5.000 mm apart. **PASS.**

## 6. Pins

| File | Section (W × H) | Length | Round part radius | Bed flat width | End chamfer | Bodies |
|---|---|---|---|---|---|---|
| pins_3mm_printed | 3.000 × 2.700 ✔ | 20.0 ✔ | 1.498–1.500 | 1.80 | 0.3 (section 2.6 wide at 0.1 mm from end) ✔ | 12 ✔ |
| pins_2mm_printed | 2.000 × 1.700 ✔ | 18.0 ✔ | 0.999–1.000 | 1.43 | 0.3 ✔ | 12 ✔ |

**PASS** geometrically.

## 7. Printing risks / notes (none are mesh defects)

1. **Small teardrop former (17 × 10):** the wall between a bore and the outline is 0.82 mm at mid-height and 0.57 mm in the 0.3 mm chamfer bands. That is about two 0.4 mm perimeters, so it will print but is the weakest point in the set and may crack if forced over a rod. Consider moving the bores ~0.3 mm toward the fat end or enlarging the piece.
2. **OD 5 sleeve:** the wall is 0.825 mm, and 0.575 mm where the inner and outer chamfers overlap at each end. It is printable with a 0.4 nozzle (2 perimeters) but fragile. A 3 mm rod through a 3.35 bore leaves little margin.
3. **Former tips:** leaf and teardrop tips have outline radii of 0.16–0.57 mm, under 0.4 mm on the leaves. FDM will round these off slightly, so the formed wire curve at the point will be a little blunter than modelled. This is cosmetic.
4. **Printed pins:** the bed contact strip is narrow (1.8 mm / 1.43 mm wide). The end chamfer is applied all round, so the last 0.3 mm at each end lifts ~0.24 mm off the bed, a tiny ~39° overhang. Ø2 printed pins (1.7 mm tall) will be weak in bending. Metal rods are advisable, as the brief anticipates.
5. Base plate webs are ≥ 1.64 mm at mid-depth and ≈ 1.04 mm at the chamfer mouths on the +0.35 plate. No concern.

## 8. Not verified here

There was no physical print or fit check. The slicer was not run, so actual perimeter counts, elephant's-foot and hole shrinkage were not checked. Self-intersection was checked by slices, not by an exhaustive triangle–triangle test. No check was made against the editable source design or the docs, apart from the spec given in the brief.
