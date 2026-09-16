# Pinger schematic

Open `pinger.kicad_pro` with KiCad 10, then open the schematic editor.
`pinger.kicad_sch` is the root sheet. Double-click a hierarchical block to open
its circuit. `pinger.pdf` contains all eight pages.

| Page | Circuit |
|---|---|
| 1 | Block diagram and hierarchical connections |
| 2 | USB-C, CC current detection, BC1.2 detection, USB data and ESD |
| 3 | 3.3 V regulator, PHY supply switch, analog filter and reset coupling |
| 4 | STM32F407, HSE crystal, boot straps and decoupling |
| 5 | LAN8742A, oscillator, RMII isolation and straps |
| 6 | Magjack, MDI terminations, ESD and PHY decoupling |
| 7 | RGB LEDs, status LEDs, four user buttons, reset and BOOT0 |
| 8 | SWD, top-side UART/GPIO headers and mounting holes |

Matching labels connect wires within a sheet. Hierarchical ports carry connections
between sheets through page 1; there are no hidden cross-sheet signal connections.
J4 and J5 are intentionally DNP, so KiCad draws a cross through them.

## Validation

The capture contains 110 physical references and 102 named nets. `erc.json` records
KiCad 10.0.6 ERC with zero errors and warnings; no ERC exclusions are added.
`verify_capture.py` checks KiCad's exported `netlist.xml` against the pin-level
contract in `capture-manifest.json`, including opens, shorts, unexpected pins,
VDDCR isolation, USB, PHY power/reset, RGB mapping and UART power isolation.

After editing the circuit, regenerate `netlist.xml` (`kicadxml` format) and
`erc.json` with KiCad, update the connectivity contract when intended wiring
changes, then run from this directory:

```text
uv run python verify_capture.py
```

The PDF is visually checked. These checks do not establish measured USB compliance,
signal integrity, timing accuracy, thermal performance, or manufacturing readiness.
There is no PCB layout in this project.

## Symbols and footprint status

`Pinger.kicad_sym` and `sym-lib-table` keep all symbols local to the project.
Standard symbol graphics and pin definitions derive from the installed KiCad 10
libraries. Project-specific definitions cover the AP7361C DFN regulator,
SN74CB3Q3245 bus switch and HR911105A magjack. The TUSB320LAI symbol describes GPIO
mode; LAN8742A pin 6 is a power output with the internal regulator enabled.
TPS22919 QOD is represented as a passive analog discharge node: it is tied to OUT,
and the discharge FET is active only while the load switch is off.

The EKINGLUX E6C0606RGBC3UDA pin mapping is 1 blue cathode, 2 common anode,
3 green cathode, 4 red cathode, per the manufacturer drawing in
`../../docs/reference/e6c0606rgbc3uda-datasheet.pdf` (page 8).
U3 uses pad 9 for its exposed ground pad. J2 uses pads 13/14 for its shield tabs;
the eventual footprint must preserve these assignments.

Footprints are unassigned for J1, J2, J3, U3, U6, Y1, D3-D5 and SW1-SW6.
Select and verify the exact manufacturer land patterns before PCB layout.
Assigned standard footprints also require manufacturer drawing verification.
The local mounting-hole footprint has a 2.8 mm NPTH and a 5 mm screw-head envelope
on both sides. Hole coordinates remain a PCB placement task.

Circuit specifications and acceptance limits are in `../../docs/architecture.md`,
`../../docs/power-and-bringup.md` and `../../docs/firmware-contract.md`.

Standard library symbols are by the KiCad library contributors, under
[CC BY-SA 4.0 with the KiCad design exception](https://www.kicad.org/libraries/license/).
