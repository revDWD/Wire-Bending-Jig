# Cloisonné wire jig, v6 test set: pattern tools

Small tools that make one repeat unit of a real cloisonné pattern the same way every time. Every tool slides over the printed 3 mm pins (3.45 mm bores), so the square base, the hex plate and the rosette plate are the workbench.

This is a **test set**: one of each tool, to check the fit and the wire result before making a full range of sizes.

| File | What it is | Size (mm) |
|---|---|---|
| `stl/v6_test_wave_press_25mm.stl` | Wave press pair: fixed bar and sliding bar, three 25 mm scallops | 83 × 50 × 6 (both bars) |
| `stl/v6_test_nested_arc_former.stl` | Nested arc former, steps R12 / R9 / R6 | 24 × 20.5 × 7.5 |
| `stl/v6_test_scroll_formers_LR.stl` | Scroll formers, left and right, one turn R4 to R9 | 37 × 13 × 6 (both) |

## How each tool works

**Wave press pair.** The fixed bar (three humps) goes on two pins 30 mm apart, and the sliding bar on two pins whose slots let it move toward and away from the fixed bar. Lay a straight wire against the fixed bar's humps, then push the sliding bar toward it until it stops on the wire. The wire comes out as three scallops (fish scale / wave band).

- **Hex plate:** fixed-bar pins 6 holes apart in one row; sliding-bar pins in the same two columns, 6 rows behind (26 mm). Use an even number of rows, because odd rows are shifted half a hole sideways.
- **Square base:** the bars run along the base. Fixed-bar pins 4 rows apart (30 mm) in the outer column on one side; sliding-bar pins in the same rows, in the outer column on the other side (25 mm across). The bars overhang the base edges a little.

Closed, the pins sit near the top of the slots, which leaves 10.5 to 11.5 mm to open. A straight wire needs about 6.5 mm to slip in past the humps.

**Nested arc former.** Two pins 5 mm apart in one row hold it. Wrap the wire round one step: the bottom step makes R12 arcs, the middle R9 and the top R6. Each step is 2.5 mm tall, so a 1 mm wire sits on a step without slipping off. Three arcs from the same former nest exactly, which is the seigaiha (blue ocean wave) unit.

**Scroll formers.** On one pin (centre bore) the former turns, and you wind the wire round the spiral from the shoulder. On two pins (centre bore plus the second bore) it is held still. The wire end hooks behind the shoulder to start the curl. The left and right versions are mirror images, for a band of scrolls that face each other.

## Assumptions to check

- **Wire thickness 0.25 mm.** You gave 1 mm tall; thickness is assumed. The press gap is 0.35 mm (0.25 + 0.10). For a different wire, change `WIRE_T` in `source/generate_jig_v6.py` and run it again.
- The press makes the scallop at the wire's centre line; springback may open the curve slightly. If so, press a second time or reduce `GAP`.
- Bores are 3.45 mm, the same as every earlier accessory (sliding fit on the printed 3 mm pins).
- Print flat, no supports, 0.2 mm layers. The arc former's steps all face up.

## Validation

All three STLs: closed and manifold (0 open edges, every edge used once in each direction), no self-intersections (exact coplanar test), positive volumes. Minimum wall round a bore or slot: fixed bar 3.27, sliding bar 3.27, arc former 1.77, scrolls 1.42 mm (rule: 1.2). With the sliding bar closed, the gap between the die faces is 0.35 mm at the crests and 0.58 mm at the cusps (the wire still meets both faces at the crests and on the slopes).

## Source

`source/generate_jig_v6.py` makes all three STLs (Python 3 and numpy; it uses `v5/source/svg_former.py` and `source/generate_jig.py`). `source/render_v6_preview.py` makes `images/v6_preview_test_set.png`.
