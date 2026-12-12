// =============================================================================
// Radioberry enclosure — AURSINC Pi 4B + Radioberry HAT + Preamp V2
// =============================================================================
// Layout (component side up, Pi mechanical-drawing axes):
//   X: SD / RF-jumper bay  →  Ethernet / USB / ANT out
//   Y: power + HDMI edge   →  GPIO edge
//   Z: up from case floor
//
// AURSINC stack notes this model is built around:
//   - Radioberry RX/TX SMAs face the SD-card end (opposite Ethernet).
//   - Short SMA jumpers between Radioberry and preamp stay INSIDE the case;
//     they need ~50 mm of free bay on that end — not wall cutouts.
//   - Preamp ANT faces the Ethernet/USB end but is recessed — the HAT/preamp
//     does not reach the Pi USB/Eth shells — so the Ethernet-end wall needs a
//     ≥10 mm access hole so a cable can reach the board SMA.
//   - 8.4 VDC preamp feed is a single rear-wall (GPIO-side) panel jack /
//     pigtail exit. No SDR-port holes on that wall.
//
// Export:
//   openscad -o stl/base.stl -D 'part="base"' radioberry-case.scad
//   openscad -o stl/lid.stl  -D 'part="lid"'  radioberry-case.scad
// =============================================================================

/* [Export] */
part = "assembly"; // ["base", "lid", "assembly"]

/* [Fit clearance] */
clearance = 0.35;
port_clearance = 0.6;

/* [Case shell] */
wall = 2.4;
floor_t = 2.4;
lid_t = 2.6;
corner_r = 4;
// Left bay holds the Radioberry↔preamp RX/TX SMA jumpers (internal only).
rf_jumper_bay = 50.0;      // ~5 cm as measured on the AURSINC loom
front_clear = 9.0;         // power / HDMI edge (also clears lid bosses)
rear_extra = 12.0;         // GPIO edge — 8.4 V jack body + dress
right_extra = 9.0;         // Ethernet/USB edge (connectors overhang ~3 mm)
side_clear = rf_jumper_bay; // alias used below

/* [Internal height / stack] */
stack_clearance_z = 58;
pi_standoff_h = 4.0;
pi_pcb_t = 1.5;

/* [Fan — 50 x 50 mm] */
fan_size = 50;
fan_hole_pitch = 40;
fan_screw_d = 3.4;
fan_bore_d = 47;
fan_recess = 1.2;
// Bias fan over the Radioberry / preamp (not the empty RF bay)
fan_cx_from_pi = 36;
fan_cy_from_pi = 34;

/* [Preamp 8.4 V — rear / GPIO wall only] */
dc_jack_d = 8.2;
dc_jack_x_from_pi = 42.0;  // mid-stack; clear of lid boss
dc_jack_z_above_pcb = 22.0;

/* [Preamp ANT — Ethernet / USB end wall] */
// Board ANT is on the Ethernet side of the preamp but recessed (~HAT ends
 // near Pi X=65, short of the USB/Eth shells). Keep wall geometry; open a
 // ≥10 mm hole so a cable/connector can reach the recessed SMA.
ant_y_from_pi = 23.0;      // along the Ethernet-end wall
ant_z_above_pcb = 34.0;    // stacked SMA centre — measure and tweak
ant_access_d = 12.0;       // ≥10 mm wide; default 12 mm for connector clearance
include_mic_cutout = false; // AURSINC MIC jack — enable if you use it
mic_d = 8.2;
mic_x_from_pi = 20.0;
mic_z_above_pcb = 30.0;

/* [Lid screws] */
lid_screw_d = 3.2;
lid_boss_id = 2.7;
use_heatset_inserts = false;
heatset_id = 4.0;
heatset_depth = 5.5;

/* [Hidden] */
$fn = 64;
eps = 0.05;

// -----------------------------------------------------------------------------
// Derived geometry
// -----------------------------------------------------------------------------
pi_w = 85.0;
pi_d = 56.0;

inner_x = pi_w + side_clear + right_extra;
inner_y = pi_d + front_clear + rear_extra;
inner_z = pi_standoff_h + pi_pcb_t + stack_clearance_z;

outer_x = inner_x + 2 * wall;
outer_y = inner_y + 2 * wall;
outer_z = floor_t + inner_z;

pi_ox = wall + side_clear;
pi_oy = wall + front_clear;
pi_oz = floor_t + pi_standoff_h;

pi_holes = [
    [3.5,  3.5],
    [61.5, 3.5],
    [3.5,  52.5],
    [61.5, 52.5]
];

