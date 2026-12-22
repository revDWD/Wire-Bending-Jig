# Cloisonné wire jig, v7: the complete set

Every part worth keeping from v3 to v6, each as its **own STL file**, so you can pick only what you need and print it on its own. All 51 files are in `stl/`, sorted into six folders. A zip of the same files is kept outside the repository, for download.

![All parts](images/v7_all_parts_overview.png)

## What to print first

1. A base: the **hex plate** (main base) and/or the **rosette plate** (radial base).
2. **3 mm pins**: `pins_3mm_x24.stl`, or `pin_3mm_single.stl` to make your own count.
3. Then any tools you want. Every tool has 3.45 mm bores that slide over the 3 mm pins, so they all work on both bases.

The square base and the 2 mm pins are optional. They are the earlier layout, kept for anyone who wants it; only the square base takes 2 mm pins.

## Print settings

PLA, 0.2 mm layers, no supports, printed in the orientation the file is saved in (flat side down; pins lie on their flat). The 2.35 mm holes for 2 mm pins on the square base were never checked with the v4 check strip.

## Parts

### Bases

| File | Part | Size (mm) |
|---|---|---|
| `1_bases/hex_plate_105x64.stl` | Hex (60 deg) plate, 254 holes for 3 mm pins | 105 × 64 × 9.5 |
| `1_bases/rosette_plate_68.stl` | Radial rosette plate, 127 holes for 3 mm pins | 68 × 68 × 9.5 |
| `1_bases/square_base_140x32_optional.stl` | Square base (optional): 3 mm and 2 mm holes; needs 2 mm pins for the 2 mm rows | 32 × 140 × 9.5 |

### Pins

| File | Part | Size (mm) |
|---|---|---|
| `2_pins/pin_3mm_single.stl` | One 3 mm pin, 20 mm long | 3 × 20 × 2.6 |
| `2_pins/pins_3mm_x24.stl` | 24 x 3 mm pins | 69 × 45 × 2.6 |
| `2_pins/pin_2mm_single_optional.stl` | One 2 mm pin (square base only) | 2 × 14 × 1.6 |
| `2_pins/pins_2mm_x24_optional.stl` | 24 x 2 mm pins (square base only) | 57 × 33 × 1.6 |

### Circles (sleeves, rings, mandrels)

| File | Part | Size (mm) |
|---|---|---|
| `3_circles/sleeve_06mm.stl` | Sleeve 6 mm | 6 × 6 × 8 |
| `3_circles/sleeve_07mm.stl` | Sleeve 7 mm | 7 × 7 × 8 |
| `3_circles/sleeve_08mm.stl` | Sleeve 8 mm | 8 × 8 × 8 |
| `3_circles/sleeve_09mm.stl` | Sleeve 9 mm | 9 × 9 × 8 |
| `3_circles/sleeve_10mm.stl` | Sleeve 10 mm | 10 × 10 × 8 |
| `3_circles/sleeve_11mm.stl` | Sleeve 11 mm | 11 × 11 × 8 |
| `3_circles/sleeve_12mm.stl` | Sleeve 12 mm | 12 × 12 × 8 |
| `3_circles/sleeve_14mm.stl` | Sleeve 14 mm | 14 × 14 × 8 |
| `3_circles/sleeve_16mm.stl` | Sleeve 16 mm | 16 × 16 × 8 |
| `3_circles/ring_18mm.stl` | Ring 18 mm | 18 × 18 × 6 |
| `3_circles/ring_20mm.stl` | Ring 20 mm | 20 × 20 × 6 |
| `3_circles/ring_22mm.stl` | Ring 22 mm | 22 × 22 × 6 |
| `3_circles/ring_25mm.stl` | Ring 25 mm | 25 × 25 × 6 |
| `3_circles/mandrel_6-20mm_even.stl` | Stepped mandrel 6, 8, 10, 12, 14, 16, 18, 20 mm | 20 × 20 × 20 |
| `3_circles/mandrel_7-19mm_odd.stl` | Stepped mandrel 7, 9, 11, 13, 15, 17, 19 mm | 19 × 19 × 17.5 |

### Shape formers

