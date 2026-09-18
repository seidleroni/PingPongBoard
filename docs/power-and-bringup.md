# Power, interfaces, and bring-up contract

Automatic source selection; no jumper or user setting. Firmware and prototype qualification are pending.
This document supplements the MCU/PHY wiring in architecture.md.

## PCB readiness

Power and ground connectivity checks pass. All PCB nets
are connected. Complete the release checks before
fabrication; see [power routing](power-routing.md).

## Rails and operating envelope

- USB sink only, 5 V. No PD voltage request and no VBUS sourcing.
- U3: AP7361C-33FGE-7, U-DFN3030-8 Type E, LCSC C151007. IN pin 8 to VBUS;
  OUT pin 1 to +3V3; EN pin 5 to VBUS; GND pin 4 and exposed pad to ground;
  pins 2, 3, 6, 7 NC. C24 = 4.7 uF input, C25 = 10 uF output, C26 = 100 nF output.
  Select capacitors with effective capacitance >=1 uF input and >=2.2 uF output
  at bias and temperature, per the regulator datasheet.
- +3V3 powers MCU, USB source detection, and indicators. No external power input
  through UART, GPIO, or SWD. GPIO 3V3 is an output, maximum 10 mA.
- U8 TPS22919DCKR switches +3V3 into +3V3_PHY: IN 1, GND 2, ON 3 = PD4,
  NC 4, QOD 5 tied to OUT 6. PD4 has 100 k pull-down. Local 1 uF input bypass.
  PHY, bus isolator, and all PHY-side pull-ups use the switched rail. Y2 uses
  unswitched +3V3 for supply tolerance; its enable follows +3V3_PHY so its output
  is high-impedance and standby current <=10 uA while the PHY is off.
- FB2 feeds +3V3_ETH_A from +3V3_PHY, with 100 nF + 10 uF after the bead.
  Connect PHY VDD1A/VDD2A, magjack center taps, four 49.9 ohm resistors, and
  Ethernet ESD VBUS clamp to +3V3_ETH_A. PHY VDDIO uses +3V3_PHY.
- PHY VDDCR is a separate 1.2 V regulator-output net, with 1 uF + 470 pF to ground.
  Never connect it to either 3.3 V rail. REGOFF stays low.

Normal HCLK is **168 MHz**: HSE 8 MHz, PLLM=8, PLLN=336,
PLLP=2, PLLQ=7; AHB=168 MHz, APB1=42 MHz, APB2=84 MHz, USB=48 MHz.
Before power authorization, divide AHB by two for 84 MHz HCLK. Set APB dividers,
voltage scaling and flash latency safely before increasing HCLK; USB remains 48 MHz.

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
| Continuous board limit | **450 mA** |
| Remaining allowance | **43.96 mA** |

Allocations are not measured aggregate maxima. ST's 168 MHz run-current tables
and the PHY's traffic-current tables support an illustrative normal operating
estimate of **240-300 mA**, depending on traffic, firmware and LEDs. The PHY alone
has a typical 139 mA figure including magnetics for 10BASE-T traffic. Characterize
both link speeds; 100 Mbps is not automatically the highest-current case.
[STM32 DS8626 tables 20-21](reference/mcu/stm32f407ve-datasheet.pdf),
[LAN8742A table 5-5](reference/ethernet/lan8742a-datasheet.pdf).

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

## Regulator thermal limits

The AP7361C DFN requires an effective board thermal resistance target of
**75 C/W or better**, with local ambient no higher than 40 C. This is a layout
target, not a property established for a 72 x 125 mm board.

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
thermal limit must not simply be waived. [AP7361C datasheet](reference/usb-power/ap7361c-datasheet.pdf).

Direct VBUS capacitance: C24 4.7 uF +/-20%, BQ24392 bypass 1 uF +/-20%, and USB ESD
clamp bypass 100 nF +/-20%: <=6.96 uF before small parasitics. Downstream charging
still contributes inrush. Verify plug-in droop/inrush with the complete board;
PHY bulk capacitance is charged only after permission through U8's controlled rise.

## USB automatic detection wiring

U6 TUSB320LAIRWBR (C132554) supplies CC pull-downs, including dead-battery attach.
**Use the internal Rd only; do not put external 5.1 k resistors in parallel.**

