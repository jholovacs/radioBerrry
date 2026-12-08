// =============================================================================
// Radioberry enclosure for Raspberry Pi 4B + Radioberry HAT + Preamp board
// =============================================================================
// Parametric, FDM-friendly case with:
//   - All Pi 4B ports exposed (USB-C, micro-HDMI x2, A/V, Ethernet, USB, SD)
//   - Preamp ANT SMA access (lid hole over the board jack + optional bulkhead)
//   - Panel cutout for 8.4 VDC preamp feed (5.5 x 2.1 mm barrel jack)
//   - Optional MIC/PTT jack cutout on the rear wall
//   - 50 mm exhaust fan mount in the lid (40 mm hole pattern)
//   - Intake vents for cross-flow cooling
//
// Units: millimetres
//
// Export:
//   openscad -o stl/base.stl -D 'part="base"' radioberry-case.scad
//   openscad -o stl/lid.stl  -D 'part="lid"'  radioberry-case.scad
//   openscad -o stl/preview.stl -D 'part="assembly"' radioberry-case.scad
//
// Orientation (component side up, matching Raspberry Pi mechanical drawing):
//   X: SD-card end → Ethernet/USB end (0 → 85 on the Pi PCB)
//   Y: power/HDMI edge → GPIO edge (0 → 56 on the Pi PCB)
//   Z: up from case floor
// =============================================================================

/* [Export] */
part = "assembly"; // ["base", "lid", "assembly"]

/* [Fit clearance] */
clearance = 0.35;          // general printer clearance for mating parts
port_clearance = 0.6;      // extra around connector openings

/* [Case shell] */
wall = 2.4;
floor_t = 2.4;
lid_t = 2.6;
corner_r = 4;
// Extra room beyond the Pi PCB outline. Margins must clear the lid-screw
 // bosses (see boss_inset) so the towers do not hit the Pi corners.
 // USB/Eth overhang ~3 mm is handled by the right-wall cutouts.
side_clear = 9.0;
front_clear = 9.0;         // power / HDMI edge
rear_extra = 14.0;         // GPIO edge — DC jack + cable dress
right_extra = 9.0;         // Ethernet/USB edge

/* [Internal height / stack] */
// From top of Pi PCB to underside of lid. Sized for:
//   GPIO/Radioberry ~10 + Radioberry body ~12 + 11 mm standoffs + preamp ~16
//   + airflow under the fan. Tighten after test-fitting your stack.
stack_clearance_z = 58;
pi_standoff_h = 4.0;       // boss height under Pi (air + SD lip clearance)
pi_pcb_t = 1.5;

/* [Fan — 50 x 50 mm] */
fan_size = 50;
fan_hole_pitch = 40;       // standard 50 mm fan mounting pitch
fan_screw_d = 3.4;         // clearance for M3
fan_bore_d = 47;           // airflow opening
fan_recess = 1.2;          // shallow recess so the fan seats square
// Fan centre over the Radioberry / preamp (left-centre of the Pi cavity)
fan_cx_from_pi = 36;
fan_cy_from_pi = 34;

/* [Preamp 8.4 V panel jack] */
// Chassis 5.5 x 2.1 mm barrel jack (panel mount) on the rear (GPIO) wall.
 // Open-source preamp barrel sits near Pi X≈54, Y≈45; AURSINC pigtail boards
 // can use the same hole as a cable exit / strain-relief.
dc_jack_d = 8.2;
dc_jack_x_from_pi = 54.0;
dc_jack_z_above_pcb = 18.0;

/* [Preamp ANT SMA] */
// Edge-mount ANT on the preamp (open-source layout ≈ Pi X=60.5, Y=23).
 // The jack does not reach the Ethernet-end wall (~20 mm short), so the lid
 // gets a direct-access hole over the connector. An optional bulkhead hole on
 // the rear wall lets you run a short SMA jumper for a cleaner cable exit.
ant_x_from_pi = 60.5;
ant_y_from_pi = 23.0;
ant_z_above_pcb = 34.0;    // tune after measuring your stacked SMA centre
ant_lid_hole_d = 12.0;     // lid access over board SMA (finger + connector)
include_ant_bulkhead = true;
ant_bulkhead_d = 6.7;      // SMA female bulkhead thread (~1/4-36)
ant_bulkhead_x_from_pi = 72.0;
ant_bulkhead_z_above_pcb = 28.0;

