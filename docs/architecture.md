# Architecture and pin assignment

Derived from the NUCLEO-F429ZI schematic (MB1137 rev B-01), the STM32F407 datasheet
(DS8626 rev 12, Table 7), AN2606 rev 70 section 34, and the LAN8742A datasheet.

## Block diagram

```mermaid
flowchart LR
  USB[USB-C receptacle]
  LDO[AP7361C 3.3 V LDO]
  SW[PHY load switch + isolation]
  DET[Automatic CC and BC1.2 detection]
  MCU[STM32F407VET6 LQFP-100]
  PHY[LAN8742A RMII PHY]
  JACK[Magjack RJ45 link + activity LEDs]
  X8[8 MHz crystal]
  X25[25 MHz CMOS oscillator]
  RGB[3x RGB LEDs 9 PWM]
  HB[Heartbeat LED]
  BTN[4 buttons + reset, BOOT0]
  SWD[Cortex Debug 10-pin SWD]
  UART[UART header FTDI 6-pin]
  GPIO[Spare GPIO 10-pin]
  PWR[Power LED]

  USB -- 5 V --> LDO
  LDO -- 3.3 V --> MCU
  LDO -- 3.3 V --> SW
  SW -- switched power --> PHY
  USB --> DET
  DET --> MCU
  MCU -- power permission --> SW
  LDO --> PWR
  USB -- D+ / D- --> DET
  DET -- USB data / DFU --> MCU
  X8 --> MCU
  X25 --> PHY
  MCU -- RMII 9 lines --> PHY
  PHY -- 50 MHz REF_CLK --> MCU
  PHY -- TX / RX pairs --> JACK
  MCU --> RGB
  MCU --> HB
  BTN --> MCU
  SWD <--> MCU
  UART <--> MCU
  GPIO <--> MCU
```

## Clocking

- **MCU HSE: 8 MHz crystal.** AN2606 requires an HSE crystal for USB DFU, 4-26 MHz in 1 MHz
  steps, and explicitly recommends 8 MHz over 25 MHz because the bootloader measures HSE
  against the internal RC. Nucleo uses an 8 MHz MCO from the ST-LINK; we use a crystal.
- **PHY: 25 MHz CMOS oscillator, REF_CLK Out mode.** The LAN8742A generates the 50 MHz RMII
  reference clock and drives it out of pin 14 (nINT/REFCLKO) to the MCU's PA1. This is the
  Nucleo configuration (nINTSEL strap pulled low). The MCU's own clock is then irrelevant to
  Ethernet timing.
