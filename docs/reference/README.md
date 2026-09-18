# Reference material

Manufacturer datasheets, application notes and drawings for the parts and interfaces
on the board, grouped by subsystem. Every IC, connector, LED, switch, crystal and
bead in `bom/parts-preliminary.csv` has a document here. Plain chip resistors and
capacitors do not; qualify those by supplier part number at BOM release.

Retrieval dates: 2026-09-16 for the original set, 2026-09-18 for ST application
notes, errata, ESD diodes, LEDs and ferrite beads. Revisions are as printed on the
document at retrieval.

## mcu/ - STM32F407VET6, clock and bootloader

| File | Source | Revision | Use |
|---|---|---|---|
| stm32f407ve-datasheet.pdf | ST DS8626, https://www.st.com/resource/en/datasheet/stm32f407ve.pdf | - | Pinout, alternate functions, electrical characteristics |
| es0182-stm32f407-errata.pdf | ST ES0182, https://www.st.com/resource/en/errata_sheet/es0182-stm32f405407xx-and-stm32f415417xx-device-errata-stmicroelectronics.pdf | Rev 19, July 2026 | Silicon limitations; check the Ethernet MAC, USB OTG FS, RCC and I/O items against the design |
| an2606-bootloader.pdf | ST AN2606 | - | System bootloader: USB DFU entry conditions and clock requirements |
| an4488-stm32f4-hardware-development.pdf | ST AN4488, https://www.st.com/resource/en/application_note/an4488-getting-started-with-stm32f4xxxx-mcu-hardware-development-stmicroelectronics.pdf | Rev 7, October 2018 | Decoupling, VCAP, NRST, BOOT, oscillator and layout guidance |
| an2867-oscillator-design.pdf | ST AN2867, https://www.st.com/resource/en/application_note/an2867-guidelines-for-oscillator-design-on-stm8afals-and-stm32-mcusmpus-stmicroelectronics.pdf | Rev 24, February 2026 | HSE crystal load capacitor sizing, gain margin and drive level for Y1 |
| taxm8m4rfdcet2t-datasheet.pdf | [Yajingxin drawing via LCSC](https://datasheet.lcsc.com/datasheet/pdf/76a50db2fd3fd58f8e916049b7bcf68f.pdf?productCode=C403948) | - | 8 MHz crystal pin numbering, case ground and solder lands |

Not stored: RM0090 reference manual (large; download from ST when register-level
detail is needed).

## ethernet/ - PHY, magnetics, clock, isolation and protection

| File | Source | Revision | Use |
|---|---|---|---|
| lan8742a-datasheet.pdf | Microchip DS00001989A | A | PHY strapping, magnetics interface, layout |
| hr911105a-datasheet.pdf | HanRun via handsontec.com reseller copy | - | Magjack pinout, internal schematic, Bob Smith termination, dimensions |
| ase-oscillator-datasheet.pdf | https://abracon.com/Oscillators/ASEseries.pdf | - | 25 MHz oscillator pinout, stability and supply |
| tps22919-datasheet.pdf | https://www.ti.com/lit/ds/symlink/tps22919.pdf | - | PHY load switch |
| sn74cb3q3245-datasheet.pdf | https://www.ti.com/lit/ds/symlink/sn74cb3q3245.pdf | SCDS124C | PHY bus isolation and timing |
| usblc6-4sc6-datasheet.pdf | ST, https://www.st.com/resource/en/datasheet/usblc6-4.pdf | DocID11068 Rev 7, November 2015 | U5 four-line ESD array on the MDI pairs; pinout and line capacitance |

SN74CB3Q3245 revision C omits the legacy pinout figure; PW pin mapping was checked
against the manufacturer's revision B viewer at
https://www.ti.com.cn/document-viewer/cn/SN74CB3Q3245/datasheet .

## usb-power/ - USB-C, detection, regulator and protection

| File | Source | Revision | Use |
|---|---|---|---|
| ap7361c-datasheet.pdf | https://www.diodes.com/datasheet/download/AP7361C.pdf | - | DFN regulator wiring, caps and thermal reference |
| tusb320lai-datasheet.pdf | https://www.ti.com/lit/ds/symlink/tusb320lai.pdf | - | Automatic USB-C sink/current detection |
| bq24392-datasheet.pdf | https://www.ti.com/lit/ds/symlink/bq24392.pdf | - | BC1.2 detection and autonomous USB data path |
| usblc6-2sc6-datasheet.pdf | ST, https://www.st.com/resource/en/datasheet/usblc6-2.pdf | DS4260 Rev 7, 2021 | U4 two-line ESD array on D+/D-; pinout and line capacitance |
| hro-type-c-31-m-12-drawing.pdf | [HRO drawing via LCSC](https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948) | - | USB-C signal pads, pegs and shield slots |
| an4879-stm32-usb-hardware-guidelines.pdf | ST AN4879, https://www.st.com/resource/en/application_note/an4879-introduction-to-usb-hardware-and-pcb-guidelines-using-stm32-mcus-stmicroelectronics.pdf | Rev 12, June 2026 | USB FS routing, ESD placement, VBUS sensing and crystal accuracy for the OTG FS peripheral |

## ui/ - LEDs, switches and debug header

| File | Source | Revision | Use |
|---|---|---|---|
| e6c0606rgbc3uda-datasheet.pdf | EKINGLUX drawing, [distributor mirror](https://static.chipdip.ru/lib/428/DOC014428860.pdf) | V2.2 | RGB LED D3-D5. Page 8: pins 1 blue cathode, 2 common anode, 3 green cathode, 4 red cathode |
| kt-0603g-datasheet.pdf | Hubei KENTO KT-0603G, [via LCSC C12624](https://datasheet.lcsc.com/datasheet/pdf/69e84a3abd84e5ab5856c47a2d0334ce.pdf?productCode=C12624) | Rev A.0, 2018-12-06 | Green power LED D1 as named in the BOM. Bilingual specification; part identified by the electro-optical table (513-528 nm), not by a printed part number |
| everlight-19-217-ghc-yr1s2-3t-datasheet.pdf | Everlight 19-217/GHC-YR1S2/3T, [Octopart mirror](https://datasheet.octopart.com/19-217-GHC-YR1S2-3T-Everlight-datasheet-155996615.pdf) | DSE-0006617 Rev 4, 2017-05-27 | Green 0603 LED that LCSC C72043 resolves to; see open questions |
| kt-0603r-datasheet.pdf | Hubei KENTO KT-0603R, [via LCSC C2286](https://datasheet.lcsc.com/datasheet/pdf/011ec3e8cb1e825f6961d29bc4db4c7a.pdf?productCode=C2286) | Rev A.0, 2018-12-06 | Red heartbeat LED D2; forward voltage and polarity marking |
| ts-1187a-drawing.pdf | [XKB drawing via LCSC](https://datasheet.lcsc.com/datasheet/pdf/56c8799ae5193945a16a1ffbe378246a.pdf?productCode=C318884) | A0 | Button pad geometry and duplicated contacts |
| ftsh-dv-drawing.pdf | [Samtec FTSH DV part drawing](https://suddendocs.samtec.com/prints/ftsh-1xx-xx-xxx-dv-xxx-xxx-mkt.pdf) | Rev FQ | Exact -K/-P/-TR options; contacts and housing |
| ftsh-dv-footprint.pdf | [Samtec PCB pattern](https://suddendocs.samtec.com/prints/ftsh-1xx-xx-xxx-dv-xxx-footprint.pdf) | Rev H | SWD pad geometry |

## passives/ - ferrite beads FB1 and FB2

| File | Source | Revision | Use |
|---|---|---|---|
| murata-blm18-ferrite-bead-family.pdf | Murata BLM18 family reference specification, [via LCSC C19330](https://datasheet.lcsc.com/datasheet/pdf/2d503a4b167da9bb5d0eb4a3fa711314.pdf?productCode=C19330) | JENF243A-0003AC-01 | Impedance, DC resistance and current rating for every 0603 BLM18 grade (AG, KG, PG and others) |
| sunlord-gz-series-ferrite-bead.pdf | Sunlord GZ series catalogue, [via LCSC C1017](https://datasheet.lcsc.com/datasheet/lcsc_datasheet_C1017.pdf) | Revised 2024-06-19; image-only PDF | Part that LCSC C1017 resolves to; see open questions |

## nucleo/ - reference design

| File | Source | Revision | Use |
|---|---|---|---|
| nucleo_144pins_sch/ | ST schematic pack, PDF + Altium source | MB1137 rev B-01 | Reference design for MCU, RMII/PHY, USB sections |
| um1974-nucleo-144-user-manual.pdf | ST UM1974, https://www.st.com/resource/en/user_manual/um1974-stm32-nucleo144-boards-mb1137-stmicroelectronics.pdf | Rev 11, August 2025 | Explains the MB1137 Ethernet, USB, clock and solder-bridge options that the schematic pack shows without commentary |

## Open questions raised while collecting documents

- **FB1/FB2 part number.** The BOM names Murata BLM18PG601SN1D, 0603, LCSC C1017.
  No such Murata part exists: the BLM18PG grade stops at BLM18PG600SN1D (60 ohm),
  and the 600 ohm 0603 parts are BLM18AG601SN1D (500 mA, 0.38 ohm, LCSC C19330)
  and BLM18KG601SN1D (1.3 A, 0.15 ohm). LCSC C1017 is Sunlord GZ2012D601TF, a
  600 ohm 0805 bead that does not fit the L_0603 footprint. Choose before BOM
  release: a Murata BLM18 0603 grade from the family specification, or the Sunlord
  basic part with an 0805 footprint. Both documents are stored.
- **D1 part number.** The BOM names KENTO KT-0603G with LCSC C72043. C72043 is
  Everlight 19-217/GHC-YR1S2/3T; the KENTO KT-0603G is C12624. Either green 0603
  LED works with the 4.7 k series resistor; choose one and align the LCSC code.
  Both datasheets are stored. D2 (KT-0603R, C2286) is consistent.

## Retrieval notes

st.com and microchip.com reject command-line downloads; open the PDF URL in Chrome
and use the viewer's download button. LCSC datasheet links return an HTML wrapper
to command-line tools; the real PDF URL is in that page's `previewPdfUrl` field and
downloads with a lcsc.com Referer. Octopart and handsontec mirrors download directly.
