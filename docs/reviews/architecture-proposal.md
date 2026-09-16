# Pinger architecture proposal

Status: **proposed, awaiting user approval; not captured or qualified**.
This document specifies a candidate circuit. The KiCad schematic, manufacturing
BOM and current-design specifications are separate and remain unchanged.

The product is a USB-powered Ethernet pinger with STM32F407VET6 and LAN8742A,
ROM USB DFU, four user buttons, three RGB indicators, top-side UART/GPIO and no
power-source selector jumper. The enclosure study targets 25 x 100 mm; exact
dimensions are subject to connector, screw and routing clearances.

## Recommended circuit

The candidate supports active PC USB data ports and recognized standalone
USB-A/USB-C charging supplies. Unknown sources cannot be assumed to support the
operating current merely because 5 V is present. Cost and component count are
secondary to retaining that automatic behavior.

```mermaid
flowchart LR
  USB[USB-C receptacle] -->|VBUS| LDO[AP7361C / 3.3 V]
  USB -->|CC1 and CC2| CC[TUSB320LAI]
  USB -->|D+ and D- through ESD| BC[BQ24392]
  BC -->|USB data| MCU[STM32F407 / 168 MHz]
  CC -->|source current indication| MCU
  BC -->|charger and switch status| MCU
  LDO --> MCU
  LDO --> SW[TPS22919]
  MCU -->|power enable| SW
  SW --> PHY[LAN8742A]
  MCU <-->|RMII via partial isolation| BUS[SN74CB3Q3245]
  BUS <--> PHY
  MCU -->|controlled reset release| PHY
  OSC[25 MHz ASE oscillator] --> PHY
  PHY --> JACK[HR911105A magjack]
```

The drawing summarizes functions. Only TX_EN, TXD0, TXD1, MDC and MDIO pass
through U9; PHY-to-MCU RMII signals retain their direct series-resistor paths.

| Function | Candidate implementation |
|---|---|
| USB attach/current identification | U6 TUSB320LAIRWBR, C132554; internal CC pull-downs only; GPIO mode |
| USB-A charger identification and USB data path | U7 BQ24392RSER, C128408; GOOD_BAT tied to 3.3 V; existing ESD protection |
| Charger-status level conversion | U7 pin 10 -> R43 20 k, 1% -> PD7 (U1 pin 88); R44 33 k, 1% from PD7 to GND; active-high `BC_CHARGER` |
| Main supply | U3 AP7361C-33FGE-7, C151007; 4.7 uF input, 10 uF plus 100 nF output; exposed ground pad and thermal vias |
| PHY supply | U8 TPS22919, controlled by PD4 with its pull-down; QOD tied to OUT; ferrite-fed analog rail |
| MCU-to-PHY isolation | U9 SN74CB3Q3245, powered by the switched PHY rail; OE pulled high to that rail and controlled by PE0 |
| PHY reset | PD5 (U1 pin 86) directly to U2 pin 15, net `PHY_RESET_N`; R46 10 k to GND; PD5 high releases reset |
| PHY clock | Y2 ASE-25.000MHZ-L-R-T; supply on main 3.3 V, enable on switched PHY rail, output via 33 ohms |
| MCU clock | 8 MHz crystal; PLLM=8, PLLN=336, PLLP=2, PLLQ=7; normal HCLK 168 MHz, APB1 42 MHz, APB2 84 MHz, USB 48 MHz |
| RGB indicators | R21-R29 each 470 ohms, 1%; active-low PWM, common anodes to 3.3 V |
| Status indicators | R30 power LED 4.7 k, 1%; R31 heartbeat LED 1 k, 1% |
| Mechanical | H1-H4: 2.8 mm NPTH, 5 mm screw-head clearance on both faces |

Q1, R42, D6 and C33 are absent from this candidate. H3 and H4 are included.
All other references and signal assignments follow the captured schematic unless
explicitly specified above. The candidate has **108 references**, including DNP
headers and four mounting holes. It is a modest simplification, not an always-on
PHY design.

## Why the USB and RMII switches remain

