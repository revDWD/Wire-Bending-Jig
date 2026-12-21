# Fit test: print this first

**File:** `stl/fit_test.stl` (final). One plate holds a 36 × 30.4 × 9.5 mm coupon, three test sleeves and one printed pin of each size. It takes about 30–40 min and 12 g.

## What you need
- **3 mm rods:** stainless or steel dowel pins, drill blanks, or brass rod. 3 × 20 mm dowel pins are ideal.
- **2 mm rods:** the same kinds, in 2 × 16–20 mm.
- **Imperial sizes:** 5/64 in (1.98 mm) rods work as 2 mm. A 1/8 in rod (3.175 mm) is about 0.18 mm bigger than 3 mm, so read the 1/8 in note under step 3.

## Print settings
Print it **in the same filament, printer and profile you'll use for the base**. Hole fit depends on these settings.
- **Layout:** flat, as oriented in the file, with no supports.
- **Layers:** 0.2 mm (0.12–0.16 mm for the pins).
- **Walls:** 4 or more perimeters. Infill can be anything 20% or above.
- **Hole compensation:** set slicer hole/XY compensation to **0**.
- **Elephant-foot compensation:** use it if your profile already does. The holes have 0.3 mm chamfers at both ends to absorb a small first-layer flare.
- **Brim:** add one around the pins and the small sleeves.

## Coupon layout
The coupon's **clipped corner marks the tightest hole** in each test row:

```
 clipped corner
 /  ○   ○   ○   ○   ○      Row A: 3 mm rods   holes 3.05 3.15 3.25 3.35 3.45
    o   o   o   o   o      Row B: 2 mm rods   holes 2.05 2.15 2.25 2.35 2.45
                          (tight  →  loose)
      ○   ○   ○
        o   o              Grid sample: the real jig spacing at the default +0.25 holes
      ○   ○   ○
```

These are **modelled sizes**. Printed holes normally come out 0.1–0.2 mm smaller.

## How to test
1. **Grip.** Push a rod into each hole in rows A and B by hand. The hole you want lets the rod:
   - go in with light finger pressure, with no hammering;
   - stand upright without wobbling;
   - push out from below with a finger or another rod.
2. **Choose the base that matches your best hole in row A:**

   | Best row-A hole | Print this base |
   |---|---|
   | 3.15 | `base_holes_plus015.stl` |
   | 3.25 | `base_holes_plus025.stl` (default) |
   | 3.35 | `base_holes_plus035.stl` |
   | 3.05 or 3.45 | Ask for a regenerated base, or edit `clearance` in `source/wire_jig.scad`. |

   Each base uses the same offset for its 2 mm holes. Check that the matching hole in row B also feels right. If it doesn't, tell me both results.
3. **Sleeves.** The three sleeves have bores of 3.25, 3.35 and 3.45 mm, and their heights tell them apart: 4, 5 and 6 mm (taller is looser).
   - A sleeve should slide down a 3 mm rod and turn freely, without rattling.
   - The accessory files are made with the 3.35 bore (the 5 mm-tall test sleeve).
   - If only the 6 mm sleeve fits, tell me and I'll regenerate the accessories with a looser bore.
   - **1/8 in rods** usually need the 3.45 sleeve and the plus035 base. Confirm on the fit test first.
4. **Grid sample.** Put rods in all 8 holes at once: six 3 mm and two 2 mm. Look for cracks between holes or rods pushed off vertical. The thinnest wall between holes is about 1.75 mm.
5. **Printed pins.** Try the printed 3 mm and 2 mm pins in their holes.
   - The 3 mm printed pin is fine for soft cloisonné wire.
   - The 2 mm printed pin is weak, so treat it as a stop-gap and use metal rods for real work.

## Please report back
- **Row A:** which hole you'd pick.
- **Row B:** which hole you'd pick.
- **Sleeves:** which one slides best.
- **Rods:** what you used (metric or 1/8 in).
- **Grid sample:** any cracking, or rods that wouldn't stand straight.

Nothing in this set has been physically printed or fitted yet. These clearances are starting points, not measured results.
