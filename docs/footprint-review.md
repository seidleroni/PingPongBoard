# Footprints and assembly constraints

All 108 physical references, including DNP headers and four mounting holes, have
KiCad footprints. `hardware/ping-pong/verify_capture.py --require-footprints` compares
every symbol pin, including NC pins, with the complete footprint pad-number set.
The BOM CSV includes the exact footprint identifier for each group.

The installed stock library is KiCad 10. Manufacturer drawing geometry checks below
cover the connector, crystal, RGB and regulator assignments. Final supplier substitutions,
stencil settings, mating hardware and the routed PCB still require manufacturing review.

| Reference | Footprint | Geometry and pin mapping |
|---|---|---|
| J1 | `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` | HRO drawing: 0.5 mm signal pitch, 5.78 mm locating-peg spacing, 8.65 mm shield-row spacing; A/B contacts and shield match. Common VBUS/GND contacts share land areas. |
| J2 | `Connector_RJ:RJ45_Hanrun_HR911105A_Horizontal` | HanRun body 16 x 21.4 mm; stock signal, LED, shield and locating-hole pattern. Symbol pin `SH` connects both physical shield tabs; pin 8 is also GND. |
| J3 | `Pinger:Samtec_FTSH-105-01-L-DV-K-P-TR` | Samtec PCB drawing Rev H: 1.27 mm pitch, 2.79 x 0.74 mm lands, 6.86 mm outer land span. Local footprint has all ten contacts, odd row left, pin 1 at upper left. No locating holes. |
| U3 | `Pinger:AP7361C_U-DFN3030-8_TypeE` | Diodes DS37274 Rev 5-2, page 20: 0.65 mm pitch; 0.65 x 0.30 mm lands, 2.75 mm row-center spacing, exposed pad 1.60 x 2.35 mm. Pad 9 is GND. |
| U6 | `Package_DFN_QFN:Texas_X2QFN-12_1.6x1.6mm_P0.4mm` | TI RWB0012A drawing: 0.4 mm pitch, 0.2 mm land width; pin order and inner land edges match. Stock lands extend their outer toes 0.15 mm beyond TI's example. No exposed pad. |
| Y1 | `Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm` | Yajingxin TAXM8M4RFDCET2T drawing: lands 1.4 x 1.2 mm, gaps 0.8 x 0.5 mm; pins 1/3 crystal, 2/4 case GND. |
| D3-D5 | `Pinger:LED_EKINGLUX_E6C0606RGBC3UDA` | EKINGLUX V2.2 page 8: 0.6 x 0.7 mm lands, overall 2.0 x 1.7 mm. Top view: 1 blue upper left, 2 common anode upper right, 3 green lower left, 4 red lower right. |
| SW1-SW6 | `Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A` | XKB drawing A0: 1.0 x 0.75 mm lands, 7.0 x 4.5 mm outer span. A/B form contact 1, C/D contact 2; duplicated pad numbers express the internal connections. |
| H1-H4 | `Pinger:MountingHole_2.8mm_M2.5` | 2.8 mm NPTH; 5 mm screw-head envelope on both faces. No copper pad. |

J3's **-K keys the housing**, **-P specifies the pick-and-place pad**, and **-TR
specifies packaging**. This exact part has neither a -007 contact omission nor
-A alignment posts. Pin 7 is electrically NC but physically present. The mating
debug cable must have an unblocked pin-7 cavity and compatible housing. Confirm
that cable before ordering; a blocked Cortex Debug cable cannot simply be forced on.
Place J3 on top at zero rotation, with the odd-numbered row on the left and pin 1 toward Ethernet; do not mirror pad numbers.

U3 has four exposed-pad stencil apertures with approximately 65% paste coverage.
Thermal vias, via tenting/filling and final stencil reduction belong to PCB/assembly
design. Its land pattern alone does not establish the <=75 C/W thermal target.
Custom SMD footprints have fabrication outlines, courtyards and pin-1 silk markers.
They do not include exact 3D body models; enclosure STEP validation remains open.

The 72 x 125 mm paddle PCB has four 2.8 mm NPTH holes at (12, 17), (60, 17),
(28, 114) and (44, 114) mm from the upper-left outline bounding-box corner, with 5 mm screw-head
envelopes on both faces. J4/J5 are top-side DNP headers with mating space reserved.
See [pcb-placement.md](pcb-placement.md) for mechanical checks and open enclosure
qualification. J1's board-instance silkscreen is clipped at the USB board edge;
its pad geometry and assigned stock footprint identifier are unchanged. KiCad
reports this cosmetic library mismatch; it is not suppressed.

Drawing sources, retrieved 2026-09-16:

- [Samtec part drawing](reference/ui/ftsh-dv-drawing.pdf) and [PCB land pattern](reference/ui/ftsh-dv-footprint.pdf).
- [HRO USB-C](reference/usb-power/hro-type-c-31-m-12-drawing.pdf), [HanRun magjack](reference/ethernet/hr911105a-datasheet.pdf), and [XKB switch](reference/ui/ts-1187a-drawing.pdf).
- [Diodes regulator](reference/usb-power/ap7361c-datasheet.pdf), [TI CC controller](reference/usb-power/tusb320lai-datasheet.pdf), [Yajingxin crystal](reference/mcu/taxm8m4rfdcet2t-datasheet.pdf), and [EKINGLUX RGB](reference/ui/e6c0606rgbc3uda-datasheet.pdf).
