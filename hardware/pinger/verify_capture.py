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
together(('U2', '6'), ('C20', '1'), ('C21', '1'))
assert actual['U2', '6'] not in {actual['U2', '1'], actual['U2', '9']}
assert actual['U1', '68'].startswith('unconnected-'), 'PA9 must be unconnected'
together(('U1', '70'), ('U7', '2'))
together(('U1', '71'), ('U7', '3'))
together(('U8', '5'), ('U8', '6'), ('U9', '20'), ('U2', '9'))
together(('U1', '85'), ('U8', '3'), ('R45', '1'))
together(('U1', '97'), ('U9', '19'), ('R48', '2'))
together(('D6', '3'), ('U2', '15'), ('R46', '2'), ('C33', '1'))
together(('U1', '92'), ('R26', '1'))
together(('U1', '93'), ('R27', '1'))
for ref in ['D3', 'D4', 'D5']:
    together((ref, '2'), ('U3', '1'))
for n, pin in [('UART_RX','4'), ('UART_TX','5')]:
    assert ('J4', pin) in expected[n]
assert all(actual['J4', p].startswith('unconnected-') for p in ['2', '3', '6'])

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
    folder = base / 'Pinger.pretty' if library == 'Pinger' else args.footprint_root / (library + '.pretty')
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
