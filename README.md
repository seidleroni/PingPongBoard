# Ping Pong

USB-powered STM32 Ethernet ping tester.

Open [hardware/pinger/ping-pong.kicad_pro](hardware/pinger/ping-pong.kicad_pro) in KiCad 10.
The [schematic PDF](hardware/pinger/ping-pong.pdf) contains the block diagram and seven
hierarchical circuit sheets. See the [project notes](hardware/pinger/README.md) for
validation and footprint status, and [requirements](docs/requirements.md) for the design.

The [unrouted PCB](hardware/pinger/ping-pong.kicad_pcb) contains component placement.
See [placement notes and previews](docs/pcb-placement.md) before routing.

## Setup

The venv must be built on KiCad's bundled interpreter with system site-packages so `pcbnew` is importable:

    uv venv --system-site-packages --python "C:/Program Files/KiCad/10.0/bin/python.exe"
    uv run python -c "import pcbnew; print(pcbnew.GetBuildVersion())"
