# Ping Pong schematic

Open `ping-pong.kicad_pro` with KiCad 10, then open the schematic editor.
`ping-pong.kicad_sch` is the root sheet. Double-click a hierarchical block to open
its circuit. `ping-pong.pdf` contains all eight pages.

| Page | Circuit |
|---|---|
| 1 | Block diagram and hierarchical connections |
| 2 | USB-C, CC current detection, BC1.2 detection, USB data and ESD |
| 3 | 3.3 V regulator, PHY supply switch, analog filter and PHY reset bias |
| 4 | STM32F407, HSE crystal, boot straps and decoupling |
| 5 | LAN8742A, oscillator, RMII isolation and straps |
| 6 | Magjack, MDI terminations, ESD and PHY decoupling |
| 7 | RGB LEDs, status LEDs, four user buttons, reset and BOOT0 |
| 8 | Top-side SWD/UART/GPIO headers and mounting holes |

Matching labels connect wires within a sheet. Hierarchical ports carry connections
between sheets through page 1; there are no hidden cross-sheet signal connections.
J4 and J5 are intentionally DNP, so KiCad draws a cross through them.

## Validation

The capture contains 108 physical references and 100 named nets. `erc.json` records
KiCad 10.0.6 ERC with zero errors and warnings; no ERC exclusions are added.
`verify_capture.py` checks KiCad's exported `netlist.xml` against the pin-level
contract in `capture-manifest.json`, including opens, shorts, unexpected pins,
VDDCR isolation, USB, PHY power/reset, RGB mapping and UART power isolation.
It also checks values, footprint assignments and all symbol pin numbers against
the pads of the 108 assigned footprints, including unused pins. Pad-number agreement
does not establish correct dimensions, orientation or manufacturer land patterns.

After editing the circuit, regenerate `netlist.xml` (`kicadxml` format) and
`erc.json` with KiCad, update the connectivity contract when intended wiring
changes, then run from this directory:

```text
uv run python verify_capture.py --require-footprints
```

Use `--footprint-root` to specify the KiCad footprint library directory on other
systems. `--require-footprints` additionally enforces complete footprint assignment;
all 108 references pass that gate.

The PDF is visually checked. These checks do not establish measured USB compliance,
signal integrity, timing accuracy, thermal performance, or manufacturing readiness.
The native `ping-pong.kicad_pcb` contains a partial layout: 72 x 125 mm, four layers,
108 references, ground planes, primary power distribution, local decoupling/thermal copper, clock, RMII, USB data and Ethernet MDI routes. See [PCB placement](../../docs/pcb-placement.md)
for previews, placement checks and routing constraints. `placement-drc.json` retains
3 unconnected items and one documented J1 silkscreen/library warning.
GPIO_PA3, GPIO_PC2 and USB CC2 remain open.
Power and ground connectivity checks pass. See [power status](../../docs/power-routing.md).
There are no schematic-parity issues or detected placement clearance collisions.
Run `uv run python verify_placement.py` and `uv run python verify_routing.py`
after regenerating `placement-drc.json` with KiCad's schematic-parity check.
The routing check verifies the implemented clock connections, ground zones and
via geometry. `uv run python verify_rmii.py` measures RMII paths and checks
ground references. Neither check qualifies the incomplete board for manufacture.
See [RMII routing and inspection images](../../docs/rmii-routing.md) and
[USB routing and inspection images](../../docs/usb-routing.md), plus
[Ethernet MDI routing](../../docs/mdi-routing.md).
`uv run python verify_mdi.py` verifies MDI paths, ESD and termination connections,
matched via counts and ground references.
`uv run python verify_usb.py` checks both plug orientations, path lengths,
via counts and adjacent ground-plane coverage.

## Symbols and footprint status

`PingPong.kicad_sym` and `sym-lib-table` keep all symbols local to the project.
Standard symbol graphics and pin definitions derive from the installed KiCad 10
libraries. Project-specific definitions cover the AP7361C DFN regulator,
SN74CB3Q3245 bus switch and HR911105A magjack. The TUSB320LAI symbol describes GPIO
mode; LAN8742A pin 6 is a power output with the internal regulator enabled.
TPS22919 QOD is represented as a passive analog discharge node: it is tied to OUT,
and the discharge FET is active only while the load switch is off.

The EKINGLUX E6C0606RGBC3UDA pin mapping is 1 blue cathode, 2 common anode,
3 green cathode, 4 red cathode, per the manufacturer drawing in
`../../docs/reference/e6c0606rgbc3uda-datasheet.pdf` (page 8).
U3 uses pad 9 for its exposed ground pad. J2's symbol pin SH connects both
physical shield tabs in the stock footprint. Local footprints define the Diodes
DFN regulator, EKINGLUX RGB LED, Samtec SWD connector and mounting holes.
All other footprints use stock KiCad libraries. Geometry evidence and assembly
constraints are in [footprint-review.md](../../docs/footprint-review.md).
3D model coverage and preview limitations are in [3dmodels/README.md](3dmodels/README.md).

J3 has all ten contacts; pin 7 is NC. Its keyed housing requires a compatible
unblocked cable. J4/J5 remain top-side DNP. Four holes use 2.8 mm NPTH with 5 mm
screw-head envelopes on both faces. Coordinates are in `placement.json`. Case
clearances, thermal-via qualification, stencil settings and exact custom-part 3D models remain open.

The BOM CSV contains exact schematic values, references and footprint identifiers.
Its workbook includes an engineering view and a JLCPCB view; supplier availability,
passive selections and unpriced lines require procurement qualification.

During layout, place bypass capacitors at their IC pins even when shown on another
sheet, qualify the regulator ground copper and thermal vias, preserve the magjack
cable-side isolation region, and apply USB/MDI differential-pair and RMII clock
routing constraints. Prototype acceptance includes USB enumeration/current limits,
suspend current, inrush, PHY-off back-power, clock/reset timing and regulator
temperature at 40 C local ambient. See the acceptance limits in the documents below.

Circuit specifications and acceptance limits are in `../../docs/architecture.md`,
`../../docs/power-and-bringup.md` and `../../docs/firmware-contract.md`.

Standard library symbols are by the KiCad library contributors, under
[CC BY-SA 4.0 with the KiCad design exception](https://www.kicad.org/libraries/license/).

[Power routing](../../docs/power-routing.md) describes the primary supply pours and local decoupling.
Run `uv run python hardware/ping-pong/verify_power.py` from the project root to check supply connectivity.

[PHY strap and control routing](../../docs/phy-control-routing.md) is checked with
`uv run python hardware/ping-pong/verify_phy_control.py` from the project root.

[Return-path and fanout review](../../docs/return-path-review.md) records prototype geometry checks and
the constraints for an ordinary-signal autorouter trial.