| U6 pin | Wiring |
|---|---|
| 1, 2 CC1/CC2 | Respective USB-C CC pins |
| 3 PORT | GND, fixed UFP/sink |
| 4 VBUS_DET | VBUS through 887 k 1% (within 855-920 k specified range) |
| 5 ADDR | NC, GPIO mode |
| 6 OUT3 | PD2, 200 k pull-up to +3V3; accessory indication |
| 7 OUT1 | PD0, 10 k pull-up to +3V3 |
| 8 OUT2 | PD1, 10 k pull-up to +3V3 |
| 9 ID | NC; source mode is not used |
| 10 GND | GND |
| 11 EN_N | GND |
| 12 VDD | +3V3, 100 nF bypass |

OUT1/OUT2 decode: HH unattached; HL attached/default current; LH 1.5 A;
LL 3 A. OUT3 low means accessory: do not enable normal operation.
Treat unstable/invalid states as insufficient power. Recheck changes during operation.

U7 BQ24392RSER (C128408) detects legacy USB charging ports and automatically
connects D+/D- to the MCU for data ports, including ROM DFU without firmware assistance.

| U7 pin | Wiring |
|---|---|
| 1 SW_OPEN | PD3, 10 k pull-up to +3V3 |
| 2 DM_HOST | PA11 |
| 3 DP_HOST | PA12 |
| 4 CHG_AL_N | PD6, 10 k pull-up to +3V3 |
| 5 GOOD_BAT | +3V3 (this board has no battery; powered MCU means data is available) |
| 6 GND | GND |
| 7 DP_CON | USB-C D+ via USB ESD shunt protection |
| 8 DM_CON | USB-C D- via USB ESD shunt protection |
| 9 VBUS | VBUS, 1 uF bypass |
| 10 CHG_DET | R43 20 k 1% to BC_CHARGER / PD7; R44 33 k 1% from that node to GND |

PD7 is a five-volt-tolerant digital input with **both internal pulls disabled**.
The 20 k/33 k divider uses ST's design-specified FT input threshold,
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
6.5 and STM32 DS8626 tables 11 and 48.

Tie both receptacle D+ contacts together and both D- contacts together close to J1.
USBLC6-2SC6 VBUS clamp goes to VBUS with its local 100 nF bypass, ground to GND.
PA9 is **NC**. USB is exclusively bus-powered, native VBUS sensing is
disabled in application firmware, and AN2606 section 34 ROM DFU requires PA11/PA12
and HSE, without a PA9 connection. Add 10 k pull-up on unused PA10 to avoid noise
being mistaken for USART1 activity during ROM interface selection.

## PHY isolation and reset

U9 SN74CB3Q3245PWR (C470961), powered from +3V3_PHY, isolates five MCU-driven
signals so the MCU and ROM cannot back-power an unpowered PHY. Do not substitute
a conventional powered buffer: its propagation delay can consume RMII timing margin.

| U9 A pin / B pin | Signal |
|---|---|
| 2 / 18 | PB11 / PHY TXEN |
| 3 / 17 | PB12 / PHY TXD0 |
| 4 / 16 | PB13 / PHY TXD1 |
| 5 / 15 | PC1 / PHY MDC |
| 6 / 14 | PA2 / PHY MDIO |

U9 pin 20 to +3V3_PHY with 100 nF; pin 10 GND; pin 1 NC; unused A/B pairs
7/13, 8/12, 9/11 to GND. Pin 19 /OE has 100 k pull-up to +3V3_PHY and connects
to PE0, **open-drain only**. Ioff isolates data ports when the switched supply is off.
Place MDIO pull-up on the PHY side. PHY RXD0/RXD1/CRS_DV/REFCLKO go directly
to MCU inputs via their 33 ohm source resistors. No MCU pull-ups on these nets.

PHY_RESET_N connects PD5 (U1 pin 86) directly to U2 pin 15, with R46 10 k
to GND. PD5 is push-pull: low asserts reset, high releases it. MCU reset returns
PD5 to an input so the pull-down asserts PHY reset. NRST has its own 100 nF and
is electrically separate from PHY_RESET_N. ROM DFU leaves the PHY unpowered/reset.

Startup sequence after power permission:
1. Leave PE0 high-impedance (/OE pulled high), drive PD5 low, and make TX/MDC/MDIO safe inputs.
2. Set PD4 high. Wait at least 30 ms after the switched supply settles, covering
   oscillator startup and the PHY's 25 ms supply-to-reset-release interval.
