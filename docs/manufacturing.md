# PCB manufacturing and routing constraints

Manufacturer: **JLCPCB**. The current board is a routed 72 x 125 mm,
four-layer prototype layout. No fabrication order or manufacturing-ready output exists.

## Configured stackup and routing rules

The KiCad board uses **JLC04161H-3313**, nominal 1.6 mm FR-4, 1 oz outer
copper and 0.5 oz inner copper, green solder mask and ENIG. Order this stackup
explicitly with controlled impedance; a generic four-layer order is insufficient.

| Layer / material | Thickness (mm) | Role / dielectric constant |
|---|---:|---|
| F.Cu | 0.035 | Top signals and components |
| 3313 prepreg | 0.0994 | Dk 4.1 |
| In1.Cu | 0.0152 | Continuous GND reference |
| FR-4 core | 1.265 | Dk 4.6 |
| In2.Cu | 0.0152 | GND reference; any future slow signals/power regions must preserve critical return paths |
| 3313 prepreg | 0.0994 | Dk 4.1 |
| B.Cu | 0.035 | Bottom signals and components |

These published copper/dielectric layers total 1.5642 mm. The calculator labels
this stackup approximately 1.56 mm finished, +/-10%, in the nominal 1.6 mm option.
KiCad retains the nominal 1.6 mm board thickness; its mask model adds 0.01524 mm
per face (total modeled stack 1.59468 mm). The manufacturer's mask calculation
uses Dk 3.8, 0.03048 mm coating above substrate/between traces and 0.01524 mm
above traces. A flat KiCad mask layer cannot represent that full profile.
Dielectric loss tangent 0.02 and mask loss tangent zero are display/model
placeholders, not characterized simulation data. Confirm finished thickness with
the fabrication order for enclosure work. [JLCPCB stackup data](https://jlcpcb.com/impedance)

### Trace geometry

Results from the [JLCPCB calculator](https://jlcpcb.com/pcb-impedance-calculator),
checked 2026-09-17: rigid, four layers, nominal 1.6 mm, 1 oz outer/0.5 oz inner,
JLC04161H-3313, differential pair **non-coplanar with solder mask**, signal L1,
reference L2, no top reference, width/spacing complement disabled. Its displayed
0.5% solver tolerance is not the manufacturing impedance tolerance.

| Net class | Target | Track / pair width (mm) | Pair edge gap (mm) |
|---|---|---:|---:|
| USB90 | 90 ohm differential | 0.1356 | 0.1501 |
| Ethernet100 | 100 ohm differential | 0.1321 | 0.3000 |
| RMII | Short digital interconnect | 0.15 | Not applicable |
| Clock | Short clock/crystal interconnect | 0.15 | Not applicable |
| Default | Ordinary signals | 0.20 | Not applicable |
| Power | Power/GND starting width | 0.50 | Not applicable |

USB calculator input gap was 0.15 mm; Ethernet input gap was 0.30 mm. The table
records returned dimensions. Bottom-layer use assumes the symmetric dielectric
and a continuous GND region on In2.Cu beneath the entire route. Never cross power
island boundaries. RMII/Clock widths are practical routing defaults, not a
claimed 50 ohm solution. Power trunks, pin escapes and thermal copper require
current/voltage-drop review during routing; 0.50 mm is not an enforced minimum
on narrow IC-pad escapes.

The project assigns net classes and width/via presets. `ping-pong.kicad_dru`
enforces differential widths/gaps, outer-layer-only critical tracks, no tracks
on the L2 reference plane, ordinary through vias with at least 0.30 mm drill, PTH
hole-to-other-net copper spacing of 0.30 mm and component hole separation of
0.45 mm. Keep the rules file with the project. The differential corridor rule
holds unrelated same-layer copper pours 0.50 mm away. Keep other traces similarly
clear where possible; pad fanouts, coupling interruptions and reference-plane
continuity require manual review. [USB routing](usb-routing.md) records USB geometry and connector via tenting.
[Ethernet MDI routing](mdi-routing.md) records pair lengths, fanouts and capacitor placement.
[RMII routing](rmii-routing.md) records prototype
geometry targets and measured paths; electrical timing qualification remains open.

USB pair names are `USB_P` / `USB_N` at the MCU and `USB_CONN_P` / `USB_CONN_N`
at the connector side of the data switch; P is D+ and N is D-. Ethernet uses
`MDI_TX_P/N` and `MDI_RX_P/N`. These suffixes let KiCad recognize each pair.
[KiCad differential-pair routing](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#routing-differential-pairs)

Keep USB, MDI, clocks, decoupling and regulator power/ground under manual routing
control. An autorouter may handle remaining signals under the same rules.

## Manufacturing checks

The following are project routing targets, not a claim that the routed layout
has passed fabrication review:

| Feature | Target / required action |
|---|---|
| Ordinary signal track | 0.20 mm preferred; 0.127 mm minimum for escape routing |
| Copper clearance | 0.127 mm minimum; separately check fine-pitch pad-to-pad spacing |
| Ordinary routing via | 0.60 mm diameter / 0.30 mm drill |
| PA0 expansion escape vias | Two tented through vias, 0.50 mm diameter / 0.20 mm drill, 0.15 mm annular ring |
| Copper to routed board edge | 0.30 mm minimum |
| Inner-plane antipads | Check drill-to-copper clearance by hole type, including PTH connectors |
| Power distribution | Size for the 450 mA input ceiling and local branch currents; do not use the signal default blindly |
| Surface finish | ENIG is the working preference for flat fine-pitch solder lands |
| Solder mask | Green is the working preference; review dams around fine-pitch packages |
| Silkscreen | At least 1.0 mm text height and 0.15 mm stroke; existing 0.8 mm labels need resizing/repositioning |
| PHY exposed pad | Stock footprint includes 0.20 mm thermal holes; define filling/capping and stencil treatment before assembly |
| Regulator exposed pad | Ground copper on both faces, internal ground planes and four 0.60/0.30 mm thermal vias outside the paste area; thermal performance and assembly processing remain unqualified |

JLCPCB specifies 0.20 mm inner-layer via-hole-to-copper clearance and 0.30 mm for
PTH pad holes. Its published silkscreen minimums are 1.0 mm height, 0.15 mm line
width and 0.15 mm pad clearance. Small thermal holes can carry additional process
costs; solder-mask tenting is not equivalent to filled/capped via-in-pad processing.
[JLCPCB capabilities](https://jlcpcb.com/capabilities/Capab)

## Release gates

Prototype routing follows the [Nucleo reference approach](nucleo-layout-reference.md).
Release requires the [RMII timing budget](routing-readiness.md) to be
resolved. The nominal-period transmit setup budget leaves 1 ns for clock-path,
additional transmit-path delays and uncertainty; the isolation switch's
ideal-source delay does not establish system timing.

The stackup and routing rules are configured; thermal-hole processing and existing
small silkscreen labels still require resolution. Final release requires completed
routing and plane fills, electrical/clearance DRC, impedance and return-path review,
thermal review, and manufacturer DFM review of the exported fabrication files.
The present placement DRC does not cover those release gates.

Assembly service, panel tooling, exact supplier components, quantities and the
final quotation remain unspecified. The design includes components on both faces
and a through-hole magjack. Case clearance remains subject to the model limitations
in [3D model notes](../hardware/ping-pong/3dmodels/README.md).

Manufacturer specifications checked 2026-09-17. Impedance is a design target;
request fabrication confirmation and controlled-impedance testing at release.

[Power routing](power-routing.md) specifies the primary supply pours, local bypass
connections and Ethernet analog distribution. Both inner layers retain GND.

[Return-path and fanout review](return-path-review.md) records prototype geometry checks and
the constraints for an ordinary-signal autorouter trial.

The GPIO_PA0 via rule permits 0.50/0.20 mm through vias; other routing vias
retain the 0.60/0.30 mm minimum. The global diameter minimum is 0.50 mm,
with the ordinary-net minimum enforced by the custom rule. This size is within
[JLCPCB multilayer capabilities](https://jlcpcb.com/capabilities/Capab), checked
2026-09-18. PA0 uses outer-layer routing; both inner layers remain GND.
