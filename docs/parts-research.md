# Parts research

Stock and price checks against JLCPCB via jlcsearch.tscircuit.com. All parts are
"extended" (none are basic), so each distinct part adds a small setup fee at assembly.

## MCU candidates (all have Ethernet MAC, all in Nucleo-144 designs)

| Part            | LCSC    | Stock (2026-09-16) | Price  | Package  | Notes |
|-----------------|---------|--------------------|--------|----------|-------|
| STM32F407VET6   | C28730  | 2,043              | $4.08  | LQFP-100 | Smallest/cheapest, 512 KB flash. No Nucleo-144 uses the V pinout. |
| STM32F407ZGT6   | C19156  | 1,607              | $5.69  | LQFP-144 | Pin-compatible with F429ZI; NUCLEO-F429ZI schematic applies directly. |
| STM32F429ZIT6   | C84808  | 1,202              | $8.32  | LQFP-144 | Exact NUCLEO-F429ZI part. |
| STM32H743ZIT6   | C114408 | 1,357              | $10.25 | LQFP-144 | Exact NUCLEO-H743ZI2 part. Overkill for ms-scale pings. |

## Ethernet PHY candidates (RMII)

| Part            | LCSC    | Stock  | Price | Package | Notes |
|-----------------|---------|--------|-------|---------|-------|
| LAN8742A-CZ-TR  | C621424 | 11,292 | $1.60 | QFN-24  | Exact Nucleo PHY. |
| LAN8720A-CP-TR  | C45223  | 74,874 | $0.80 | QFN-24  | Older sibling, same RMII, widely used on Chinese boards. |

## Reference designs

Nucleo-144 schematics (PDF + Altium source) published by ST:
- MB1137: NUCLEO-F429ZI / F439ZI / F746ZG / F767ZI / F207ZG / F303ZE / F412ZG / F413ZH
- MB1364: NUCLEO-H743ZI2 / H723ZG
- MB1404: NUCLEO-H563ZI
No KiCad source; schematic must be re-drawn from the PDF.

## Round 2: remaining components (checked 2026-09-16)

| Role | Part | LCSC | Stock | Price | Basic | Notes |
|------|------|------|-------|-------|-------|-------|
| 3.3 V LDO | AP2112K-3.3TRG1, SOT-23-5, 600 mA | C51118 | 79,480 | $0.16 | no | Replaces Nucleo LD3985 (150 mA) |
| USB-C receptacle | HRO TYPE-C-31-M-12, 16-pin USB 2.0 | C165948 | 89,797 | $0.19 | no | Most common JLCPCB USB-C |
| Magjack | HanRun HR911105A, RJ45 + magnetics + 2 LEDs | C12074 | 56,644 | $1.51 | no | Through-hole; includes Bob Smith termination internally (datasheet in reference/) |
| USB ESD | USBLC6-2SC6 (ST) | C7519 | 36,380 | $0.16 | no | Clones at C2687116 ($0.05) if preferred |
| Ethernet ESD | USBLC6-4SC6 (ST) | C111212 | 19,079 | $0.27 | no | Same as Nucleo U10 |
| MCU crystal 8 MHz | TAXM8M4RFDCET2T, 3225, 12 pF | C403948 | 106,940 | $0.15 | no | Load caps 2x 15 pF |
| PHY crystal 25 MHz | Yangxing X322525MOB4SI, 3225, 12 pF | C9006 | 236,320 | $0.10 | **yes** | LAN8742A 100 uW spec wants CL 8-12 pF. Load caps 2x 15 pF |
| RGB LED x3 | E6C0606RGBC3UDA, 1.6x1.6 mm, common anode | C375569 | 26,684 | $0.05 | no | 20 mA/channel; common anode suits active-low PWM |
| Power LED | KT-0603G green 0603 | C72043 | large | ~$0.01 | yes (verify) | |
| Heartbeat LED | KT-0603R red 0603 | C2286 | 8.1 M | $0.01 | **yes** | |
| Buttons x6 | TS-1187A-B-A-B, 5.1 mm SMD tactile | C318884 | 1.68 M | $0.02 | **yes** | 4 user + reset + BOOT0 |
| SWD header | Samtec FTSH-105-01-L-DV-K-P-TR, 2x5 1.27 mm keyed | C2932107 | 12,156 | $1.35 | no | Canonical ARM Cortex Debug connector |
| UART header | 1x6 2.54 mm, unpopulated | - | - | - | - | Footprint only |
| Spare GPIO header | 1x10 2.54 mm (8 IO + 3V3 + GND), unpopulated | - | - | - | - | Footprint only |
| RBIAS 12.1 k 1% | RCA0312K1FLF 0603 | C22356456 | 25,457 | ~$0.00 | no | PHY bias, must be 1% |
| 49.9 R 1% x4 | RC0603FR-0749R9L | C114625 | 290,373 | ~$0.00 | no | Ethernet TX/RX terminations (Nucleo uses 50 R) |
| Ferrite bead | BLM18PG601SN1D 600 R 0603 | C1017 | large | ~$0.02 | yes (verify) | MCU VDDA filter |
| Passives | 0603 resistors 33 R, 270 R, 1k5, 5k1, 10 k; caps 15 pF, 100 nF, 470 pF, 1 uF, 2.2 uF, 4.7 uF, 10 uF | basic | | | yes | Pick exact LCSC at BOM export |

Items marked "verify" were not confirmed by the parts search tool today and must be checked when the BOM is generated.

Crystal load capacitor sizing: CL = C/2 + Cstray, with Cstray about 3-5 pF, so a 12 pF crystal takes 2x 15 pF.
