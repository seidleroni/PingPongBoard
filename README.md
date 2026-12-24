# Ping Pong

A USB-powered STM32 Ethernet ping tester shaped like a ping-pong paddle. I built this as an experiment to see how far I could get having AI design and lay out a real schematic and 4-layer PCB in KiCad.

<img src="docs/paddle-3d.png" alt="Ping Pong Board 3D PCB render" width="320" />

Open [hardware/ping-pong/ping-pong.kicad_pro](hardware/ping-pong/ping-pong.kicad_pro) in KiCad 10.
The [schematic PDF](hardware/ping-pong/ping-pong.pdf) contains the block diagram and seven
hierarchical circuit sheets. See the [project notes](hardware/ping-pong/README.md) for
validation and footprint status, and [requirements](docs/requirements.md) for the design.

The [partially routed PCB](hardware/ping-pong/ping-pong.kicad_pcb) includes primary power distribution, local decoupling
and clock/RMII/USB data/Ethernet MDI routing. See [power routing](docs/power-routing.md). See [routing status](docs/routing-readiness.md) and
[placement notes and previews](docs/pcb-placement.md).

## Setup

The venv must be built on KiCad's bundled interpreter with system site-packages so `pcbnew` is importable:

    uv venv --system-site-packages --python "C:/Program Files/KiCad/10.0/bin/python.exe"
    uv run python -c "import pcbnew; print(pcbnew.GetBuildVersion())"

[PHY strap and control routing](docs/phy-control-routing.md) records the address/mode straps, power enable, bus enable and jack LEDs.

[Return-path and fanout review](docs/return-path-review.md) records prototype geometry checks and
the constraints for an ordinary-signal autorouter trial.
