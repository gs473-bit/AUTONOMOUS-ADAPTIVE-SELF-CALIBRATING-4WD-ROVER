# R1 hatch service check: nominal Arduino Uno Rev3

The original Uno position fits under the lid but the board does not lift vertically through the open hatch. Its forward edge is at +107.2 mm against a +93 mm hatch edge (14.2 mm beyond the opening). A straight-ahead plug reserve also intersects the fixed shell. Sliding or tilting that position was not assessed.

A better candidate is the same board turned around, shifted 20.5 mm rearward, and raised 6 mm to sit above the retained battery bridge. Its USB face points toward the middle. The nominal board and short plug/cable allowance can each clear the opening on a straight lift. No change to the roof or hatch is needed for this comparison. Use this candidate for the next packaging iteration, not as a finalized mounting instruction.

| Check | A: original / USB forward | B: shifted and raised / USB inward |
| --- | ---: | ---: |
| Board vertically through open hatch: fixed-shell overlap | 3635.19 mm³ | 0 mm³ |
| Plug/bend envelope parked: fixed-shell overlap | 1171.90 mm³ | 0 mm³ |
| Plug/bend envelope vertically through hatch: fixed-shell overlap | 1696.50 mm³ | 0 mm³ |
| Board and plug parked with lid installed: overlap | 0 mm³ | 0 mm³ |

Tested against the R1 shell STEP and selected retained Rev G chassis, deck, battery pack/tray/bridge and drive reference solids. Positive volumes measure geometric overlaps, not remaining clearance. For B the board stopped at 90.5 mm and the plug reserve at 92.0 mm against the hatch underside at 92.5 mm: the margin is small. The check is not full extraction of a connected harness or proof that a real USB connector fits. It excludes tray fasteners, tool/finger clearance, wire strain relief and slack, sensor mounts, new camera package, and battery removal path. Design the raised support as removable, and verify actual board, USB plug, bend radius and service sequence before making holes or printing.

The PCB footprint (68.6 × 53.4 mm) comes from [Arduino’s Uno Rev3 specifications](https://store.arduino.cc/products/arduino-uno-rev3). Height and connector envelope are assumptions. R1, Rev G, and main were not altered. For a controlled corridor CAD use the nominal **238 mm wheel span**, plus tolerance and protrusions, not the 159 mm cowl width. This is packaging evidence only; no rubble performance claim.

Reproduce: `python uno_service_fit.py R1_shell.step RevG.step` (CadQuery, exact Rev G export used by the original shell check).
