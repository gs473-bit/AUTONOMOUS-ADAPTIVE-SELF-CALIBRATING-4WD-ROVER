# AETHER-X 01 — Raspberry Pi + Arduino Uno rebuild

State: **team-reported architecture, proposed implementation, no current hardware sign-off**.
The December ECE357 report assigns drive commands to the Raspberry Pi 4B and
ultrasonic acquisition to the Arduino Uno; it removes the Nucleo. ESP and
Nucleo files remain reproducible references for older configurations. The
existing default configuration, services and safety interlocks are unchanged.

| Interface | Proposed ownership | Gate before use |
| --- | --- | --- |
| Camera, IMU, UI, maps and navigation | Pi 4B | Verify actual hardware, drivers and baseline data |
| Four HC-SR04 range channels | Uno; channel order 0–3 | Confirm actual count, location, supply, wiring and crosstalk |
| Pi ↔ Uno range transport | USB serial, 115200, Uno-to-Pi telemetry only | Confirm Uno model, port/reset behavior and stale handling; no 5 V signals into Pi GPIO |
| Four motor-driver commands | Pi-owned control; hardware path unverified | No enable/PWM pin assignment or actuation in this phase; verify drivers and independent safe stop |
| Wheel feedback, current/fault sensing and radio override | Not yet assigned | Resolve explicit ownership and demonstrate equivalent capabilities or safe stop |
| Motor power and emergency stop | Independent hardware | Verify power cut, safe defaults and a watchdog independent of a frozen Pi before any motion |

## Phase 1: no motor power; Uno sonar only

Build the default reference with `pio run -d firmware/uno-sonar` (Arduino Uno
Rev3/ATmega328P reference; confirm exact board first). The default build starts
USB serial and reports `configured:false`; no sonar pins are initialized.
A separate local build profile may provide all eight reviewed TRIG/ECHO pin
defines. D0/D1 and duplicate/out-of-range pins are rejected. Do not infer pin
assignments or sensor positions from the firmware. No motor commands, serial
command parser, motor libraries, or automatic installation are added.

The firmware sends versioned newline-delimited JSON at 115200:
`{"v":1,"type":"status","configured":false,"uptime_ms":0}`
or `{"v":1,"type":"range","channel":0,"seq":12,"uptime_ms":785,"echo_us":2341}`.
Timed-out/out-of-range readings use `"echo_us":null`. It pings sequentially,
with at least 60 ms between pings and a bounded 25 ms echo wait. At this
cadence a given channel updates roughly every 240 ms under nominal
conditions. Determine real acceptance bounds on the actual test setup.

A future Pi adapter must bound serial line length, reject malformed/version-
mismatched frames and invalid channel/echo values, timestamp reception with a
host monotonic clock, track per-channel freshness, and reset validity after
disconnect/reboot or unconfigured status. Neither `null` nor a stale sample
means an obstacle-free path. Data collection only until measured stopping and
latency tests set an appropriate freshness policy. This phase does not wire
the telemetry into the current motor service, planner, or UI.

## Outcome preservation

Retain camera/ArUco mapping, pose estimation, route planning and obstacle
replanning/no-safe-route hold, four-wheel Mecanum movement, encoder-aware
wheel self-calibration, fault-aware behavior and manual override. Preserve
the mechanical wheel design and keep LiDAR a future comparison, not an
installed capability. Acceptance evidence must distinguish host mock, compile,
simulation, bench measurement and integrated run. The older
[ESP guide](esp-controller.md) is not the wiring guide for this rebuild.

## Rebuild gates and acceptance checklist

Only work one gate at a time. A documented or simulated result is not a physical pass.

| Gate | Check | Evidence required |
| --- | --- | --- |
| 1. Freeze the baseline | Preserve Rev G chassis, wheel CAD, comparison branches and submitted scope. Reconcile exact part markings and mounting points. | Archive references, bill of materials with ownership and verification status, independent stop design. |
| 2. Uno transport | Prove configured vs. unconfigured behavior, per-channel identity, known-distance error and cadence, no echo, crosstalk, and USB disconnect/reboot. | Build log, host-side replay/negative tests, then motor-power-off bench logs. |
| 3. Perception and autonomy | Confirm phone camera stream, ArUco map and repeatable pose on a marked course. Compare original path, obstacle-triggered replan from current pose and no-route hold. | Saved logs and route replay; integrated run required before claiming physical autonomy. |
| 4. Drive and override | Verify independent stop and safe boot/logout first. Then confirm forward/reverse, strafe both ways, yaw both ways, manual phone/radio override, encoder feedback, wheel calibration, driver fault behavior, and stop under stale command or controller loss. | Bench evidence, then supervised floor tests; preserve published capabilities, do not infer from compilation or simulation. |
| 5. Regression and package | Repeat equivalent fixture tests, record metrics and failure cases, and publish current wiring, a reproducible setup and an honest demo. | Results mapped to the submitted deliverables; LiDAR stays future work. |

The submitted report is evidence of the proposed Pi/Uno division, not acceptance. Prior BenchTwin checks had motor outputs disabled. Existing route-replan/no-path results are synthetic. Reuse Rev G as the mechanical baseline until measurements justify a specific change. Retain radio, camera, mapping and calibration as explicit open requirements, not removals.
  
## Drivetrain inventory

- Four 25GA/JGA-370 12 V, **60 RPM** DC gearmotors with encoders were ordered. The earlier 26:1 / approximately 231 RPM candidate is not the purchased specification.
- Four DRV8876 (QFN) single brushed DC motor driver carriers, supplier SKU R175416, were ordered.
- These records do not establish which parts are installed, the exact motor/encoder electrical data, or the ratings of the assembled power path. Verify the parts' markings, matching variants, encoder data, and power/stop hardware before wiring or drive tests. The Uno revision is still unverified.
