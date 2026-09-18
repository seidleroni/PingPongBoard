# Power routing

VBUS, +3V3, +3V3_PHY, Ethernet filtered analog power, MCU VDDA/VCAP and PHY
VDDCR are connected. All 41 +3V3 pads reach the regulator output, and all 103
ground pads reach board ground. GPIO_PC2 remains incomplete.
The PCB is not ready for fabrication.

[MCU top copper](power-mcu.png) | [USB/regulator bottom copper](power-input.png) |
[PHY bottom copper](power-phy.png) |
[Ethernet power top](ethernet-power-top.png) | [Ethernet power bottom](ethernet-power-bottom.png)

These inspection images use through-board coordinates and simplified pad envelopes.
Supply pours are red (+3V3), purple (+3V3_PHY), blue-green (+3V3_ETH_A)
or ochre (VBUS); ground is green.
Use the native KiCad board for exact geometry, pad shapes and layer visibility.

## Distribution and local connections

- F.Cu carries the main +3V3 pour, clipped to the board outline and keepouts.
- B.Cu carries separate VBUS copper near USB/U3 and +3V3_PHY copper near U2/U9.
  U8 separates the unswitched and switched rails. FB2 feeds a local B.Cu
  +3V3_ETH_A pour spanning the PHY analog bypasses and magjack centre taps.
  Short tracks/vias connect termination resistors and bridge isolated pour regions.
- In1.Cu and In2.Cu retain GND reference planes. The four ground zones include
  the two local outer-layer regulator heat spreaders; there are eight filled
  zones in total. Supply pours respect the critical-route clearance rules.
- Main input/output trunks are 0.8 mm wide. Short local escapes use narrower
  traces according to pad geometry. Through vias are 0.6 mm diameter with
  0.3 mm drills, tented on both faces. The main 3V3 output has parallel vias.
- MCU bypass capacitors face the supply pins. VDDA connects through FB1 and
  C10/C27. VCAP1 and VCAP2 each connect to their own capacitor and remain
  isolated from the 3.3 V supply.
- PHY VDDCR connects to C20/C21 and remains isolated from 3.3 V. C16 and C17
  connect locally to U2 analog supply pins and the filtered supply from FB2.
  Local capacitor and IC ground pads connect to GND.

## PHY bias and reset

R3 (12.1 kohm) is on the underside near U2 pin 24, with a local ground via.
Its bias connection is approximately 5.1 mm of planar copper with one through
via. R46 (10 kohm) sits on top near the reset escape, with a local ground via.
PHY_RESET_N runs on F.Cu from MCU PD5 (pin 86) to U2 pin 15 and R46; it is
separate from MCU NRST. The trace follows the available outer-layer corridor
around the existing RMII routes. R3 and R46 placement is recorded in placement.json.
Both inner layers remain GND, with no reset or supply tracks on them.

## Verification and limits

`hardware/ping-pong/power-audit.json` identifies the PCB and DRC report by
SHA-256. Native copper connectivity, including filled zones, verifies VBUS
(12 pads), +3V3 (41), +3V3_PHY (14), VDDA (5), VCAP1 (2), VCAP2 (2), VDDCR (3),
+3V3_ETH_A (14), PHY_RESET_N (3) and PHY_RBIAS (2) against their source pads.
All 103 GND pads are connected. `verify_power.py` passes.

The MCU right-side supply capacitors share an explicit 3.3 V feed. U1 pin 19
connects directly to C2. MDC uses a short B.Cu section with ground stitching;
PHY_RESET_N passes outside the capacitor row. C11 is at (48.8, 52.8) mm on
F.Cu. The crystal ground pad has a local GND via at (45.1, 53.15) mm.
C27 is at (41.75, 49.3) mm on B.Cu. A 0.3 mm B.Cu power bridge between
(43.75, 64.0) and (45.0, 64.0) mm supplies the U1 pin 100/C6 pour region.

Native DRC reports one unconnected item: GPIO_PC2.
Its only other finding is the documented J1 library graphics warning; there
are no schematic-parity errors or DRC exclusions. Placement, routing, power,
PHY controls, USB, RMII, MDI and critical return-path checks pass.

Connectivity and clearance checks do not establish rail voltage drop, thermal
performance, USB inrush/suspend behavior, ESD immunity or signal integrity.
The 450 mA power budget, regulator thermal target and electrical acceptance
criteria in [power and bring-up](power-and-bringup.md) still require qualification.
The [return-path/fanout review](return-path-review.md) sets the geometry constraints for completing the remaining power and signal connections.