- Y2 is **ASE-25.000MHZ-L-R-T**, 3.3 V, 3225, +/-25 ppm overall stability,
  +/-3 ppm first-year aging (28 ppm combined versus PHY's 50 ppm requirement),
  45-55% duty cycle, 13 mA maximum at 25 MHz. Pin 4 to +3V3 with C14
  100 nF bypass, pin 2 GND, pin 1 enable tied to +3V3_PHY, pin 3 output through
  R35 33 ohms to PHY XTAL1/CLKIN pin 5. XTAL2 pin 4 NC. No crystal load caps
  or crystal drive-limiting resistor. This replaces the unqualified YXC crystal
  and resolves the conflicting 15/30 pF circuits. Keep clock load <=15 pF.
- MCU operating clock is 84 MHz with a separate 48 MHz USB PLL output;
  see power-and-bringup.md for PLL settings and current limits.
- No 32.768 kHz LSE crystal. RTC not needed.

## Power

| Rail | Source | Consumers | Est. current |
|------|--------|-----------|--------------|
| VBUS 5 V | USB-C, TUSB320 internal Rd and automatic detection | LDO, BQ24392 | <=350 mA configured/authorized |
| +3V3 | AP7361C-33FGE-7, 1 A rated DFN with thermal pad | MCU, indicators, USB detection, oscillator, switched Ethernet | 350 mA design ceiling |
| +3V3_PHY | TPS22919 load switch | PHY VDDIO, isolation and straps | Off until power permitted |
| +3V3_ETH_A | FB2 from +3V3_PHY | PHY analog, terminations, magjack center taps | Included above |
| PHY_VDDCR | PHY internal regulator | PHY core only, 1.2 V | No external supply |

U3 replaces the thermally marginal AP2112K. Full power, automatic USB detection,
reset/isolation wiring, thermal calculations and startup/suspend limits are specified in
[power-and-bringup.md](power-and-bringup.md), which is required for capture.
MCU VDDA fed through a ferrite bead from +3V3 per Nucleo. VCAP1/VCAP2 each get 2.2 uF.
Decoupling, MCU (LQFP-100 has VDD on pins 11, 19, 28, 50, 75, 100; VDDA 22; VBAT 6; VREF+ 21):
100 nF on each of the six VDD pins, 100 nF + 1 uF on VDDA, 100 nF on VBAT (tied to VDD), 4.7 uF bulk,
2.2 uF on each VCAP, VREF+ tied to VDDA. PHY: 100 nF at each of its three 3.3 V supply pins, 1 uF + 470 pF only on
the isolated VDDCR net; 100 nF + 10 uF at the filtered analog rail.

## MCU pin assignment (STM32F407VET6, LQFP-100)

RMII on the F407V uses PB11/PB12 instead of PG11/PG13; PB13 already matches
the Nucleo. TX_EN/TXD0/TXD1, MDC and MDIO pass through U9 for power-off isolation.
Receive lines and REF_CLK remain direct PHY outputs through source resistors.

| Function | Pin | LQFP-100 # | AF | Notes |
|----------|-----|-----------|----|-------|
| ETH_RMII_REF_CLK | PA1 | 24 | AF11 | 50 MHz from PHY pin 14, 33 R series |
| ETH_MDIO | PA2 | 25 | AF11 | 1k5 pull-up to 3V3 (Nucleo R46) |
| ETH_MDC | PC1 | 16 | AF11 | |
| ETH_RMII_CRS_DV | PA7 | 32 | AF11 | 33 R series |
| ETH_RMII_RXD0 | PC4 | 33 | AF11 | 33 R series |
| ETH_RMII_RXD1 | PC5 | 34 | AF11 | 33 R series |
| ETH_RMII_TX_EN | PB11 | 48 | AF11 | Nucleo: PG11 |
| ETH_RMII_TXD0 | PB12 | 51 | AF11 | Nucleo: PG13 |
| ETH_RMII_TXD1 | PB13 | 52 | AF11 | same as Nucleo |
| PHY reset | NRST + PD5 | 14 / 86 | | D6 diode reset coupling; separate PHY_RESET_N; see power-and-bringup.md |
| USB_DM | PA11 | 70 | AF10 | DFU bootloader fixed pins |
| USB_DP | PA12 | 71 | AF10 | no external pull-up needed |
| SWDIO | PA13 | 72 | | Cortex Debug pin 2 |
| SWCLK | PA14 | 76 | | Cortex Debug pin 4 |
| SWO | PB3 | 89 | | Cortex Debug pin 6 |
| NRST | NRST | 14 | | Cortex Debug pin 10; reset button; 100 nF |
| BOOT0 | BOOT0 | 94 | | 10k pull-down, button to 3V3 for DFU |
| HSE in/out | PH0/PH1 | 12/13 | | 8 MHz crystal |
| UART TX | PC10 | 78 | AF7 | USART3; also a ROM bootloader UART (AN2606 lists USART3 on PC10/PC11) |
| UART RX | PC11 | 79 | AF7 | USART3 |
| PA9 | PA9 | 68 | | NC; bus-powered USB with VBUS sensing disabled. No 5 V connection. PA10 (69) has 10 k pull-up for quiet ROM UART detection. |
| BOOT1 | PB2 | 37 | | 10k pull-down. AN2606 Pattern 1 needs BOOT0=1 AND BOOT1=0 to enter the bootloader. |
| RGB1 R/G/B | PC6/PC7/PC8 | 63/64/65 | AF2 | TIM3_CH1/2/3 |
| RGB2 R/G/B | PC9/PB6/PB7 | 66/92/93 | AF2 | TIM3_CH4, TIM4_CH1/2 |
| RGB3 R/G/B | PE9/PE11/PE13 | 40/42/44 | AF1 | TIM1_CH1/2/3 |
| Heartbeat LED | PD12 | 59 | | plain GPIO |
| Button 1-4 | PD8/PD9/PD10/PD11 | 55-58 | | to GND, internal pull-ups, RC debounce optional |
| Spare header | PB8, PB9, PA3, PA4, PA5, PA6, PC2, PC3 | 95, 96, 26, 29, 30, 31, 17, 18 | | I2C1 on PB8/PB9, ADC-capable PA3-PA6/PC2/PC3 |

## Pre-capture audit (2026-09-16)

Current closure: [pre-capture-review.md](pre-capture-review.md).

Items found and fixed before schematic entry:
1. BOOT1 (PB2) needs a pull-down or DFU entry is undefined. Added 10k.
2. UART uses USART3 PC10/PC11. The earlier direct PA9/VBUS jumper has been removed; PA9 is NC in this bus-powered design.
3. PHYAD0 strap is a pull-down (address 0), not a pull-up. Corrected.
4. MCU decoupling count corrected: 8 x 100 nF, not 6.

Four layers selected. Pin numbers corrected for LQFP-100; USB source detection,
PHY power isolation and thermal requirements are now part of the capture baseline.

Added control pins (all GPIO): PD0/PD1/PD2 = CC OUT1/OUT2/OUT3 (81/82/83);
PD3 = SW_OPEN (84); PD4 = PHY power enable (85); PD5 = PHY reset hold (86);
PD6 = CHG_AL_N (87); PD7 = BC_CHARGER_N (88); PE0 = PHY bus /OE (97).
PD4 has a hardware pull-down. PD5 and PE0 must be open-drain outputs.
These assignments do not overlap the user buttons, LEDs, or expansion header.

## PHY (LAN8742A) connections, adapted from Nucleo sheet 5

All PHY pull-ups go to +3V3_PHY (MDIO on PHY side of U9).

| PHY pin | Signal | Connection |
|---------|--------|------------|
| 4/5 | XTAL2/XTAL1 | Pin 4 NC; pin 5 from Y2 CMOS oscillator through 33 ohms; see clocking |
| 7 | RXD1/MODE1 | to PC5 via 33 R; 10k pull-up (strap: all modes enabled, auto-neg) |
| 8 | RXD0/MODE0 | to PC4 via 33 R; 10k pull-up |
| 10 | RXER/PHYAD0 | 10k pull-DOWN, PHY address 0 (verified: Nucleo R41 is on the GND net; ST's LAN8742 driver defaults to address 0) |
| 11 | CRS_DV/MODE2 | to PA7 via 33 R; 10k pull-up |
| 12 | MDIO | to PA2; 1k5 pull-up |
| 13 | MDC | to PC1 |
| 14 | nINT/REFCLKO | 50 MHz out to PA1 via 33 R; 10k pull-up (Nucleo R47) |
| 15 | nRST | PHY_RESET_N, diode-coupled to NRST and PD5 |
| 16 | TXEN | PB11 |
| 17 | TXD0 | PB12 |
| 18 | TXD1 | PB13 |
| 20/21 | TXN/TXP | to magjack TD-/TD+, 49.9 R x2 to +3V3_ETH_A |
| 22/23 | RXN/RXP | to magjack RD-/RD+, 49.9 R x2 to +3V3_ETH_A |
| 24 | RBIAS | 12.1k 1% to GND |
| 2 | LED2/nINTSEL | 10k pull-down selects REF_CLK Out mode; jack green LED anode here, cathode via 270 R to GND (Nucleo R66, R65) |
| 3 | LED1/REGOFF | Jack yellow LED anode here, cathode via 270 R to GND (Nucleo R67); no pull-up so internal regulator stays on |
| 1,19 | VDD2A, VDD1A | +3V3_ETH_A, 100 nF each |
| 9 | VDDIO | +3V3_PHY, 100 nF |
| 6 | VDDCR | Isolated internal 1.2 V output; 1 uF + 470 pF to GND only |
| 25 | GND_EP | GND |

## Magjack (HanRun HR911105A), verified against datasheet 2026-09-16

Internal to the jack: two 1CT:1CT transformers with common-mode chokes, the Bob Smith network
(4 x 75 R to a 1000 pF 2 kV cap on chassis), green and yellow LEDs. Body 16.0 x 21.4 mm, 13.5 mm tall.

| Jack pin | Signal | Connection |
|----------|--------|------------|
| P1 / P2 | TD+ / TD- | PHY TXP (21) / TXN (20), through USBLC6-4SC6; 49.9 R each to +3V3_ETH_A |
| P4 | TD center tap | +3V3_ETH_A |
| P3 / P6 | RD+ / RD- | PHY RXP (23) / RXN (22), through USBLC6-4SC6; 49.9 R each to +3V3_ETH_A |
| P5 | RD center tap | +3V3_ETH_A |
| P7 | NC | - |
| P8 | Chassis GND | GND (datasheet: connect to PCB ground) |
| 9 / 10 | Green LED | 9 anode to PHY LED2 (pin 2), 10 cathode via 270 R to GND |
| 12 / 11 | Yellow LED | 12 to PHY LED1 (pin 3), 11 via 270 R to GND |

Consequence: the Nucleo's discrete R54-R57 (75 R) and C51 (1 nF 2 kV) are not needed. Removed from BOM.

