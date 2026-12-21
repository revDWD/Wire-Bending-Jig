# Listing text (ready to paste into Printables)

## Title
Cloisonné Wire-Forming Jig: All-Printed Pin Board with Sleeves, Rings and Shape Formers

## Short summary
A pin board for bending fine cloisonné wire into shape, with printed pins, size sleeves, rings and two-pin shape formers. No metal parts are needed.

## Description

A pin board for bending cloisonné wire into consistent shapes for enamel work.

Set printed pins where the wire should turn. Add a sleeve, ring or shape former where you want a smooth curve. Then bend fine silver or fine gold wire around them, standing on edge. To release a closed shape, push the pins up from underneath.

Everything prints on an ordinary FDM printer with no supports. In my test print every part came off cleanly without a brim.

### What's included
| File | Contents |
|---|---|
| `base_standard_3.25-2.25.stl` | Base board, 140 × 32 × 9.5 mm. It has 18 rows of 3 mm holes and 17 rows of 2 mm holes (193 in total), with a chamfer on both ends of every hole. Small notches on both long edges mark rows 5, 10 and 15 of the 3 mm holes. **This is the version I printed and tested.** |
| `base_easy-fit_3.35-2.35.stl` | The same base with holes 0.1 mm larger, for printers whose holes come out tight. *I haven't printed this variant.* |
| `pins_3mm_x24.stl` | 24 pins, 3 mm × 20 mm. They stand 10.5 mm above the board, tall enough to hold a sleeve. |
| `pins_2mm_x24.stl` | 24 pins, 2 mm × 14 mm. They're kept short (4.5 mm above the board) to make them harder to snap. |
| `sleeves_and_rings.stl` | Nine sleeves (OD 6–16 mm, 8 mm tall) and four rings (OD 18–25 mm, 6 mm tall). All of them slide over a 3 mm pin. |
| `shape_formers.stl` | Seven formers, each 6 mm tall: three ovals, two leaves and two teardrops. Each one sits on two neighbouring 3 mm pins, so it can't spin. |
| `optional_clearance_test.stl` | A test block with 3 mm and 2 mm holes in six sizes, from 0.05 to 0.55 mm over pin size in 0.1 mm steps. The front-edge notches number them 1–6, where 1 is the tightest (3.05 / 2.05) and 3 matches the standard base. Use it to find the hole size that suits your printer. |
| `cloisonne_wire_jig.scad` | Editable OpenSCAD source. The hole sizes are the first settings in the file. |

### Print settings
- **Material:** PLA or PETG.
- **Base:** 0.2 mm layers, at least 4 walls, 15–20% infill, no supports, no brim. Print it flat as oriented.
- **Pins:** 0.12–0.16 mm layers, printed lying flat as oriented. A small flat on one side holds them to the bed, and printing them this way runs the layers along the pin, which makes them strong.
- **Sleeves, rings and formers:** 0.2 mm layers, flat, no brim. Their bottom edge is chamfered so they don't form an "elephant's foot" lip.
- **Hole compensation:** set your slicer's hole or XY compensation to 0.
- **If small parts lift:** use a brim with a 0.1–0.2 mm gap between brim and part, so it snaps off cleanly.

### Fit
- **On my printer (PLA):**
  - The 3 mm pins pushed in firmly and held well.
  - The 2 mm pins were tight enough that I pressed them in with pliers.
- **If your pins are tight:**
  - Print the easy-fit base.
  - Or run a 2 mm or 3 mm drill bit through the holes by hand.
  - Or raise `hole_2` or `hole_3` in the .scad file by 0.05–0.10 mm.
- **If you're unsure:** print the clearance test first.

### Using it
1. Put the board on a flat surface and press pins into the holes from the top. The table stops them from going through.
2. Slide sleeves or rings over 3 mm pins to make larger curves.
3. Drop a shape former over two neighbouring 3 mm pins.
4. Bend the wire against the pins and formers. Fine silver and fine gold are soft, so finger pressure is enough.
5. Push the pins up from underneath to release the shape.

### Notes
- Printed pins and holes loosen slightly with use. If the fit gets sloppy, reprint the pins; they're quick.
- The sleeves, rings and formers are sized for the 3 mm pins. The 2 mm pins are for tight turns and fine detail.

This is an original design, created and tested by me.

## Tags
cloisonne, enamel, enameling, jewelry, jewelry tools, wire, wire jig, wire forming, jig, pegboard, metalsmithing, silversmithing
