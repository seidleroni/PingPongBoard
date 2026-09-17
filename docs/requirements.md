# Requirements

Status key: **DECIDED** / **OPEN** / **DEFERRED**. Last updated 2026-09-16.

## Purpose

A small standalone board that sends ICMP pings over Ethernet with controllable
timing and payload, powered from USB. Intended for network timing tests.

## Functional

| # | Requirement | Status |
|---|-------------|--------|
| F1 | Send ICMP echo requests with configurable target, interval, payload contents, and payload size. | DECIDED |
| F2 | Receive and measure replies. Timing precision of ~1-3 ms is sufficient. | DECIDED |
| F7 | Results reported over Ethernet as a UDP stream to a host PC (one datagram per ping: seq, RTT, status). A web status page may be added later. USB CDC serial and UART are fallbacks. | DECIDED |
| F3 | No arbitrary/raw frame crafting (spoofed MAC/IP, malformed headers, VLAN tags) required. | DECIDED |
| F4 | Runtime control method: hardcoded in firmware, over Ethernet, or physical controls. Do not close off any of these in hardware. | OPEN |
| F6 | 4 general-purpose push buttons, function assigned in firmware later. | DECIDED |
| F5 | LEDs: (a) power LED on 3.3 V; (b) heartbeat LED driven by MCU at ~2 Hz; (c) Ethernet link/activity LEDs, driven by PHY, preferably integrated in the RJ45 jack, elsewhere on board is acceptable; (d) 3 general-purpose multicolor LEDs. | DECIDED |
| F5a | Multicolor LEDs are discrete RGB (common-anode, 3 GPIO each, 9 total, PWM-capable pins). | DECIDED |

## Hardware architecture

| # | Requirement | Status |
|---|-------------|--------|
| H1 | STM32 MCU with built-in Ethernet MAC, external RMII PHY. Follow Nucleo-144 reference design. | DECIDED |
| H2 | MCU: STM32F407VET6, LQFP-100 (LCSC C28730). RMII TX lines use the port-B alternate mapping (PB11 TX_EN, PB12 TXD0, PB13 TXD1) instead of Nucleo's port G. | DECIDED |
| H3 | PHY: LAN8742A-CZ-TR, QFN-24 (LCSC C621424). Successor to LAN8720A; exact Nucleo part. | DECIDED |
| H4 | Ethernet: 10/100 RJ45 with integrated magnetics (magjack). | DECIDED |
| H5 | USB provides power and automatic source identification. Application USB enumeration is required from first firmware for PC-port power authorization; CDC serial reporting may be added later. ROM DFU remains supported. | DECIDED |
| H5a | USB-C receptacle with TUSB320LAI internal CC pull-downs/current detection and BQ24392 charger detection. Automatic PC/adapter operation; no selector jumper. 5 V sink only. | DECIDED |
| H6 | USB DFU firmware update supported: USB D+/D- to MCU native USB pins, 8 MHz HSE crystal, BOOT0 button with pull-down, reset button. | DECIDED |
| H7 | SWD debug header: standard ARM 10-pin Cortex Debug connector, 2x5 1.27 mm (SWDIO, SWCLK, SWO, NRST, VTref, GND). Supports ST-LINK V2/V3, J-Link, Black Magic Probe for programming and live debugging. | DECIDED |
| H8 | Spare GPIO broken out to a small header so buttons/switches/other control can be added later (supports F4). | DECIDED |
| H9 | No Arduino headers, no Morpho headers, no on-board ST-LINK. | DECIDED |
| H10 | Four-layer PCB; AP7361C-33FGE-7 regulator with thermal pad; 168 MHz normal MCU clock; <=450 mA continuous board load; local enclosure ambient 0-40 C. | DECIDED |
| H11 | PHY supply switched off until USB power is authorized, with MCU-interface isolation; automatic suspend/resume required and subject to prototype qualification. | DECIDED |

## Mechanical

| # | Requirement | Status |
|---|-------------|--------|
| M1 | Paddle-shaped board, 72 x 125 mm overall with a 24 mm-wide handle. USB at the handle end and RJ45 at the flat head edge. UART, GPIO and SWD accessible from the top. | DECIDED |
| M2 | A 3D-printed case will be made later. Provide mounting holes (M2.5, four required), keep connectors flush with board edges, and export a STEP model of the finished board for case design. | DECIDED |
| M3 | UART J4 and GPIO J5 mount on top near the paddle neck, with pin 1 at the left end and room for mating connectors. SWD J3 mounts on top to the right of the MCU, with pin 1 toward the Ethernet end. Case must clear through-hole tails below the PCB. | DECIDED |

## Manufacturing

| # | Requirement | Status |
|---|-------------|--------|
| P1 | Fabricated and assembled by JLCPCB. Prefer parts in JLCPCB stock. | DECIDED |
| P2 | Cost is not a primary driver. | DECIDED |

## Open decisions

- F4: runtime control method (hardcoded vs Ethernet vs physical).
- Capture and bring-up acceptance criteria are in power-and-bringup.md.
