# Independent pre-capture review

Reviewed 2026-09-16 against commit `d1b966de5ed6cdf89b1e9100614ca6f126b7a403`.

**Current status: the seven document-level findings below are resolved by this revision.**
The original findings are retained as history. Capture baseline is architecture.md plus
power-and-bringup.md; firmware acceptance is in firmware-contract.md. Electrical,
thermal and USB compliance measurements remain prototype acceptance work, not completed tests.

| Finding | Resolution |
|---|---|
| 1 VDDCR | Separate 1.2 V output net, decoupling only |
| 2 PA9 | Direct VBUS jumper deleted; PA9 NC for bus-powered USB |
| 3 PHY crystal | Qualified 25 MHz +/-25 ppm CMOS oscillator replaces crystal and both conflicting load-cap circuits |
| 4 LDO thermal | AP7361C DFN with exposed pad, 350 mA ceiling, 84 MHz MCU baseline, explicit copper/ambient/thermal requirements |
| 5 MCU pin map | PB6/PB7 corrected to pins 92/93 |
| 6 Jack LED | Green pin 9 anode, pin 10 cathode |
| 7 USB power | Automatic CC and BC1.2 detection plus USB configuration; PHY power gating and isolation; no selector jumper |

Mechanical update after review: UART J4 and GPIO J5 move to the top; the placement
envelope grows from 25 x 70 mm to 25 x 100 mm. The original mechanical finding below
retains the dimensions reviewed at that time. See placement-study.svg for the revision.

Additional closure: LED currents reduced; headers fully specified; four layers and a
two-hole placement envelope selected; timing/network/memory acceptance documented.
Parts procurement IDs/prices still require normal BOM-release confirmation; hardware
part types and values are specified for capture. This is a document and reference review: there is no KiCad schematic or PCB in the project yet, so ERC, routing, footprints, and measured performance cannot be signed off.

Reviewed requirements, architecture, HTML review, preliminary CSV BOM, BOM generation script, MCU and PHY datasheets, bootloader documentation, magjack drawings, and the Nucleo Ethernet reference sheet. The CSV is the source for the generated workbook; the updated workbook was reconciled against the CSV and its rendered sheets visually checked. Stock, pricing, and exact supplier substitutions were not revalidated.

## Original findings at d1b966d (resolved as above)

### 1. Critical: PHY VDDCR is incorrectly assigned to 3.3 V

Location: architecture.md line 136.

The supply row groups pins 1, 6, 9, and 19 under +3V3. Pin 6, VDDCR, is the **1.2 V core regulator output** with the selected REGOFF-low configuration. Its absolute maximum is 1.5 V; connecting it to 3.3 V can damage the PHY.

Give VDDCR its own isolated net with the specified 1 uF and 470 pF capacitors to ground. Only VDD2A, VDDIO, and VDD1A belong on the appropriate 3.3 V supplies. The Nucleo drawing already shows this correctly.

Evidence: [LAN8742A datasheet](reference/lan8742a-datasheet.pdf), sections 3.7.3.2 and 5.1; [MB1137](reference/nucleo_144pins_sch/NUCLEO-144pins_Altium_Schematics-Layout/MB1137.pdf), sheet 5.

### 2. High: the new direct VBUS-to-PA9 connection is unsafe during supply sequencing

Location: architecture.md line 94; BOM R34.

The latest commit adds 5 V VBUS to PA9 through 0 ohms. Five-volt tolerance is conditional: the MCU datasheet specifies an absolute maximum of VDD + 4 V. VBUS can appear while the regulator output is still at zero, exceeding that limit.

Replace the direct connection with a properly qualified sensing circuit, or omit sensing if verified compatible with the bus-powered application and ROM DFU. Do not blindly substitute a GPIO divider for native USB VBUS sensing: ST's current note distinguishes GPIO detection from the dedicated sensing function. Verify the chosen solution against ROM behavior and thresholds before capture.

