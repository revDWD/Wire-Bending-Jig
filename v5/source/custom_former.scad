// Your own shape former for the cloisonne wire jig, from an SVG drawing.
// OpenSCAD route (the Python route is svg_former.py, which also places the
// bores for you).  Millimetres.  Needs OpenSCAD 2019.05 or newer.
//
// 1. Draw one closed outline and save it as plain SVG (document units mm).
// 2. Put the file name below, set the width, then preview (F5).
// 3. Move the bores (blue dots in preview) to the widest part of the shape:
//    keep at least 3 mm from each bore centre to the edge.
// 4. Render (F6) and export STL.

svg_file = "../examples/paisley.svg";
size = 22;            // width (x) of the finished former in mm; 0 = keep the SVG size
height = 6;           // same as the other formers
bore = 3.45;          // slides over a 3 mm printed pin
bores = [[-2.5, 0], [2.5, 0]];   // centres (mm), relative to the centre of the shape;
                                 // 5 mm apart = two neighbouring holes on every plate
center_shape = true;

function cr(r, fn) = r / cos(180 / fn);

module shape2d() {
    if (size > 0) resize([size, 0], auto = true) import(svg_file, center = center_shape);
    else import(svg_file, center = center_shape);
}

module bore_hole(h) {
    r = bore / 2; c = 0.3;
    translate([0, 0, -0.01]) cylinder(h = h + 0.02, r = cr(r, 48), $fn = 48);
    translate([0, 0, h - c]) cylinder(h = c + 0.01, r1 = cr(r, 48), r2 = cr(r + c + 0.01, 48), $fn = 48);
    translate([0, 0, -0.01]) cylinder(h = c + 0.01, r1 = cr(r + c + 0.01, 48), r2 = cr(r, 48), $fn = 48);
}

difference() {
    linear_extrude(height) shape2d();
    for (b = bores) translate([b[0], b[1], 0]) bore_hole(height);
}
%for (b = bores) translate([b[0], b[1], height]) color("blue") cylinder(h = 0.2, r = 0.6, $fn = 16);
