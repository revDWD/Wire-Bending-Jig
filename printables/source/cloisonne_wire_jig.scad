// Cloisonne wire-forming jig: all-printed pin board, pins, sleeves, rings, formers
// Editable source.  Pick a part below, Render (F6), Export STL.  Millimetres.
// Needs OpenSCAD 2019.05 or newer.
// Tight pins?  Raise hole_3 / hole_2 by 0.05-0.10.  Loose pins?  Lower them.

part = "base";   // [base, pins3, pins2, sleeves, formers]

/* [Hole sizes: tune these for your printer] */
hole_3 = 3.25;   // for 3 mm printed pins ("easy fit" STL uses 3.35)
hole_2 = 2.25;   // for 2 mm printed pins ("easy fit" STL uses 2.35)

/* [Printed pins] */
pin3_d = 3.0; pin3_len = 20; pin3_flat = 0.45; pin3_count = 24;
pin2_d = 2.0; pin2_len = 14; pin2_flat = 0.40; pin2_count = 24;
pin_tip = 0.4;
pins_per_row = 12;

/* [Sleeves, rings, formers] */
bore = 3.45;     // sleeves, rings and formers slide over a 3 mm pin
sleeve_ods = [6, 7, 8, 9, 10, 11, 12, 14, 16];
sleeve_h = 8;
ring_ods = [18, 20, 22, 25];
ring_h = 6;
former_h = 6;
bore_spacing = 5;

/* [Base layout] */
base_L = 140; base_W = 32; base_T = 9.5; corner_r = 3;
rows_3mm = 18; rows_2mm = 17;
row_pitch = 3.75; col_pitch = 5;
holes_3mm_row = 6; holes_2mm_row = 5;
hole_chamfer = 0.3;
index_rows = [5, 10, 15];          // 3 mm rows marked by notches on both long edges
index_w = 1.0; index_d = 0.5;
seg3 = 48; seg2 = 40;

function cr(r, fn) = r / cos(180 / fn);   // flats at r: holes never undersized

module chamfered_hole(d, h, c, fn) {
    r = d / 2;
    translate([0, 0, -0.01]) cylinder(h = h + 0.02, r = cr(r, fn), $fn = fn);
    translate([0, 0, h - c]) cylinder(h = c + 0.01, r1 = cr(r, fn), r2 = cr(r + c + 0.01, fn), $fn = fn);
    translate([0, 0, -0.01]) cylinder(h = c + 0.01, r1 = cr(r + c + 0.01, fn), r2 = cr(r, fn), $fn = fn);
}

module base() {
    nrows = rows_3mm + rows_2mm;
    y_first = (base_L - (nrows - 1) * row_pitch) / 2;
    assert(col_pitch - (hole_3 + 2 * hole_chamfer) >= 0.8, "hole_3 too large for col_pitch");
    difference() {
        hull() for (x = [corner_r, base_W - corner_r], y = [corner_r, base_L - corner_r])
            translate([x, y, 0]) cylinder(h = base_T, r = corner_r, $fn = 48);
        for (k = [0 : nrows - 1]) {
            is3 = k % 2 == 0;
            nh = is3 ? holes_3mm_row : holes_2mm_row;
            for (i = [0 : nh - 1])
                translate([base_W / 2 + (i - (nh - 1) / 2) * col_pitch, y_first + k * row_pitch, 0])
                    chamfered_hole(is3 ? hole_3 : hole_2, base_T, hole_chamfer, is3 ? seg3 : seg2);
        }
        // row-index notches: 3 mm row n sits at k = 2(n-1)
        for (n = index_rows, side = [0, 1])
            translate([side == 0 ? 0 : base_W, y_first + 2 * (n - 1) * row_pitch, -1])
                scale([side == 0 ? 1 : -1, 1, 1]) linear_extrude(base_T + 2)
                    polygon([[-0.01, -index_w / 2 * (1 + 0.01 / index_d)], [index_d, 0], [-0.01, index_w / 2 * (1 + 0.01 / index_d)]]);
    }
}

