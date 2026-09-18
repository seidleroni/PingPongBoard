"""Check a KiCad-exported netlist against the captured design contract.

Run: uv run python verify_capture.py
Regenerate netlist.xml and erc.json with KiCad before validating schematic edits.
"""
from pathlib import Path
from collections import defaultdict
import json
import xml.etree.ElementTree as ET

base = Path(__file__).resolve().parent
manifest = json.loads((base / 'capture-manifest.json').read_text())
root = ET.parse(base / 'netlist.xml').getroot()
components = manifest['components']
assert {c.get('ref') for c in root.find('components')} == {c['ref'] for c in components}
actual, groups = {}, {}
for net in root.find('nets'):
    nodes = {(n.get('ref'), n.get('pin')) for n in net.findall('node')}
    groups[net.get('name')] = nodes
    for node in nodes:
        assert node not in actual, ('pin in multiple nets', node)
        actual[node] = net.get('name')

expected = defaultdict(set)
for c in components:
    for pin, net in c['pins'].items():
        if net is not None:
            expected[net].add((c['ref'], pin))
owners = {}
for name, nodes in expected.items():
    nets = {actual.get(node) for node in nodes}
    assert len(nets) == 1 and None not in nets, ('open connection', name, nets)
    net = next(iter(nets))
    assert net not in owners, ('short circuit', name, owners.get(net))
    owners[net] = name
    # Flags are virtual power-source declarations, not physical components.
    physical = {node for node in groups[net] if not node[0].startswith('#')}
    assert physical == nodes, ('unexpected pin on net', name, physical ^ nodes)

def together(*nodes):
    assert len({actual[node] for node in nodes}) == 1, nodes

# Independent critical electrical checks against the design specification.
together(('U1', '23'), ('J5', '9'))
assert actual['U1', '17'].startswith('unconnected-'), 'PC2 must be unconnected'
together(('U2', '6'), ('C20', '1'), ('C21', '1'))
assert actual['U2', '6'] not in {actual['U2', '1'], actual['U2', '9']}
assert actual['U1', '68'].startswith('unconnected-'), 'PA9 must be unconnected'
together(('U1', '70'), ('U7', '2'))
together(('U1', '71'), ('U7', '3'))
together(('U8', '5'), ('U8', '6'), ('U9', '20'), ('U2', '9'))
together(('U1', '85'), ('U8', '3'), ('R45', '1'))
together(('U1', '97'), ('U9', '19'), ('R48', '2'))
together(('U1', '86'), ('U2', '15'), ('R46', '1'))
together(('R46', '2'), ('U3', '4'))
assert actual['U1', '14'] != actual['U2', '15'], 'MCU and PHY reset must be separate'
together(('U7', '10'), ('R43', '1'))
together(('R43', '2'), ('R44', '1'), ('U1', '88'))
together(('R44', '2'), ('U3', '4'))
parts = {c['ref']: c for c in components}
assert not {'Q1', 'R42', 'D6', 'C33'} & parts.keys()
assert len(parts) == 108 and {'H1', 'H2', 'H3', 'H4'} <= parts.keys()
for ref, value in {'R43': '20k', 'R44': '33k', 'R46': '10k',
                   'R30': '4.7k', 'R31': '1k',
                   **{f'R{i}': '470' for i in range(21, 30)}}.items():
    assert parts[ref]['value'] == value, (ref, value)
assert parts['U1']['pins']['88'] == 'BC_CHARGER'
together(('J2', 'SH'), ('J2', '8'), ('U3', '4'))
together(('U1', '92'), ('R26', '1'))
together(('U1', '93'), ('R27', '1'))
for ref in ['D3', 'D4', 'D5']:
    together((ref, '2'), ('U3', '1'))
for n, pin in [('UART_RX','4'), ('UART_TX','5')]:
    assert ('J4', pin) in expected[n]
assert all(actual['J4', p].startswith('unconnected-') for p in ['2', '3', '6'])

project = json.loads((base / 'ping-pong.kicad_pro').read_text())
assert not project['erc']['erc_exclusions'], 'ERC exclusions are not permitted'
report = json.loads((base / 'erc.json').read_text())
violations = [v for sheet in report['sheets'] for v in sheet['violations']]
assert not violations, violations
assert len(root.find('design').findall('sheet')) == 8
print(f'PASS: 8 sheets, {len(components)} components, {len(expected)} named nets; '
      'complete pin partitions and critical circuits; ERC zero violations.')

# Compare exported component metadata and the complete symbol pin set to pads.
# Pad-number agreement does not validate land-pattern dimensions or orientation.
import argparse
import os
import re

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--footprint-root', type=Path, default=Path(os.environ.get(
    'KICAD10_FOOTPRINT_DIR', 'C:/Program Files/KiCad/10.0/share/kicad/footprints')))
parser.add_argument('--require-footprints', action='store_true',
                    help='Fail unless every physical reference has a footprint.')
args = parser.parse_args()
exported = {c.get('ref'): c for c in root.find('components')}
libparts = {(p.get('lib'), p.get('part')): p for p in root.find('libparts')}
missing = []
checked = 0
for c in components:
    item = exported[c['ref']]
    assert item.findtext('value') == c['value'], ('value mismatch', c['ref'])
    footprint = item.findtext('footprint') or ''
    assert footprint == c['footprint'], ('footprint mismatch', c['ref'])
    if not footprint:
        missing.append(c['ref'])
        continue
    library, name = footprint.split(':', 1)
    folder = base / 'PingPong.pretty' if library == 'Pinger' else args.footprint_root / (library + '.pretty')
    path = folder / (name + '.kicad_mod')
    assert path.is_file(), ('footprint not found; set --footprint-root', path)
    pads = set(re.findall(r'\(pad\s+"([^"\n]+)"', path.read_text(encoding='utf-8')))
    source = item.find('libsource')
    part = libparts[source.get('lib'), source.get('part')]
    pins = {pin.get('num') for pin in part.findall('pins/pin')}
    assert pads == pins, ('symbol/footprint pad mismatch', c['ref'], pads ^ pins)
    checked += 1
print(f'PASS: values and footprint assignments; {checked} footprints match all symbol pins.')
print('UNASSIGNED footprints: ' + ', '.join(missing) if missing else 'All footprints assigned.')
if args.require_footprints:
    assert not missing, ('PCB layout prerequisite: assign and verify footprints', missing)

# Engineering BOM groups must account for every physical reference exactly once.
import csv
bom_refs = set()
for row in csv.DictReader((base.parents[1] / 'bom/parts-preliminary.csv').open(encoding='utf-8')):
    refs = row['Ref'].split(',')
    assert len(refs) == int(row['Qty']), ('BOM quantity', row['Ref'])
    for ref in refs:
        assert ref not in bom_refs, ('duplicate BOM reference', ref)
        bom_refs.add(ref)
        assert row['Value'] == parts[ref]['value'], ('BOM value', ref)
        assert row['Footprint'] == parts[ref]['footprint'], ('BOM footprint', ref)
assert bom_refs == parts.keys(), 'BOM reference set differs from schematic'
print('PASS: BOM references, quantities, values and footprints match the capture.')
