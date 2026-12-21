// Cloisonne wire-forming jig, v5 parts: hex plate, rosette plate, angle blocks, wall bars.
// Editable source.  Pick a part below, Render (F6), Export STL.  Millimetres.
// Needs OpenSCAD 2019.05 or newer.  The earlier parts (base, pins, sleeves,
// formers, mandrels) are in ../../v4/source/wire_jig_v4.scad and fit these plates.
// Tight pins?  Raise hole_3 by 0.05-0.10.  Loose pins?  Lower it.

part = "hex_plate";   // [hex_plate, rosette_plate, tools, angle_block, wall_bar]

/* [Hole size: tune for your printer] */
hole_3 = 3.25;        // for 3 mm printed pins (same as the base)
hole_chamfer = 0.3;
seg = 48;

/* [Plates] */
plate_T = 9.5;        // same as the base: pins stand at the same height
pitch = 5;            // hole spacing on every plate
hex_W = 105; hex_H = 64; hex_corner = 4;
hex_cols = 20;        // holes in the long rows (the rows between have one fewer)
hex_rows = 13;
rosette_rings = 6;    // rings at pitch, 2*pitch ... ; ring k has 6k holes
rosette_D = 68;

/* [Angle blocks and wall bars] */
bore = 3.45;          // slides over a 3 mm pin, like every other accessory
tool_h = 6;
angles = [30, 45, 60, 90, 120];
tip_r = 0.6;
one_angle = 60;       // used when part = "angle_block"
wall_bars = [2, 3, 4, 2, 3, 4];   // pins per bar
wall_w = 6;
one_wall = 3;         // used when part = "wall_bar"

need = bore / 2 + 0.3 + 1.0;      // bore radius + chamfer + 1 mm wall

function cr(r, fn) = r / cos(180 / fn);   // flats at r: holes never undersized

module chamfered_hole(d, h, c, fn) {
    r = d / 2;
    translate([0, 0, -0.01]) cylinder(h = h + 0.02, r = cr(r, fn), $fn = fn);
    translate([0, 0, h - c]) cylinder(h = c + 0.01, r1 = cr(r, fn), r2 = cr(r + c + 0.01, fn), $fn = fn);
    translate([0, 0, -0.01]) cylinder(h = c + 0.01, r1 = cr(r + c + 0.01, fn), r2 = cr(r, fn), $fn = fn);
}

// ---------------------------------------------------------------- hex plate
module hex_plate() {
    dy = pitch * sqrt(3) / 2;
    assert((hex_W - (hex_cols - 1) * pitch) / 2 - hole_3 / 2 - hole_chamfer >= 1.5, "hex plate too narrow for hex_cols");
    assert((hex_H - (hex_rows - 1) * dy) / 2 - hole_3 / 2 - hole_chamfer >= 1.5, "hex plate too short for hex_rows");
    difference() {
        hull() for (x = [hex_corner, hex_W - hex_corner], y = [hex_corner, hex_H - hex_corner])
            translate([x, y, 0]) cylinder(h = plate_T, r = hex_corner, $fn = 48);
        for (r = [0 : hex_rows - 1]) {
            n = r % 2 == 0 ? hex_cols : hex_cols - 1;
            for (c = [0 : n - 1])
                translate([hex_W / 2 + (c - (n - 1) / 2) * pitch, hex_H / 2 + (r - (hex_rows - 1) / 2) * dy, 0])
                    chamfered_hole(hole_3, plate_T, hole_chamfer, seg);
        }
    }
}

// ---------------------------------------------------------------- rosette plate
module rosette_plate() {
    R = rosette_D / 2;
    assert(R - rosette_rings * pitch - hole_3 / 2 - hole_chamfer >= 1.5, "rosette_D too small for rosette_rings");
    translate([R, R, 0]) difference() {
        cylinder(h = plate_T, r = R, $fn = 192);
        chamfered_hole(hole_3, plate_T, hole_chamfer, seg);
        for (k = [1 : rosette_rings], j = [0 : 6 * k - 1])
            rotate(360 * j / (6 * k)) translate([pitch * k, 0, 0])
                chamfered_hole(hole_3, plate_T, hole_chamfer, seg);
    }
}

// ---------------------------------------------------------------- angle blocks
// Tip at x = 0 side pointing to -x, bores on the +x axis, pitch apart.
function first_bore(a) = ceil(need / sin(a / 2) * 2) / 2;

module angle_block_2d(a) {
    h = a / 2;
    d2 = first_bore(a) + pitch;
    s = d2 + need;
    hull() {
        translate([tip_r / sin(h), 0]) circle(r = tip_r, $fn = 48);
        polygon([[s * cos(h), s * sin(h)], [s * cos(h), -s * sin(h)], [d2, 0]]);
        translate([d2, 0]) circle(r = need, $fn = 96);
    }
}

module angle_block(a) {
    d1 = first_bore(a);
    // centred on the bore pair, as in the STL
    translate([-(d1 + d1 + pitch) / 2, 0, 0]) difference() {
        linear_extrude(tool_h) angle_block_2d(a);
        for (x = [d1, d1 + pitch]) translate([x, 0, 0]) chamfered_hole(bore, tool_h, 0.3, 48);
    }
}

// ---------------------------------------------------------------- wall bars
module wall_bar(n) {
    L = pitch * (n - 1) + wall_w;
    difference() {
        linear_extrude(tool_h) hull() for (x = [-L / 2 + 0.8, L / 2 - 0.8], y = [-wall_w / 2 + 0.8, wall_w / 2 - 0.8])
            translate([x, y]) circle(r = 0.8, $fn = 24);
        for (k = [0 : n - 1]) translate([(k - (n - 1) / 2) * pitch, 0, 0]) chamfered_hole(bore, tool_h, 0.3, 48);
    }
}

function sum_to(v, i) = i <= 0 ? 0 : v[i - 1] + sum_to(v, i - 1);
function block_len(a) = first_bore(a) + pitch + need - (tip_r / sin(a / 2) - tip_r);
function bar_len(n) = pitch * (n - 1) + wall_w;

module tools() {
    lens = [for (a = angles) block_len(a)];
    for (i = [0 : len(angles) - 1])
        translate([sum_to(lens, i) + 5 * i + lens[i] / 2, 12, 0]) angle_block(angles[i]);
    bl = [for (n = wall_bars) bar_len(n)];
    for (i = [0 : len(wall_bars) - 1])
        translate([sum_to(bl, i) + 5 * i + bl[i] / 2, -6, 0]) wall_bar(wall_bars[i]);
}

if (part == "hex_plate") hex_plate();
else if (part == "rosette_plate") rosette_plate();
else if (part == "tools") tools();
else if (part == "angle_block") angle_block(one_angle);
else if (part == "wall_bar") wall_bar(one_wall);
else assert(false, str("unknown part: ", part));
