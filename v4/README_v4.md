# v4 enhancement round

This round adds three things to the v3 all-printed jig: an easier fit for the 2 mm pins, more shape formers, and stepped ring mandrels. The v3 pins, sleeves, rings and original formers are unchanged and still current.

**Status:** checked digitally and independently validated, but **not printed yet**.

## Files

| File | What it is | Print |
|---|---|---|
| `stl/v4_2mm_check_strip.stl` | **Print this first** (about 20 min). It's a 46 × 15 × 9.5 mm strip with three 2 mm holes: 2.30, 2.35 and 2.40 mm, under 1, 2 and 3 notches. It also has one 3.25 mm hole for comparison. | Flat, no brim |
| `stl/v4_base_holes_3p25_2p35.stl` | Base with the 2 mm holes opened to **2.35 mm** (v3 was 2.25, which needed pliers). The 3 mm holes stay at 3.25 mm. | Same as v3 |
| `stl/v4_more_shape_formers.stl` | 9 new formers, each 6 mm tall with 3.45 mm bores (listed below). | Flat, no brim |
| `stl/v4_stepped_mandrels.stl` | 2 stepped ring mandrels. Even sizes: 20, 18, 16, 14, 12, 10, 8 and 6 mm. Odd sizes: 19, 17, 15, 13, 11, 9 and 7 mm. Each step is 2.5 mm tall. | Upright as oriented, no supports, no brim |
| `source/wire_jig_v4.scad` | Every part in one editable OpenSCAD file. Hole sizes are on the first lines. | |
| `source/generate_jig_v4.py` | Script that made the STLs. It needs numpy and the v1, v2 and v3 source folders. | |
| `images/` | CAD renders, not photos. | |

**Choosing the 2 mm hole size:** push a printed 2 mm pin into each hole of the check strip.
- **2 notches (2.35 mm) feels right:** print the v4 base as it is.
- **1 or 3 notches feels better:** change `hole_2` to 2.30 or 2.40 in the .scad file (or `HOLE_2` in the generator) before printing the base.

## New formers

Each former drops over 2, 3 or 4 pins in the 3 mm holes. Holes in a row are 5 mm apart, and the 3 mm rows are 7.5 mm apart.

| Former | Size (mm) | Pins |
|---|---|---|
| Small heart | 14 × 13 | 2, 5 mm apart |
| Large heart | 20 × 18 | 2, 10 mm apart |
| Rounded square | 12 × 12 | 2, 5 mm apart |
| Rounded square | 16 × 16 | 2, 5 mm apart |
| Egg | 16 × 12 | 2, 5 mm apart |
| Half-moon | 16 × 10 | 2, 5 mm apart |
| Triangle | 19 × 16.5 | 3: two in one 3 mm row, 10 mm apart, and one centred between them in the next 3 mm row |
| Long oval | 24 × 10 | 3 in a row, 5 mm apart |
| Rounded rectangle | 14 × 16.5 | 4: two in each of two neighbouring 3 mm rows, 5 mm apart |

With three or four pins, a former can't rock or rotate.

## Stepped mandrels

1. Slide a mandrel over a 3 mm pin. It sits on the base.
2. Wrap the wire around the step you want. The step below it holds the wire up, so every ring is formed at a consistent height.
3. Lift the wire off over the smaller steps above.

For rings smaller than 6 mm, use a bare 3 mm or 2 mm pin.

## Validation

**Checked**
- All four STLs were checked independently: watertight, 2-manifold, consistent normals, no self-intersections, and correct body counts.
- All dimensions match the design: hole positions and sizes, notches, every former outline and bore position, and mandrel steps.
- No part needs supports.

**Thinnest walls**

| Where | Wall |
|---|---|
| Base: row-mark notch to the nearest hole, at the chamfer | 1.08 mm |
| Between former bores, at the chamfer | 0.95 mm |
| Smallest mandrel step (OD 6) | 1.27 mm |

**Not yet tested:** printing, fit of the 2.35 mm holes, how well the formers seat on 3 or 4 pins at once, and how the wire behaves on the mandrel steps. The .scad file was reviewed line by line but has not been rendered in OpenSCAD.
