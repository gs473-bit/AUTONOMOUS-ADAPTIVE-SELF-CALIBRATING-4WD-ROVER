# AETHER-X 01: power-off hardware inventory

**Status:** Open. GitHub Actions [run 50008513787](https://github.com/gs473-bit/AUTONOMOUS-ADAPTIVE-SELF-CALIBRATING-4WD-ROVER/actions/runs/50008513787) passed on commit `ea1613cebab34e339c4ba4b2a674eed4228f4826`: status-only Arduino Uno firmware compiled and host telemetry replay tests passed. This is not a configured build, flash, sensor test, or drive test.

## 1. Collect visual evidence only

Keep the rover off, battery disconnected, and USB unplugged. Do not reconnect, probe, move jumpers, or remove parts to read hidden labels. Take one overhead photo, then close-ups of labels and connectors that are accessible. If unavailable, mark the row unknown. Strip serial numbers and other private identifiers from anything posted publicly.

Use left and right as seen looking forward from the rover. Mark which end is forward before assigning positions.

| Item | Documentary baseline | Installed marking / photo | Result |
| --- | --- | --- | --- |
| Front-left motor + encoder | 25GA/JGA-370, 12 V, 60 RPM | | Unverified |
| Front-right motor + encoder | Same | | Unverified |
| Rear-left motor + encoder | Same | | Unverified |
| Rear-right motor + encoder | Same | | Unverified |
| Four motor driver carriers | DRV8876 single brushed DC carrier, SKU R175416 on order | Note visible board markings and jumper positions separately per driver | Unverified |
| Raspberry Pi | Pi 4B, controls motor drivers in the documented architecture | | Unverified |
| Sonar controller | Arduino Uno; exact model/revision not confirmed | | Unverified |
| Sonar modules | Record model, count, and location | | Unverified |
| Battery and independent motor stop | Record visible labels and whether a separate stop exists; no ratings inferred from photos alone | | Unverified |
| Camera, motion sensors, manual-control receiver | Record which units are actually mounted and their labels | | Unverified |

## 2. Reconcile, don't guess

For each unit, record physical position, readable model/revision, visible connector or pin labels, and a photo reference. Mark it **match**, **mismatch**, **unreadable**, or **not present**. The motor and driver order quantities are not installation evidence. Avoid carrying over historical 231 RPM parameters or assuming encoder counts, stall current, current limit, pin assignments, or working emergency stop.

## Exit for this step

Inventory is complete when every row has a photo-backed status or an explicit unknown. Everything stays off. Physical motor enable remains blocked until wiring, electrical limits, and an independent stop have been separately verified. Keep the [promised rover capabilities](pi-uno-rebuild.md) intact; this is an inventory, not a scope change.
