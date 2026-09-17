# Critical routing readiness

The PCB is unrouted. Critical routing is blocked on a verified RMII transmit
timing budget for the STM32F407, LAN8742A REF_CLK Out mode and SN74CB3Q3245
isolation switch. This is an unresolved timing analysis, not proof that the
circuit cannot work.

## Transmit setup budget

| Parameter | Value | Evidence |
|---|---:|---|
| REFCLKO period | 20 ns nominal | LAN8742A DS00001989A, table 5-12, page 110 |
| STM32 transmit-data valid delay | 11.5 ns maximum | STM32 DS8626 Rev 12, table 65, page 134 |
| PHY transmit-data setup requirement | 7.5 ns minimum | LAN8742A table 5-12 |
| Residual nominal-period budget | 1.0 ns | 20 - 11.5 - 7.5 |

The PHY sources the clock. It travels through a 33 ohm source resistor to the
MCU; the clock does not pass through U9. MCU TXD0/TXD1/TX_EN travel through U9
to the PHY. The clock's travel time to the MCU delays the MCU's launch relative
to the PHY's sampling edge, so it adds to the returning transmit-data path delay.

A preliminary setup condition is:

`clock path delay + additional TX path delay + uncertainty < 1.0 ns`

The additional TX delay includes U9 and interconnect effects beyond the STM32's
specified output timing. A proper analysis must avoid double-counting loading
already represented by the MCU's 30 pF characterization load. The STM32 timing
conditions also specify OSPEEDR=10 and measurement at half the supply voltage
(DS8626 page 133). Firmware drive settings, actual loading and receiver thresholds
must be consistent with the timing model. Clock period tolerance/jitter and a
positive design margin also consume the residual budget.

TI lists 0.20 ns for U9 at 3.3 V, but explicitly describes this as the calculated
RC constant using typical on-resistance, a specified load and an ideal zero-ohm
source. It is not an end-to-end worst-case delay for the assembled circuit.
The listed enabled capacitance reaches 11 pF and on-resistance reaches 8 ohms
under the stated 3 V test conditions. The headline delay alone cannot close
this budget. [SN74CB3Q3245 SCDS124C, pages 4-6](reference/sn74cb3q3245-datasheet.pdf)

Microchip explicitly requires a MAC/PHY timing analysis for REF_CLK Out mode;
its timing table states a 10-25 pF system-load range.
[LAN8742A, pages 34 and 110](reference/lan8742a-datasheet.pdf)
[STM32F407, pages 133-134](reference/stm32f407ve-datasheet.pdf)

## Required evidence before critical routing

- Bound clock and TX path delays with applicable driver/receiver/switch models,
  intended series resistors, loads and interconnect. Establish allowable lengths
  and loading with positive setup margin across the required operating corners.
- Check TX hold and PHY-to-MCU RXD/CRS_DV setup/hold separately. Matching all
  RMII lengths equally is not a substitute for those direction-specific budgets.
- If timing cannot be established for this topology, review the clock/isolation
  architecture before routing. Powered-off PHY isolation remains a requirement;
  removing U9 without addressing back-power is not an acceptable shortcut.

Power/ground planes, thermal copper/vias, USB, Ethernet MDI and RMII tracks are
not implemented. The current placement and configured routing rules remain the
starting point. Independent timing review or a suitable signal-integrity model
is needed to resolve this gate.
