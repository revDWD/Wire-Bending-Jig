# Changes made after the two reviews

Both reports in this folder describe the first build of the files.

**Changes**
- **Small teardrop former:** enlarged from 5×17 to 6×18, because the wall between its tip-side bore and the outline was 0.82 mm. It is now about 1.58 mm. The change is in both generate_jig.py and wire_jig.scad.
- **5 mm OD sleeve:** removed, because its wall was 0.83 mm. The smallest sleeve is now 6 mm.
- **wire_jig.scad, sleeves layout:** no longer hard-codes 10 sleeves.
- **wire_jig.scad, base():** now has an assert that guards against oversized clearances.
- **Generator:** dead code removed. Geometry is unchanged apart from the items above.

**Re-checks**
- sleeves_and_rings.stl and shape_formers.stl were re-checked with the independent validator's script (/tmp/validate/meshcheck.py):
  - 0 boundary edges, 0 non-manifold edges or vertices, 0 degenerate triangles.
  - Normals agree with winding.
  - 13 and 7 bodies, as expected.
- All files were also re-checked by the generator's own self-check.

**Unchanged:** fit_test.stl, all three base files and both pin files are the same as in the reports. The fit-test grid sample has 8 holes (six 3 mm, two 2 mm), as the validator noted.
