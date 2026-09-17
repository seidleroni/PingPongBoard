# PCB placement

`hardware/ping-pong/ping-pong.kicad_pcb` is a KiCad 10 placement-only board with all
108 schematic references. It has no tracks, vias added for routing, or filled
copper planes. It is not ready for fabrication or electrical testing.

The board is 28 x 110 mm, 1.6 mm thick, with four copper layers. Coordinates
are in millimetres from the USB-end left corner, looking at the top face.
`hardware/ping-pong/placement.json` records each footprint's anchor, rotation and face.
Footprint anchors are not necessarily body centres.

[Top and underside placement drawing](placement-study.svg)

For 3D inspection, open the PCB and press Alt+3. All component references have
model assignments. The [3D model notes](../hardware/ping-pong/3dmodels/README.md)
identify simplified previews and their limits. Press D in the viewer to show
the DNP UART/GPIO headers. Exact enclosure-qualified STEP models remain open.

| Item | Placement / access |
|---|---|
| USB J1 | Top, centred at x=14; mouth at USB edge |
| Magjack J2 | Top, centred at x=14; mouth at opposite edge |
| MCU U1 | Top, anchor (14, 36) |
| RMII switch U9 / PHY U2 | Top, anchors (14, 73.5) / (14, 81) |
| UART J4 | Top, pin 1 at (23, 54); DNP |
| GPIO J5 | Top, pin 1 at (5, 51); DNP |
| SWD J3 | Top, anchor (14, 55); pin 1 toward USB |
| Regulator U3 | Underside, anchor (21, 17) |
| Holes H1-H4 | (3, 3), (25, 3), (3, 85), (25, 85); 2.8 mm NPTH |

UART and GPIO pin 1 face the USB end. Their provisional mating envelopes are
x=19.5..26.5, y=50.75..69.95 for UART and x=1.5..8.5, y=47.93..76.93 for GPIO.
SWD reserves x=9.5..18.5, y=49.5..60.5 (9 x 11 mm) between the headers.
The SWD envelope has 1 mm lateral clearance to each adjacent mating envelope.
These provisional envelopes appear on the drawing layer; cable strain relief and
bend space require checking against the selected debug cable. Both faces reserve a 5 mm diameter
screw-head envelope. Exact cable housings, washers, case bosses, button travel,
through-hole pin tails and connector openings still need enclosure verification.
J3 requires a compatible unblocked ten-contact cable; pin 7 is electrically NC.

KiCad's placement DRC reports no courtyard overlaps, copper-clearance collisions,
silkscreen-to-pad collisions or schematic-parity issues. The report retains 304
unconnected items because the board is unrouted. One warning is intentional:
J1's silkscreen at the board edge is clipped, so its board instance differs from
the stock footprint's graphics. Its electrical pads are unchanged. No DRC
exclusions are added. This is not a clean final-board DRC result.

Run KiCad DRC with schematic parity and then the independent placement checks:

```text
kicad-cli pcb drc --schematic-parity --format json -o placement-drc.json ping-pong.kicad_pcb
uv run python verify_placement.py
```

The verifier checks reference/value/footprint agreement, pad connectivity against
the exported schematic, actual coordinates and faces, screw envelopes, mating
envelopes, and MCU bypass proximity. It runs with KiCad's Python environment as
described in the repository README. Stored reports must be regenerated after edits.

JLCPCB is the selected manufacturer. [Manufacturing constraints](manufacturing.md)
define the working stackup target and outstanding fabrication checks.
Routing requires a specified fabrication stackup and impedance calculation.
Intended layer roles are top signals/components, continuous GND, power/slow
signals, and bottom signals/components. Default trace/pair dimensions in the
project are placeholders, not qualified impedance settings. Keep a continuous
ground reference under USB, RMII and MDI; route USB at 90 ohm differential and
MDI at 100 ohm differential. Review clock/return paths, RMII timing and pair
geometry before and after using an autorouter. The header corridor must preserve
that reference plane. Routing feasibility is not established by placement DRC.

The magjack central cable-side region (x=11..17, y=97..109.7) contains an all-layer
track/via/zone keepout; qualify its final extent against the connector drawing and
cable-side pads. Ground the jack shield and pin 8 as specified in the schematic.
U3 has a reserved copper area shown on the comments layer. Ground planes, thermal
vias, regulator heat spreading and PHY thermal-pad processing are not implemented.
The <=75 C/W regulator thermal target requires layout and prototype qualification.

Schematic checks, placement checks and footprint pad mapping do not establish
signal integrity, USB current compliance, suspend performance or manufacturing
readiness. Prototype acceptance remains in [power-and-bringup.md](power-and-bringup.md).
