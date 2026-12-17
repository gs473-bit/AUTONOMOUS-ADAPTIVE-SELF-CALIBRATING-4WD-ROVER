# AETHER-X 01 | Rubble Scout R1

**Fit concept for controlled search-and-rescue exercises. Not print-ready or rated for collapsed structures, impact, dust ingress, fire, or water. Do not deploy in an actual collapse zone.**

## Design

The low faceted cowl gives AETHER a protective, armoured-car silhouette without putting rigid panels around the wheels. The removable roof hatch exposes the electronics bay. The chamfered front has a central camera opening and two light openings; side openings reserve space for sonar, and a rear window reserves access to the switch/stop and service connections. The replaceable underbody skid protects the layout in concept but consumes 3 mm of nominal underbody clearance: 12 mm Rev G becomes 9 mm at the lowest point in this geometry. Treat this as a tradeoff, not an improvement in obstacle-crossing.

| Item | R1 CAD envelope (mm) |
|---|---:|
| Cowl | 252 × 159 × 46 |
| Lift-off hatch | 185 × 95 × 3.5 |
| Skid | 240 × 142 × 3 |
| Rev G reference wheel base / track | 160 / 201 |
| Nominal wheel diameter | 80 |

## What was verified

Three closed, individually valid solids round-trip through STEP. Against the Rev G export, no occupied-volume overlap was found between the cowl/skid and the retained lower chassis, or between the cowl and the Rev G deck, motor clamps, and original motor placeholders. All three new solids clear the conservative wheel envelopes (|y| ≥ 82 mm, four Ø80 wheel swept bounding boxes); that is a nominal geometry check, not a physical test. The model's flat hatch and body are separated by a nominal 0.5 mm edge gap. Mounting holes, seals, captive hardware, removable inserts, actual connectors, and cable bends are not yet modeled. The STEP contains only the three new solids; the illustrated chassis and wheels are reference geometry, not supplied as new parts.

## Preserve functionality

Keep the Pi 4B direct motor-driver architecture and Uno ultrasonic architecture from the current report. The Uno fit reserve is a placeholder; verify the exact PCB, end connectors and wire bends before designing the tray. Preserve the camera/phone feed, ArUco mapping, localization, rerouting and no-route hold, independent wheel/encoder functions and self-calibration, and phone/FlySky manual override. Reserve unobstructed sightlines and verify camera and sonar fields after mounting; LiDAR remains a future option. Preserve Mecanum forward/reverse, strafe, yaw and diagonal motion on appropriate surfaces. Loose rubble is a separate, unproven requirement: measure wheel hang-up, roller fouling, slip, and clearance in a supervised mock-up, and assess a separate off-road mobility module if needed rather than silently dropping strafing.

## Next fit gate

Overlay the shell on the complete Rev G STEP with the previous upper shell and obsolete brackets suppressed. Fit actual Pi/Uno, camera, sonar modules, 60 RPM motors, battery/retention and stop hardware, including cable and tool access. Verify how the shell and skid bolt to retained datums without blocking a stop, sensor view, wheel removal or ventilation. Resolve the 9 mm clearance before committing to fabrication. Do not change the original Rev G files or enable power for this fit gate.

Source: `aether_rubble_scout.py` (CadQuery). Rebuild/export with `python aether_rubble_scout.py r1_output [path-to-RevG.step]`. Use the same Rev G export for its optional retained-component checks.
