# Power, interfaces, and bring-up contract

Capture baseline, 2026-09-16. Automatic source selection; no jumper or user setting.
This document supplements the MCU/PHY wiring in architecture.md.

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

Normal firmware clock is **84 MHz**, not 168 MHz: HSE 8 MHz, PLLM=8, PLLN=336,
PLLP=4, PLLQ=7; AHB=84 MHz, APB1=42 MHz, APB2=84 MHz, USB=48 MHz.
The MCU remains an STM32F407VET6. Increasing its clock requires revisiting this budget.

| Consumer | Design allocation |
|---|---:|
| MCU core + enabled peripherals at 84 MHz, excluding LED sinks | 100 mA |
| PHY including magnetics, 10/100 operation | 170 mA |
| 25 MHz oscillator | 13 mA |
| RGB, status, jack LEDs, USB controllers, isolator, pull-ups, header | 67 mA |
| Total continuous input/load ceiling | 350 mA |

These are design allocations, not measured or manufacturer-guaranteed aggregate maxima.
The PHY allocation includes magnetics: DS00001989A Table 5-5 gives 10BASE-T traffic
current 139 mA including magnetics, materially higher than the old 60 mA estimate.
Confirm the complete board stays below 350 mA in both link speeds and all LED states.
If allocations fail, reduce loads or revise the supply; do not waive the limit.

Thermal design: allow VBUS up to 5.5 V and +3V3 down to 3.2 V, so U3 dissipation
is bounded at about 0.805 W plus quiescent loss. At the DFN datasheet reference
70 C/W this is about 56 C rise. Specify an effective board thermal resistance
<=90 C/W and local enclosure ambient <=40 C, giving approximately 113 C junction,
below the 125 C design target. The 70 C/W reference used a 2 x 2 inch board and
cannot be assumed for this smaller PCB. Use four layers, an uninterrupted ground
plane, soldered exposed pad, and thermal vias into ground copper. Verify the thermal
target on the actual layout and prototype before fabrication release/production.

Direct VBUS capacitance: C24 4.7 uF +/-20%, BQ24392 bypass 1 uF +/-20%, and USB ESD
clamp bypass 100 nF +/-20%: <=6.96 uF before small parasitics. Downstream charging
still contributes inrush. Verify plug-in droop/inrush with the complete board;
PHY bulk capacitance is charged only after permission through U8's controlled rise.

## USB automatic detection wiring

U6 TUSB320LAIRWBR (C132554) supplies CC pull-downs, including dead-battery attach.
**Remove R1/R2; do not put external 5.1 k resistors in parallel with its internal Rd.**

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
| 10 CHG_DET | 47 k to Q1 MMBT3904 base; 100 k base-emitter; emitter GND |

Q1 collector = BC_CHARGER_N to PD7, 10 k pull-up to +3V3. This inverts and
level-shifts the VBUS-level CHG_DET output, including during MCU power-up.
Do not wire CHG_DET directly to an MCU pin. Q1 SOT-23 pins: 1 base, 2 emitter, 3 collector.

Tie both receptacle D+ contacts together and both D- contacts together close to J1.
USBLC6-2SC6 VBUS clamp goes to VBUS with its local 100 nF bypass, ground to GND.
PA9 is **NC**; remove R34. USB is exclusively bus-powered, native VBUS sensing is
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

PHY_RESET_N has a 10 k pull-up to +3V3_PHY and 100 nF to ground. D6 BAT54A
common-anode dual Schottky: common anode pin 3 to PHY_RESET_N, cathode pin 1
to MCU NRST and cathode pin 2 to PD5. PD5 is open-drain PHY reset hold.
This preserves propagation of MCU/SWD/button reset to PHY while allowing its rail
to be off without feeding 3.3 V through the reset line. MCU NRST keeps its own 100 nF.

Startup sequence after power permission:
1. Set PE0 high-impedance (/OE pulled high), PD5 low, and TX/MDC/MDIO to safe inputs.
2. Set PD4 high. Wait at least 25 ms for the switched rail, oscillator startup,
   and PHY reset timing. No RMII clock is assumed before this point.
3. Release PD5; wait at least 1 ms before management access. Enable U9 by PE0 low,
   initialize MDIO/MDC, confirm PHY address 0 and ID, and initialize MAC/RMII.
4. On power revocation, stop DMA/transmission, isolate U9 by releasing PE0,
   make interface pins inputs without pull-ups, assert PD5, then set PD4 low.
   Disable RGB/heartbeat and unneeded clocks before entering USB suspend/STOP.

## Automatic operating policy

