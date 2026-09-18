# RMII prototype routing

The PHY U2 is at (36, 29) mm and the isolation switch U9 at (42, 35) mm,
rotated 180 degrees. R8/R9/R10 are below the PHY receive pins; R11 is beside
REFCLKO. Pull-ups are on the underside. U9's local bypass capacitor is C32.

The 18 RMII signal nets, including the PHY-side pull-up branches, are connected.
Tracks are 0.15 mm wide on the outer layers. Ground references are In1.Cu for
top routes and In2.Cu for bottom routes. The switch's two ground-pin banks, its
bypass ground, the MCU ground pins and C18 ground connect to the ground planes.
Ethernet filtered supply and PHY bias/reset are routed. [PHY straps and isolation/power control](phy-control-routing.md) are routed.

## Measured signal paths

| Signal | Planar copper path (mm) | Signal vias on path |
|---|---:|---:|
| REF_CLK | 22.145 | 0 |
| TX_EN | 35.939 | 4 |
| TXD0 | 39.132 | 4 |
| TXD1 | 35.780 | 4 |
| RXD0 | 15.341 | 0 |
| RXD1 | 16.335 | 0 |
| CRS_DV | 14.719 | 2 |
| MDC | 37.387 | 2 |
| MDIO | 23.379 | 2 |

Lengths are sums of pad-centre track paths on each side of the series resistor
or isolation switch. They exclude component internals and vertical via lengths;
they are not propagation-delay measurements. Transmit signals use two vias on
each side of U9 to accommodate pin ordering. The clock and RXD0/RXD1 stay on top;
CRS_DV and MDC use short bottom segments. Pull-up branches can have additional vias
outside the tabulated main paths. There are no length-matching serpentines.

Prototype geometry targets are REF_CLK below 25 mm, each TX path below 40 mm,
and receive/status paths below 20 mm. These are placement/routing targets, not
electrical timing limits. The [RMII timing qualification](routing-readiness.md)
still applies, including U9 loading and clock-source uncertainty.

## Checks and inspection

- Every RMII signal via has a through ground connection within 2 mm; the largest
  measured distance is 1.970 mm. Existing grounded PHY thermal holes can provide
  the connection between reference planes.
- Ground coverage is sampled at the track centre and both edges every 0.1 mm or
  less on the adjacent inner plane. Samples within 0.65 mm of a via are exempt
  because of local antipads; nearby ground stitching is checked separately.
  All 7,627 non-exempt samples lie over ground copper. This geometric check is
  not an electromagnetic simulation.
- KiCad reports no RMII opens, no added clearance or courtyard violations, and
  no schematic-parity issues. The whole board retains 3 unconnected items
  and the documented J1 footprint-graphics warning. No exclusions are used.

[Top routing inspection](rmii-top.png) |
[Underside routing inspection, viewed through the board](rmii-bottom.png)

Inspection images show actual track/via positions with simplified pad envelopes.
Gold marks clocks, blue receive data, purple CRS_DV and green ground; other
signals are orange. Both views use top-view coordinates.
Use the native PCB Editor for exact pad shapes, copper zones and design rules.
The machine-readable measurements are in
[`hardware/ping-pong/rmii-audit.json`](../hardware/ping-pong/rmii-audit.json).
Run `uv run python verify_rmii.py` from the hardware directory to check the
current geometry. DRC and the placement/connectivity checks remain separate.

USB detection/CC and remaining ordinary signals require routing. The
[return-path review](return-path-review.md) defines the constrained autorouter handoff. Setup/hold timing, signal
integrity, PHY-off isolation and operation across operating corners remain
unqualified.