3. Drive PD5 high. Keep U9 disabled through strap sampling; wait at least 1 ms,
   then enable U9 by PE0 low, initialize MDIO/MDC, confirm PHY address 0 and ID,
   and initialize MAC/RMII. No RMII clock is assumed before reset release.
4. On power revocation, stop DMA/transmission, release PE0 to isolate U9, make
   interface pins inputs without pulls, drive PD5 low, then set PD4 low.
   Disable RGB/heartbeat and unneeded clocks before default-current USB suspend/Stop.

AN2606 initializes CAN2 TX on PB13 and USART3 RX on PB11 during ROM execution.
These share the PHY interface; U9 provides powered-off isolation independently
of application firmware. Include its resistance/capacitance and routed loads in
RMII timing verification; the quoted 0.20 ns ideal-source RC delay is not timing signoff.

## Automatic operating policy

| Source state | Allowed behavior |
|---|---|
| Startup, detection incomplete, unknown adapter | PHY off, LEDs off except low-current power indicator; USB input <=100 mA |
| Attached CC advertising 1.5 A or 3 A, no accessory | Permit <=450 mA operation automatically |
| BC_CHARGER high AND CHG_AL_N low | Recognized charging source; permit <=450 mA operation automatically |
| Default-current data port, SW_OPEN low | Enumerate USB device; declare bMaxPower=225 (450 mA); enable PHY only after SET_CONFIGURATION |
| Default-current port unconfigured/reset/deconfigured | Revoke Ethernet permission and return to <=100 mA |
| USB suspend on default-current SDP | PHY off and USB input <=2.5 mA; USB wake enabled, no remote-wake claim |
| CC/charger capability lost | Revoke elevated current immediately; re-evaluate from safe state |

CC and BC permissions are independent of enumeration on a data-capable charging port.
USB suspend does not revoke a separately valid charging-current advertisement; still
handle USB protocol suspend correctly. Never infer a charger from enumeration timeout.
Unidentified power-only sources remain in low-power mode. Approved standalone supplies
advertise Type-C current or a charging signature recognized by U7, rated >=5 V/500 mA.
Allow at least 1 s for charger detection before reporting its outcome.

USB enumeration is required from the first application firmware; CDC serial payloads
can still be added later. Reserve a legitimate VID/PID before distribution; do not reuse
the ROM bootloader's VID/PID for application firmware. ROM DFU and blank MCU startup
leave PD4 low and therefore PHY off, independently of application power management.

## Suspend qualification

**Suspend current is not yet proven.** STM32 Stop current is typically 0.28 mA in
its lowest listed configuration, but its maxima are 1.1 mA at 25 C and 8 mA at
85 C. The complete-board 2.5 mA suspend requirement cannot be guaranteed from
these values across temperature. For an SDP/default-current case, an illustrative
sum is about 1.8 mA: MCU 0.28, status pull-ups about 0.99, CC controller 0.07,
charger detector about 0.08, LDO 0.06, power LED about 0.28 and small leakage.
These are typical estimates, not acceptance evidence; exact source states alter
the sum. Verify the complete board across the specified 0-40 C
local ambient range, including self-heating. Automatic USB resume and ROM DFU
suspend also need tests. J5's 3.3 V output remains on the main rail: the suspend
estimate assumes no external header load. Attached peripherals must fit the
complete suspend budget; the 10 mA active allowance does not apply in suspend.
[STM32 DS8626 table 23](reference/mcu/stm32f407ve-datasheet.pdf).

## Indicators and external headers

R21-R29 are **470 ohms, 1%** per RGB channel, common anodes to +3V3,
active-low PWM. Each pin has a conservative 7.74 mA resistor-only bound at 3.6 V;
nine channels total 69.63 mA. MCU ground-current allocation is 205.27 mA versus
the 240 mA absolute maximum, including 120 mA MCU, heartbeat and 12 mA interface allowance.
R30 power LED is 4.7 k 1%; R31 heartbeat is 1 k 1%. Verify visibility and PWM color
balance with the intended enclosure. RGB and heartbeat stay off before authorization
and during default-current suspend. All user buttons connect to GND.