Evidence: [STM32F407 datasheet](reference/stm32f407ve-datasheet.pdf), Table 11; [ST AN4879](https://www.st.com/resource/en/application_note/an4879-introduction-to-usb-hardware-and-pcb-guidelines-using-stm32-mcus-stmicroelectronics.pdf), section 2.6.

### 3. High: the selected PHY crystal circuit is incomplete and contradictory

Location: architecture.md line 119; parts-research.md PHY crystal row; BOM Y2 and C14/C15.

The architecture says two 30 pF capacitors, while the selected 12 pF-load crystal and BOM use two 15 pF capacitors. More significantly, the research explicitly selects the PHY's 100 uW crystal approach but omits its required **500 ohm, 1% XTAL2 series resistor**. That circuit differs from the Nucleo crystal circuit.

Choose and document one complete oscillator circuit. For the 100 uW approach, add the series resistor and verify the exact crystal's drive rating, ESR, shunt capacitance, frequency tolerance, temperature drift, and aging against Table 5-17. Alternatively qualify a crystal for the 300 uW circuit. The exact YXC manufacturer's electrical drawing was not available in the stored reference set, so its qualification remains open. Final load capacitances must include pin and PCB parasitics.

Evidence: [LAN8742A manufacturer datasheet](https://www.microchip.com/content/dam/mchp/documents/OTH/ProductDocuments/DataSheets/DS_LAN8742_00001989A.pdf), Figure 5-8 and Table 5-17, page 114.

### 4. High: 600 mA regulator rating does not establish thermal adequacy

Location: architecture.md power budget; parts-research.md AP2112K selection; BOM U3.

At the project's estimated 300 mA, a 5 V to 3.3 V LDO dissipates approximately **0.51 W**. The AP2112 datasheet lists 184 degrees C/W junction-to-ambient for SOT25 without a heatsink. Using that reference condition gives about **94 degrees C temperature rise**, or approximately 119 degrees C junction at 25 degrees C ambient and 144 degrees C at 50 degrees C ambient. These are estimates, not predictions for the eventual PCB; copper and enclosure conditions matter.

Select a regulator/package with demonstrated thermal margin, or reconsider a buck regulator. First bound full-load current, input voltage, ambient temperature inside the case, and copper area. A nominal 600 mA electrical rating alone is insufficient for this small enclosed board.

Evidence: [AP2112 datasheet](https://www.diodes.com/datasheet/download/AP2112.pdf), thermal resistance and maximum ratings, page 3.

### 5. Medium: RGB2 uses LQFP-64 pin numbers in an LQFP-100 table

Location: architecture.md line 97.

PC9/PB6/PB7 must be **66/92/93**, not 66/58/59. Pins 58 and 59 are PD11 and PD12, already allocated to a button and heartbeat. The logical PWM assignments are valid; the physical numbers are wrong. Correct the table and check the KiCad symbol against the LQFP-100 package before wiring.

Evidence: STM32F407 datasheet, Figure 13 on page 44 and Table 7 on page 60. The document's claim that all pin numbers were verified is therefore incorrect.

### 6. Medium: the magjack green LED polarity is reversed

Location: architecture.md magjack table, green LED row.

The stored jack drawing shows **pin 9 as green anode and pin 10 as green cathode**. The document drives pin 10 and grounds pin 9 through a resistor. For the selected active-high PHY LED2 arrangement, connect PHY pin 2 to jack pin 9, with jack pin 10 through 270 ohms to ground. The yellow LED mapping, pin 12 anode / pin 11 cathode, agrees with the drawing.

The green LED otherwise will not operate as intended. Verify the ordered part against its supplier drawing when assigning the footprint; the stored PDF is a reseller copy.

Evidence: [HR911105A reference](reference/hr911105a-datasheet.pdf), page 3 internal schematic. The built-in Bob Smith network and transformer pin mappings do agree with the recent magjack update.

### 7. Medium: USB power-source assumptions are not specified

Location: requirements H5/H5a; architecture power section.

The board budgets about 300 mA but describes USB as power-only, with only CC pull-down resistors. Those resistors establish attachment; they do not establish that an arbitrary host port has granted this operating current. In particular, a legacy USB 2.0 host via an A-to-C cable expects a device to remain within the unconfigured current allowance until configuration. A power-only application never performs that configuration.

Decide whether this is a board for a specified USB power adapter or for general PC-port operation. For general host compatibility, plan startup consumption, USB configuration/current declaration, and any CC or charging-port detection needed for the supported sources. Also check input-capacitor tolerance and inrush: the BOM already places a nominal 10 uF directly on VBUS, leaving little room around the usual USB input-capacitance limit.

Evidence: [USB-IF interoperability procedures](https://www.usb.org/sites/default/files/3.2%20Interoperability%20Testing%20v1.03%20w%20USB%20Type-C.pdf), configured and unconfigured full-speed device current checks. This is a compatibility gap, not a claim that every USB supply will refuse to power the prototype.

## Additional closure items

- **RGB current:** With the documented estimate, 150 mA MCU consumption plus 72 mA LED sinking is already about 222 mA through MCU ground, before other output loads. The datasheet's total VSS absolute maximum is 240 mA. This does not prove a violation, but leaves little estimated margin. Calculate worst-case current using resistor tolerance, LED forward voltage, GPIO VOL, and simultaneous operation. Lower LED current or add drivers if needed; average PWM duty does not bound simultaneous peak current. Green/blue headroom at 3.3 V also needs checking against the exact LED datasheet.
- **Header definitions:** Reconcile the advertised 8-pin GPIO header with the 10-pin BOM footprint. Specify every UART header pin and connector orientation, including whether its power pin is NC, an output, or an input. Prevent accidental parallel powering through a USB-UART cable or expansion header. Define all Cortex Debug pins, including the key and ground positions.
- **Mechanical/layout:** Do a footprint placement trial for the jack, LQFP-100, six buttons, headers, and M2.5 screw-head clearances within 20-25 x 70 mm. Confirm the mounting-hole requirement fits before freezing connector choices. Define the ground/shield treatment and PHY analog/termination supply filtering explicitly; the Nucleo has a filtered termination/center-tap supply, while the current text simplifies this to +3V3. Put series termination resistors near the signal source and preserve appropriate ground references.
- **Firmware test contract:** Bound minimum interval, payload size, outstanding requests, timeouts, IP configuration, and UDP destination. Define whether RTT includes software queueing and ARP resolution. These choices can stay out of schematic capture if their worst-case memory/current needs are bounded, but they are required to demonstrate the stated timing accuracy. Track relevant [STM32 Ethernet errata](https://www.st.com/resource/en/errata_sheet/es0182-stm32f405407xx-and-stm32f415417xx-device-limitations-stmicroelectronics.pdf) during driver implementation.

## Comparison with the latest commits

`d1b966d` already adds the BOOT1 pull-down, moves the UART to PC10/PC11, corrects PHYAD0 to address 0, and fixes MCU decoupling to six VDD capacitors plus VDDA and VBAT. These are not outstanding findings. The UART pins are supported in the AN2606 section 34 bootloader tables. Its new PA9 connection is finding 2 above.

`2387290` correctly removes the redundant external Bob Smith network for the documented magjack, but its green LED polarity remains wrong.

The original review was read-only. The subsequent user-authorized fix updates the
design documents, preliminary BOM/workbook, and supporting reference material.
