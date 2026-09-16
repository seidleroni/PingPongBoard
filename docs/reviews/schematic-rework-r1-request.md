# Rework request for the Pinger schematic (r1)

Context: the schematic capture in hardware/pinger is good, but the power and USB architecture
was redesigned beyond the approved requirements. Read docs/reviews/schematic-review-r1.md
first. Then make the changes below. Do not change anything not listed here.

## Ground rules

- The approved baseline is the requirements and architecture text at git commit d1b966d.
  Restore docs/requirements.md and docs/architecture.md from that commit, then apply only
  the corrections in this request. Do not mark anything DECIDED that the user has not
  confirmed in conversation. Keep the "Confirmations" section.
- Delete AGENTS.md and docs/AGENTS.md. They were not requested.
- Keep the eight-sheet hierarchy, the root block diagram, the local symbol library,
  verify_capture.py and capture-manifest.json. Update the manifest to the new wiring.
- Use uv for all Python. Commit to the local git repo with clear messages. Do not amend
  or rewrite existing commits.
- Delete docs/.review-work/. Commit or discard the whitespace-only re-saves so the tree is clean.

## Schematic changes

### USB sheet (usb.kicad_sch)
1. Remove U6 TUSB320LAI, U7 BQ24392, Q1 MMBT3904 and all their resistors, capacitors and
   nets (CC_OUT1/2/3, USB_SW_OPEN, USB_CHG_AL_N, BC_CHARGER_N, CHG_DET_5V, CC_VBUS_SENSE).
2. Add R1, R2 = 5.1k 0603 from CC1 and CC2 to GND (one each; do not tie CC1 and CC2 together).
3. Wire J1 D+ (A6/B6) and D- (A7/B7) through U4 USBLC6-2SC6 directly to nets USB_DP and USB_DM
   and on to MCU PA12 and PA11. No switch in the data path.
4. Add R34 = 0R 0603 from VBUS to MCU PA9 (OTG_FS_VBUS). Remove the PA10 pull-up R47; leave
   PA10 unconnected.

### Power sheet (power.kicad_sch)
5. Replace U3 AP7361C with AP2112K-3.3TRG1, SOT-23-5, LCSC C51118: VIN and EN to VBUS,
   VOUT to +3V3, GND to GND. C24 10uF on VIN, C25 10uF and C26 100nF on VOUT.
6. Remove U8 TPS22919, C31, R45 and net PHY_PWR_EN. Delete the +3V3_PHY net everywhere and
   connect its former loads to +3V3.
7. Remove D6 BAT54A, R46, C33 and nets PHY_RESET_HOLD_N and PHY_RESET_N. Connect PHY nRST
   (U2 pin 15) directly to NRST, as on the Nucleo (SB177).
8. Keep FB2 + C19 + C22 feeding +3V3_ETH_A from +3V3 for the PHY analog pins, center taps
   and terminations.

### Ethernet sheet (ethernet.kicad_sch)
9. Remove U9 SN74CB3Q3245, C32, R48 and net PHY_BUS_OE_N. Connect RMII_TX_EN, RMII_TXD0,
   RMII_TXD1, RMII_MDC, RMII_MDIO directly from MCU PB11, PB12, PB13, PC1, PA2 to PHY pins
   16, 17, 18, 13, 12. Keep R12 1.5k MDIO pull-up (now to +3V3).
10. Replace Y2 oscillator with a 25 MHz crystal, Yangxing X322525MOB4SI, LCSC C9006, 3225
    package, across U2 XTAL1 (pin 5) and XTAL2 (pin 4), with C14, C15 = 15pF to GND. Remove
    R35 and C14 as previously used for the oscillator; renumber cleanly.
11. All PHY strap pull-ups/downs (R13-R17, R32) now reference +3V3 or GND.

### MCU sheet (mcu.kicad_sch)
12. Remove the hierarchical pins and nets for CC_OUT1/2/3, USB_SW_OPEN, USB_CHG_AL_N,
    BC_CHARGER_N, PHY_BUS_OE_N, PHY_PWR_EN, PHY_RESET_HOLD_N. PD0-PD7 and PE0 become
    unconnected. Everything else on this sheet stays exactly as it is.
13. Remove the "84 MHz" text notes. The design target is 168 MHz.

### Controls sheet (controls.kicad_sch)
14. RGB series resistors: red channels R21, R22, R23 = 150R; green and blue channels
    R24-R29 = 47R. Power LED R30 and heartbeat LED R31 = 1k.

### Headers sheet (headers.kicad_sch)
15. Add H3 and H4 mounting holes (four total).

### Footprints
16. Assign footprints for every reference. Use stock KiCad footprints where they exist:
    J1 Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12; J2 Connector_RJ:RJ45_Hanrun_HR911105A_Horizontal
    (change the local symbol's shield pins to a single "SH" pin to match the footprint);
    J3 Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD; U3 Package_TO_SOT_SMD:SOT-23-5;
    Y1 and Y2 Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm; SW1-SW6 a 5.1 mm 4-pad SMD tactile
    footprint matching TS-1187A; D3-D5 a 1.6 x 1.6 mm 4-pad RGB footprint (create in Pinger.pretty
    from the E6C0606RGBC3UDA datasheet page 8, and record the pin-to-pad mapping in the README).

## Documentation
17. Update hardware/pinger/README.md to describe the current design only. Remove
    docs/power-and-bringup.md and docs/firmware-contract.md, or cut them down to content that
    still applies (thermal note for the LDO, LED current table, header pinouts). Do not keep
    the USB power-authorization policy, the 350 mA ceiling, the PHY gating sequence or the
    84 MHz clock.
18. Update bom/parts-preliminary.csv to match the schematic exactly and regenerate the xlsx
    with scripts/bom_to_xlsx.py. Add LCSC numbers for every populated part.

## Acceptance
- kicad-cli sch erc: 0 errors, 0 warnings, no exclusions.
- verify_capture.py passes with --require-footprints.
- Netlist matches the pin map in docs/architecture.md (restored version) for every MCU pin
  listed there.
- Component count drops by roughly 20 (six ICs plus their passives removed, a few added).
- git status clean; each logical change its own commit.
