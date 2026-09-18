# Initial firmware and acceptance scope

Firmware is not yet implemented.

- IPv4 ICMP echo, Ethernet 10/100 auto-negotiation, MTU 1500. Payload 0-1472 bytes;
  do not fragment. Runtime target, payload bytes, interval, and timeout are configurable.
- Default interval 1000 ms; supported minimum 10 ms. Maximum 64 outstanding probes.
  Default timeout 1000 ms; allowed 10-60000 ms. When the pending table is full,
  report local-overrun rather than silently skipping or overwriting a probe.
- DHCP by default, with a documented firmware static-address fallback configurable
  over UART initially. MAC must be locally administered/unicast and unique per board,
  derived from the MCU UID or provisioned in flash. Never clone a reference-board MAC.
- Results: one UDP datagram per completed/failed probe to a configurable host IP/port.
  Include format version, run ID, 32-bit application sequence, target IP, payload length,
  monotonic send time, RTT in microseconds, and status. ICMP ID/16-bit sequence must
  be correlated with run/target so wraparound and late replies cannot match new probes.
- Status values distinguish reply, timeout, link-down, unresolved neighbor, ICMP error,
  local-overrun, and transmission failure. UDP sequence/run IDs let the receiver detect
  lost result datagrams; UDP delivery is not guaranteed. Keep UART logging available.
- Resolve ARP before scheduling measured traffic. Timestamp TX immediately before
  handing the frame to DMA and RX at the earliest driver receive-completion point,
  before task/UDP processing. Report this as software-measured RTT including local MAC
  queueing, not pure wire RTT. Use a free-running 32-bit timer extended across wraps.
- Acceptance: compare RTT to an independent wire capture with hardware timestamps
  where available; <=3 ms absolute measurement error across the supported interval,
  payload and outstanding-probe ranges. Test with result UDP traffic enabled, 10 and
  100 Mbps links, loss, late replies, and link changes. Do not assess timing from the
  host's arrival time of UDP result messages.
- Normal HCLK 168 MHz, preauthorization HCLK 84 MHz, and USB 48 MHz per power-and-bringup.md. Clock changes,
  heavy web services, larger payloads, faster traffic, or more outstanding probes need
  fresh memory, timing and power checks before enabling them.
- Ethernet DMA descriptors and packet buffers must be in DMA-accessible main SRAM,
  not CCM. Budget <=64 KiB for network buffers/pending state within the 128 KiB main
  SRAM. Store repeated payload templates once; do not allocate a full MTU per pending
  request. Reserve stack/heap headroom and check actual linker/map usage.
- Implement automatic USB source authorization and suspend/resume from the first
  firmware revision. USB data-interface/CDC features may be minimal initially;
  enumeration and power management cannot be postponed. Firmware must never enable
  Ethernet merely because USB enumeration timed out.
- Review applicable [ES0182 Ethernet/USB errata](https://www.st.com/resource/en/errata_sheet/es0182-stm32f405407xx-and-stm32f415417xx-device-limitations-stmicroelectronics.pdf)
  against the populated MCU silicon revision and driver. Exercise checksum offload,
  receive overflow recovery and link reinitialization; do not assume Nucleo defaults
  establish correctness for a custom pin map.
- Runtime button meanings and a web page remain optional decisions. They do not change
  the hardware specification: four user buttons, nine PWM LED channels, UART and GPIO remain.

Power interface: PD7 `BC_CHARGER` is active high, with both internal pulls off;
combine it with PD6 `USB_CHG_AL_N` low for charger permission. PD5 is push-pull
`PHY_RESET_N`, initially low. Hold it low until at least 30 ms after PHY supply
settles, drive it high, and keep U9 disabled for another 1 ms. PE0 /OE is open-drain.
Application USB requests 450 mA (`bMaxPower=225`). Startup target is 90 mA with a
100 mA acceptance limit. Default-current suspend requires <=2.5 mA for the complete
board; MCU Stop, automatic resume and ROM DFU suspend must be qualified at 0-40 C.
J5's main-rail output is not switched off; attached loads must fit the suspend budget.

## Expansion GPIO

J5 pin 9 connects to PA0 (U1 pin 23), available as digital GPIO or
ADC1/ADC2/ADC3 channel 0. PC2 is unconnected. Keep the PA0 wake-up function
disabled unless firmware intentionally uses an external wake-up input.

Pin functions: [STM32F407 datasheet, pin definitions](https://www.st.com/resource/en/datasheet/stm32f407ve.pdf).
