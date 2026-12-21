# Cloisonné wire-forming jig (3D-printable)

This is a perforated base with removable rods for bending cloisonné wire. It comes with slip-on forming sleeves, rings and two-pin shape formers.

It is an original design, inspired by commercial cloisonné wire jigs. The overall size is a 5½ × 1¼ × ⅜ in plate with 18 rows of 3 mm holes and 17 rows of 2 mm holes. The spacing, clearances and accessories are my own choices, listed below.

**Status: designed and checked digitally only. Nothing has been printed or fitted yet.** Start with `FIT_TEST_START_HERE.md`.

## Files

| File | What it is |
|---|---|
| `FIT_TEST_START_HERE.md` | One-page print-and-fit procedure. **Print the fit test first.** |
| `stl/fit_test.stl` | Fit test: a coupon of test holes (3.05–3.45 and 2.05–2.45 mm), a sample of the real hole grid, 3 test sleeves and 1 printed pin of each size. |
| `stl/base_holes_plus025.stl` | Base plate (default). The holes are 3.25 / 2.25 mm. |
| `stl/base_holes_plus015.stl` | Base plate, tighter: 3.15 / 2.15 mm holes. |
| `stl/base_holes_plus035.stl` | Base plate, looser: 3.35 / 2.35 mm holes. Also the one to use with 1/8 in rods. |
| `stl/sleeves_and_rings.stl` | 9 sleeves, OD 6–16 mm × 8 mm tall, and 4 rings, OD 18/20/22/25 mm × 6 mm tall. All have a 3.35 mm bore that fits over a 3 mm rod. |
| `stl/shape_formers.stl` | 7 formers, each 6 mm tall with two 3.35 mm bores 5 mm apart: ovals 9×14, 12×18 and 15×22; leaves 10×18 and 14×24; teardrops 6×18 and 6.5×22. |
| `stl/pins_3mm_printed.stl` | 12 printed pins, Ø3 × 20 mm, printed lying on a 0.3 mm flat. Use them if you have no metal rod. |
| `stl/pins_2mm_printed.stl` | 12 printed pins, Ø2 × 18 mm. These are fragile, so metal is strongly preferred. |
| `source/wire_jig.scad` | Editable parametric design for OpenSCAD. Choose a part with `part = ...`, then render with F6 and export. |
| `source/generate_jig.py` | Pure Python + numpy script that generated every STL here. It holds the same parameters as the .scad file. |
| `source/render_preview.py` | numpy software renderer used for the preview images. |
| `images/preview_hero.png` | Listing preview: the jig in use, with rods, a teardrop former, sleeves, a ring and formed wire. This is a CAD render, and the rods and wire are illustrative. |
| `images/preview_parts.png` | All printable parts laid out (CAD render). |
| `images/base_hole_map_1to1.svg` | 1:1 hole map. Print it at 100% to check the dimensions, or use it as a paper template. |
| `validation/` | Independent mesh-validation report and design review. |

## Design choices

| | Value | Reason |
|---|---|---|
| Plate | 140 × 32 × 9.5 mm, 3 mm corner radius | About 5½ × 1¼ × ⅜ in. |
| Rows | 35 rows alternating 3 mm and 2 mm, starting and ending with 3 mm | Gives 18 + 17 rows. |
| Row pitch | 3.75 mm | Spreads the rows evenly, leaving 6.25 mm at each end. Rows of the same size repeat every 7.5 mm. |
| Holes per row | 3 mm rows: 6 holes, 5 mm apart. 2 mm rows: 5 holes, offset by 2.5 mm | Leaves a 1.65–1.85 mm plastic wall between holes and about 1.8 mm to the edge. That gives at least 4 perimeters with a 0.4 mm nozzle. |
| Holes | Through holes, 0.3 mm 45° chamfer top and bottom | Rods stand on the bench and can be pushed out from below. The chamfers ease insertion and offset first-layer squish. |
| Hole size | Rod + 0.25 mm by default; +0.15 and +0.35 variants | FDM holes usually print 0.1–0.2 mm under size. Aimed at a snug slide fit. |
| Hole shape | Polygon with its flats on the nominal circle (48 sides for 3 mm, 40 for 2 mm) | A faceted hole is never smaller than its stated size. |
| Rods | Metal 3 mm × 20 mm and 2 mm × 16–20 mm | They stand about 10 mm above a 9.5 mm plate. Steel dowel pins, drill blanks or brass rod all work. |
| Accessory bore | 3.35 mm | Slides freely over a 3 mm rod. |
| Former bore spacing | 5.0 mm | Matches two neighbouring holes in a 3 mm row, so a former can't rotate. |