boss_d = 8.2;
boss_inset = wall + 3.6;
lid_bosses = [
    [boss_inset,              boss_inset],
    [outer_x - boss_inset,    boss_inset],
    [boss_inset,              outer_y - boss_inset],
    [outer_x - boss_inset,    outer_y - boss_inset]
];

function boss_clears_pi() =
    (boss_inset + boss_d / 2 + 1.0) <= (wall + min(side_clear, front_clear));
assert(boss_clears_pi(), "Increase side/front clearances — lid bosses hit the Pi");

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

module counterbored_hole(d, cb_d, cb_h, through_h) {
    union() {
        cylinder(d = d, h = through_h + eps);
        translate([0, 0, through_h - cb_h])
            cylinder(d = cb_d, h = cb_h + eps);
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
// Port cutouts
// -----------------------------------------------------------------------------
module pi_front_ports() {
    z0 = pi_oz + pi_pcb_t;
    translate([pi_ox + 11.2, wall / 2, z0 + 1.6])
        cube([9.5 + port_clearance, wall + 4, 4.0 + port_clearance], center = true);
    for (cx = [26.0, 39.5])
        translate([pi_ox + cx, wall / 2, z0 + 1.8])
            cube([8.2 + port_clearance, wall + 4, 4.0 + port_clearance], center = true);
    translate([pi_ox + 54.0, wall / 2, z0 + 3.0])
        rotate([90, 0, 0])
            cylinder(d = 7.2 + port_clearance, h = wall + 4, center = true);
}

module pi_right_ports() {
    z0 = pi_oz + pi_pcb_t;
    xwall = outer_x - wall / 2;
    for (cy = [9.0, 27.0])
        translate([xwall, pi_oy + cy, z0 + 8.0])
            cube([wall + 4, 15.2 + port_clearance, 16.5 + port_clearance], center = true);
    translate([xwall, pi_oy + 45.75, z0 + 7.0])
        cube([wall + 4, 16.5 + port_clearance, 14.5 + port_clearance], center = true);
}

module pi_sd_cutout() {
    // Card is best swapped with the lid off (deep RF bay). Keep a wall slot
    // aligned with the slot for visibility / emergency access.
    z0 = pi_oz - 0.8;
    translate([wall / 2, pi_oy + 28.0, z0 + 1.0])
        cube([wall + 4, 14.0 + port_clearance, 3.2 + port_clearance], center = true);
}

module dc_jack_cutout() {
    // Single service hole on the GPIO / rear wall — 8.4 V only
    translate([
        pi_ox + dc_jack_x_from_pi,
        outer_y - wall / 2,
        pi_oz + pi_pcb_t + dc_jack_z_above_pcb
    ])
        rotate([90, 0, 0])
            cylinder(d = dc_jack_d + port_clearance, h = wall + 4, center = true);
}

module mic_cutout() {
    if (include_mic_cutout)
        translate([
            pi_ox + mic_x_from_pi,
            outer_y - wall / 2,
            pi_oz + pi_pcb_t + mic_z_above_pcb
        ])
            rotate([90, 0, 0])
                cylinder(d = mic_d + port_clearance, h = wall + 4, center = true);
}

module ant_access_cutout() {
    // Ethernet-end wall, above RJ45 / USB — large enough to reach recessed ANT
    assert(ant_access_d >= 10, "ANT access hole must be at least 10 mm wide");
    translate([
        outer_x - wall / 2,
        pi_oy + ant_y_from_pi,
        pi_oz + pi_pcb_t + ant_z_above_pcb
    ])
        rotate([0, 90, 0])
            cylinder(d = ant_access_d + port_clearance, h = wall + 4, center = true);
}

module intake_vents() {
    // Front, under the Pi port row
    translate([pi_ox + pi_w / 2, wall / 2, floor_t + 7])
        rotate([90, 0, 0])
            slot_vent(36, 8, bars = 5);
    // RF-jumper bay wall (left) — cool air into the bay / stack
    translate([wall / 2, outer_y / 2, floor_t + inner_z * 0.42])
        rotate([90, 0, 90])
            slot_vent(32, 18, bars = 5);
    // Rear flanks around the DC jack
    translate([pi_ox + 12, outer_y - wall / 2, floor_t + 10])
        rotate([90, 0, 0])
            slot_vent(14, 10, bars = 3);
}

// -----------------------------------------------------------------------------
// Base
// -----------------------------------------------------------------------------
module pi_standoffs() {
    standoff_d = 6.4;
    hole_d = 2.45;
    for (h = pi_holes) {
        translate([pi_ox + h[0], pi_oy + h[1], floor_t]) {
            difference() {
                cylinder(d = standoff_d, h = pi_standoff_h);
                translate([0, 0, -eps])
                    cylinder(d = hole_d, h = pi_standoff_h + 2 * eps);
            }
        }
    }
}

module lid_screw_bosses() {
    // Full-height posts: tops meet the lid so M3 screws have something to bite.
    // Earlier builds only raised ~10 mm stubs from the floor — useless at the rim.
    boss_h = inner_z;
    pilot_depth = use_heatset_inserts ? heatset_depth : 14;
    id = use_heatset_inserts ? heatset_id : lid_boss_id;
    brace_t = 2.0;
    for (b = lid_bosses) {
        bx = b[0];
        by = b[1];
        // Distances from boss centre to inner faces of the nearest walls
        to_left = bx - wall;
        to_right = outer_x - wall - bx;
        to_front = by - wall;
        to_back = outer_y - wall - by;
        translate([bx, by, floor_t]) {
            difference() {
                union() {
                    cylinder(d = boss_d, h = boss_h);
                    cylinder(d1 = boss_d + 3.0, d2 = boss_d, h = 3.0);
                    // Ribs tying each corner post to the two nearest walls
                    if (to_left <= to_right)
                        translate([-to_left, -brace_t / 2, 0])
                            cube([to_left, brace_t, boss_h]);
                    else
                        translate([0, -brace_t / 2, 0])
                            cube([to_right, brace_t, boss_h]);
                    if (to_front <= to_back)
                        translate([-brace_t / 2, -to_front, 0])
                            cube([brace_t, to_front, boss_h]);
                    else
                        translate([-brace_t / 2, 0, 0])
                            cube([brace_t, to_back, boss_h]);
                }
                // Pilot / insert only in the top — leave the column mostly solid
                translate([0, 0, boss_h - pilot_depth - eps])
                    cylinder(d = id, h = pilot_depth + 2 * eps);
                // Lead-in chamfer at the rim for the screw tip
                translate([0, 0, boss_h - 1.2])
                    cylinder(d1 = id, d2 = id + 1.6, h = 1.2 + eps);
            }
        }
    }
}

module rf_bay_label_ridge() {
    // Subtle floor ridge marking the RF jumper bay vs Pi footprint
    translate([wall + 1, pi_oy + 4, floor_t])
        cube([side_clear - 2, 1.2, 0.6]);
}

module base() {
    difference() {
        union() {
            shell_tub([outer_x, outer_y, outer_z], inner_z, wall, corner_r);
            translate([outer_x / 2, outer_y / 2, floor_t / 2])
                cube([outer_x - 2 * wall - 2, 2.0, floor_t], center = true);
            translate([outer_x / 2, outer_y / 2, floor_t / 2])
                cube([2.0, outer_y - 2 * wall - 2, floor_t], center = true);
        }

        pi_front_ports();
        pi_right_ports();
        pi_sd_cutout();
        dc_jack_cutout();
        mic_cutout();
        ant_access_cutout();
        intake_vents();

        translate([wall / 2, wall / 2, outer_z - 1.2])
            rounded_box([outer_x - wall, outer_y - wall, 1.4], corner_r - wall / 2);

        for (fx = [8, outer_x - 8], fy = [8, outer_y - 8])
            translate([fx, fy, -eps])
                cylinder(d = 10.5, h = 1.0);
    }

