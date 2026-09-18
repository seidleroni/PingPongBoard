# Power routing

Primary VBUS, unswitched +3V3 and switched +3V3_PHY distribution is routed.
MCU VDDA, VCAP1/VCAP2, PHY VDDCR and local bypass connections are implemented.
Ethernet filtered analog distribution, termination and transformer centre-tap
supplies, PHY bias/reset, [straps and power/isolation controls](phy-control-routing.md)
are routed. USB detection/CC and remaining ordinary signals are incomplete. The PCB remains a partial prototype.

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

`hardware/ping-pong/verify_power.py` checks KiCad's native copper connectivity.
The stored `power-audit.json` identifies the PCB by SHA-256 and verifies all
12 VBUS, 41 +3V3, 14 +3V3_PHY, five VDDA, two VCAP1, two VCAP2 and three VDDCR
pads against their respective source pads, plus 82 capacitor/IC/oscillator/
connector ground pads. All 14 +3V3_ETH_A pads, three PHY_RESET_N pads and
two PHY_RBIAS pads are connected. R3/R46 ground connections and both local
PHY analog bypass connections are checked.
VCAP1, VCAP2, VDDA and VDDCR have respectively 2.541, 3.316, 7.628 and 4.065 mm
of total planar track copper, with one signal via each; these are copper totals,
not electrical path-delay measurements.

Native DRC reports 81 unconnected items, the documented J1 footprint/library
warning and no schematic-parity errors. Placement, complete footprint mapping,
routing, USB, RMII and MDI geometry/connectivity checks pass. There are no DRC
exclusions. The board is not ready for fabrication.

Connectivity and clearance checks do not establish rail voltage drop, thermal
performance, USB inrush/suspend behavior, ESD immunity or signal integrity.
The 450 mA power budget, regulator thermal target and electrical acceptance
criteria in [power and bring-up](power-and-bringup.md) still require qualification.
The [return-path/fanout review](return-path-review.md) permits a constrained
autorouter trial for the remaining ordinary signals, with existing copper preserved.
