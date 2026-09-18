# Ethernet MDI routing

The four LAN8742A MDI signals connect to J2, their 49.9-ohm termination
resistors R4-R7, and the USBLC6-4SC6 protection device U5. U5's ground pin has
a short connection to a through via and the ground planes. The termination
supply connections, transformer centre-tap supply, PHY bias/reset, local bypass
and VDDCR connections are implemented. PHY straps, jack LEDs and power/isolation controls are routed; see
[PHY control routing](phy-control-routing.md) and
[power routing](power-routing.md).

[Top copper inspection](mdi-top.png) | [Underside copper inspection](mdi-bottom.png)

Images use through-board coordinates and simplified pad envelopes. MDI positive
conductors are blue, negative conductors orange, and ground green. Use KiCad for
exact pads, planes and clearances. Nearby RMII and clock tracks are also visible.

## Geometry and placement

Tracks are 0.1321 mm wide. Coupled sections use the configured 0.3000 mm edge gap
for the project's calculated 100-ohm differential geometry. These short paths
include substantial uncoupled fanout around the PHY, termination resistors,
ESD package, vias and magjack. They are not uniformly controlled-impedance pairs.
Length matching and a clean geometry check do not establish end-to-end impedance,
electrical delay matching or Ethernet compliance.

TX uses one transition to B.Cu per conductor. RX uses two transitions per
conductor, reaching J2 on F.Cu. Signal vias are 0.60/0.30 mm through vias, tented
on both faces. Adjacent inner ground planes reference both outer layers. Every
MDI signal via has a ground through connection within 1.61 mm. The cable-side
all-layer keepout remains clear.

| Path, PHY pad centre to J2 pad centre | Positive | Negative | Absolute mismatch |
|---|---:|---:|---:|
| RX | 14.599 mm | 14.578 mm | 0.021 mm |
| TX | 14.006 mm | 13.973 mm | 0.033 mm |

These are shortest planar copper lengths, excluding vertical via lengths, pad
spreading, connector internals and component internal paths. Termination branches
from the signal vias to R4-R7 signal pads are 0.700-0.875 mm long. U5 connects
at the routing junctions; its channels retain the schematic pin assignments.

U5 is underneath at (36, 23), rotated 180 degrees. R4-R7 are on top around
the PHY escapes. Analog bypass C16 is underneath at (33.2, 28.55), close to
PHY pin 1; C17 is underneath at (36, 27), close to PHY pin 19. Their analog
pad-centre distances to those pins are approximately 0.81 and 0.48 mm,
respectively. These are placement distances, not completed supply trace lengths.
C19 is at (30.5, 27), and VDDCR filter capacitor C21 at (33, 30.2), underneath.
R17 is on top at (30.8, 24); R3 is on top at (44.5, 26).
The placement manifest records all anchors, rotations and faces.

## Verification and remaining work

`uv run python verify_mdi.py --output mdi-audit.json` in `hardware/ping-pong`
checks PHY-to-jack, ESD and termination-pad connectivity, outer-layer track width,
equal via counts within each pair, planar mismatch below 0.5 mm, and path lengths
below 20 mm. These length limits are prototype layout targets, not compliance limits.

The reference check samples track centres and edges at intervals of 0.1 mm or
less. All 1,358 checked samples lie over the adjacent inner ground plane. It
exempts 518 samples within 0.65 mm of vias and 146 within 1.1 mm of same-net PTH
connector pads, where antipads interrupt that reference. Other connector-pad
antipads are not exempted. This is a geometric check, not field simulation.

Schematic-parity DRC reports no MDI opens, copper-clearance violations, courtyard
overlaps or pair-spacing violations under the existing rules. No rules are
relaxed and no exclusions are present. The full board retains 81 unconnected
items and the documented J1 footprint-graphics warning. USB and RMII verification
also pass; existing signal routes are retained.

Complete USB detection/CC and remaining ordinary signals before fabrication. Release also requires review of the uncoupled
fanouts and signal integrity, manufacturer impedance confirmation, ESD return
paths, and prototype Ethernet testing. The board is not ready for manufacture.