    pi_standoffs();
    lid_screw_bosses();
    rf_bay_label_ridge();
}

// -----------------------------------------------------------------------------
// Lid + fan
// -----------------------------------------------------------------------------
module fan_sector_ring(r_inner, r_outer, a0, a1, h) {
    steps = max(4, floor((a1 - a0) / 6));
    outer_pts = [for (i = [0 : steps])
        [r_outer * cos(a0 + (a1 - a0) * i / steps),
         r_outer * sin(a0 + (a1 - a0) * i / steps)]];
    inner_pts = [for (i = [steps : -1 : 0])
        [r_inner * cos(a0 + (a1 - a0) * i / steps),
         r_inner * sin(a0 + (a1 - a0) * i / steps)]];
    linear_extrude(height = h)
        polygon(concat(outer_pts, inner_pts));
}

module lid() {
    cx = pi_ox + fan_cx_from_pi;
    cy = pi_oy + fan_cy_from_pi;
    spoke_half = 3.5;
    hub_r = 5.0;

    difference() {
        union() {
            rounded_box([outer_x, outer_y, lid_t], corner_r);
            translate([wall / 2 + clearance / 2, wall / 2 + clearance / 2, -1.1])
                rounded_box([
                    outer_x - wall - clearance,
                    outer_y - wall - clearance,
                    1.1
                ], max(0.1, corner_r - wall / 2));
        }

        for (b = lid_bosses)
            translate([b[0], b[1], -eps])
                counterbored_hole(lid_screw_d, 6.2, 1.4, lid_t + 1.2);

        translate([cx, cy, -eps]) {
            for (a = [0, 45, 90, 135, 180, 225, 270, 315])
                fan_sector_ring(hub_r, fan_bore_d / 2, a + spoke_half, a + 45 - spoke_half, lid_t + 2 * eps);
        }

        translate([cx, cy, 0]) {
            for (a = [0, 90, 180, 270])
                rotate([0, 0, a])
                    translate([fan_hole_pitch / 2, fan_hole_pitch / 2, -eps])
                        cylinder(d = fan_screw_d, h = lid_t + 2 * eps);
            difference() {
                translate([0, 0, lid_t - fan_recess])
                    cube([fan_size + clearance, fan_size + clearance, fan_recess + eps], center = true);
                translate([0, 0, lid_t - fan_recess - eps])
                    cylinder(d = fan_bore_d - 1, h = fan_recess + 2 * eps);
            }
        }

        // Hex vents over the RF jumper bay (extra exhaust / intake)
        translate([wall + side_clear / 2, pi_oy + pi_d / 2, lid_t / 2])
            hex_grid(d = 4.5, pitch = 6.5, rows = 4, cols = 4);

        // Small hex field near Ethernet end
        translate([pi_ox + 72, pi_oy + 14, lid_t / 2])
            hex_grid(d = 4.2, pitch = 6.2, rows = 3, cols = 2);
    }
}

// -----------------------------------------------------------------------------
// Ghost stack (assembly preview)
// -----------------------------------------------------------------------------
module ghost_stack() {
    color([0.2, 0.55, 0.25, 0.35])
        translate([pi_ox, pi_oy, pi_oz])
            cube([pi_w, pi_d, pi_pcb_t]);
    // Radioberry + preamp (HAT is shorter than the Pi toward Ethernet)
    color([0.15, 0.35, 0.7, 0.35])
        translate([pi_ox, pi_oy, pi_oz + pi_pcb_t + 9])
            cube([65, 56, 1.6]);
    color([0.7, 0.25, 0.15, 0.35])
        translate([pi_ox, pi_oy, pi_oz + pi_pcb_t + 9 + 1.6 + 11])
            cube([65, 56, 1.6]);
    // Internal RX/TX jumper loom in the left bay (stays inside)
    color([0.2, 0.2, 0.2, 0.45])
        translate([wall + 6, pi_oy + 18, pi_oz + pi_pcb_t + 18])
            cube([side_clear - 10, 20, 8]);
    // Recessed board ANT + cable path out the ≥10 mm Ethernet-wall hole
    color([0.9, 0.8, 0.2, 0.7])
        translate([pi_ox + 60.5, pi_oy + ant_y_from_pi, pi_oz + pi_pcb_t + ant_z_above_pcb])
            rotate([0, 90, 0])
                cylinder(d = 6.5, h = 8, center = true);
    color([0.85, 0.75, 0.15, 0.5])
        translate([pi_ox + 64, pi_oy + ant_y_from_pi - ant_access_d / 2,
                   pi_oz + pi_pcb_t + ant_z_above_pcb - ant_access_d / 2])
            cube([outer_x - wall - (pi_ox + 64), ant_access_d, ant_access_d]);
    color([0.1, 0.1, 0.1, 0.4])
        translate([
            pi_ox + fan_cx_from_pi - fan_size / 2,
            pi_oy + fan_cy_from_pi - fan_size / 2,
            outer_z + lid_t
        ])
            cube([fan_size, fan_size, 10]);
}

// -----------------------------------------------------------------------------
// Output select
// -----------------------------------------------------------------------------
if (part == "base") {
    base();
} else if (part == "lid") {
    lid();
} else {
    base();
    translate([0, 0, outer_z + 0.2])
        color([0.85, 0.85, 0.9, 0.92])
            lid();
    ghost_stack();

    echo("=== Radioberry case (AURSINC) ===");
    echo(str("Outer: ", outer_x, " x ", outer_y, " x ", outer_z + lid_t, " mm"));
    echo(str("RF jumper bay (left): ", side_clear, " mm"));
    echo(str("Inner cavity height: ", inner_z, " mm"));
    echo(str("Pi origin: ", pi_ox, ", ", pi_oy, ", PCB underside Z=", pi_oz));
    echo(str("ANT access Ø", ant_access_d, " mm on Ethernet wall at Y=",
             pi_oy + ant_y_from_pi, " Z=", pi_oz + pi_pcb_t + ant_z_above_pcb));
}
