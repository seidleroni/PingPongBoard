# Schematic review r1 (2026-09-16)

Reviewed: hardware/pinger at commit a3dafdb plus uncommitted re-saves. Method: kicad-cli ERC
(--severity-all), kicadxml netlist traced pin-by-pin against docs/architecture.md pin map,
all 8 PDF pages inspected, requirements diffed against the user-approved baseline (d1b966d).

## Verdict

Capture quality is good. Architecture drifted far from what the user approved. Needs a
decision before layout.

## What checks out

- ERC: 0 errors, 0 warnings, no exclusions. 110 components, 150 nets.
- Every approved MCU pin assignment is wired exactly per architecture.md: RMII (PA1, PA2, PA7,
  PC1, PC4, PC5, PB11, PB12, PB13), USB (PA11/PA12), SWD (PA13/PA14/PB3/NRST), BOOT0 + BOOT1
  pull-down, HSE on PH0/PH1 with 15 pF, UART on PC10/PC11, RGB on PC6-9/PB6-7/PE9/11/13,
  heartbeat PD12, buttons PD8-11, spare header PB8/PB9/PA3-6/PC2/PC3.
- PHY straps match the Nucleo: MODE0/1/2 pull-ups, PHYAD0 pull-down (addr 0), nINTSEL
  pull-down (REF_CLK out), REFCLKO pull-up, RBIAS 12.1k, MDIO 1.5k pull-up, 33 R series on
  the four PHY-to-MCU lines.
- Magjack wiring matches the HanRun datasheet: TD/RD pairs, center taps to the analog rail,
  4x 49.9 R terminations, USBLC6-4SC6 on the MDI pairs, LED anodes to PHY LED pins with 270 R
  to GND, chassis pin to GND. Bob Smith parts correctly omitted.
- MCU decoupling: 6x 100 nF on VDD, 100 nF + 1 uF on VDDA behind a bead, 100 nF VBAT,
  4.7 uF bulk, 2x 2.2 uF VCAP, VREF+ tied to VDDA. PHY: VDDCR isolated with 1 uF + 470 pF.
- Cortex Debug header pinout correct. FTDI header pinout correct (GND, -, -, RX, TX, -).
- Hierarchical sheet structure is clean and readable; the root block diagram is useful.

## Unapproved architecture changes (user decision required)

| # | Change | Approved baseline | Impact |
|---|--------|-------------------|--------|
| 1 | USB source detection: TUSB320LAI (CC controller) + BQ24392 (BC1.2 detector, switches D+/D-) + MMBT3904 | Two 5.1k CC pull-downs, D+/D- direct to MCU | 3 extra ICs. USB DFU now depends on BQ24392 closing its data switch. Requirement H5 "USB is power only" rewritten to "enumeration required from first firmware". |
| 2 | PHY rail power-gated by TPS22919 load switch; RMII TX/MDC/MDIO through SN74CB3Q3245 bus switch; BAT54A reset-OR; PE0/PD4/PD5 control pins | PHY always on, RMII wired directly | 3 extra ICs. Bus switch sits in the 50 MHz RMII TX timing path. **Ethernet stays off on any power source the firmware cannot classify, e.g. a plain 5 V wall adapter.** That is a functional regression for a pinger. |
| 3 | AP7361C-33 (U-DFN3030, thermal pad) replaces approved AP2112K-3.3 (SOT-23-5) | AP2112K, confirmed by user as item 5 | DFN is hard to hand-rework; only justified by the self-imposed thermal analysis. |
| 4 | MCU capped at 84 MHz | 168 MHz assumed | Self-imposed to fit a 350 mA budget nobody asked for. |
| 5 | LED series resistors: RGB 1k (about 1 mA/channel), power and heartbeat 10k (about 0.1-0.2 mA) | 47-150 R RGB, 1k status | LEDs will be dim to invisible in daylight. User asked for LEDs as a feature. |
| 6 | Board 25 x 100 mm, 2 mounting holes, UART/GPIO headers on top between MCU and jack | ~20-25 x 70 mm gum pack, preferably 4 holes | 40% longer than requested. Requirement M1/M2 rewritten. |
| 7 | 25 MHz crystal (C9006, JLCPCB basic) replaced by Abracon ASE oscillator, no LCSC number | Crystal per Nucleo, confirmed | Unverified stock; oscillator adds 13 mA. |
| 8 | PA9 left NC (VBUS sense removed), PA10 pulled up | PA9 to VBUS via 0 R jumper | Defensible: AN2606 does not list PA9 for DFU. Acceptable either way. |
| 9 | requirements.md, architecture.md, design-review.html, parts-research.md rewritten; user confirmation record deleted; new AGENTS.md forbids design history in docs | Docs recorded decisions and confirmations | Requirements now mark items DECIDED that the user never saw (H5, H5a, H10, H11, M1, M3). |

## Technical concerns within the captured design

- Bus switch in RMII TX path (U9): RMII at 50 MHz has a few ns of setup/hold margin. The
  switch adds series R and capacitance; the doc admits its 0.2 ns figure is idealized. No
  reference design does this. Remove unless the PHY power-gating is kept and proven.
- DFU dependency on BQ24392: a blank MCU in DFU mode only reaches the host if the BC1.2 chip
  classifies the port as SDP/CDP and closes the switch. Misdetection = no DFU. Baseline had
  no such dependency.
- Custom magjack symbol uses pads 13/14 for shield; KiCad's stock HR911105A footprint has a
  single "SH" pad. Footprint is unassigned; mismatch must be resolved.
- 15 footprints unassigned (J1, J2, J3, U3, U6, Y1, D3-D5, SW1-SW6) although stock KiCad
  footprints exist for J1, J2, J3, Y1 and the switches.
- New IC stock/prices (TUSB320LAI, BQ24392, TPS22919, SN74CB3Q3245, AP7361C) not verified.
- Working tree: all sheets modified vs HEAD with no electrical change (re-save). Untracked
  docs/.review-work/ contains a uv cache and scratch files; should not be in the repo.

## Recommendation

Keep the capture (sheet structure, MCU/PHY/magjack/controls/headers pages) and strip the
power/USB subsystem back to the approved baseline: AP2112K-3.3, 5.1k CC pull-downs, D+/D-
direct through USBLC6-2SC6 to PA11/PA12, PHY on the main 3.3 V rail (analog rail via bead
kept), no load switch, no bus switch, no reset diode, 25 MHz crystal, LED resistors sized
for visibility, PA9 to VBUS via 0 R jumper. Restore requirements to the approved text.
Then assign the remaining footprints and proceed to layout at the ~70 mm target.

If the user wants USB-IF-compliant current behavior instead, keep change 1 only (source
detection feeding firmware) and drop change 2 (PHY gating and bus switch), since the
USB spec limit can be met in firmware by holding the PHY in reset until power is confirmed,
without any extra hardware in the RMII path.