J4, 1x6 FTDI cable ordering, numbered from square pad: 1 GND; 2 NC (CTS);
3 NC (cable VCC); 4 PC11 (adapter TX to board RX); 5 PC10 (board TX to adapter RX);
6 NC (RTS). Label RX/TX from the board perspective and specify a 3.3 V logic cable.

J5, 1x10: 1 GND; 2 +3V3 OUT (10 mA max); 3 PB8; 4 PB9; 5 PA3;
6 PA4; 7 PA5; 8 PA6; 9 PA0; 10 PC3. External devices must not drive an unpowered
board, and must be disconnected/quiescent during ROM DFU (some pins are boot interfaces).

J3 Cortex Debug: 1 VTref (+3V3 sense only), 2 SWDIO, 3 GND, 4 SWCLK,
5 GND, 6 SWO, 7 NC (contact present), 8 NC, 9 GND/GNDDetect, 10 NRST.
Samtec FTSH-105-01-L-DV-K-P-TR keys the housing; it has no -007 contact omission
and no -A locating posts. Use a compatible cable without a blocked pin-7 cavity.
VTref is sense-only. Verify cable orientation and access from the top.

## Capture/layout and prototype checks

- Four-layer PCB: signals/components, uninterrupted GND, power/slow signals, signals/components.
  The paddle placement is 72 x 125 mm with four M2.5 holes at (12, 17), (60, 17),
  (28, 114) and (44, 114) mm from the upper-left outline bounding-box corner. Hole drill is 2.8 mm;
  reserve 5 mm screw-head clearance on both faces. UART J4 and GPIO J5 mount on
  top near the neck, with pin 1 to the left. SWD is on top to the right of the MCU.
  The native PCB contains primary power distribution, local decoupling and clock
  routing. Ethernet filtered analog distribution and PHY bias/reset are routed, together with [PHY straps and control](phy-control-routing.md).
  USB detection/CC and all other PCB nets are connected.
  See [power routing](power-routing.md).
  USB data and Ethernet MDI routes are implemented; USB CC/control wiring is connected.
  RMII routing geometry is checked; its timing and signal integrity remain unqualified.
  See [pcb-placement.md](pcb-placement.md) for coordinates, mating envelopes,
  validation results and routing constraints. Exact cable housings, washers,
  case bosses and openings require mechanical qualification.
- Solid ground reference under RMII and USB. USB 90 ohm differential; Ethernet
  MDI 100 ohm differential. Termination/center-tap supply is filtered as above.
  No copper across the magjack's cable-side isolation region. Jack P8 and metal shell
  join board ground at the connector per the selected jack drawing; USB shell joins GND.
- Footprint geometry and pin mapping are recorded in [footprint-review.md](footprint-review.md).
  Confirm final supplier parts, stencil/thermal-via implementation and THT assembly for J2.
- Probe +3V3, +3V3_PHY, VDDCR, reset, 25/50 MHz clocks, and USB current.
  Test C-to-C in both orientations, A-to-C SDP/CDP, recognized DCP, unknown charger,
  unplug/replug, suspend/resume, reset, and blank-flash ROM DFU.
- Verify <=100 mA unconfigured, <=2.5 mA SDP suspend, <=450 mA full operation,
  acceptable inrush, and thermal target at 40 C local ambient. Verify no PHY back-power
  with its rail off while ROM DFU or application USB is active.
- Check RMII setup/hold including switch resistance/capacitance and routing.
  The bus switch's quoted 0.20 ns is an ideal-source RC calculation, not a substitute
  for signal-integrity verification. Verify oscillator output loading <=15 pF.

Sources: [AP7361C](reference/usb-power/ap7361c-datasheet.pdf),
[TUSB320LAI](reference/usb-power/tusb320lai-datasheet.pdf), [BQ24392](reference/usb-power/bq24392-datasheet.pdf),
[TPS22919](reference/ethernet/tps22919-datasheet.pdf), [SN74CB3Q3245](reference/ethernet/sn74cb3q3245-datasheet.pdf),
[LAN8742A](reference/ethernet/lan8742a-datasheet.pdf), [AN2606](reference/mcu/an2606-bootloader.pdf),
and [ST AN4879](https://www.st.com/resource/en/application_note/an4879-introduction-to-usb-hardware-and-pcb-guidelines-using-stm32-mcus-stmicroelectronics.pdf).

Calculations: `uv run python docs/verify_design_limits.py` from the repository root.
