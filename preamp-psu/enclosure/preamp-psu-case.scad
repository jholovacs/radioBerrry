// =============================================================================
// preamp-psu enclosure — Holovacs / KJ5SKJ
// =============================================================================
// Fits the Rev A 120 × 90 mm PCB (preamp-psu.kicad_pcb).
//
// Axes (component side up, matches KiCad board coords):
//   X: USB-C edge  →  opposite long edge
//   Y: ESP32 antenna edge  →  VIN / test-point edge
//   Z: up from case floor
//
// Panel I/O (chassis-wired to onboard screw terminals):
//   Left wall  (−X): USB-C mid-mount on the PCB (programming)
//   Front wall (+Y): Anderson Powerpole pair — shack 13.8 V VIN
//   Right wall (+X): 5.5 × 2.1 mm barrel jack — preamp VOUT
//
// Export:
//   openscad -o stl/base.stl -D 'part="base"' preamp-psu-case.scad
//   openscad -o stl/lid.stl  -D 'part="lid"'  preamp-psu-case.scad
// =============================================================================

/* [Export] */
part = "assembly"; // ["base", "lid", "assembly", "powerpole_clip"]

/* [Fit clearance] */
clearance = 0.35;
port_clearance = 0.6;

/* [Case shell] */
wall = 2.4;
floor_t = 2.4;
lid_t = 2.6;
corner_r = 4;
// Board edge → inner wall margins (keep lid corner bosses clear of H1–H4)
margin_left = 6.0;   // USB-C overhang + clearance past lid boss
margin_right = 10.0; // barrel jack body + dress
margin_front = 16.0; // Powerpole housing + leads to J1
margin_rear = 8.0;   // antenna keepout end — vented, clear of lid boss

/* [PCB] */
pcb_w = 120.0;
pcb_d = 90.0;
pcb_t = 1.6;
standoff_h = 6.0;
// Internal air above PCB top (C1/C8 ~10.5 mm + slack)
board_clear_z = 16.0;

/* [Mounting holes — board local coords] */
pcb_holes = [
    [4.0,   4.0],
    [116.0, 4.0],
    [4.0,   86.0],
    [116.0, 86.0]
];
standoff_od = 7.2;
standoff_id = 3.2; // M3 clearance through (use M3×8–10 into heatset or nut)

/* [USB-C — left wall, board J2 at (4, 20)] */
usb_cy = 20.0;          // board Y of connector centre
usb_z_above_pcb = 0.5;  // mid-mount straddles PCB
usb_cut_w = 10.0;       // along Y
usb_cut_h = 5.0;        // Z height of shell opening

/* [Powerpole pair — front wall, near J1] */
// Vertical red/black stack (Anderson PP15/30/45 same housing OD).
pp_cx = 18.0;           // board X of cutout centre (near J1 pads)
pp_z_above_pcb = 8.0;   // centre of stacked pair above PCB
pp_cut_w = 9.0;         // single housing width + clearance
pp_cut_h = 17.5;        // two housings stacked
pp_recess = 1.2;        // outer face recess for printed retainer clip
pp_clip_screw_d = 3.2;

/* [Barrel VOUT — right wall, near J3] */
barrel_cy = 68.0;       // board Y ≈ J3
barrel_z_above_pcb = 6.0;
barrel_d = 8.2;         // 5.5×2.1 panel jack major Ø

/* [Lid screws] */
lid_screw_d = 3.2;
lid_boss_id = 2.7;
use_heatset_inserts = false;
heatset_id = 4.0;
heatset_depth = 5.5;
boss_d = 8.2;

/* [Hidden] */
$fn = 64;
eps = 0.05;

// -----------------------------------------------------------------------------
// Derived geometry
// -----------------------------------------------------------------------------
inner_x = pcb_w + margin_left + margin_right;
inner_y = pcb_d + margin_rear + margin_front;
inner_z = standoff_h + pcb_t + board_clear_z;

outer_x = inner_x + 2 * wall;
outer_y = inner_y + 2 * wall;
outer_z = floor_t + inner_z;

pcb_ox = wall + margin_left;
pcb_oy = wall + margin_rear;
pcb_oz = floor_t + standoff_h;

boss_inset = wall + 3.6;
lid_bosses = [
    [boss_inset,              boss_inset],
    [outer_x - boss_inset,    boss_inset],
    [boss_inset,              outer_y - boss_inset],
    [outer_x - boss_inset,    outer_y - boss_inset]
];

echo(str("Outer XYZ mm: ", outer_x, " × ", outer_y, " × ", outer_z + lid_t));

// -----------------------------------------------------------------------------
// Helpers
// -----------------------------------------------------------------------------
module rounded_rect(size, r) {
    x = size[0]; y = size[1];
    rr = min(r, x / 2, y / 2);
    hull() {
        for (px = [rr, x - rr], py = [rr, y - rr])
            translate([px, py]) circle(r = rr);
    }
}

