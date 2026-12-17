# AETHER-X 01 / R2 Mecanum wheel

**Scope:** a prototype wheel CAD and an unpowered fit-first package. It removes snap latches from the design; it does not establish fatigue life, load capacity, traction, or field readiness. Keep the current rover unpowered until its separate electrical and stop checks pass.

## 1. What changed

Nine identical cartridges on each wheel, each with a rigid clevis and a replaceable roller. Put the roller between the ears and slide in a smooth metal axle. Capture it with a head on one end and a mechanically locking nut or equivalent fastener on the other; nothing needs snapping past a hook. Assemble the cartridge off the wheel, then bolt it to the wheel carrier with its two through bolts. Each cartridge can be removed individually with the wheel off the rover. Hands A and B have mirrored 45° axes; use the existing diagonal handedness once checked against Rev G and the rover's roller orientation. Do not assume the A/B names map to an absolute side.

## 2. CAD dimensions (millimetres)

| Feature | Nominal model |
|---|---:|
| Wheel profile, plate layout | Ø80 nominal, 9 stations at 40° |
| Roller axes | 45° mirrored, on 33.0 mm pitch radius |
| Overall modeled bounds including fastener envelopes | 79.80 × 79.97 × 32.99 mm; installation adapter excluded |
| Barrel length, bore option in model | 26.0 length; Ø3.35 through bore |
| Ear-to-ear open span | 27.2, or 0.6 nominal end clearance per side before washers |
| Clevis ear | 4.0 thick, 8.7 wide locally, radius 0.8 on modeled outer edges |
| Clevis axle bore | Ø3.25, through both ears; axis shared |
| Span across the two ears | 35.2 |
| Axle model | Ø3.0 smooth running surface; the STEP axle is an envelope, not a sourced fastener |
| Cartridge foot blank | 6.7 radial × 12.6 tangential × 6.0 high with rounded corners |
| Mounting pattern per foot | 2 × Ø3.4 clear holes, 8.2 mm apart along tangent; radial centerline 19.8 |
| Carrier prototype | Ø47.5 × 8.0 plate; 18 cartridge holes |
| Carrier adapter interface | Ø6.2 center clearance pilot; 4 × Ø3.35 on 16 mm pitch circle |
| Axle fit coupon, left to right | Ø3.15 / 3.25 / 3.35 |
| Roller bore coupon, left to right | Ø3.25 / 3.35 / 3.45 |

The Ø6.2 hole is not a keyed, D-shaft, or clamp solution. Measure the installed motor shaft diameter, profile, exposed length and chosen flange before making the adapter. The wider installed package still has to clear the chassis, including its adapter and fastener heads; do not assume it fits just because the reference assembly is 32.99 mm wide.

## 3. Assemble one cartridge first

1. Print the two hole coupons and one clevis and roller in the intended final print orientations. Check each bore with the actual pin or shoulder fastener; choose holes that accept it without pressing. Use the same process and materials for production; don't mix roller materials across the wheelset.
2. Place the roller between the ears. Use a properly retained metal axle with a smooth section under the full roller; no printed pin or threads running in the roller bore. Check physical head and nut access, grip length (35.2 mm clevis span) and clearance if you add washers.
3. Check that the roller spins freely after retention and does not rub either ear or pull sideways. If it binds, measure the gap and hardware stack; don't force or deform the ears.
4. Only then assemble one complete wheel, by mounting preassembled cartridges to the carrier. Verify hand/orientation and free rotation of all nine rollers with no power; repeat removal of one cartridge and inspect for cracking. Print the other wheels only after this trial.
5. Integrate the measured shaft adapter and do chassis fit checks. Compare manual movement and later supervised smooth-floor strafe/diagonal/yaw against the old wheel. Loose rubble remains a separate, unverified requirement.

Tough printable material and correct print orientation/fastener preload are still necessary. Inspect printed layer adhesion around the ear roots and around the two cartridge holes. Rev G wheel, R1 shell, motor settings and core drive software are unchanged.

## 4. Verification and files

Both handed STEP assemblies re-imported with 28 valid solids. Checked nominal roller/clevis, roller/carrier, clevis/carrier, axle clearance and adjacent roller/holder/fastener envelopes. This did not check load capacity, tolerances, print strength, weighted deformation, tool reach in a fully installed chassis, dynamic wheel-to-shell clearance, or pin selection. Test report is based on nominal CAD.

- STEP assemblies include mechanical hardware envelopes for context. STEP part exports and STL parts are named separately; axle hardware is not a printable part.
- The editable CadQuery source regenerates both hands and the two coupons with the dimensions above. Use `python wheel_r2.py output_folder`.