// D-section pin lying on its flat, axis along +Y; tip chamfers keep the flat on the bed
module pin(d, len, flat) {
    r = d / 2;
    module section(s) {
        translate([0, -(r - flat)]) scale(s) translate([0, r - flat])
            intersection() {
                circle(r = r, $fn = 96);
                translate([-r, -(r - flat)]) square([2 * r, 2 * r]);
            }
    }
    s = (r - pin_tip) / r;
    translate([0, 0, r - flat]) rotate([-90, 0, 0]) mirror([0, 1, 0])
        hull() {
            linear_extrude(0.01) section(s);
            translate([0, 0, pin_tip]) linear_extrude(len - 2 * pin_tip) section(1);
            translate([0, 0, len - 0.01]) linear_extrude(0.01) section(s);
        }
}

module pin_plate(d, len, flat, count) {
    for (i = [0 : count - 1])
        translate([(i % pins_per_row) * (d + 3) + d / 2, floor(i / pins_per_row) * (len + 5), 0])
            pin(d, len, flat);
}

module sleeve(od, h) {
    R = od / 2; rb = cr(bore / 2, 96); c = 0.3;
    eb = od > 7 ? 0.5 : 0.3;   // keep the bottom ring >= ~0.7 mm on the smallest sleeves
    rotate_extrude($fn = 96) polygon([
        [rb + c, 0], [R - eb, 0], [R, eb], [R, h - 0.3], [R - 0.3, h],
        [rb + c, h], [rb, h - c], [rb, c]]);
}

function sum_to(v, n) = n <= 0 ? 0 : v[n - 1] + sum_to(v, n - 1);

module sleeves() {
    for (i = [0 : len(sleeve_ods) - 1])
        translate([sum_to(sleeve_ods, i) + 4 * i + sleeve_ods[i] / 2, max(sleeve_ods) / 2, 0])
            sleeve(sleeve_ods[i], sleeve_h);
    for (i = [0 : len(ring_ods) - 1])
        translate([sum_to(ring_ods, i) + 4 * i + ring_ods[i] / 2, max(sleeve_ods) + 5 + max(ring_ods) / 2, 0])
            sleeve(ring_ods[i], ring_h);
}

module former_outline(shape, a, b) {
    if (shape == "oval")
        hull() for (s = [-1, 1]) translate([s * (b / 2 - a / 2), 0]) circle(d = a, $fn = 96);
    else if (shape == "leaf") {
        R = ((b / 2) * (b / 2) + (a / 2) * (a / 2)) / a;
        intersection() {
            translate([0, R - a / 2]) circle(r = R, $fn = 360);
            translate([0, -(R - a / 2)]) circle(r = R, $fn = 360);
        }
    } else if (shape == "teardrop")
        hull() {
            translate([-b / 2 + a, 0]) circle(r = a, $fn = 96);
            translate([b / 2 - 0.01, 0]) square(0.02, center = true);
        }
}

module former(shape, a, b) {
    difference() {
        linear_extrude(former_h) former_outline(shape, a, b);
        for (s = [-1, 1]) translate([s * bore_spacing / 2, 0, 0]) chamfered_hole(bore, former_h, 0.3, 48);
    }
}

module formers() {
    // same layout as shape_formers.stl
    translate([ 7,  4.5, 0]) former("oval", 9, 14);
    translate([28,  6,   0]) former("oval", 12, 18);
    translate([53,  7.5, 0]) former("oval", 15, 22);
    translate([78,  5,   0]) former("leaf", 10, 18);
    translate([12, 37,   0]) former("leaf", 14, 24);
    translate([38, 36,   0]) former("teardrop", 6, 18);     // bulb radius 6 -> 12 mm wide
    translate([63, 36.5, 0]) former("teardrop", 6.5, 22);   // bulb radius 6.5 -> 13 mm wide
}

if (part == "base") base();
else if (part == "pins3") pin_plate(pin3_d, pin3_len, pin3_flat, pin3_count);
else if (part == "pins2") pin_plate(pin2_d, pin2_len, pin2_flat, pin2_count);
else if (part == "sleeves") sleeves();
else if (part == "formers") formers();
