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
| F3 | No arbitrary/raw frame crafting (spoofed MAC/IP, malformed headers, VLAN tags) required. | DECIDED |
| F4 | Runtime control method: hardcoded in firmware, over Ethernet, or physical controls. Do not close off any of these in hardware. | OPEN |
| F5 | Status LEDs. Specific indications TBD. | OPEN |

## Hardware architecture

| # | Requirement | Status |
|---|-------------|--------|
| H1 | STM32 MCU with built-in Ethernet MAC, external RMII PHY. Follow Nucleo-144 reference design. | DECIDED |
| H2 | Specific MCU part number. Candidates in parts-research.md. Size goal pushes toward LQFP-100. | OPEN |
| H3 | PHY: LAN8742A (Nucleo part) preferred. | LEANING |
| H4 | Ethernet: 10/100 RJ45 with integrated magnetics (magjack). | DECIDED |
| H5 | USB provides power only. No USB serial console. | DECIDED |
| H6 | USB DFU firmware update supported: USB D+/D- to MCU native USB pins, 8 MHz HSE crystal, BOOT0 button or jumper with pull-down, reset button. | DECIDED |
| H7 | 4-pin SWD debug header. | DECIDED |
| H8 | Spare GPIO broken out to a small header so buttons/switches/other control can be added later (supports F4). | DECIDED |
| H9 | No Arduino headers, no Morpho headers, no on-board ST-LINK. | DECIDED |

## Mechanical

| # | Requirement | Status |
|---|-------------|--------|
| M1 | "Pack of gum" form factor: roughly 20-25 mm wide, ~70 mm long, USB at one end, RJ45 at the other. Best effort. | DECIDED |
| M2 | Mounting holes / enclosure. | OPEN |

## Manufacturing

| # | Requirement | Status |
|---|-------------|--------|
| P1 | Fabricated and assembled by JLCPCB. Prefer parts in JLCPCB stock. | DECIDED |
| P2 | Cost is not a primary driver. | DECIDED |

## Open questions log

- F4: runtime control method (hardcoded vs Ethernet vs physical).
- F5: what should the LEDs indicate?
- H2: final MCU package/part.
- M2: mounting holes, enclosure.
- USB connector type (USB-C vs micro-B).
- Power budget / regulator (5 V USB to 3.3 V).
