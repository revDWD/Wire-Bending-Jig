// Cloisonne wire jig -- FIT TEST v2 (editable OpenSCAD source)
// Same geometry as generate_fit_test_v2.py, which produced the STLs in ../stl.
// Choose a part, Render (F6), Export STL.  Millimetres.

part = "coupon";   // [coupon, sleeves, pins]

/* [Coupon] */
T = 9.5;                       // base thickness, so grip matches the real jig
col_pitch = 10;
clearances = [0.05, 0.15, 0.25, 0.35, 0.45, 0.55];   // column 1..6, notches 1..6
edge = 3;
notch_band = 4; notch_w = 0.9; notch_depth = 1.2; notch_step = 1.6;
band_A = 9; band_B = 8; spacer = 2; end_band = 4;
grid_clearance = 0.35;         // loosest base variant -> thinnest walls
row_pitch = 3.75; band3 = 4.4; band2 = 2 * row_pitch - band3; grid_col = 5;
chamfer = 0.3;
seg3 = 48; seg2 = 40;

/* [Sleeves] */
sleeve_od = 10; sleeve_h = 10;
sleeve_bores = [3.25, 3.35, 3.45, 3.55];   // 1..4 grooves
bottom_chamfer = 0.5; top_chamfer = 0.3; bore_chamfer = 0.3;
groove_depth = 0.4; groove_w = 0.8; groove_step = 1.3;

/* [Pins] */
pins = [[3, 24, 0.45], [3, 24, 0.45], [2, 24, 0.40], [2, 24, 0.40]];  // [d, length, flat]
pin_tip = 0.4;

function cr(r, fn) = r / cos(180 / fn);   // flats at r: never undersized

n_cols = len(clearances);
W = n_cols * col_pitch + 2 * edge;
L = notch_band + band_A + band_B + spacer + 3 * band3 + 2 * band2 + end_band;

module chamfered_hole(d, h, c, fn) {
    r = d / 2;
    translate([0, 0, -0.01]) cylinder(h = h + 0.02, r = cr(r, fn), $fn = fn);
    translate([0, 0, h - c]) cylinder(h = c + 0.01, r1 = cr(r, fn), r2 = cr(r + c + 0.01, fn), $fn = fn);
    translate([0, 0, -0.01]) cylinder(h = c + 0.01, r1 = cr(r + c + 0.01, fn), r2 = cr(r, fn), $fn = fn);
}

function colx(i) = W / 2 + (i - (n_cols - 1) / 2) * col_pitch;

module coupon() {
    difference() {
        cube([W, L, T]);
        // notch labels in the front (y = 0) edge: column i gets i+1 notches
        for (i = [0 : n_cols - 1]) for (k = [0 : i])
            translate([colx(i) + (k - i / 2) * notch_step, 0, -1])
                linear_extrude(T + 2)
                    polygon([[-notch_w / 2, -0.01], [notch_w / 2, -0.01], [0, notch_depth]]);
        // clearance rows
        for (i = [0 : n_cols - 1]) {
            translate([colx(i), notch_band + band_A / 2, 0]) chamfered_hole(3 + clearances[i], T, chamfer, seg3);
            translate([colx(i), notch_band + band_A + band_B / 2, 0]) chamfered_hole(2 + clearances[i], T, chamfer, seg2);
        }
        // real-grid sample, rows 3-2-3-2-3
        y0 = notch_band + band_A + band_B + spacer;
        for (k = [0 : 4]) {
            is3 = k % 2 == 0;
            yc = y0 + floor((k + 1) / 2) * band3 + floor(k / 2) * band2 + (is3 ? band3 : band2) / 2;
            nh = is3 ? 5 : 4;
            for (i = [0 : nh - 1])
                translate([W / 2 + (i - (nh - 1) / 2) * grid_col, yc, 0])
                    chamfered_hole((is3 ? 3 : 2) + grid_clearance, T, chamfer, is3 ? seg3 : seg2);
        }
    }
}

// sleeve: revolved profile, bottom-edge chamfer, n label grooves near the top
module sleeve(bore, n) {
    R = sleeve_od / 2; rb = cr(bore / 2, 96);
    zs = [for (i = [n - 1 : -1 : 0]) sleeve_h - 1.5 - i * groove_step];
    grooves = [for (z = zs) each [[R, z - groove_w / 2], [R - groove_depth, z], [R, z + groove_w / 2]]];
    prof = concat(
        [[rb + bore_chamfer, 0], [R - bottom_chamfer, 0], [R, bottom_chamfer]],
        grooves,
        [[R, sleeve_h - top_chamfer], [R - top_chamfer, sleeve_h], [rb + bore_chamfer, sleeve_h],
         [rb, sleeve_h - bore_chamfer], [rb, bore_chamfer]]);
    rotate_extrude($fn = 96) polygon(prof);
}

module sleeves() {
    for (i = [0 : len(sleeve_bores) - 1])
        translate([sleeve_od / 2 + i * (sleeve_od + 6), sleeve_od / 2, 0]) sleeve(sleeve_bores[i], i + 1);
}

// D-section pin lying on its flat, axis along +Y; tip chamfers keep the flat on the bed
module pin(d, len, flat) {
    r = d / 2;
    module section(s) {
        // scale about the middle of the flat (0, -(r - flat))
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

pin_gap = 5;
function pin_left(i) = i == 0 ? 0 : pin_left(i - 1) + pins[i - 1][0] + pin_gap;
module pins_plate() {
    for (i = [0 : len(pins) - 1])
        translate([pin_left(i) + pins[i][0] / 2, 0, 0]) pin(pins[i][0], pins[i][1], pins[i][2]);
}

if (part == "coupon") coupon();
else if (part == "sleeves") sleeves();
else if (part == "pins") pins_plate();
