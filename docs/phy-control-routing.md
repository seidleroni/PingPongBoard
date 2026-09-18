# PHY straps and control routing

The PHY straps, MCU power/isolation controls and both magjack LED circuits are
routed on the outer copper layers. Both inner layers remain GND reference planes.
The schematic's USB power-authorization and firmware sequencing requirements
still apply; routed copper does not establish correct startup behavior.

[Top copper](phy-control-top.png) | [Bottom copper](phy-control-bottom.png)

These are through-board inspection views with simplified pad envelopes.
Use the native KiCad board for exact geometry and complete routing to the MCU.

| Function | Routed connection and intended level |
|---|---|
| MODE[2:0] | R15/R14/R13, 10k to +3V3_PHY; 111 selects all modes with auto-negotiation |
| PHY address | U2 pin 10 to R16, 10k to GND; address 0 |
| nINTSEL | U2 pin 2 to R17, 10k to GND; REF_CLK Out mode |
| REGOFF / LED1 | U2 pin 3 to yellow LED anode; no external pull-up, internal regulator enabled |
| MDIO and REF_CLK | R12 1.5k and R32 10k respectively to +3V3_PHY |
| Power enable | MCU PD4 (85) to U8 pin 3 and R45 100k to GND |
| Bus enable | MCU PE0 (97) to U9 pin 19 and R48 100k to +3V3_PHY; firmware uses open-drain |
| Green LED | U2 pin 2 to J2 pin 9; J2 pin 10 through R19 270R to GND |
| Yellow LED | U2 pin 3 to J2 pin 12; J2 pin 11 through R20 270R to GND |

The PHY address strap uses about 4.35 mm of planar copper and one through via.
R12 is on the underside at (36.1, 33.2) mm; the address escape has clearance to
the adjacent RMII tracks and pads. The control and LED traces use 0.15 or 0.20 mm
widths and standard 0.60/0.30 mm through vias. Pull-down and LED-resistor grounds
have local connections to the ground planes. The magjack cable-side keepout
remains clear.

`hardware/ping-pong/verify_phy_control.py` checks the seven complete strap/control/
LED nets, resistor values and pull directions, ground and switched-supply feeds,
and connectivity to the three mode straps, MDIO and REF_CLK pull-ups. Its
`phy-control-audit.json` records the board hash, geometry and connectivity results.
The separate power, USB, RMII, MDI, placement and schematic checks also pass.

Native DRC reports 81 unconnected items elsewhere, the documented J1 footprint
library warning and no schematic-parity issues. No DRC exclusions are used.
USB detection/CC and other ordinary signals still need routing. The [return-path and fanout review](return-path-review.md) permits a constrained
autorouter trial with existing copper preserved. This board is not a fabrication release. Prototype tests must verify strap sampling,
reset timing, rail sequencing and powered-off isolation against the
[firmware contract](firmware-contract.md) and [bring-up limits](power-and-bringup.md).
