// Cloisonne wire-forming jig -- parametric OpenSCAD source
// Original design, inspired by commercial cloisonne wire jigs.
//
// Open in OpenSCAD (free, openscad.org), pick a part below, then
// Render (F6) and Export STL.  All dimensions in millimetres.
// The STLs in ../stl were produced by generate_jig.py using the same
// numbers; this file is the easy-to-edit version of the same design.

part = "base";   // [base, sleeves, formers, pins3, pins2, fit_test]

/* [Base plate] */
base_L = 140;      // about 5-1/2 in
base_W = 32;       // about 1-1/4 in
base_T = 9.5;      // about 3/8 in
corner_r = 3;
rows_3mm = 18;
rows_2mm = 17;     // rows alternate 3,2,3,...,3 along the length
row_pitch = 3.75;  // between adjacent rows
col_pitch = 5;     // between holes in a row
holes_3mm_row = 6;
holes_2mm_row = 5; // staggered half a pitch
clearance = 0.25;  // modelled hole = rod diameter + clearance
hole_chamfer = 0.3;
seg3 = 48;
seg2 = 40;

/* [Accessories] */
sleeve_bore = 3.35;          // slides over a 3 mm rod
sleeve_h = 8;
sleeve_ods = [6, 7, 8, 9, 10, 11, 12, 14, 16];  // keep >= 6 (wall >= 1.3 mm)
ring_h = 6;
ring_ods = [18, 20, 22, 25];
former_h = 6;
bore_spacing = 5;            // = col_pitch: two 3 mm holes in one row
pin3_d = 3;   pin3_len = 20; pin_count = 12;
pin2_d = 2;   pin2_len = 18;
pin_flat = 0.3;
pin_tip = 0.3;

// circumscribed polygon: flats sit at r, so holes are never undersized
function cr(r, fn) = r / cos(180 / fn);

module chamfered_hole(d, h, c, fn) {
    r = d / 2;
    translate([0, 0, -0.01]) cylinder(h = h + 0.02, r = cr(r, fn), $fn = fn);
    translate([0, 0, h - c]) cylinder(h = c + 0.01, r1 = cr(r, fn), r2 = cr(r + c + 0.01, fn), $fn = fn);
    translate([0, 0, -0.01]) cylinder(h = c + 0.01, r1 = cr(r + c + 0.01, fn), r2 = cr(r, fn), $fn = fn);
}

module rounded_plate(L, W, T, r) {
    hull() for (x = [r, W - r], y = [r, L - r])
        translate([x, y, 0]) cylinder(h = T, r = r, $fn = 48);
}

module base() {
    assert(col_pitch - (3 + clearance + 2 * hole_chamfer) >= 0.8, "clearance too large for col_pitch");
    nrows = rows_3mm + rows_2mm;
    y_first = (base_L - (nrows - 1) * row_pitch) / 2;
    difference() {
        rounded_plate(base_L, base_W, base_T, corner_r);
        for (k = [0 : nrows - 1]) {
            is3 = (k % 2 == 0);
            nh = is3 ? holes_3mm_row : holes_2mm_row;
            for (i = [0 : nh - 1])
                translate([base_W / 2 + (i - (nh - 1) / 2) * col_pitch, y_first + k * row_pitch, 0])
                    chamfered_hole((is3 ? 3 : 2) + clearance, base_T, hole_chamfer, is3 ? seg3 : seg2);
        }
    }
}

module ring(od, h) {
    difference() {
        cylinder(h = h, r = od / 2, $fn = 96);
        chamfered_hole(sleeve_bore, h, 0.3, 48);
    }
}

module sleeves() {
    // row 1: sleeves, row 2: rings (works for any list lengths)
    for (i = [0 : len(sleeve_ods) - 1])
        translate([sum_to(sleeve_ods, i) + 4 * i + sleeve_ods[i] / 2, 0, 0]) ring(sleeve_ods[i], sleeve_h);
    for (i = [0 : len(ring_ods) - 1])
        translate([sum_to(ring_ods, i) + 4 * i + ring_ods[i] / 2, max(sleeve_ods) / 2 + 4 + max(ring_ods) / 2, 0])
            ring(ring_ods[i], ring_h);
}
function sum_to(v, n) = n <= 0 ? 0 : v[n - 1] + sum_to(v, n - 1);

