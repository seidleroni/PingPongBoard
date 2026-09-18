# USB data routing

The USB full-speed data path is routed from J1 through the USBLC6-2SC6
protection device U4 and BQ24392 switch U7 to STM32 pins PA11/PA12.
USB power and local decoupling are implemented; CC and control wiring
remain incomplete. See [power routing](power-routing.md). This is a partial prototype layout, not a fabrication release.

[Top copper inspection](usb-top.png) | [Underside copper inspection](usb-bottom.png)

Both images use through-board coordinates; orange is D−, blue is D+, and green
is ground. Pads are simplified bounding boxes. Inspect actual pad shapes and
filled reference planes in KiCad before release.

The long pair runs on F.Cu outside the left end of the GPIO header, then through
the handle to U7. In1.Cu supplies its ground reference. The U4-to-U7 pair runs on
B.Cu over In2.Cu ground. Coupled sections use 0.1356 mm tracks and 0.1501 mm edge
spacing, the project's calculated 90-ohm geometry for the specified stackup.
Impedance remains subject to fabrication confirmation and prototype validation.

J1's interleaved duplicate contacts merge near the connector. Each contact's path
to U7 uses one signal via; each U7-to-MCU path uses one signal via. Connector,
ESD-package, switch-pad and via breakouts are locally uncoupled and do not maintain
90-ohm geometry throughout. U4 is on the underside at (36, 112.5), rotated 90
degrees. Copper connects both pads of each ESD channel in a flow-through path.
U4 and U7 ground pins have short connections to through vias and the ground planes.

| Copper path | D+ length | D− length | Absolute mismatch |
|---|---:|---:|---:|
| J1 A6/A7 to U7 | 17.332 mm | 17.302 mm | 0.030 mm |
| J1 B6/B7 to U7 | 17.332 mm | 17.302 mm | 0.030 mm |
| U7 to MCU | 63.954 mm | 64.024 mm | 0.070 mm |
| Sum, either plug orientation | 81.286 mm | 81.326 mm | 0.040 mm |

Lengths are shortest planar pad-centre copper paths, excluding package internal
paths and vertical via lengths. They do not establish electrical delay matching.
The branched connector net's total copper length is not the contact-to-MCU path.

`uv run python verify_usb.py --output usb-audit.json` in `hardware/ping-pong`
checks both plug orientations, matched via counts, a 0.5 mm geometric mismatch
limit, track width and adjacent ground reference. It samples track centres and
edges every 0.1 mm or less, exempting points within 0.65 mm of a via antipad.
The stored audit records 4,954 covered samples and 323 exempted samples. All five
USB signal vias have a ground through connection within 1.422 mm.
This sampling is a geometric check, not an electromagnetic simulation.

USB and associated ground vias are 0.6 mm diameter with 0.3 mm drills, tented on
both faces. Connector vias beneath the housing require confirmation of solder-mask
coverage with the fabricator and assembly review; tenting is not via filling or
capping. Final checks must include ESD return paths, powered switch operation,
enumeration in both plug orientations, suspend behavior and USB signal quality.

The current schematic-parity DRC has no USB opens, pair-spacing, clearance or
parity errors. The board retains 1 unconnected item on other nets and the
documented J1 footprint-graphics warning, with no DRC exclusions.

CC1 and CC2 are connected to U6 on the outer copper layers. R36 is at
(46.25, 109.5) mm on B.Cu. The USB differential routing retains its specified
widths and measured paths.
