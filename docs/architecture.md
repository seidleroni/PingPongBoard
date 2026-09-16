# Architecture and pin assignment

Derived from the NUCLEO-F429ZI schematic (MB1137 rev B-01), the STM32F407 datasheet
(DS8626 rev 12, Table 7), AN2606 rev 70 section 34, and the LAN8742A datasheet.

## Block diagram

```mermaid
flowchart LR
  USB[USB-C receptacle]
  LDO[LDO 3.3 V 600 mA]
  MCU[STM32F407VET6 LQFP-100]
  PHY[LAN8742A RMII PHY]
  JACK[Magjack RJ45 link + activity LEDs]
  X8[8 MHz crystal]
  X25[25 MHz crystal]
  RGB[3x RGB LEDs 9 PWM]
  HB[Heartbeat LED]
  BTN[4 buttons + reset, BOOT0]
  SWD[Cortex Debug 10-pin SWD]
  UART[UART header FTDI 6-pin]
  GPIO[Spare GPIO 8-pin]
  PWR[Power LED]

  USB -- 5 V --> LDO
  LDO -- 3.3 V --> MCU
  LDO -- 3.3 V --> PHY
  LDO --> PWR
  USB -- D+ / D-  DFU --> MCU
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
- **PHY: 25 MHz crystal, REF_CLK Out mode.** The LAN8742A generates the 50 MHz RMII
  reference clock and drives it out of pin 14 (nINT/REFCLKO) to the MCU's PA1. This is the
  Nucleo configuration (nINTSEL strap pulled low). The MCU's own clock is then irrelevant to
  Ethernet timing.
- No 32.768 kHz LSE crystal. RTC not needed.

## Power

| Rail | Source | Consumers | Est. current |
|------|--------|-----------|--------------|
| VBUS 5 V | USB-C, CC1/CC2 5.1 k pull-downs | LDO only | |
| +3V3 | LDO, >= 600 mA | MCU (~150 mA @168 MHz w/ ETH), PHY (~60 mA), LEDs (9 x ~8 mA), pull-ups | ~300 mA |

The Nucleo's LD3985 (150 mA) is too small; use a 600 mA class LDO in SOT-23-5 or SOT-89.
MCU VDDA fed through a ferrite bead from +3V3 per Nucleo. VCAP1/VCAP2 each get 2.2 uF.
Decoupling, MCU (LQFP-100 has VDD on pins 11, 19, 28, 50, 75, 100; VDDA 22; VBAT 6; VREF+ 21):
100 nF on each of the six VDD pins, 100 nF + 1 uF on VDDA, 100 nF on VBAT (tied to VDD), 4.7 uF bulk,
2.2 uF on each VCAP, VREF+ tied to VDDA. PHY per Nucleo C40-C50: 100 nF on each supply pin,
1 uF + 470 pF on VDDCR, 10 uF bulk.

## MCU pin assignment (STM32F407VET6, LQFP-100)

RMII on the F407V uses port B for the three TX lines. All other RMII pins match the Nucleo.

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
| PHY nRST | NRST | 14 | | Tied to MCU NRST as on Nucleo (SB177) |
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
| OTG_FS_VBUS | PA9 | 68 | | To USB VBUS (5 V, pin is 5 V tolerant) through a 0 R solder-jumper resistor, so the USB core can VBUS-sense. Cut the jumper to free PA9. PA10 left spare. |
| BOOT1 | PB2 | 37 | | 10k pull-down. AN2606 Pattern 1 needs BOOT0=1 AND BOOT1=0 to enter the bootloader. |
| RGB1 R/G/B | PC6/PC7/PC8 | 63/64/65 | AF2 | TIM3_CH1/2/3 |
| RGB2 R/G/B | PC9/PB6/PB7 | 66/58/59 | AF2 | TIM3_CH4, TIM4_CH1/2 |
| RGB3 R/G/B | PE9/PE11/PE13 | 40/42/44 | AF1 | TIM1_CH1/2/3 |
| Heartbeat LED | PD12 | 59 | | plain GPIO |
| Button 1-4 | PD8/PD9/PD10/PD11 | 55-58 | | to GND, internal pull-ups, RC debounce optional |
| Spare header | PB8, PB9, PA3, PA4, PA5, PA6, PC2, PC3 | 95, 96, 26, 29, 30, 31, 17, 18 | | I2C1 on PB8/PB9, ADC-capable PA3-PA6/PC2/PC3 |

## Pre-capture audit (2026-09-16)

Items found and fixed before schematic entry:
1. BOOT1 (PB2) needs a pull-down or DFU entry is undefined. Added 10k.
2. PA9 is OTG_FS_VBUS. Wired to VBUS via 0 R jumper so VBUS sensing works if the ROM bootloader or firmware wants it. UART header moved to USART3 PC10/PC11, which the ROM bootloader also supports.
3. PHYAD0 strap is a pull-down (address 0), not a pull-up. Corrected.
4. MCU decoupling count corrected: 8 x 100 nF, not 6.

Deferred to layout: 2-layer vs 4-layer stack (recommend 4-layer for a solid ground under RMII and the 50 MHz clock; JLCPCB 4-layer is a few dollars more at this size).

All LQFP-100 pin numbers verified against DS8626 Table 7 on 2026-09-16.

## PHY (LAN8742A) connections, from Nucleo sheet 5

| PHY pin | Signal | Connection |
|---------|--------|------------|
| 4/5 | XTAL2/XTAL1 | 25 MHz crystal, 2x 30 pF (Nucleo X4, C43, C45) |
| 7 | RXD1/MODE1 | to PC5 via 33 R; 10k pull-up (strap: all modes enabled, auto-neg) |
| 8 | RXD0/MODE0 | to PC4 via 33 R; 10k pull-up |
| 10 | RXER/PHYAD0 | 10k pull-DOWN, PHY address 0 (verified: Nucleo R41 is on the GND net; ST's LAN8742 driver defaults to address 0) |
| 11 | CRS_DV/MODE2 | to PA7 via 33 R; 10k pull-up |
| 12 | MDIO | to PA2; 1k5 pull-up |
| 13 | MDC | to PC1 |
| 14 | nINT/REFCLKO | 50 MHz out to PA1 via 33 R; 10k pull-up (Nucleo R47) |
| 15 | nRST | NRST |
| 16 | TXEN | PB11 |
| 17 | TXD0 | PB12 |
| 18 | TXD1 | PB13 |
| 20/21 | TXN/TXP | to magjack TD-/TD+, 50 R x2 to center-tap cap |
| 22/23 | RXN/RXP | to magjack RD-/RD+, 50 R x2 to center-tap cap |
| 24 | RBIAS | 12.1k 1% to GND |
| 2 | LED2/nINTSEL | 10k pull-down selects REF_CLK Out mode; jack green LED anode here, cathode via 270 R to GND (Nucleo R66, R65) |
| 3 | LED1/REGOFF | Jack yellow LED anode here, cathode via 270 R to GND (Nucleo R67); no pull-up so internal regulator stays on |
| 1,6,9,19 | VDD2A, VDDCR, VDDIO, VDD1A | +3V3 with 100 nF each; VDDCR also 1 uF + 470 pF |
| 25 | GND_EP | GND |

## Magjack (HanRun HR911105A), verified against datasheet 2026-09-16

Internal to the jack: two 1CT:1CT transformers with common-mode chokes, the Bob Smith network
(4 x 75 R to a 1000 pF 2 kV cap on chassis), green and yellow LEDs. Body 16.0 x 21.4 mm, 13.5 mm tall.

| Jack pin | Signal | Connection |
|----------|--------|------------|
| P1 / P2 | TD+ / TD- | PHY TXP (21) / TXN (20), through USBLC6-4SC6; 49.9 R each to +3V3 |
| P4 | TD center tap | +3V3 (Nucleo ties CT to the PHY analog supply) |
| P3 / P6 | RD+ / RD- | PHY RXP (23) / RXN (22), through USBLC6-4SC6; 49.9 R each to +3V3 |
| P5 | RD center tap | +3V3 |
| P7 | NC | - |
| P8 | Chassis GND | GND (datasheet: connect to PCB ground) |
| 9 / 10 | Green LED | 10 to PHY LED2 (pin 2), 9 via 270 R to GND |
| 12 / 11 | Yellow LED | 12 to PHY LED1 (pin 3), 11 via 270 R to GND |

Consequence: the Nucleo's discrete R54-R57 (75 R) and C51 (1 nF 2 kV) are not needed. Removed from BOM.