The BQ24392 performs charger classification and connects the USB data path for
SDP/CDP ports when GOOD_BAT is high. Its switch is autonomous; initial application
firmware is not needed to make the USB connection for ROM DFU. Its detection delay
and behavior under slow insertion still require board-level DFU testing.
[BQ24392 sections 7.3 and 8.1](https://www.ti.com/lit/ds/symlink/bq24392.pdf).

The MCU bootloader initializes CAN2 TX on PB13 and USART3 RX on PB11. Those pins
also drive the PHY interface. Application firmware cannot guarantee their state
during ROM execution, so powering the PHY off requires isolation even if normal
firmware makes the pins high-impedance. [AN2606 section 34](https://www.st.com/resource/en/application_note/an2606-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf).

U9 is a FET switch with specified powered-off isolation. Its quoted 0.20 ns delay
is an ideal-source RC calculation; routing and capacitive loading must be included
in RMII timing verification. The diagram does not constitute that verification.
[SN74CB3Q3245 sections 2 and 3.6](https://www.ti.com/lit/ds/symlink/sn74cb3q3245.pdf).

## Reset and charger-status details

The 10 k PHY reset pull-down holds the PHY in reset while the MCU is unpowered,
reset, or running ROM DFU. Firmware initially drives PD5 low. It enables the PHY
supply with U9 disabled, waits at least 30 ms after the supply settles, then drives
PD5 high. U9 remains disabled through strap sampling. Before power-down, firmware
disables U9, drives PD5 low and only then disables U8. An MCU reset returns PD5 to
an input, allowing R46 to assert PHY reset. The reset button therefore resets the
MCU and causes this default reset state; PHY reset is not directly tied to NRST.
The interval includes the PHY's 25 ms supply-to-reset-release requirement.
[LAN8742A section 5.6.3](../reference/lan8742a-datasheet.pdf).

PD7 is a five-volt-tolerant digital input with **both internal pulls disabled**.
The proposed 20 k/33 k divider uses ST's design-specified FT input threshold,
`VIH = 0.45*VDD + 0.3`, rather than assuming every input needs `0.7*VDD`.
At 1% resistor tolerance, 3 uA leakage and the BQ24392's 3.5 V minimum high output:

| Check | Calculated voltage | Required limit |
|---|---:|---:|
| Minimum high | 2.125 V | >=1.920 V at VDD=3.6 V |
| Maximum low | 0.289 V | <=0.920 V at VDD=3.2 V |
| Maximum input, including VDD=0 and VBUS=5.5 V | 3.488 V | <4.0 V powered-off FT input limit |

Classification uses `BC_CHARGER=high` together with `CHG_AL_N=low`; the divider
does not by itself authorize power. The calculation assumes the specified 5 V
source range and no negative injection on adjacent MCU pins. See BQ24392 section
6.5 and STM32 DS8626 tables 11 and 48. PA9 remains unconnected for this exclusively
bus-powered design; native VBUS sensing is disabled. [ST AN4879 section 2.6](https://www.st.com/resource/en/application_note/DM00296349-.pdf).

## Power estimates and operating limits

The 168 MHz selection is a firmware operating target, not a requirement to run
at that speed during startup or suspend. Before power authorization, HCLK is
84 MHz using the same PLL with AHB divided by two; peripheral dividers are changed
in a safe order when increasing HCLK. The USB clock remains 48 MHz.

| Load | Engineering allocation at 3.3 V |
|---|---:|
| MCU at 168 MHz, including clock/analog allowance, excluding LED sinks | 120 mA |
| PHY including magnetics | 170 mA |
| Oscillator | 13 mA |
| All nine RGB channels, conservative resistor-only bound | 69.63 mA |
| Two magjack LEDs | 12 mA |
| GPIO header output allowance | 10 mA |
| Bus switch | 2 mA |
| USB detectors and miscellaneous pull resistors | 5 mA |
| Power and heartbeat LEDs, conservative resistor-only bound | 4.41 mA |
| Allocated total | **406.04 mA** |
| Proposed continuous board limit | **450 mA** |
| Remaining allowance | **43.96 mA** |

Allocations are not measured aggregate maxima. ST's 168 MHz run-current tables
and the PHY's traffic-current tables support an illustrative normal operating
estimate of **240-300 mA**, depending on traffic, firmware and LEDs. The PHY alone
has a typical 139 mA figure including magnetics for 10BASE-T traffic. Characterize
both link speeds; 100 Mbps is not automatically the highest-current case.
[STM32 DS8626 tables 20-21](../reference/stm32f407ve-datasheet.pdf),
[LAN8742A table 5-5](../reference/lan8742a-datasheet.pdf).

Each 470 ohm RGB resistor limits its pin to 7.74 mA even for a zero-voltage LED at
3.6 V. MCU ground current is allocated below 206 mA, including those sinks,
heartbeat and 12 mA of interface allowance, below the 240 mA absolute maximum.
Actual RGB current is lower; visibility and color balance require a sample-board
check with the intended enclosure. An LED current limit is not a daylight
brightness guarantee.

Startup/unconfigured operation has a **90 mA design target and 100 mA acceptance
limit**, with PHY, RGB and heartbeat off. This includes the header allowance and
requires measurements in application startup and ROM DFU. Application firmware
requests 450 mA (`bMaxPower=225` in USB 2.0 units), enabling Ethernet only after
configuration or a valid independent charger/CC indication. The bootloader has
its own USB descriptor; it never enables the PHY.

## Regulator temperature

Keep the AP7361C DFN and specify an effective board thermal resistance target of
**75 C/W or better**, with local ambient no higher than 40 C. This is a layout
target, not a property established for a 25 x 100 mm board.

| Operating point | Estimated regulator loss | Junction estimate at 40 C ambient and 75 C/W |
|---|---:|---:|
| 240 mA, 5 V input, 3.3 V output | 0.408 W | 71 C |
| 300 mA, 5 V input, 3.3 V output | 0.510 W | 78 C |
| 450 mA, 5 V input, 3.3 V output | 0.765 W | 97 C |
| 450 mA, 5.5 V input, 3.2 V output | 1.035 W | 118 C |

These calculations include 80 uA regulator quiescent current. The design target
is junction temperature below 125 C. Copper area, vias, soldering and enclosure
temperature determine whether the target is met. If the layout cannot support it,
the power stage needs another review, potentially using a buck regulator; the
thermal limit must not simply be waived. The AP2112K SOT-23-5 is not selected for
this load. [AP7361C datasheet](../reference/ap7361c-datasheet.pdf).

## Behavior on each source

| Source/state | Intended behavior |
|---|---|
| Active PC USB-A data port, A-to-C cable | Enumerate first; enable Ethernet after the 450 mA configuration is accepted |
| PC USB-C, default-current advertisement | Enumerate first unless a recognized charger indication independently permits operation |
| USB-C supply advertising 1.5 A or 3 A | Enable Ethernet automatically after stable valid CC detection; no PD negotiation or jumper |
| Recognized USB-A charging adapter, A-to-C cable | Enable Ethernet automatically after charger detection; qualify a >=500 mA, 5 V supply |
| Supply with unknown/open data pins and no sufficient CC advertisement | PHY stays off; show insufficient-power status within the low-power budget; no timeout-based override |
| PC default-current USB suspend | PHY, U9 and oscillator off; RGB and heartbeat off; MCU enters Stop; automatic wake is a qualification target |
| Replug/reset/ROM DFU | PHY defaults off; ROM DFU uses the autonomous USB data path; qualify blank-flash entry and recovery |

**Suspend current is not yet proven.** STM32 Stop current is typically 0.28 mA in
its lowest listed configuration, but its maxima are 1.1 mA at 25 C and 8 mA at
85 C. The complete-board 2.5 mA suspend requirement cannot be guaranteed from
these values across temperature. For an SDP/default-current case, an illustrative
sum is about 1.8 mA: MCU 0.28, status pull-ups about 0.99, CC controller 0.07,
charger detector about 0.08, LDO 0.06, power LED about 0.28 and small leakage.
These are typical estimates, not acceptance evidence; exact source states alter
the sum. Verify the complete board across the proposed 0-40 C
local ambient range, including self-heating. Automatic USB resume and ROM DFU
suspend also need tests. J5's 3.3 V output remains on the main rail: the suspend
estimate assumes no external header load. Attached peripherals must fit the
complete suspend budget; the 10 mA active allowance does not apply in suspend.
[STM32 DS8626 table 23](../reference/stm32f407ve-datasheet.pdf).

The direct VBUS capacitance is nominally 5.8 uF (4.7 + 1.0 + 0.1), or 6.96 uF
at +20% tolerance. Downstream charging contributes additional inrush: verify
plug-in current and rail droop with the complete circuit.

## PHY clock selection

The candidate specifies the ASE oscillator because it supplies a defined clock
during the controlled PHY reset sequence. LCSC/JLC sourcing for its exact suffix
remains open; catalog discovery is not a stock reservation.

C9006 (X322525MOB4SI) is a plausible 25 MHz, 12 pF crystal candidate, but is not
selected without its complete drive-level/startup review. LAN8742A's 100 uW
crystal circuit includes a 500 ohm series resistor; its load capacitors depend on
pin and PCB capacitance. A generic pair of 15 pF capacitors does not establish
12 pF effective loading. The datasheet also explicitly requires an external clock
during hardware reset, while separately documenting crystal operation; clarify
the applicable reset behavior before adopting the crystal arrangement.
[LAN8742A sections 3.8.6.1 and 5.7](../reference/lan8742a-datasheet.pdf),
[C9006 assembly catalog](https://jlcpcb.com/partdetail/YXC_CrystalOscillators-X322525MOB4SI/C9006).

## Footprint and mechanical implementation

Stock library names below exist in the installed KiCad 10 library. Existence is
not manufacturer land-pattern validation; assignments remain an implementation
task after circuit approval.

| References | Candidate footprint / required work |
|---|---|
| J1 | `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` |
| J2 | `Connector_RJ:RJ45_Hanrun_HR911105A_Horizontal`; one symbol pin `SH` connects both physical shield pads |
| J3 | Verify Samtec FTSH-105-01-L-DV-K-P-TR, including missing pin 7 and locating posts; adapt generic 1.27 mm SMD 2x5 only if its drawing matches |
| U3 | Local land pattern from AP7361C U-DFN3030 Type E drawing, exposed ground pad numbered 9 |
| U6 | `Package_DFN_QFN:Texas_X2QFN-12_1.6x1.6mm_P0.4mm`; check against TI RWB drawing |
| Y1 | `Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm`; verify TAITIEN pad orientation |
| D3-D5 | Local EKINGLUX land pattern; 1 blue cathode, 2 common anode, 3 green cathode, 4 red cathode |
| SW1-SW6 | `Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A`; verify duplicated contact pads |
| H1-H4 | Local 2.8 mm NPTH with 5 mm screw-head envelope on both sides |

Proposed hole centers from the USB-end left corner are (2.8, 2.8), (22.2, 2.8),
(2.8, 76) and (22.2, 76) mm. A preliminary geometric screen against the connector,
header, switch and nearby IC envelopes finds no collision, but minimum component
clearance is only about 0.36 mm. The circles have 0.3 mm board-edge clearance.
Exact courtyards, screw heads, washers, assembly tolerances and case bosses must
be checked; a small width/length adjustment is permitted. The two rear holes are
ahead of the magjack, not at the extreme RJ45-end corners. UART and GPIO stay on
top; SWD remains underneath.

## Evidence and approval boundary

Run `uv run python docs/reviews/evaluate_architecture_proposal.py` from the project
root to reproduce the allocation, divider, thermal and provisional hole checks.
The script is a calculation aid, not a circuit simulator or compliance test.

After approval, the implementation scope is the exact candidate wiring and
values above, complete verified footprint assignments, four-hole placement,
matching BOM/Excel output, current-design documentation, and regenerated KiCad
exports. Acceptance includes ERC 0 errors/0 warnings with no exclusions, full
netlist comparison, `verify_capture.py --require-footprints`, and visual review of
all eight pages. These capture checks do not close the thermal, suspend, inrush,
DFU, oscillator-procurement or RMII timing qualification items.

A more aggressive simplification is possible if standalone operation may be
limited to qualified USB-C supplies advertising 1.5 A/3 A: USB data can then run
directly through ESD to the MCU without the BQ24392 charger detector. That option
does not preserve generic USB-A wall-charger support and is not this recommendation.
