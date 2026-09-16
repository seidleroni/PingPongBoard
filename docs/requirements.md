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
| F5a | Multicolor LEDs are discrete RGB (common-anode or common-cathode, 3 GPIO each, 9 total, PWM-capable pins). | DECIDED |

## Hardware architecture

| # | Requirement | Status |
|---|-------------|--------|
| H1 | STM32 MCU with built-in Ethernet MAC, external RMII PHY. Follow Nucleo-144 reference design. | DECIDED |
| H2 | MCU: STM32F407VET6, LQFP-100 (LCSC C28730). RMII TX lines use the port-B alternate mapping (PB11 TX_EN, PB12 TXD0, PB13 TXD1) instead of Nucleo's port G. | DECIDED |
| H3 | PHY: LAN8742A-CZ-TR, QFN-24 (LCSC C621424). Successor to LAN8720A; exact Nucleo part. | DECIDED |
| H4 | Ethernet: 10/100 RJ45 with integrated magnetics (magjack). | DECIDED |
| H5 | USB provides power only for now. Hardware must allow USB CDC serial later (D+/D- already wired for DFU, so nothing extra). | DECIDED |
| H5a | USB-C receptacle (USB 2.0, 16-pin or 24-pin), 5.1 k pull-downs on CC1/CC2 so C-to-C cables supply 5 V. USB-A plug was considered and rejected. | DECIDED |
| H6 | USB DFU firmware update supported: USB D+/D- to MCU native USB pins, 8 MHz HSE crystal, BOOT0 button or jumper with pull-down, reset button. | DECIDED |
| H7 | SWD debug header: standard ARM 10-pin Cortex Debug connector, 2x5 1.27 mm (SWDIO, SWCLK, SWO, NRST, VTref, GND). Supports ST-LINK V2/V3, J-Link, Black Magic Probe for programming and live debugging. | DECIDED |
| H8 | Spare GPIO broken out to a small header so buttons/switches/other control can be added later (supports F4). | DECIDED |
| H9 | No Arduino headers, no Morpho headers, no on-board ST-LINK. | DECIDED |

## Mechanical

| # | Requirement | Status |
|---|-------------|--------|
| M1 | "Pack of gum" form factor: roughly 20-25 mm wide, ~70 mm long, USB at one end, RJ45 at the other. Best effort. | DECIDED |
| M2 | A 3D-printed case will be made later. Provide mounting holes (M2.5, at least 2, preferably 4 at corners), keep connectors flush with board edges, and export a STEP model of the finished board for case design. | DECIDED |

## Manufacturing

| # | Requirement | Status |
|---|-------------|--------|
| P1 | Fabricated and assembled by JLCPCB. Prefer parts in JLCPCB stock. | DECIDED |
| P2 | Cost is not a primary driver. | DECIDED |

## Confirmations

2026-09-16: user confirmed all six recommendation-based decisions in design review rev 0.1: F407VET6 LQFP-100, LAN8742A, 8 MHz MCU crystal, PHY nRST tied to NRST, 600 mA LDO, integrated magjack with LEDs.

## Open questions log

- F4: runtime control method (hardcoded vs Ethernet vs physical).
- Power budget / regulator (5 V USB to 3.3 V).