/* [Optional MIC / PTT 3.5 mm on preamp] */
include_mic_cutout = true;
mic_d = 8.2;
mic_x_from_pi = 20.0;
mic_z_above_pcb = 30.0;

/* [Lid screws] */
lid_screw_d = 3.2;         // M3 clearance through lid
lid_boss_id = 2.7;         // pilot for M3 self-tap OR heat-set insert ID
use_heatset_inserts = false;
heatset_id = 4.0;          // M3 short heat-set insert bore
heatset_depth = 5.5;

/* [Hidden] */
$fn = 64;
eps = 0.05;

// -----------------------------------------------------------------------------
// Derived geometry
// -----------------------------------------------------------------------------
pi_w = 85.0;               // X
pi_d = 56.0;               // Y

inner_x = pi_w + side_clear + right_extra;
inner_y = pi_d + front_clear + rear_extra;
inner_z = pi_standoff_h + pi_pcb_t + stack_clearance_z;

outer_x = inner_x + 2 * wall;
outer_y = inner_y + 2 * wall;
outer_z = floor_t + inner_z;           // base tub height (lid sits on top)

// Pi PCB origin inside the case cavity
pi_ox = wall + side_clear;
pi_oy = wall + front_clear;
pi_oz = floor_t + pi_standoff_h;       // top of standoff = underside of PCB

pi_holes = [
    [3.5,  3.5],
    [61.5, 3.5],
    [3.5,  52.5],
    [61.5, 52.5]
];

// Keep bosses in the perimeter margin, clear of the Pi PCB by ≥1 mm.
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
// Port cutouts (case coordinates)
// -----------------------------------------------------------------------------
module pi_front_ports() {
    z0 = pi_oz + pi_pcb_t;
    // USB-C
    translate([pi_ox + 11.2, wall / 2, z0 + 1.6])
        cube([9.5 + port_clearance, wall + 4, 4.0 + port_clearance], center = true);
    // micro-HDMI 0 / 1
    for (cx = [26.0, 39.5])
        translate([pi_ox + cx, wall / 2, z0 + 1.8])
            cube([8.2 + port_clearance, wall + 4, 4.0 + port_clearance], center = true);
    // A/V 3.5 mm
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
    z0 = pi_oz - 0.8;
    translate([wall / 2, pi_oy + 28.0, z0 + 1.0])
        cube([wall + 4, 14.0 + port_clearance, 3.2 + port_clearance], center = true);
}

module dc_jack_cutout() {
    // Rear wall (GPIO side)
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

module ant_bulkhead_cutout() {
    if (include_ant_bulkhead)
        translate([
            pi_ox + ant_bulkhead_x_from_pi,
            outer_y - wall / 2,
            pi_oz + pi_pcb_t + ant_bulkhead_z_above_pcb
        ])
            rotate([90, 0, 0])
                cylinder(d = ant_bulkhead_d + port_clearance, h = wall + 4, center = true);
}

module intake_vents() {
    // Front wall, below the port row
    translate([outer_x / 2, wall / 2, floor_t + 7])
        rotate([90, 0, 0])
            slot_vent(36, 8, bars = 5);
    // Left wall (SD side), mid-height
    translate([wall / 2, outer_y / 2, floor_t + inner_z * 0.45])
        rotate([90, 0, 90])
            slot_vent(28, 16, bars = 4);
    // Rear wall, away from DC jack / bulkhead
    translate([pi_ox + 12, outer_y - wall / 2, floor_t + 10])
        rotate([90, 0, 0])
            slot_vent(16, 10, bars = 3);
}

// -----------------------------------------------------------------------------
// Base
// -----------------------------------------------------------------------------
module pi_standoffs() {
    boss_d = 6.4;
    hole_d = 2.45;         // M2.5 self-tap / machine screw pilot
    for (h = pi_holes) {
        translate([pi_ox + h[0], pi_oy + h[1], floor_t]) {
            difference() {
                cylinder(d = boss_d, h = pi_standoff_h);
                translate([0, 0, -eps])
                    cylinder(d = hole_d, h = pi_standoff_h + 2 * eps);
            }
        }
    }
}

module lid_screw_bosses() {
    boss_h = min(10, inner_z - 1);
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

module base() {
    difference() {
        union() {
            shell_tub([outer_x, outer_y, outer_z], inner_z, wall, corner_r);
            // Light floor ribs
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
        ant_bulkhead_cutout();
        intake_vents();

        // Lid registration recess
        translate([wall / 2, wall / 2, outer_z - 1.2])
            rounded_box([outer_x - wall, outer_y - wall, 1.4], corner_r - wall / 2);

        // Rubber foot wells
        for (fx = [8, outer_x - 8], fy = [8, outer_y - 8])
            translate([fx, fy, -eps])
                cylinder(d = 10.5, h = 1.0);
    }

    pi_standoffs();
    lid_screw_bosses();
}

// -----------------------------------------------------------------------------
// Lid + fan
// -----------------------------------------------------------------------------
module fan_sector_ring(r_inner, r_outer, a0, a1, h) {
    // Annular pie slice — cuts airflow between spokes while leaving the hub
    steps = max(4, floor((a1 - a0) / 6));
    outer = [for (i = [0 : steps])
        [r_outer * cos(a0 + (a1 - a0) * i / steps),
         r_outer * sin(a0 + (a1 - a0) * i / steps)]];
    inner = [for (i = [steps : -1 : 0])
        [r_inner * cos(a0 + (a1 - a0) * i / steps),
         r_inner * sin(a0 + (a1 - a0) * i / steps)]];
    linear_extrude(height = h)
        polygon(concat(outer, inner));
}

module lid() {
    cx = pi_ox + fan_cx_from_pi;
    cy = pi_oy + fan_cy_from_pi;
    spoke_half = 3.5;          // angular half-width of each spoke (degrees)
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

