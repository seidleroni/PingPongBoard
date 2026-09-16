# Reference material

| File | Source | Use |
|------|--------|-----|
| nucleo_144pins_sch/ | ST schematic pack (MB1137 rev B-01), PDF + Altium source | Reference design for MCU, RMII/PHY, USB sections |
| stm32f407ve-datasheet.pdf | ST DS8626 | Pinout, alternate functions, electrical characteristics |
| an2606-bootloader.pdf | ST AN2606 | System bootloader: USB DFU entry conditions and clock requirements |
| lan8742a-datasheet.pdf | Microchip DS00001989A | PHY strapping, magnetics interface, layout |
| hr911105a-datasheet.pdf | HanRun via handsontec.com reseller copy | Magjack pinout, internal schematic, dimensions |

Not stored (large or well known): RM0090 reference manual, UM1974 Nucleo-144 user manual.

## Power and interface references (retrieved 2026-09-16)

| File | Manufacturer source | Use |
|---|---|---|
| ap7361c-datasheet.pdf | https://www.diodes.com/datasheet/download/AP7361C.pdf | DFN regulator wiring, caps and thermal reference |
| ase-oscillator-datasheet.pdf | https://abracon.com/Oscillators/ASEseries.pdf | 25 MHz oscillator pinout, stability and supply |
| tusb320lai-datasheet.pdf | https://www.ti.com/lit/ds/symlink/tusb320lai.pdf | Automatic USB-C sink/current detection |
| bq24392-datasheet.pdf | https://www.ti.com/lit/ds/symlink/bq24392.pdf | BC1.2 detection and autonomous USB data path |
| tps22919-datasheet.pdf | https://www.ti.com/lit/ds/symlink/tps22919.pdf | PHY load switch |
| sn74cb3q3245-datasheet.pdf | https://www.ti.com/lit/ds/symlink/sn74cb3q3245.pdf | PHY bus isolation and timing |

SN74CB3Q3245 revision C omits the legacy pinout figure; PW pin mapping was checked
against the manufacturer's revision B viewer at
https://www.ti.com.cn/document-viewer/cn/SN74CB3Q3245/datasheet .

## RGB LED

- `e6c0606rgbc3uda-datasheet.pdf`: EKINGLUX V2.2 manufacturer drawing,
  [distributor mirror](https://static.chipdip.ru/lib/428/DOC014428860.pdf).
  Page 8 identifies pins 1 blue cathode, 2 common anode, 3 green cathode, 4 red cathode.

## Land-pattern sources (retrieved 2026-09-16)

| File | Manufacturer document / mirror | Use |
|---|---|---|
| ftsh-dv-drawing.pdf | [Samtec FTSH DV part drawing](https://suddendocs.samtec.com/prints/ftsh-1xx-xx-xxx-dv-xxx-xxx-mkt.pdf), Rev FQ | Exact -K/-P/-TR options; contacts and housing |
| ftsh-dv-footprint.pdf | [Samtec PCB pattern](https://suddendocs.samtec.com/prints/ftsh-1xx-xx-xxx-dv-xxx-footprint.pdf), Rev H | SWD pad geometry |
| hro-type-c-31-m-12-drawing.pdf | [HRO drawing via LCSC](https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948) | USB-C signal pads, pegs and shield slots |
| ts-1187a-drawing.pdf | [XKB drawing via LCSC](https://datasheet.lcsc.com/datasheet/pdf/56c8799ae5193945a16a1ffbe378246a.pdf?productCode=C318884), A0 | Button pad geometry and duplicated contacts |
| taxm8m4rfdcet2t-datasheet.pdf | [Yajingxin drawing via LCSC](https://datasheet.lcsc.com/datasheet/pdf/76a50db2fd3fd58f8e916049b7bcf68f.pdf?productCode=C403948) | Crystal pin numbering, case ground and solder lands |