module rounded_box(size, r) {
    linear_extrude(height = size[2])
        rounded_rect([size[0], size[1]], r);
}

module shell_tub(outer, inner_h, t, r) {
    difference() {
        rounded_box(outer, r);
        translate([t, t, t])
            rounded_box([outer[0] - 2 * t, outer[1] - 2 * t, inner_h + eps], max(0.1, r - t));
    }
}

module slot_vent(w, h, bars = 4, bar = 1.2) {
    pitch = w / bars;
    for (i = [0 : bars - 1]) {
        translate([-w / 2 + pitch * (i + 0.5), 0, 0])
            cube([pitch - bar, h, wall + 2], center = true);
    }
}

module hex_grid(d, pitch, rows, cols) {
    for (row = [0 : rows - 1], col = [0 : cols - 1]) {
        odd = row % 2;
        translate([
            (col + 0.5 * odd) * pitch - (cols - 1) * pitch / 2,
            row * pitch * sin(60) - (rows - 1) * pitch * sin(60) / 2,
            0
        ])
            cylinder(d = d, h = lid_t + 2, center = true, $fn = 6);
    }
}

// -----------------------------------------------------------------------------
// Cutouts
// -----------------------------------------------------------------------------
module usb_c_cutout() {
    // Left wall; connector faces −X. Mid-mount straddles PCB thickness.
    translate([
        wall / 2,
        pcb_oy + usb_cy,
        pcb_oz + pcb_t / 2 + usb_z_above_pcb
    ])
        cube([wall + 4, usb_cut_w + port_clearance, usb_cut_h + port_clearance], center = true);
}

module powerpole_cutout() {
    // Front (+Y) wall — shack VIN
    translate([
        pcb_ox + pp_cx,
        outer_y - wall / 2,
        pcb_oz + pcb_t + pp_z_above_pcb
    ])
        cube([pp_cut_w + port_clearance, wall + 4, pp_cut_h + port_clearance], center = true);
}

module powerpole_outer_recess() {
    // Shallow face pocket so a retainer clip sits flush
    translate([
        pcb_ox + pp_cx,
        outer_y - pp_recess / 2 + eps,
        pcb_oz + pcb_t + pp_z_above_pcb
    ])
        cube([pp_cut_w + 6, pp_recess + eps, pp_cut_h + 6], center = true);
}

module barrel_cutout() {
    translate([
        outer_x - wall / 2,
        pcb_oy + barrel_cy,
        pcb_oz + pcb_t + barrel_z_above_pcb
    ])
        rotate([0, 90, 0])
            cylinder(d = barrel_d + port_clearance, h = wall + 4, center = true);
}

module intake_vents() {
    // Front flanks around Powerpole
    translate([pcb_ox + 50, outer_y - wall / 2, floor_t + 9])
        rotate([90, 0, 0])
            slot_vent(28, 10, bars = 4);
    translate([pcb_ox + 95, outer_y - wall / 2, floor_t + 9])
        rotate([90, 0, 0])
            slot_vent(18, 10, bars = 3);
    // Right wall below barrel
    translate([outer_x - wall / 2, pcb_oy + 30, floor_t + 10])
        rotate([90, 0, 90])
            slot_vent(24, 12, bars = 4);
    // Rear (antenna end) — light intake, keep copper-free zone airy
    translate([pcb_ox + pcb_w / 2, wall / 2, floor_t + 10])
        rotate([90, 0, 0])
            slot_vent(40, 10, bars = 5);
}

// -----------------------------------------------------------------------------
// Base internals
// -----------------------------------------------------------------------------
module pcb_standoffs() {
    for (h = pcb_holes) {
        translate([pcb_ox + h[0], pcb_oy + h[1], floor_t]) {
            difference() {
                union() {
                    cylinder(d = standoff_od, h = standoff_h);
                    cylinder(d1 = standoff_od + 2.0, d2 = standoff_od, h = 1.6);
                }
                translate([0, 0, -eps])
                    cylinder(d = standoff_id, h = standoff_h + 2 * eps);
            }
        }
    }
}

module lid_screw_bosses() {
    boss_h = min(12, inner_z - 1);
    id = use_heatset_inserts ? heatset_id : lid_boss_id;
    for (b = lid_bosses) {
        translate([b[0], b[1], floor_t]) {
            difference() {
                union() {
                    cylinder(d = boss_d, h = boss_h);
                    cylinder(d1 = boss_d + 2.5, d2 = boss_d, h = 2.0);
                }
                translate([0, 0, boss_h - (use_heatset_inserts ? heatset_depth : boss_h) - eps])
                    cylinder(d = id, h = (use_heatset_inserts ? heatset_depth : boss_h) + 2 * eps);
            }
        }
    }
}

