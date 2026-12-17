# AETHER-X 01: R3 three-piece Mecanum wheel body

This is the **three-piece-body option** for the R2 steel-axle roller system. It brings back a plate stack, not the old snap hooks. The existing Rev G file has separate hub and cap plates; R3 is a fresh CAD interpretation of the three-part layout, not a drop-in copy of those archived parts.

## Stack and dimensions

| Part | Nominal CAD dimensions and role |
| --- | --- |
| 01 Circular carrier | Ø47.50 × 8.00 mm. All nine removable roller holders attach to this base; 18 × Ø3.40 holes, two per station, 8.20 mm apart. Stations are 40° apart, with their fastener midpoint at radius 19.80 mm. |
| 02 Inner support ring | Ø33.00 × 4.00 mm main section plus a 1.25 mm pilot. Backs the center hub region. It intentionally stops short of the cartridge bolts and leaves their 14 mm carrier-plus-foot grip stack unchanged. |
| 03 Removable outer plate | Ø33.00 × 4.00 mm main section plus a 1.25 mm pilot. It covers the center, not the rollers or their fasteners. |
| Pilots | Paired Ø10.60 × 1.25 mm spigots engage Ø11.10 × 1.45 mm recesses; nominal 0.25 mm radial and 0.20 mm axial allowance. No press fit. |
| Body joining bolts | 3 × Ø3.40 on Ø26.00 pitch circle at 30°, 150°, and 270° from +X in the wheel plane, through all three pieces. 16.0 mm nominal plate stack, excluding washers. |
| Hub interface | Ø6.20 clearance pilot and 4 × Ø3.35 on Ø16.00 pitch circle. **Not** a motor coupling: shaft profile, hub bolt pattern, installed axial offset, and actual screw lengths must still be measured. |
| Roller system | Both mirrored R2 hands are unchanged; nine replaceable clevises and nine 26 mm barrels per wheel, on smooth Ø3.0 mm metal pins with positive retention. |

## Assembly / next gate

1. Dry-fit the two slip pilots and align all three joining holes. Put the circular carrier between the inner support ring and outer plate; use retained through-fasteners for the body.
2. Off the wheel, place one barrel between the clevis ears, slide in the smooth pin, and mechanically retain its ends. Confirm free spin without forcing or flexing anything.
3. Bolt that single cartridge to the outer part of the circular carrier and physically check that the two bolts and the pin can be reached and that the holder can come off with the hub plates still installed. Do not batch-print until the printed fit and tool access pass.
4. Verify the actual shaft adapter, printed strength and fatigue, and complete wheel clearance before power. Nominal CAD fit is not a load rating.

The revised body intentionally reinforces the **center**, not the perimeter of every ear. The cartridge keeps the R2 solid clevis and does not depend on a body snap latch. CAD checks compare both handed R2 assemblies, verify body plate/retained-part interference and fastener passages, test the outer plate's straight lift with fasteners removed, and sample the bare holder against the body along a radial pull. This is not an installed wrench-access, vibration, or load test. Review the exploded view for orientation.

Contents: separate printable-geometry STLs and STEP for the three new body pieces; a body assembly and both prototype wheel assembly STEP files. R2 clevises, rollers and coupons are reused unchanged and included as convenience STLs. The reference input models to regenerate R3 are `R2_Carrier_16PCD_Prototype.step`, `R2_A_Clevis.step`, `R2_B_Clevis.step`, and both R2 wheel assemblies, from the R2 CAD package. Run `python wheel_r3_body.py R2_WHEEL_DIRECTORY OUTPUT_DIRECTORY` with CadQuery.