| Source state | Allowed behavior |
|---|---|
| Startup, detection incomplete, unknown adapter | PHY off, LEDs off except low-current power indicator; USB input <=100 mA |
| Attached CC advertising 1.5 A or 3 A, no accessory | Permit <=350 mA operation automatically |
| BC_CHARGER_N low AND CHG_AL_N low | Recognized charging source; permit <=350 mA operation automatically |
| Default-current data port, SW_OPEN low | Enumerate USB device; declare bMaxPower=175 (350 mA); enable PHY only after SET_CONFIGURATION |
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

## Indicators and external headers

Each RGB channel has **1 k 1%** in series, common anode to +3V3, active-low PWM.
At 3.6 V even a zero-forward-voltage load is limited to 3.64 mA/channel; all nine
sink <=32.73 mA. With 100 mA MCU allocation and heartbeat <=0.364 mA, total MCU
ground current remains below 134 mA plus small interface currents, versus 240 mA
absolute maximum. Typical LED current is lower; tune PWM color balance in firmware.
Power and heartbeat series resistors are 10 k. Verify visibility at bring-up rather
than increasing current without updating the budget. All user buttons connect to GND.

J4, 1x6 FTDI cable ordering, numbered from square pad: 1 GND; 2 NC (CTS);
3 NC (cable VCC); 4 PC11 (adapter TX to board RX); 5 PC10 (board TX to adapter RX);
6 NC (RTS). Label RX/TX from the board perspective and specify a 3.3 V logic cable.

J5, 1x10: 1 GND; 2 +3V3 OUT (10 mA max); 3 PB8; 4 PB9; 5 PA3;
6 PA4; 7 PA5; 8 PA6; 9 PC2; 10 PC3. External devices must not drive an unpowered
board, and must be disconnected/quiescent during ROM DFU (some pins are boot interfaces).

J3 Cortex Debug: 1 VTref (+3V3 sense only), 2 SWDIO, 3 GND, 4 SWCLK,
5 GND, 6 SWO, 7 key/no pin, 8 NC, 9 GND/GNDDetect, 10 NRST.
Use the specified keyed missing-pin-7 connector orientation, square pad at pin 1.

## Capture/layout and prototype checks

- Four-layer PCB: signals/components, uninterrupted GND, power/slow signals, signals/components.
  Target 25 x 100 mm with two M2.5 mounting holes at (2.8, 76) and (22.2, 76) mm
  from the USB-end left corner, with 5 mm screw-head keep-outs. UART J4 and GPIO J5
  mount on top, between MCU and Ethernet, with pin 1 toward USB. Reserve 7 x 19.2 mm
  for the UART mating connector and 7 x 29 mm for GPIO, centered at (19, 55) and
  (6, 55) mm respectively. These are provisional access envelopes; verify selected
  cable housings, finger access, and case openings before freezing placement. SWD
  retains underside access; keep components clear of header solder pads underneath
  and provide case clearance for through-hole pin tails. See placement-study.svg.
  Check RMII timing/routing across the added header area and keep a continuous
  ground reference; the envelope study does not establish routing feasibility.
  This envelope study is not a routed layout or final drill drawing.
- Solid ground reference under RMII and USB. USB 90 ohm differential; Ethernet
  MDI 100 ohm differential. Termination/center-tap supply is filtered as above.
  No copper across the magjack's cable-side isolation region. Jack P8 and metal shell
  join board ground at the connector per the selected jack drawing; USB shell joins GND.
- Resolve all connector footprints/pin-1 orientations against manufacturer drawings,
  especially HR911105A, USB-C, and the two DFN/QFN packages. Confirm THT assembly for J2.
- Probe +3V3, +3V3_PHY, VDDCR, reset, 25/50 MHz clocks, and USB current.
  Test C-to-C in both orientations, A-to-C SDP/CDP, recognized DCP, unknown charger,
  unplug/replug, suspend/resume, reset, and blank-flash ROM DFU.
- Verify <=100 mA unconfigured, <=2.5 mA SDP suspend, <=350 mA full operation,
  acceptable inrush, and thermal target at 40 C local ambient. Verify no PHY back-power
  with its rail off while ROM DFU or application USB is active.
- Check RMII setup/hold including switch resistance/capacitance and routing.
  The bus switch's quoted 0.20 ns is an ideal-source RC calculation, not a substitute
  for signal-integrity verification. Verify oscillator output loading <=15 pF.

Sources: [AP7361C](reference/ap7361c-datasheet.pdf),
[TUSB320LAI](reference/tusb320lai-datasheet.pdf), [BQ24392](reference/bq24392-datasheet.pdf),
[TPS22919](reference/tps22919-datasheet.pdf), [SN74CB3Q3245](reference/sn74cb3q3245-datasheet.pdf),
[LAN8742A](reference/lan8742a-datasheet.pdf), [AN2606](reference/an2606-bootloader.pdf),
and [ST AN4879](https://www.st.com/resource/en/application_note/an4879-introduction-to-usb-hardware-and-pcb-guidelines-using-stm32-mcus-stmicroelectronics.pdf).