module strain_relief_posts() {
    // Tie-wrap posts inside near Powerpole / barrel for pigtails to J1/J3
    for (p = [
        [pcb_ox + 30, outer_y - wall - 8],
        [outer_x - wall - 10, pcb_oy + barrel_cy - 12]
    ]) {
        translate([p[0], p[1], floor_t]) {
            difference() {
                cylinder(d = 6.0, h = 8.0);
                translate([0, 0, 3.5])
                    rotate([0, 90, 0])
                        cylinder(d = 3.2, h = 8, center = true);
            }
        }
    }
}

module floor_ribs() {
    translate([outer_x / 2, outer_y / 2, floor_t / 2])
        cube([outer_x - 2 * wall - 2, 2.0, floor_t], center = true);
    translate([outer_x / 2, outer_y / 2, floor_t / 2])
        cube([2.0, outer_y - 2 * wall - 2, floor_t], center = true);
}

module base() {
    difference() {
        union() {
            shell_tub([outer_x, outer_y, outer_z], inner_z, wall, corner_r);
            floor_ribs();
        }
        usb_c_cutout();
        powerpole_cutout();
        powerpole_outer_recess();
        barrel_cutout();
        intake_vents();
        // Counterbore from below for optional M3 PCB screws through floor
        for (h = pcb_holes) {
            translate([pcb_ox + h[0], pcb_oy + h[1], -eps]) {
                cylinder(d = 3.4, h = floor_t + standoff_h + 2 * eps);
                cylinder(d = 6.2, h = 1.8);
            }
        }
    }
    pcb_standoffs();
    lid_screw_bosses();
    strain_relief_posts();
}

// -----------------------------------------------------------------------------
// Lid
// -----------------------------------------------------------------------------
module lid_label() {
    // Embossed callsign — shallow positive so it prints clean on the top face
    translate([outer_x / 2, outer_y * 0.22, lid_t - 0.6])
        linear_extrude(height = 0.7)
            text("KJ5SKJ", size = 7, halign = "center", valign = "center",
                 font = "Arial:style=Bold");
    translate([outer_x / 2, outer_y * 0.22 - 9, lid_t - 0.6])
        linear_extrude(height = 0.7)
            text("preamp-psu", size = 4, halign = "center", valign = "center",
                 font = "Arial");
}

module lid() {
    difference() {
        union() {
            rounded_box([outer_x, outer_y, lid_t], corner_r);
            // Lip seats into base
            translate([wall + clearance, wall + clearance, -2.0])
                rounded_box([
                    outer_x - 2 * wall - 2 * clearance,
                    outer_y - 2 * wall - 2 * clearance,
                    2.0 + eps
                ], max(0.1, corner_r - wall));
            lid_label();
        }
        // Hex vents — keep rear (antenna) end lighter / more open
        translate([outer_x / 2, outer_y * 0.58, lid_t / 2])
            hex_grid(d = 5.2, pitch = 7.2, rows = 7, cols = 11);
        // Screw holes
        for (b = lid_bosses) {
            translate([b[0], b[1], -3])
                cylinder(d = lid_screw_d, h = lid_t + 6);
            translate([b[0], b[1], lid_t - 1.4])
                cylinder(d = 6.2, h = 2);
        }
        // Clearance for USB / Powerpole / barrel sticking near walls
        translate([wall / 2, pcb_oy + usb_cy, -1])
            cube([6, usb_cut_w + 4, 6], center = true);
    }
}

// -----------------------------------------------------------------------------
// Optional Powerpole retainer clip (print 1, screws into front recess)
// -----------------------------------------------------------------------------
module powerpole_clip() {
    cw = pp_cut_w + 5.5;
    ch = pp_cut_h + 5.5;
    ct = 2.0;
    difference() {
        cube([cw, ct, ch], center = true);
        // Window for the housings
        cube([pp_cut_w + 0.4, ct + 2, pp_cut_h + 0.4], center = true);
        // Screw slots left/right
        for (sx = [-1, 1])
            translate([sx * (cw / 2 - 2.2), 0, 0])
                rotate([90, 0, 0])
                    cylinder(d = pp_clip_screw_d, h = ct + 2, center = true);
    }
}

// -----------------------------------------------------------------------------
// Ghost PCB (assembly preview only)
// -----------------------------------------------------------------------------
module pcb_ghost() {
    color("ForestGreen", 0.55)
        translate([pcb_ox, pcb_oy, pcb_oz])
            cube([pcb_w, pcb_d, pcb_t]);
    // USB stub
    color("Silver", 0.8)
        translate([pcb_ox - 3.5, pcb_oy + usb_cy - 4.5, pcb_oz - 1.5])
            cube([8, 9, 5]);
}

module assembly() {
    base();
    translate([0, 0, outer_z + 0.5])
        lid();
    pcb_ghost();
}

// -----------------------------------------------------------------------------
if (part == "base")
    base();
else if (part == "lid")
    lid();
else if (part == "powerpole_clip")
    powerpole_clip();
else
    assembly();