| File | Part | Size (mm) |
|---|---|---|
| `4_formers/oval_9x14.stl` | oval 9 x 14 | 14 × 9 × 6 |
| `4_formers/oval_12x18.stl` | oval 12 x 18 | 18 × 12 × 6 |
| `4_formers/oval_15x22.stl` | oval 15 x 22 | 22 × 15 × 6 |
| `4_formers/leaf_10x18.stl` | leaf 10 x 18 | 18 × 10 × 6 |
| `4_formers/leaf_14x24.stl` | leaf 14 x 24 | 24 × 14 × 6 |
| `4_formers/teardrop_6x18.stl` | teardrop 6 x 18 | 18 × 12 × 6 |
| `4_formers/teardrop_6p5x22.stl` | teardrop 6.5 x 22 | 22 × 13 × 6 |
| `4_formers/heart_14x13.stl` | heart 14 x 13 | 14 × 13 × 6 |
| `4_formers/heart_20x18.stl` | heart 20 x 18 | 20 × 18 × 6 |
| `4_formers/rounded_square_12.stl` | rounded square 12 | 12 × 12 × 6 |
| `4_formers/rounded_square_16.stl` | rounded square 16 | 16 × 16 × 6 |
| `4_formers/egg_12x16.stl` | egg 12 x 16 | 16 × 12 × 6 |
| `4_formers/halfmoon_16x10.stl` | half-moon 16 x 10 | 16 × 10 × 6 |
| `4_formers/3pin_triangle.stl` | 3-pin triangle | 19 × 16.5 × 6 |
| `4_formers/3pin_long_oval_24x10.stl` | 3-pin long oval 24 x 10 | 24 × 10 × 6 |
| `4_formers/4pin_rounded_rectangle.stl` | 4-pin rounded rectangle | 14 × 16.5 × 6 |

### Angle blocks and wall bars

| File | Part | Size (mm) |
|---|---|---|
| `5_angles/angle_block_030deg.stl` | Angle block 30 deg | 18.3 × 10.4 × 6 |
| `5_angles/angle_block_045deg.stl` | Angle block 45 deg | 15.1 × 12.3 × 6 |
| `5_angles/angle_block_060deg.stl` | Angle block 60 deg | 13.9 × 14.5 × 6 |
| `5_angles/angle_block_090deg.stl` | Angle block 90 deg | 12.3 × 17.7 × 6 |
| `5_angles/angle_block_120deg.stl` | Angle block 120 deg | 11.4 × 20 × 6 |
| `5_angles/wall_bar_2pin.stl` | Wall bar, 2 pins | 11 × 6 × 6 |
| `5_angles/wall_bar_3pin.stl` | Wall bar, 3 pins | 16 × 6 × 6 |
| `5_angles/wall_bar_4pin.stl` | Wall bar, 4 pins | 21 × 6 × 6 |

### Pattern tools (v6)

| File | Part | Size (mm) |
|---|---|---|
| `6_patterns/wave_press_25mm_fixed_bar.stl` | Wave press, fixed bar (three 25 mm scallops) | 83 × 16.1 × 6 |
| `6_patterns/wave_press_25mm_sliding_bar.stl` | Wave press, sliding bar (print with the fixed bar) | 83 × 26 × 6 |
| `6_patterns/nested_arc_former_R12_R9_R6.stl` | Nested arc former R12 / R9 / R6 | 24 × 20.5 × 7.5 |
| `6_patterns/scroll_former_left.stl` | Scroll former, left | 15.5 × 13.1 × 6 |
| `6_patterns/scroll_former_right.stl` | Scroll former, right | 15.5 × 13.1 × 6 |

Wave press mounting: on the hex plate, fixed-bar pins 6 holes apart in one row and sliding-bar pins in the same columns 6 rows behind; on the square base, pins 4 rows apart in each outer column. Details in `v6/README_v6.md`.

## Left out

- The star, paisley and cloud example formers from v5: they show the drawing-to-former script but aren't typical cloisonné motifs. The script (`v5/source/svg_former.py`) still makes a former from any SVG outline.
- The v1/v2 fit-test pieces and the 2 mm check strip: test pieces only.

## Checks

The generator checks every file as it writes it (closed, no duplicate edges, positive volume) and stops with an error if any part fails. The fuller checks were run separately with the v5 validation scripts:

- `v5/validation/scripts/mesh.py`: every file manifold (each edge used once in each direction), consistent outward normals, positive volume per shell. All 51 pass.
- `v5/validation/scripts/selfx.py`: exact self-intersection test. All parts except the three bases pass with no crossings or overlaps. The bases are unchanged from v4/v5, where they passed the same test.

No geometry changed from the version that introduced each part.

## Source

`source/generate_jig_v7.py` writes all the files (Python 3 and numpy), using the v1, v3, v4, v5 and v6 generators. `source/render_v7_overview.py` makes the overview picture.
