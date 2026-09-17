# Capture readiness

The KiCad 10 schematic is in [hardware/ping-pong](../hardware/ping-pong/README.md), with
an eight-page hierarchy and a block diagram on page 1. KiCad ERC reports zero
errors and warnings, without added exclusions. Exported connectivity passes the
pin-level contract checks. The schematic PDF is visually checked.

The [PCB placement](pcb-placement.md) contains all 108 references on a 72 x 125 mm
four-layer board, with primary power/local decoupling, clock, RMII, USB data and Ethernet MDI routing. All references pass complete pin-to-pad checks.
Land-pattern evidence is in [footprint-review.md](footprint-review.md). Routing, measured USB
behavior, timing and thermal performance remain unverified.

## Design sources

- [Requirements](requirements.md): function, interfaces, mechanical target, and open decisions.
- [Architecture](architecture.md): MCU/PHY pin assignments, clocks, and magnetics.
- [Power and bring-up](power-and-bringup.md): exact power, USB detection, isolation,
  reset, header wiring, thermal limits, and startup policy.
- [Firmware contract](firmware-contract.md): network behavior, memory limits, and timing acceptance.
- [Placement study](placement-study.svg): 72 x 125 mm envelope, top-side UART/GPIO,
  top-side SWD, and mounting clearances. This is not a routed layout.
- [Selected parts](parts-research.md) and [manufacturer references](reference/README.md):
  component selection and supporting specifications.

## Required verification

- Preserve checked symbol/footprint pin mappings when placing parts; run ERC after edits.
  Keep VDDCR on its isolated 1.2 V output net. Check final procurement against the land patterns.
- Confirm supplier IDs, stock, prices, and substitutions at BOM release. Unpriced
  components are excluded from the workbook's known-cost subtotal.
- Check mating cable housings, finger access, screw clearances, header pin tails,
  magjack drill pattern, and enclosure openings against actual footprints.
- Route with the specified ground references and impedances; verify RMII timing,
  clock loading, and isolation-switch effects. Run DRC.
- Measure USB startup, configured, suspend, and inrush currents across supported
  source types. Verify detection, power revocation, reset, and ROM DFU behavior.
- Verify PHY power-off isolation, reset timing, and 25/50 MHz clock quality.
- Verify regulator temperature at the specified load and enclosure ambient.
- Validate network behavior and RTT accuracy against the firmware contract,
  including the applicable STM32 Ethernet errata.

Detailed limits and procedures are in power-and-bringup.md and firmware-contract.md.