## Printing

| Part | Material | Settings | Time / weight (estimate) |
|---|---|---|---|
| Base | PLA or PETG | 0.2 mm layers, at least 4 perimeters, at least 5 top/bottom layers, 20–30% infill, no supports. Slicer hole compensation off. | About 2.5–3.5 h, 30–40 g |
| Sleeves, rings, formers | Same as base | 0.2 mm layers, 3 perimeters, flat as oriented. Add a brim if small sleeves come loose. | About 1.5 h |
| Printed pins | Same as base | 0.12–0.16 mm layers, 100% infill (they are all walls anyway), brim. Print lying flat as oriented. | About 20 min per set |

The time and weight figures are estimates and haven't been sliced.

**Elephant foot:** the bottom edge of a sleeve or former is where the wire wraps. If your first layer flares, enable elephant-foot compensation, scrape the edge, or fit the part upside down.

## Assembly and use

1. **Fit test.** Print and check the fit test, then print the matching base (see `FIT_TEST_START_HERE.md`).
2. **Free the holes if needed.** If a hole is tight, run a 3 mm or 2 mm drill bit through it by hand (in a pin vise, not a power drill).
3. **Place rods.** Set the plate on a flat surface and push rods in from the top. Leave room around each rod for the wire to pass.
4. **Add curves.** Slide sleeves or rings over 3 mm rods to bend larger radii. Drop a shape former onto two rods 5 mm apart in the same 3 mm row for an oval, leaf or teardrop that holds its angle.
5. **Form the wire.** Bend the cloisonné wire on edge, against the rods and formers. Fine silver and fine gold are soft, so finger pressure is enough.
6. **Unload.** Lift the formed wire off, or push the rods out from below to release a closed shape.

## Assumptions

- Hole spacing, row direction and clearance were my own choices: the rows run across the plate's width and alternate in size along its length.
- I treated the "forming rings" as round sizers that sit on a rod. The real product's rings may be different.
- The rods are 3.00 mm and 2.00 mm metric. For 1/8 in (3.175 mm), use the +0.35 base and check the 3.45 mm test sleeve. 5/64 in rods work as 2 mm.

## Not yet tested or verified

- **Not printed or fitted:** no part has been printed, fitted, or used with wire. The clearances, the strength of the printed pins and the hole fit on real printers are all unconfirmed.
- **OpenSCAD file not rendered:** the `.scad` file couldn't be rendered here because no OpenSCAD is installed. A reviewer read it line by line and found no syntax errors, and its numbers match the generator. The shipped STLs come from `generate_jig.py`.
- **Not sliced:** the print times and weights above are estimates.
- **Preview images:** they are renders, not photos. Replace them with photos of a real print before you publish.
- **What was verified:** every STL was checked by my own script and by an independent validator.
  - Closed (watertight) and 2-manifold, with consistent outward normals and no degenerate triangles.
  - No self-intersections, checked only on 120 cross-section slices.
  - Body counts as expected.
  - Bounding boxes, volumes, and every hole's position and diameter as designed.
  - After review I made two changes: the small teardrop became 6×18 (its wall was 0.8 mm), and the 5 mm sleeve was removed (0.8 mm wall). Both changed files were re-checked.

## Possible next steps

- Row index marks along the edge.
- A pin caddy.
- Steeper chamfers.
- A rebuilt base once the fit test tells us the right clearance.
