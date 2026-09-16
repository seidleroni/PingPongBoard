"""Check the captured design allocations, divider and provisional mechanical envelopes.

Run with uv run python docs/verify_design_limits.py.
Numbers labelled allocations are engineering assumptions, not measured maxima.
"""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
capture = json.loads((root / 'hardware/pinger/capture-manifest.json').read_text())
parts = {c['ref']: c for c in capture['components']}
assert parts['U1']['pins']['86'] == 'PHY_RESET_N'
assert parts['U1']['pins']['88'] == 'BC_CHARGER'
assert not {'Q1', 'R42', 'D6', 'C33'} & parts.keys()
assert {'H1', 'H2', 'H3', 'H4'} <= parts.keys()
assert len(parts) == 108
for ref, value in {'R43': '20k', 'R44': '33k', 'R46': '10k', 'R30': '4.7k',
                   'R31': '1k', **{f'R{i}': '470' for i in range(21,30)}}.items():
    assert parts[ref]['value'] == value, ref

# All LED bounds allow Vf = 0 and use 3.6 V / resistor minimum.
v_high = 3.6
rgb_each_ma = 1000 * v_high / (470 * 0.99)
rgb_all_ma = 9 * rgb_each_ma
heartbeat_ma = 1000 * v_high / (1000 * 0.99)
power_led_ma = 1000 * v_high / (4700 * 0.99)
allocations_ma = {
    'MCU at 168 MHz, including analog/clock allowance, excluding GPIO sinks': 120,
    'PHY including magnetics': 170,
    '25 MHz oscillator': 13,
    'Nine RGB channels, resistor-only upper bound': rgb_all_ma,
    'Two magjack LEDs, allocation': 12,
    'GPIO header output allowance': 10,
    'RMII bus switch, static maximum': 2,
    'USB detectors and miscellaneous pulls, allocation': 5,
    'Power and heartbeat LEDs, resistor-only upper bound': power_led_ma + heartbeat_ma,
}
allocated = sum(allocations_ma.values())
ceiling_ma = 450
assert allocated < ceiling_ma < 500
gpio_ground_ma = 120 + rgb_all_ma + heartbeat_ma + 12
assert gpio_ground_ma < 240
assert rgb_each_ma < 8

# BQ24392 CHG_DET -> 20k -> PD7 -> 33k -> GND, both 1%.
# ST's design-specified FT input threshold is 0.45*VDD+0.3 V.
# 3 uA leakage is conservatively applied in both directions.
rt, rb, tol, leakage = 20000, 33000, 0.01, 3e-6
r_min = rb*(1-tol) / (rt*(1+tol) + rb*(1-tol))
r_max = rb*(1+tol) / (rt*(1-tol) + rb*(1+tol))
rth_max = (rt*rb/(rt+rb))*(1+tol)
high_min = 3.5*r_min - leakage*rth_max
high_max = 5.5*r_max + leakage*rth_max
low_max = 0.4*r_max + leakage*rth_max
vih = 0.45*3.6 + 0.3
vil = 0.3*3.2 - 0.04
assert high_min > vih and low_max < vil
assert high_max < 4.0  # FT pin limit VDD+4 V with VDD=0

# Thermal resistance is a PCB target; this does not predict an actual layout.
theta_target = 75
thermal = []
for load_ma, vin, vout in [(240, 5, 3.3), (300, 5, 3.3), (450, 5, 3.3), (450, 5.5, 3.2)]:
    loss = (vin-vout)*load_ma/1000 + vin*80e-6
    thermal.append({'load_ma': load_ma, 'vin': vin, 'vout': vout,
                    'ldo_loss_w': round(loss, 4),
                    'junction_c_at_40c_and_75c_per_w': round(40 + theta_target*loss, 2)})
assert thermal[-1]['junction_c_at_40c_and_75c_per_w'] < 125

# Bare-board mechanical envelope screen, not a manufacturer footprint review.
# Existing study uses 8 pixels/mm; coordinates are from the USB-end left corner.
holes = [(2.8, 2.8), (22.2, 2.8), (2.8, 76), (22.2, 76)]
envelopes = {
    'USB': (7.75, 0, 17.25, 5.2),
    'SW1': (0.5, 7.25, 7.5, 12.75),
    'Reset': (17.5, 7.25, 24.5, 12.75),
    'U6 underside': (2.75, 5.75, 5.25, 8.25),
    'U7 underside': (18.75, 5.5, 21.25, 8.5),
    'PHY': (9.25, 70.75, 15.75, 77.25),
    'Magjack': (4.5, 78.6, 20.5, 100),
    'UART mating connector': (15.5, 45.4, 22.5, 64.6),
    'GPIO mating connector': (2.5, 40.5, 9.5, 69.5),
    'PHY switch underside': (17, 70.5, 20, 73.5),
    'Ethernet ESD underside': (10.8, 75.6, 14.2, 78.4),
}
minimum_clearance = 100
for x,y in holes:
    assert 2.5 <= x <= 25-2.5 and 2.5 <= y <= 100-2.5
    for name,(x0,y0,x1,y1) in envelopes.items():
        dx = max(x0-x, 0, x-x1)
        dy = max(y0-y, 0, y-y1)
        clearance = (dx*dx+dy*dy)**0.5 - 2.5
        assert clearance >= 0, ('screw envelope collision', (x,y), name)
        minimum_clearance = min(minimum_clearance, clearance)

print(json.dumps({
    'status': 'DESIGN ALLOCATIONS; prototype and routed-layout qualification remains open',
    'reference_count_including_DNP_and_holes': len(parts),
    'allocations_ma': {k: round(v,3) for k,v in allocations_ma.items()},
    'allocated_ma': round(allocated,3), 'ceiling_ma': ceiling_ma,
    'unallocated_margin_ma': round(ceiling_ma-allocated,3),
    'usb_bMaxPower_2ma_units': ceiling_ma//2,
    'rgb_each_bound_ma': round(rgb_each_ma,3),
    'mcu_ground_allocation_ma': round(gpio_ground_ma,3),
    'charger_status_divider_v': {k: round(v,4) for k,v in {
        'high_min': high_min, 'high_max_including_power_off': high_max,
        'low_max': low_max, 'required_high': vih, 'required_low': vil}.items()},
    'thermal': thermal,
    'hole_centers_mm': holes,
    'minimum_screened_component_clearance_mm': round(minimum_clearance,3),
    'suspend': 'NOT PROVEN: STM32 Stop maximum is temperature dependent; measure complete board',
}, indent=2))