        // Eight airflow sectors leave four diametric spokes + solid hub
        translate([cx, cy, -eps]) {
            for (a = [0, 45, 90, 135, 180, 225, 270, 315])
                fan_sector_ring(hub_r, fan_bore_d / 2, a + spoke_half, a + 45 - spoke_half, lid_t + 2 * eps);
        }

        // Fan screw holes + outer recess for the 50 mm frame
        translate([cx, cy, 0]) {
            for (a = [0, 90, 180, 270])
                rotate([0, 0, a])
                    translate([fan_hole_pitch / 2, fan_hole_pitch / 2, -eps])
                        cylinder(d = fan_screw_d, h = lid_t + 2 * eps);
            // Recess only outside the bore so spokes keep full thickness
            difference() {
                translate([0, 0, lid_t - fan_recess])
                    cube([fan_size + clearance, fan_size + clearance, fan_recess + eps], center = true);
                translate([0, 0, lid_t - fan_recess - eps])
                    cylinder(d = fan_bore_d - 1, h = fan_recess + 2 * eps);
            }
        }

        // Direct ANT SMA access through the lid (board jack is under here)
        translate([pi_ox + ant_x_from_pi, pi_oy + ant_y_from_pi, lid_t / 2])
            cylinder(d = ant_lid_hole_d + port_clearance, h = lid_t + 2, center = true);

        // Extra hex vents opposite the fan (shelf-friendly intake)
        translate([pi_ox + 70, pi_oy + 14, lid_t / 2])
            hex_grid(d = 4.2, pitch = 6.2, rows = 3, cols = 3);
    }
}

// -----------------------------------------------------------------------------
// Ghost stack (assembly preview)
// -----------------------------------------------------------------------------
module ghost_stack() {
    color([0.2, 0.55, 0.25, 0.35])
        translate([pi_ox, pi_oy, pi_oz])
            cube([pi_w, pi_d, pi_pcb_t]);
    color([0.15, 0.35, 0.7, 0.35])
        translate([pi_ox, pi_oy, pi_oz + pi_pcb_t + 9])
            cube([65, 56, 1.6]);
    color([0.7, 0.25, 0.15, 0.35])
        translate([pi_ox, pi_oy, pi_oz + pi_pcb_t + 9 + 1.6 + 11])
            cube([65, 56, 1.6]);
    // Board ANT ghost
    color([0.9, 0.8, 0.2, 0.6])
        translate([pi_ox + ant_x_from_pi, pi_oy + ant_y_from_pi, pi_oz + pi_pcb_t + ant_z_above_pcb])
            rotate([0, 90, 0])
                cylinder(d = 6.5, h = 10, center = true);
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

    echo("=== Radioberry case dimensions ===");
    echo(str("Outer: ", outer_x, " x ", outer_y, " x ", outer_z + lid_t, " mm"));
    echo(str("Inner cavity height: ", inner_z, " mm"));
    echo(str("Pi origin: ", pi_ox, ", ", pi_oy, ", PCB underside Z=", pi_oz));
}
