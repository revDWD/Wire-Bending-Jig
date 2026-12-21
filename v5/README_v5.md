# Wire jig v5: hex plate, rosette plate, angle blocks, wall bars, your own shapes

v5 adds new layouts and tools. Nothing earlier changes. Every v5 part takes the same **printed 3 mm pins** (holes 3.25 mm, the size you tested in v3) and every accessory has the same **3.45 mm bore**. So the sleeves, rings, formers and mandrels you already have work on the new plates, and the new tools work on the original base.

**Status:** designed and mesh-checked. **Not printed yet.** The bore and hole sizes match parts that have been printed, but the new shapes themselves have not been tried with wire.

## Parts (stl/)

| File | What it is | Size (mm) |
|---|---|---|
| `v5_hex_plate_3p25.stl` | 254 holes on a 60° grid, 5 mm apart in three directions. For stars, hexagons, diamonds, chevrons, honeycomb. | 105 × 64 × 9.5 |
| `v5_rosette_plate_3p25.stl` | Centre hole plus rings at 5, 10 … 30 mm radius (6, 12 … 36 holes). Holes line up on spokes every 60°. For flowers, mandalas, anything symmetrical. | Ø68 × 9.5 |
| `v5_angle_blocks_and_wall_bars.stl` | Angle blocks with 30°, 45°, 60°, 90° and 120° tips (tip R 0.6), plus two each of straight wall bars on 2, 3 and 4 pins. | blocks 11–18 long, bars 11/16/21 × 6; all 6 high |
| `v5_pins_3mm_x24.stl` | 24 printed 3 mm pins, 20 mm long, the same pins you printed and tested with v3 (copied unchanged). Print lying on their small flat. | 20 long |
| `v5_svg_former_examples.stl` | Three formers made from drawings in `examples/`: star, paisley, cloud. | 30, 22, 22 |

Print flat as they come, PLA, 0.2 mm layers, 3 walls, 15–20 % infill, no supports. A brim is not needed (the plates are large and flat). If you use one, keep it off the small tools.

## How to use them

- **Angle blocks:** set one on two neighbouring holes so it can't turn, then bend the wire around the tip for a crisp, repeatable angle. On the hex plate it can point in six directions; on the square base, left or right; on the rosette, outward along any 60° spoke.
- **Wall bars:** a flat face for long straight runs and for keeping two parallel wires an exact distance apart.
- **Hex plate:** 60° angles fall naturally on the grid (stars, hexagons, triangles).
- **Rosette plate:** the same motif repeated around the centre, e.g. six petals each wrapped round one pin on ring 1 and one on ring 3.

## Make a former from your own drawing

1. Draw **one closed outline** in Inkscape, Illustrator or Affinity and save it as plain SVG. Convert text to a path first.
2. Run:
   ```
   python3 source/svg_former.py my_shape.svg --size 20
   ```
   `--size` is the longest side of the finished former in mm. The script:
   - places two bores 5 mm apart where the shape is widest (one bore if it is too small, and it tells you);
   - rounds tips sharper than 100° to R 0.5 so they print cleanly (`--tip-radius 0` keeps them sharp);
   - checks the mesh and writes `my_shape_former.stl`.

   Other options: `--height 6`, `--bores single` or `--bores "-2.5,0 2.5,0"`.
3. If you would rather use OpenSCAD: `source/custom_former.scad` imports the SVG directly. There you place the bores yourself.

Needs only Python 3 and numpy. Supported SVG: paths (all commands, arcs too), polygons, rects, circles, ellipses and transforms. Only the outside outline is used, because wire wraps around the outside.

## Source

- `source/generate_jig_v5.py`: rebuilds all four STLs (`python3 generate_jig_v5.py`). Parameters are at the top.
- `source/svg_former.py`: the drawing-to-former tool, plus the general polygon-with-bores builder.
- `source/wire_jig_v5.scad`: the same parts in OpenSCAD (`part = hex_plate | rosette_plate | tools | angle_block | wall_bar`). **Not rendered here**, because OpenSCAD isn't installed in this workspace.
- `source/custom_former.scad`: SVG import route.
- `source/render_v5_preview.py`: the preview images in `images/`.

## Checks and what is assumed

- An independent mesh check of all four files passed: watertight, consistent normals, no self-intersections, sits flat. It measured hole sizes, the grid and rosette layout, wall thickness and tip angles (30.0°…120.0°). See `validation/v5_validation_report.md`.
- The thinnest wall is between neighbouring bores, at 1.54 mm, or 0.94 mm inside the 0.3 mm chamfer at the faces. This is the same as the v4 formers.
- **Assumed, not tested:** that the 3.25 holes behave the same on a 60° grid as on the square base (same spacing and plate thickness, so they should). That the angle-block tips are crisp enough for your wire. That the 6 mm tool height suits your wire height.
