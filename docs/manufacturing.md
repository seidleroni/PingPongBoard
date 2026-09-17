# PCB manufacturing and routing constraints

Manufacturer: **JLCPCB**. The current board is an unrouted 72 x 125 mm,
four-layer placement. No fabrication order or manufacturing-ready output exists.

## Routing target

Use a nominal 1.6 mm FR-4 board, 1 oz outer copper and 0.5 oz inner copper.
The working stackup target is **JLC04161H-3313**: 0.0994 mm prepreg between
each outer layer and the adjacent inner layer, with a 1.265 mm central core.
JLCPCB lists prepreg Dk=4.1 and core Dk=4.6. These published inputs require
reconciliation with the selected order options and impedance calculator before
entering a final KiCad stackup. Nominal finished board thickness is not the sum
of the listed dielectric thicknesses alone. [JLCPCB stackups](https://jlcpcb.com/impedance)

This stackup is an engineering routing target; it is not yet encoded in the PCB.
Its thin outer dielectric is useful for routing near the small IC pads while
keeping a nearby reference plane. Layer roles are top signals/components,
continuous GND, power/slow signals, and bottom signals/components. Bottom critical
signals require an uninterrupted GND reference region on the adjacent inner layer;
do not route them across power-island boundaries.

USB requires 90 ohm differential routing; Ethernet MDI requires 100 ohm.
Calculate widths and gaps using JLCPCB's calculator for the selected stackup,
copper and solder mask. Do not use the project's current 0.15 mm pair dimensions
as qualified impedance geometry. Record calculator inputs/results before routing.
Keep USB, MDI, clocks, decoupling and regulator power/ground under manual routing
control; an autorouter can handle remaining signals subject to the same rules.

## Manufacturing checks

The following are project routing targets, not a claim that the unrouted board
has passed fabrication review:

| Feature | Target / required action |
|---|---|
| Ordinary signal track | 0.20 mm preferred; 0.127 mm minimum for escape routing |
| Copper clearance | 0.127 mm minimum; separately check fine-pitch pad-to-pad spacing |
| Ordinary routing via | 0.60 mm diameter / 0.30 mm drill |
| Copper to routed board edge | 0.30 mm minimum |
| Inner-plane antipads | Check drill-to-copper clearance by hole type, including PTH connectors |
| Power distribution | Size for the 450 mA input ceiling and local branch currents; do not use the signal default blindly |
| Surface finish | ENIG is the working preference for flat fine-pitch solder lands |
| Solder mask | Green is the working preference; review dams around fine-pitch packages |
| Silkscreen | At least 1.0 mm text height and 0.15 mm stroke; existing 0.8 mm labels need resizing/repositioning |
| PHY exposed pad | Stock footprint includes 0.20 mm thermal holes; define filling/capping and stencil treatment before assembly |
| Regulator exposed pad | Provide ground copper and qualified thermal vias; thermal target remains unproven |

JLCPCB specifies 0.20 mm inner-layer via-hole-to-copper clearance and 0.30 mm for
PTH pad holes. Its published silkscreen minimums are 1.0 mm height, 0.15 mm line
width and 0.15 mm pad clearance. Small thermal holes can carry additional process
costs; solder-mask tenting is not equivalent to filled/capped via-in-pad processing.
[JLCPCB capabilities](https://jlcpcb.com/capabilities/Capab)

## Release gates

Resolve the stackup/calculator inputs, thermal-hole process and silkscreen sizing;
then encode and check the routing rules in KiCad. Final release requires completed
routing and plane fills, electrical/clearance DRC, impedance and return-path review,
thermal review, and manufacturer DFM review of the exported fabrication files.
The present placement DRC does not cover those release gates.

Assembly service, panel tooling, exact supplier components, quantities and the
final quotation remain unspecified. The design includes components on both faces
and a through-hole magjack. Case clearance remains subject to the model limitations
in [3D model notes](../hardware/ping-pong/3dmodels/README.md).

Manufacturer specifications checked 2026-09-16.
