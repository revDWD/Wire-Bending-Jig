# Cloisonné wire jig, v3: the all-printed final set

v3 is the full jig, sized for **printed pins** from the v2 fit test. The v1 files (`../stl`, `../source`) and the v2 fit test (`../fit_test_v2`) are unchanged.

**Status:** checked digitally and independently validated. This exact set has not been printed yet.

## Files

| File | What it is | Print |
|---|---|---|
| `stl/v3_base_holes_3p25_2p25.stl` | Base, 140 × 32 × 9.5 mm. 18 rows of 3.25 mm holes and 17 rows of 2.25 mm holes, each hole chamfered top and bottom. Small notches on both long edges mark 3 mm rows 5, 10 and 15. | Flat, no brim, 0.2 mm layers, at least 4 walls, 15–20% infill. Hole/XY compensation off. About 2.5–3.5 h. |
| `stl/v3_pins_3mm_x24.stl` | 24 printed pins, Ø3 × 20 mm. They stand 10.5 mm above the base, enough to hold a sleeve. | Lying flat as oriented, no brim. If they lift, use a brim with a 0.1–0.2 mm gap. 0.12–0.16 mm layers. |
| `stl/v3_pins_2mm_x24.stl` | 24 printed pins, Ø2 × 14 mm. They are short on purpose: 4.5 mm above the base is enough for flat wire and gives less leverage to snap them. | As for the 3 mm pins. These are the most fragile part, so keep spares. |
| `stl/v3_sleeves_and_rings.stl` | Sleeves OD 6–16 mm × 8 mm and rings OD 18–25 mm × 6 mm. All have a 3.45 mm bore and slide over a 3 mm pin. The bottom edge is chamfered so no lip forms. | Flat, no brim. |
| `stl/v3_shape_formers.stl` | Seven formers, 6 mm tall, each with two 3.45 mm bores 5 mm apart so they fit over two neighbouring pins in a 3 mm row. Ovals 9×14, 12×18 and 15×22; leaves 10×18 and 14×24; teardrops with a 6 or 6.5 mm bulb radius, 18 and 22 long. | Flat, no brim. |
| `source/wire_jig_v3.scad` | Editable OpenSCAD design. Hole sizes are on the first lines: `hole_3`, `hole_2` and `bore`. | |
| `source/generate_jig_v3.py` | The script that made the STLs. It has the same parameters (`HOLE_3`, `HOLE_2`, `BORE`) at the top. | |
| `images/v3_preview_in_use.png`, `images/v3_preview_parts.png` | CAD renders, not photos. In the in-use render the silver wire is illustrative. | |
| `validation/v3_validation_report.md` | Independent mesh and dimension check. | |

## Sizes chosen, and why

| | Value | Basis |
|---|---|---|
| 3 mm holes | **3.25 mm** | From David's v2 test, tentative: 3 notches felt best, 4 notches (3.35) was a maybe. Printed parts loosen with use, so I took the snugger one. |
| 2 mm holes | **2.25 mm** | From David's v2 test, tentative: 3 notches. |
| Sleeve, ring and former bore | **3.45 mm** | Assumption, not yet confirmed. Your v2 sleeves have bores 3.25, 3.35, 3.45 and 3.55, marked by 1–4 grooves. If a different groove count slides best on a printed pin, change `BORE` and regenerate. |
| Pin flats | 0.45 mm (3 mm pin), 0.40 mm (2 mm pin) | Same as v2, which printed cleanly. |

**Changing a size:**
- **In OpenSCAD:** edit `hole_3`, `hole_2` or `bore` at the top of `wire_jig_v3.scad`, then render and export.
- **In Python:** edit `HOLE_3`, `HOLE_2` or `BORE` in `generate_jig_v3.py` and run `python3 generate_jig_v3.py`. It needs numpy and the v1 and v2 source folders next to it.

## Assembly and use

1. Print the base and pins. Clean any flash from the hole mouths with a hand-held 3 mm or 2 mm drill bit.
2. Set the base on a flat surface. Push pins in from the top with the flat facing any direction; the pins rest on the table.
3. Slide sleeves or rings over 3 mm pins for larger curves. Drop a former over two neighbouring pins in a 3 mm row (5 mm apart) for ovals, leaves and teardrops.
4. Bend the wire against the pins and formers. Push pins up from underneath to release a closed shape.
5. Use the edge notches to count rows: they mark the 5th, 10th and 15th rows of 3 mm holes.

## Validation

**Checked independently, and by my own self-check, on all five STLs:**
- **Mesh:** watertight and 2-manifold, consistent outward normals, no degenerate triangles, no self-intersections.
- **Base:** all 193 hole positions and diameters match, as do the chamfers and notches.
- **Pins, sleeves and formers:** dimensions match.
- **Walls:**
  - The thinnest wall on the base is 1.08 mm, between a row-mark notch and the end hole, at the chamfer.
  - Between holes it is 1.15 mm at the chamfers and 1.74 mm mid-height.
  - The thinnest sleeve feature is the 0.67 mm bottom ring on the 6 mm sleeve.

**Modelled clearances** (from the model, not the print):

| Pair | Clearance |
|---|---|
| 3 mm pin in its hole | 0.25 mm |
| 2 mm pin in its hole | 0.25 mm |
| 3 mm pin in a sleeve bore | 0.45 mm |

**Not yet checked:**
- Printing this exact set, and whether the printed pins fit the full base across all 193 holes.
- Sleeve fit on printed pins.
- Long-term wear of printed pins and holes.
- Strength of the 2 mm pins in use.
- Print times, which are estimates.
- An OpenSCAD render. The .scad file was reviewed line by line and matches the STLs.