// outlines, bores on the X axis at +/- bore_spacing/2
module former_outline(shape, a, b) {
    if (shape == "oval")          // width a, length b
        hull() for (s = [-1, 1]) translate([s * (b / 2 - a / 2), 0]) circle(d = a, $fn = 96);
    else if (shape == "leaf") {   // width a, length b (vesica)
        R = ((b / 2) * (b / 2) + (a / 2) * (a / 2)) / a;
        intersection() {
            translate([0, R - a / 2]) circle(r = R, $fn = 360);
            translate([0, -(R - a / 2)]) circle(r = R, $fn = 360);
        }
    } else if (shape == "teardrop") // round-end radius a, total length b
        hull() {
            translate([-b / 2 + a, 0]) circle(r = a, $fn = 96);
            translate([b / 2 - 0.01, 0]) square(0.02, center = true);
        }
}

module former(shape, a, b) {
    difference() {
        linear_extrude(former_h) former_outline(shape, a, b);
        for (s = [-1, 1]) translate([s * bore_spacing / 2, 0, 0])
            chamfered_hole(sleeve_bore, former_h, 0.3, 48);
    }
}

module formers() {
    translate([7, 7, 0])   former("oval", 9, 14);
    translate([28, 9, 0])  former("oval", 12, 18);
    translate([55, 11, 0]) former("oval", 15, 22);
    translate([82, 7, 0])  former("leaf", 10, 18);
    translate([10, 40, 0]) former("leaf", 14, 24);
    translate([38, 38, 0]) former("teardrop", 6, 18);
    translate([65, 38, 0]) former("teardrop", 6.5, 22);
}

// pin lying flat on its D-flat, axis along Y
module pin(d, len) {
    r = d / 2;
    translate([0, 0, r - pin_flat]) rotate([-90, 0, 0])
        difference() {
            union() {
                cylinder(h = pin_tip, r1 = r - pin_tip, r2 = r, $fn = 48);
                translate([0, 0, pin_tip]) cylinder(h = len - 2 * pin_tip, r = r, $fn = 48);
                translate([0, 0, len - pin_tip]) cylinder(h = pin_tip, r1 = r, r2 = r - pin_tip, $fn = 48);
            }
            // flat: after rotate([-90,0,0]) local +Y points down
            translate([-r, r - pin_flat, -1]) cube([2 * r, r, len + 2]);
        }
}

module pins(d, len) {
    for (i = [0 : pin_count - 1]) translate([i * (d + 3) + d / 2, 0, 0]) pin(d, len);
}

module fit_test() {
    W = 36; endb = 3;
    clrs = [0.05, 0.15, 0.25, 0.35, 0.45];
    yA = endb + 3; yB = endb + 6 + 2.5;
    y0 = endb + 6 + 5 + 1.5;
    b3 = 4.4; b2 = 2 * row_pitch - b3;
    L = y0 + b3 + b2 + b3 + endb;
    difference() {
        // chamfered corner marks the smallest (+0.05) holes
        linear_extrude(base_T) polygon([[endb, 0], [W, 0], [W, L], [0, L], [0, endb]]);
        for (i = [0 : 4]) {
            translate([W / 2 + (i - 2) * 6, yA, 0]) chamfered_hole(3 + clrs[i], base_T, hole_chamfer, seg3);
            translate([W / 2 + (i - 2) * 6, yB, 0]) chamfered_hole(2 + clrs[i], base_T, hole_chamfer, seg2);
        }
        // real-grid sample at the default clearance
        for (x = [-5, 0, 5]) {
            translate([W / 2 + x, y0 + b3 / 2, 0]) chamfered_hole(3 + clearance, base_T, hole_chamfer, seg3);
            translate([W / 2 + x, y0 + b3 + b2 + b3 / 2, 0]) chamfered_hole(3 + clearance, base_T, hole_chamfer, seg3);
        }
        for (x = [-2.5, 2.5])
            translate([W / 2 + x, y0 + b3 + b2 / 2, 0]) chamfered_hole(2 + clearance, base_T, hole_chamfer, seg2);
    }
    // test sleeves: bore 3.25 / 3.35 / 3.45 -> height 4 / 5 / 6 mm
    for (i = [0 : 2]) translate([W + 9.5, 3.5 + 10 * i, 0])
        difference() {
            cylinder(h = 4 + i, r = 3.5, $fn = 96);
            chamfered_hole(3.25 + 0.1 * i, 4 + i, 0.3, 48);
        }
    translate([W + 17.5, 0, 0]) pin(3, 20);
    translate([W + 23, 0, 0]) pin(2, 18);
}

if (part == "base") base();
else if (part == "sleeves") sleeves();
else if (part == "formers") formers();
else if (part == "pins3") pins(pin3_d, pin3_len);
else if (part == "pins2") pins(pin2_d, pin2_len);
else if (part == "fit_test") fit_test();
