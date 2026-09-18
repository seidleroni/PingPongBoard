# Selected parts

The CSV BOM specifies component quantities and values. Supplier stock, pricing, and
assembly classification require confirmation at BOM release. Manufacturer references
support electrical selection; supplier substitutions require qualification.

## MCU and Ethernet PHY

| Role | Part | LCSC | Package |
|---|---|---|---|
| MCU | STM32F407VET6 | C28730 | LQFP-100 |
| PHY | LAN8742A-CZ-TR | C621424 | QFN-24 |

## Reference designs

Nucleo-144 schematics (PDF + Altium source) published by ST:
- MB1137: NUCLEO-F429ZI / F439ZI / F746ZG / F767ZI / F207ZG / F303ZE / F412ZG / F413ZH
- MB1364: NUCLEO-H743ZI2 / H723ZG
- MB1404: NUCLEO-H563ZI
No KiCad source; schematic must be re-drawn from the PDF.

## Board components

| Role | Part | LCSC | Notes |
| ------ | ------ | ------ | ------- |
| 3.3 V LDO | AP7361C-33FGE-7, U-DFN3030-8, 1 A | C151007 | Exposed-pad thermal design |
| USB-C receptacle | HRO TYPE-C-31-M-12, 16-pin USB 2.0 | C165948 | Most common JLCPCB USB-C |
| Magjack | HanRun HR911105A, RJ45 + magnetics + 2 LEDs | C12074 | Through-hole; includes Bob Smith termination internally (datasheet in reference/) |
| USB ESD | USBLC6-2SC6 (ST) | C7519 | USB data-line protection |
| Ethernet ESD | USBLC6-4SC6 (ST) | C111212 | Same as Nucleo U10 |
| MCU crystal 8 MHz | Yajingxin TAXM8M4RFDCET2T, 3225, 12 pF | C403948 | Load caps 2x 15 pF |
| PHY oscillator 25 MHz | Abracon ASE-25.000MHZ-L-R-T, 3.3 V CMOS, 3225 | supplier match pending | +/-25 ppm overall, +/-3 ppm first-year aging; no load caps; 33 ohm output series |
| RGB LED x3 | E6C0606RGBC3UDA, 1.6x1.6 mm, common anode | C375569 | 470 ohms 1% per channel; EKINGLUX; active-low PWM; <=7.74 mA/channel conservative bound |
| Power LED | KT-0603G green 0603 | C72043 | MPN and LCSC code disagree: C72043 is Everlight 19-217/GHC-YR1S2/3T, KT-0603G is C12624; choose one at BOM release (both datasheets in reference/ui/) |
| Heartbeat LED | KT-0603R red 0603 | C2286 |  |
| Buttons x6 | TS-1187A-B-A-B, 5.1 mm SMD tactile | C318884 | 4 user + reset + BOOT0 |
| SWD header | Samtec FTSH-105-01-L-DV-K-P-TR, 2x5 1.27 mm keyed | C2932107 | All 10 contacts; pin 7 NC; keyed housing, no locating posts; verify unblocked cable |
| UART header | 1x6 2.54 mm, unpopulated | - | Top-side footprint only |
| Spare GPIO header | 1x10 2.54 mm (8 IO + 3V3 + GND), unpopulated | - | Top-side footprint only |
| RBIAS 12.1 k 1% | RCA0312K1FLF 0603 | C22356456 | PHY bias, must be 1% |
| 49.9 R 1% x4 | RC0603FR-0749R9L | C114625 | Ethernet TX/RX terminations (Nucleo uses 50 R) |
| Ferrite bead | BLM18PG601SN1D 600 R 0603 | C1017 | MCU VDDA filter. This MPN does not exist and C1017 is Sunlord GZ2012D601TF (0805); choose BLM18AG601SN1D (C19330) or BLM18KG601SN1D, or the Sunlord part with an 0805 footprint (see reference/README.md) |
| Passives | 0603 resistors 33 R, 270 R, 470 R, 1 k, 1k5, 4.7 k, 10 k, 20 k, 33 k, 100 k, 200 k, 887 k; caps 15 pF, 100 nF, 470 pF, 1 uF, 2.2 uF, 4.7 uF, 10 uF | basic | Pick exact LCSC at BOM export |


Items marked "verify" require supplier qualification at BOM release.

MCU crystal load sizing: CL = C/2 + Cstray. Two 15 pF caps give 12 pF at 4.5 pF
effective stray; verify oscillator margin and frequency on the PCB. PHY Y2 is an active
oscillator, so its output-load rating is not a crystal load-capacitor requirement.

## Power and interface components

| Role | MPN | LCSC | Notes |
|---|---|---|---|
| USB-C sink detection | TUSB320LAIRWBR | C132554 | Internal Rd; GPIO current indication |
| Legacy charger/data switch | BQ24392RSER | C128408 | BC1.2 detection; automatic USB pass-through for DFU |
| PHY supply switch | TPS22919DCKR | C2149796 | Controlled rise and output discharge |
| PHY bus isolation | SN74CB3Q3245PWR | C470961 | Bidirectional FET switch; Ioff; avoids buffer timing penalty |
| Charger status divider | 20 k / 33 k, 1% | select at BOM release | R43/R44; PD7 active-high, pulls disabled |
| PHY analog filter | BLM18PG601SN1D | C1017 | FB2, additional to MCU VDDA bead; same part-number question as FB1 |

Exact wiring, resistor values and operating budgets are in power-and-bringup.md.
Unpriced IC costs are unknown, not zero-cost parts; workbook subtotal excludes them.
Manufacturer PDFs are stored in reference/.
