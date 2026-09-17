# Nucleo layout reference

Reference: ST MB1137 revision B-01, the Nucleo-144 board design distributed with
the [NUCLEO-F429ZI design resources](https://www.st.com/en/evaluation-tools/nucleo-f429zi.html).
The local [Altium PCB and schematic sources](reference/nucleo_144pins_sch/NUCLEO-144pins_Altium_Schematics-Layout/)
provide the layout evidence. Measurements below use KiCad 10's Altium import of
`MB1137.PcbDoc`; they are CAD measurements, not measurements of manufactured boards.

## Applicable reference choices

- LAN8742A supplies the 50 MHz RMII reference clock to the MCU.
- Clock and PHY receive signals have 33 ohm series resistors. R48 is the clock
  resistor; R40/R42/R45 serve CRS_DV/RXD0/RXD1.
- The imported stack has six copper layers: top, GND, signal, power, GND, bottom.
  Outer-layer routes therefore have adjacent ground references.
- The PHY, magnetics and Ethernet connector form a compact group. MCU and PHY
  footprint anchors are approximately 32.4 mm apart.
- The clock copper is on the top layer. Some RMII and MDI nets use both faces.
  Avoiding every signal via is not a requirement demonstrated by this reference.

| Reference net | Total planar copper length | Vias | Signal layers |
|---|---:|---:|---|
| Clock after R48, `NetR48_2` | 61.009 mm | 0 | Top |
| Clock before R48, `NetR47_2` | 3.738 mm | 0 | Top |
| `TD_P` | 22.574 mm | 0 | Top |
| `TD_N` | 21.610 mm | 0 | Top |
| `RD_P` | 17.709 mm | 3 | Top and bottom |
| `RD_N` | 17.889 mm | 3 | Top and bottom |

Lengths sum every track segment belonging to the named net, including branches;
they exclude component and vertical via lengths. They must not be interpreted as
point-to-point timing limits or differential-pair skew specifications. The clock
tracks are 0.127 mm wide. MDI track widths include 0.127, 0.1295 and 0.1524 mm.
These dimensions belong to ST's stackup and do not establish impedance on Ping Pong.

## Ping Pong routing approach

Ping Pong uses its own four-layer JLCPCB stackup and calculated USB/MDI dimensions.
In1.Cu is a ground reference plane. In2.Cu is also ground in the current partial
layout, providing a return reference for bottom-side clock routes and USB
routing. Any subsequent power region or signal on In2.Cu must preserve the ground
under critical bottom-side signals.

The 25 MHz oscillator-to-PHY connection is on top, through R35. The MCU crystal
and its load capacitors are underneath the MCU; each crystal signal has one
through-via transition, with nearby ground connections. The regulator has local
input/output wiring, ground heat-spreading copper on both faces, and four ground
thermal vias outside the exposed-pad paste area.

For RMII, place source resistors close to the corresponding PHY pins, minimize
clock and TX path lengths, avoid unnecessary stubs and serpentine matching, and
use deliberate layer transitions with nearby ground returns where pin ordering
requires crossings. The [RMII layout](rmii-routing.md) places the isolation switch
beside the PHY, with the receive resistors below their source pins. USB data and Ethernet MDI pairs are routed.

Nucleo has no equivalent of Ping Pong's U9 isolation switch in the RMII TX path.
Its layout supports a practical prototype approach, but does not qualify U9's
extra loading, our clock source, four-layer geometry, regulator temperature or
USB power policy. [RMII timing qualification](routing-readiness.md) remains required
before design release. Prototype routing can proceed while that qualification is open.

[Power routing](power-routing.md) specifies the primary supply pours, local bypass
connections and remaining Ethernet analog distribution. Both inner layers retain GND.
