# PCB placement

`hardware/ping-pong/ping-pong.kicad_pcb` is a KiCad 10 routed layout with all
108 schematic references. Ground planes, primary power distribution, local decoupling and thermal
copper, the PHY's 25 MHz oscillator signal, the MCU crystal circuit, RMII, USB data and Ethernet MDI paths are routed.
See [routing status](routing-readiness.md) for outstanding work. It is not ready
for fabrication or electrical testing.

The paddle-shaped board is 72 x 125 mm overall, with a 24 mm-wide handle,
1.6 mm thickness and four copper layers. Coordinates are millimetres from the
upper-left corner of the outline bounding box, looking at the top face; the
Ethernet edge is y=0 and the USB end is y=125. Edge.Cuts contains a closed outline
of straight lines and cubic curves. `hardware/ping-pong/placement.json` records
the outline, footprint anchors, rotations, faces and mechanical reservations.
Footprint anchors are not necessarily body centres.

[Top and underside placement drawing](placement-study.svg) |
[Top 3D preview](paddle-top.png) | [Angled 3D preview](paddle-3d.png) |
[Underside 3D preview](paddle-bottom.png)

The handle's top silkscreen groups the bold PING PONG name above the Echo Rally
mark, toward the USB connector. The name is approximately 21 mm wide, with
2.4 mm text size and 0.45 mm strokes. The mark uses two paddles, a round ball and
outgoing/return arrows, with 0.55 mm outlines, a 0.6 mm ball stroke and 1.15 mm
handles. Both clear the board edges, mounting holes and USB connector.
The board version `v0.1` is printed below the logo, between the handle mounting
holes, in 1.2 mm text with 0.2 mm strokes.
Check final silkscreen reproduction at fabrication release.

For 3D inspection, open the PCB and press Alt+3. All component references have
model assignments. The [3D model notes](../hardware/ping-pong/3dmodels/README.md)
identify simplified previews and their limits. Press D in the viewer to show
the DNP UART/GPIO headers. Exact enclosure-qualified STEP models remain open.

| Item | Placement / access |
|---|---|
| USB J1 | Top, anchor (36, 121.325), 0 degrees; mouth at handle end |
| Magjack J2 | Top, anchor (40.44, 17.28), 180 degrees; mouth at head edge |
| MCU U1 | Top, anchor (36, 54), 180 degrees |
| RMII switch U9 / PHY U2 | Top, anchors (42, 35), 180 degrees / (36, 29), 0 degrees |
| UART J4 | Top, pin 1 at (28, 83), 90 degrees; DNP |
| GPIO J5 | Top, pin 1 at (23, 73), 90 degrees; DNP |
| SWD J3 | Top, anchor (58, 49), 0 degrees |
| Ethernet ESD U5 | Underside, anchor (36, 23), 180 degrees |
| USB ESD U4 | Underside, anchor (36, 112.5), 90 degrees |
| Regulator U3 | Underside, anchor (29, 103), 180 degrees |
| Holes H1-H4 | (12, 17), (60, 17), (28, 114), (44, 114); 2.8 mm NPTH |

UART and GPIO pin 1 are at the left end of each header. Their provisional mating
envelopes are x=24.75..43.95, y=79.5..86.5 for UART and
x=19.93..48.93, y=69.5..76.5 for GPIO. SWD reserves
x=53.5..62.5, y=43.5..54.5. These top-side envelopes stay within the outline and
clear other component envelopes. The headers lie above the handle's power circuitry;
route USB with a continuous reference plane through this region.

Both faces reserve a 5 mm diameter screw-head envelope. The minimum checked
screw-head-to-component-envelope clearance is 0.628 mm. Exact cable housings,
cable bends, washers, case bosses, button travel, through-hole pin tails and
connector openings still need enclosure verification. J3 requires a compatible
unblocked ten-contact cable; pin 7 is electrically NC.

KiCad's placement DRC reports no courtyard overlaps, copper-clearance collisions,
silkscreen-to-pad collisions or schematic-parity issues. The report has 0
unconnected items. One warning is intentional:
J1's silkscreen at the board edge is clipped, so its board instance differs from
the stock footprint's graphics. Its electrical pads are unchanged. No DRC
exclusions are added. This is not a clean final-board DRC result.

Run KiCad DRC with schematic parity and then the independent placement checks:

```text
kicad-cli pcb drc --schematic-parity --format json -o placement-drc.json ping-pong.kicad_pcb
uv run python verify_placement.py
```

The verifier checks reference/value/footprint agreement, pad connectivity against
the exported schematic, actual coordinates and faces, outline continuity, component containment, screw envelopes, mating
envelopes, and MCU bypass proximity. It runs with KiCad's Python environment as
described in the repository README. Stored reports must be regenerated after edits.

JLCPCB is the selected manufacturer. [Manufacturing constraints](manufacturing.md)
define the working stackup target and outstanding fabrication checks.
The project contains the JLC04161H-3313 stackup and routing rules documented in
the manufacturing notes, including calculator-derived USB/MDI pair dimensions.
Current layer roles are top signals/power/components, two inner GND planes,
and bottom signals/power/components. Keep a continuous
ground reference under USB, RMII and MDI; route USB at 90 ohm differential and
MDI at 100 ohm differential. Review clock/return paths, RMII timing and pair
geometry before and after using an autorouter. The header corridor must preserve
that reference plane. Routing feasibility is not established by placement DRC.

The magjack central cable-side region (x=33..39, y=0.3..13) contains an all-layer
track/via/zone keepout; qualify its final extent against the connector drawing and
cable-side pads. Ground the jack shield and pin 8 as specified in the schematic.
U3 has a reserved copper area shown on the comments layer. Ground planes, regulator thermal
vias and local heat-spreading copper are implemented; Ethernet filtered analog distribution and PHY bias/reset are routed, together with [PHY straps and control](phy-control-routing.md).
USB detection/CC and all other PCB nets are connected.
PHY thermal-pad manufacturing qualification remains open. See [power routing](power-routing.md).
The <=75 C/W regulator thermal target requires layout and prototype qualification.

Schematic checks, placement checks and footprint pad mapping do not establish
signal integrity, USB current compliance, suspend performance or manufacturing
readiness. Prototype acceptance remains in [power-and-bringup.md](power-and-bringup.md).

J5 pin 9 is PA0 (U1 pin 23); PC2 is unconnected. GPIO_PA0 has a 37.330 mm
planar route at 0.15 mm width with two 0.50/0.20 mm through vias.
