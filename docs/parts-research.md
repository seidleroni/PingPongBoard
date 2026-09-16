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
