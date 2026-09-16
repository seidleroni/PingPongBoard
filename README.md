# KiCadTest

KiCad 10 board project, scripted from Python.

## Setup

The venv must be built on KiCad's bundled interpreter with system site-packages so `pcbnew` is importable:

    uv venv --system-site-packages --python "C:/Program Files/KiCad/10.0/bin/python.exe"
    uv run python -c "import pcbnew; print(pcbnew.GetBuildVersion())"
