# Fit test v2: print and test notes

v2 replaces the small v1 fit test. The v1 files are kept unchanged in `../stl/fit_test.stl` and `../source/`.

## What the v1 photos show, and what they don't

**Observed in the photos:**
- **Coupon:** printed cleanly, with round holes and a tidy top. Brim remnants or flash show along its bottom edges.
- **Test sleeves:** all three have a flared lip at the bottom. One lip is torn. A sleeve sits on a printed pin standing in the coupon.
- **Printed 3 mm pin:** ragged flash runs along one side of the bed-side flat, and one end is torn. This fits your report that the brim clung to the pin.
- **Second, thinner pin:** looks cleaner.

**Not determined from the photos:**
- Which hole gives the best grip.
- The printed hole sizes.
- Whether that lip is brim, elephant foot, or both.

No clearance was inferred from the photos.

## What changed in v2

| | v1 | v2 | Why |
|---|---|---|---|
| Coupon size | 36 × 30.4 × 9.5 mm | **66 × 46.4 × 9.5 mm** | Easier to handle. The holes have room around them. |
| Hole spacing | 6 mm | **10 mm** | Easier to handle |
| Clearances | +0.05 to +0.45 | **+0.05 to +0.55** (6 steps) | Brackets a wider range, including 1/8 in rods. |
| Labels | Clipped corner only | **1–6 V-notches in the front edge**, one group per column (1 notch = tightest) | No counting from a corner. |
| Grid sample | 8 holes at +0.25 | **23 holes in 5 rows at +0.35** | Tests the thinnest walls any base can have, with rods in every hole. |
| Sleeves | OD 7, 4–6 mm tall, told apart by height | **OD 10 × 10 mm, four bores (3.25/3.35/3.45/3.55), labelled by 1–4 grooves** | More bed contact, so no brim is needed. |
| Sleeve bottom edge | Square | **0.5 mm 45° chamfer** | Absorbs elephant foot, so no lip forms. |
| Pins | 20 mm, 0.3 mm flat, tip chamfer lifted the ends | **24 mm, 0.45 mm flat (Ø3) or 0.40 mm flat (Ø2), flat stays on the bed to the tips** | Wider contact strip (2.14 / 1.6 mm). No lifted ends to snag a brim. |
| Files | One plate | **Three STLs: coupon, sleeves, pins** | Each can have its own adhesion settings. |

**On rod orientation:** I kept the pins lying flat.
- A pin printed upright is rounder, but its layers run across the pin. A 2–3 mm upright pin snaps easily and has a tiny footprint, so it would need a brim even more.
- Lying flat keeps the layers along the pin. It stays the better choice for printed pins.
- Metal rods remain the recommendation for real work.

## Print settings

| File | Brim | Notes |
|---|---|---|
| `fit_test_v2_coupon.stl` | **None** | 66 × 46 mm footprint. 0.2 mm layers, 4+ walls, 15–20% infill. Hole/XY compensation off. Use your usual elephant-foot compensation. |
| `fit_test_v2_sleeves.stl` | **None to start** | 51 mm² footprint each. If they come loose, use the options below. |
| `fit_test_v2_pins.stl` | **None to start** | 0.12–0.16 mm layers, slow first layer. If the Ø2 pins detach, use the options below, or skip them because metal is preferred. |

These are untested estimates: about 1.5–2 h and 20–25 g for the coupon, and about 30 min for sleeves and pins together.

## Adhesion if parts come loose

The options run roughly from best to last resort.

1. **Clean bed plus glue stick or textured PEI, slow first layer.** No cleanup and no lip. Needs a well-tuned first layer.
2. **Brim with a gap of 0.1–0.2 mm.** The setting is called brim-object gap in Orca/Bambu Studio and brim separation in PrusaSlicer. The brim then snaps off cleanly instead of fusing to the part, and it is the best fix for what happened in v1. It still needs trimming, and a gap that's too big lets the brim fall away.
3. **Outer-only brim, 2–3 mm wide, 1 layer.** Less material, but it still fuses without a gap.
4. **Mouse ears or brim ears** (Orca and Bambu Studio, or small discs added by hand). Little cleanup and they keep the shank clean. On round parts they add little hold.
5. **Raft.** Avoid it: rough undersides and hard removal on parts this small.

## How to test (do this in order)

1. **Clean before fitting.** Before any fit, remove any flash from the hole mouths with a deburring tool or a 3 mm / 2 mm drill bit turned by hand. This keeps flash from distorting the result.
2. **Row A (3 mm rods, front row).** In each hole, note:
   - **Push-in:** none, light, firm, or won't go.
   - **Upright:** does the rod stand straight with no wobble?
   - **Push-out:** can you push it out from below with a finger?
3. **Row B (2 mm rods).** Same test.
4. **Grid sample.** Fill all 23 holes with rods. Look for cracks, bulging walls, or rods pushed off vertical.
5. **Sleeves.** On a 3 mm rod, which groove count slides down and turns freely without rattling?
6. **Printed pins.** Do they stay flat on the bed and come off clean? Do they fit the hole you picked in steps 2 and 3?

**Please report back:**
- The column (notch count) you would pick for 3 mm and for 2 mm, plus any column either side that was also acceptable.
- The sleeve groove count you'd pick.
- Your rod type and size, metric or 1/8 in.
- Which adhesion option you used, and how cleanly the parts came off.

## Validation

**Mesh checks (all three STLs):**
- Checked by the generator's own self-check and by an independent validator that did not read the generator. See `validation/v2_validation_report.md`.
- Closed and 2-manifold, consistent normals, no degenerate triangles, no self-intersections (edge-through-triangle test).

**Dimensions:** hole positions and diameters, notches, sleeve bores, grooves and chamfers, and pin dimensions match the design. After the review I widened the notch spacing (ridges went from 0.4 to 0.7 mm) and re-checked.

**Not verified:**
- Printing, slicing and fit.
- Whether the notch and groove labels read clearly.
- How well the Ø2 pins stick.
- An OpenSCAD render: `source/fit_test_v2.scad` was reviewed by reading it and matches the STLs, which were generated by `source/generate_fit_test_v2.py`.
