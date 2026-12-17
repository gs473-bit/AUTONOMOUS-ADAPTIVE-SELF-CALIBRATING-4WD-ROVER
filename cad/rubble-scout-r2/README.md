# AETHER-X 01: Rubble Scout R2 shell and service-fit concept

R2 replaces the R1 enclosure concept with a taller roof and a removable elevated Arduino Uno tray. It retains the legacy Rev G chassis halves, deck, battery tray/bridge/pack proxies, motor bodies and clamps in the checked CAD, and retains the nominal R1 wheel envelope. It does **not** modify R1 or Rev G source assets. All dimensions below are mm, in the original assembly coordinates: **+X forward; z=0 nominal ground**. This is CAD fit evidence, not permission to fabricate, wire, operate or claim rubble-load protection.

## Part dimensions and mating geometry

| Part / interface | Nominal dimensions and coordinates | What must still be measured / selected |
| --- | --- | --- |
| R2 cowl | 252 × 159 × 54; z=50–104. R1 outer roof z=96, so nominal increase **8 mm**. Inner flat ceiling z=100.5; roof section 3.5 thick. | Physical shell tolerances, deflection/impact behavior, material, ventilation, wiring and pack cooling. |
| Cowl to Rev G bases | Integral 16.1 × 11 × 4 ears straddle the exact CAD bores at x=±116, y=±45; 232 × 90 pattern, Ø3.4 through from z=50–54. Ø8.6 vertical tool clearance above each ear. | Confirm original bore diameter/thread or inserts on both physical halves, fastener grip lengths, driver-tip/handle clearance and final torque in material. |
| Lift-off top hatch | 185 × 95 × 3.5; opening nominal 186 × 96 (0.5 per-edge XY clearance). Four Ø3.4 lid/ledge pairs at x=±69, y=±45, 138 × 90 pattern. Four ledges 11 × 13 with 2.8-thick landing zone; 0.1 nominal vertical gap at landing. | Fastener capture/closure, inserts or nuts, real clearance coupons, sealing and sealing compression. No latch or gasket is claimed. |
| Replaceable skid | 240 × 142 × 3, z=9–12; shape carried over from R1, no guessed holes. | Actual fastener, mounting plate, impact and ground-clearance checks before use. |
| Removable Uno tray | 96 × 80.6 × 16.6; deck z=62.4, tray plate z=73.6–76, PCB seats at z=79. Feet Ø8.4 except the buck-bracket-clearance foot Ø7.6. | Check physical deck flatness, standoff material and screw/washer/locknut fit. Fit tray before Uno; remove board first for fastener access. |
| Tray-to-deck holes, Ø3.4 | Actual Rev G CAD voids at (x,y)=(12,−36), (0,+36), (84,−36), (84,+12). Two diagonals are deliberately unequal; treat as explicit coordinates, not a rectangle. | Match physical deck hole pattern/fasteners, wiring under deck and nut access. |
| Uno R3 posts, Ø6.6 | Three published noncollinear PCB holes carried over; coordinates (33.34,+24.16), (84.14,+8.92), (84.14,−19.02). Right pair spaced 27.94, right vs left x spacing 50.80. Ø2.6 unthreaded prototype pilots; 3.0 clearance above tray plate. | Verify actual Uno revision, three board holes/boss material, standoff/insert choice, underside leads, board thickness/height and hardware length. Fourth hole is deliberately not assumed. |
| Uno and cable reserve | PCB plan 68.6 × 53.4; USB-B faces rear/inward (−X), PCB range x=18.1–86.7 and y=±26.7. Component-top reserve z=96.5; 37 × 18 × 16.5 plug/bend proxy reaches z=97.5. | Measure actual headers, right-angle/straight plug, USB cable bend, strain relief and fastener-head stack. Closed nominal overhead is only 4.0 mm (board) / 3.0 mm (plug); real cables may need rerouting. |
| Forward camera/lights | Retained Ø24 optical aperture at (y,z)=(0,80) and two Ø15 at (±36,80). Two interior camera adapter lands centered y=±18, z=77, 36 spacing; blind Ø2.6 pilot pockets along X, from x≈107 toward the nose. | Lens/LED actual size, bracket/pilot implementation, field of view and alignment; original **SH-03 camera pod is not a drop-in fit**. |
| Side and rear interfaces | Side openings x=−11–45, z=54–72; rear opening y=±23, z=55–73. | Actual sonar head positions, sensors' field of view/crosstalk, lighter mounting and protection where needed, stop/port access. Original **SH-04 front sensor bezel is not a drop-in fit**. |

Uno outer size and the nominal Ø3.2 board holes are from the [Arduino UNO R3 official datasheet (Mechanical Information)](https://docs.arduino.cc/resources/datasheets/A000066-datasheet.pdf#page=11). The 17.5 mm component height and USB bend block are packaging assumptions, not datasheet claims. Older payload findings remain separate from critical structure: the archived SH-03 camera pod also conflicts with the new Uno zone; redesign its bracket against the selected camera rather than trimming the tray in the field. SH-04 needs a fresh bezel to fit the documented openings.

## Verification and files

- `AETHER-X01_R2_Shell.step`: editable exchange assembly of four valid solids only; individual STL exports have the same names as the STEP parts.
- `AETHER-X01_R2_Service_Fit.step`: open-hatch scene with CAD proxies for board, USB, deck and bridge. **Never print the reference solids.**
- `r2_shell_check.json`, `r2_shell_validation.txt`, `r2_stl_validation.txt`, and `r2_service_step_validation.txt`: exact nominal test results and optional Rev G payload intersection flags; no measured bench results.
- `aether_rubble_scout_r2.py`: CadQuery 2.7 parametric source. Run `python aether_rubble_scout_r2.py OUT ORIGINAL_RevG.step`.
- Base, deck, deck support, bridge, buck bracket, battery and motor CAD were checked by exact CAD intersection (threshold 0.015 mm³). Exterior cleared four conservative rectangular **Ø80 × 37 installed-envelope** keepouts at axle centers (x,y,z)=(±80,±100.5,40). Bolt heads, wheel/shaft adapter stack-up and deflection remain unmeasured. All four shell STEP solids re-imported valid and total export round-trip volume agreed within 0.05 mm³.
- The nominal board, cable and tray clear fixed cowl geometry during simulated vertical removal with the top off. This does not certify real harness disconnect, battery access/bridge removal, finger reach, cable bend or weather protection.

**Build gate:** Check printed fit coupons and the actual Uno/cable/fasteners first; verify no wheel rub through a hand-rotated sweep, housing and bracket fit, service and physical emergency-stop access with power disconnected. Keep the archived assembly available; only integrate against a measured hardware register.
