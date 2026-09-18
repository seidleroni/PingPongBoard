# Return-path and fanout review

The current routed copper passes the prototype return-path geometry review.
Power connectivity is complete; one signal connection remains open (GPIO_PC2). Completion must
preserve the critical routing and ground reference planes. This is
not signal-integrity qualification or fabrication approval.

[PHY top over L2 ground](return-phy-top.png) |
[MCU top over L2 ground](return-mcu-top.png) |
[PHY bottom over L3 ground](return-phy-bottom.png)

The plots overlay outer-layer tracks on the actual adjacent inner-layer ground
fill. Green is ground, dark regions are voids, and red rings identify the twelve
reviewed edge-clip locations. SMT pads and component bodies are omitted here;
use the USB/MDI layout views and the native PCB for exact fanout geometry.

## Ground coverage and transitions

`hardware/ping-pong/verify_return_paths.py` checks USB, MDI, RMII, the 25 MHz
oscillator route and the MCU crystal routes. It samples each track's centre and
both edges at intervals no greater than 0.05 mm against the actual filled
adjacent ground plane. Samples near vias are tested rather than skipped.

| Result | Samples |
|---|---:|
| Ground present | 29,605 |
| Void associated with a same-net signal via | 2,825 |
| Void associated with a same-net connector pad | 244 |
| Trace-edge clipping by a different-net via clearance | 89 |
| Unexplained void or different-net void at trace centre | 0 |
| Total | 32,763 |

Samples include segment endpoints and are not an area or percentage-of-route
measurement. Own-via and connector antipads are real discontinuities; identifying
them does not qualify their electrical behavior.

Twelve different-net via clearances clip a trace edge. No sampled trace centre is
within these voids. The longest sampled edge-only run on an individual segment
is 0.397 mm. Locations and all segment runs are recorded in
`hardware/ping-pong/return-path-audit.json` and shown by the red rings above.
The broad inner ground regions remain connected around these local voids;
these locations are retained for prototype evaluation. The 0.4 mm regression
bound records the reviewed geometry, not a semiconductor or impedance limit.

All 35 critical signal vias have a verified GND through connection within
1.970 mm. Each qualifying connection belongs to the board ground network and
has nearby filled ground copper on both inner layers. The MCU crystal HSE_OUT
return connection is 1.600 mm away; a 0.60/0.30 mm tented GND via at
(42.4, 52.2) mm joins the reference planes there. HSE_IN's nearest connection
is 1.471 mm away. No signal or supply tracks occupy either inner layer.

## Fanout inspection

- USB: connector orientation branches, U4 ESD flow-through pads, U7 switch
  escapes and MCU entry are connected. Both plug orientations retain the
  checked length mismatch and matched via counts in [USB routing](usb-routing.md).
  Package/pad and via breakouts are locally uncoupled; their impedance is not
  established by the main pair's width and gap.
- Ethernet MDI: PHY, termination resistors, U5 protection and J2 fanouts retain
  the checked pair lengths and matched via counts in [MDI routing](mdi-routing.md).
  Connector and package spacing creates uncoupled sections. These remain a
  prototype signal-integrity test item, not a claim of uniform 100-ohm routing.
- RMII: the clock and receive routes retain their existing lengths and layer
  choices. Dense PHY/U9 escapes, the PHY address strap via and pull-up branches
  clear native DRC. [RMII timing qualification](routing-readiness.md) remains open.
- Clock/local supply: MCU crystal and PHY oscillator routes have checked ground
  references. VCAP, VDDA, VDDCR and PHY strap/control connectivity
  checks pass. Full power connectivity checks pass. Ground via placement does not qualify crystal startup or EMI.

Native schematic-parity DRC reports the documented J1 library-graphics warning,
1 unconnected item on unfinished nets, and no schematic-parity issues. There
are no additional clearance, hole-spacing, courtyard or dangling-via violations.
No DRC exclusions are used. Placement, PHY control, USB, MDI and RMII checks pass against the current board.
Power connectivity passes; see [power routing](power-routing.md).

## Autorouter handoff constraints

Preserve existing tracks, vias, component placement, differential rules, the
magjack isolation keepout and both inner GND planes. Route remaining ordinary
signals on F.Cu/B.Cu; do not allow rip-up of critical copper or routing through
reserved areas. USB detection/CC circuitry remains unfinished and requires
connectivity review with the completed result.

Refill zones after import and rerun native DRC with schematic parity plus all
project routing/connectivity checks, including `verify_return_paths.py`.
Added signal vias can alter ground references even when existing tracks do not
move. Any new gap or changed fanout requires review before accepting the import.
Board release still requires full connectivity, timing/impedance review,
assembly-process decisions and prototype electrical testing.
