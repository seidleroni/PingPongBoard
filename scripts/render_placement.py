"""Render current footprint envelopes and access reservations; run with uv."""
from pathlib import Path
import json,html
import pcbnew as k
root=Path(__file__).resolve().parents[1]
hw=root/'hardware/ping-pong';out=root/'docs/placement-study.svg'
b=k.LoadBoard(str(hw/'ping-pong.kicad_pcb'));m=json.loads((hw/'placement.json').read_text())
segs=m['outline']['segments'];d='M '+' '.join(map(str,segs[0][1]))
for kind,*p in segs:d+=(' L ' if kind=='line' else ' C ')+' '.join(str(v) for pair in p[1:] for v in pair)
d+=' Z'
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 190 158" width="1140" height="948">', '<rect width="190" height="158" fill="#f8fafc"/>','<style>text{font-family:Arial,sans-serif} .ref{font-size:1.3px;text-anchor:middle;fill:#172d3b}</style>', '<text x="10" y="7" font-size="4">PING PONG — 72 × 125 mm paddle placement</text>', '<text x="10" y="12" font-size="2.2">Copper omitted • envelope drawing • DNP headers shown • underside coordinates viewed through top</text>']
for side,offset,label in [('F',10,'Top'),('B',105,'Underside (through-board view)')]:
    svg.append(f'<g transform="translate({offset},23)"><text y="-3" font-size="3">{label}</text><path d="{d}" fill="#d8eee2" stroke="#1a5c44" stroke-width=".35"/>')
    for ref,xy in m['screw_centres_mm'].items():svg.append(f'<circle cx="{xy[0]}" cy="{xy[1]}" r="2.5" fill="none" stroke="#d46b19" stroke-width=".2"/><circle cx="{xy[0]}" cy="{xy[1]}" r="1.4" fill="white"/>')
    for f in b.GetFootprints():
        if f.GetReference().startswith('H') or f.IsFlipped()!=(side=='B'):continue
        bb=f.GetBoundingBox(False,False);x,y,w,h=[k.ToMM(v) for v in [bb.GetX(),bb.GetY(),bb.GetWidth(),bb.GetHeight()]]
        color='#dde4ef' if f.IsDNP() else '#f7fafc'
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" stroke="#566879" stroke-width=".12"/><text class="ref" x="{x+w/2}" y="{y+h/2+.45}">{html.escape(f.GetReference())}</text>')
    if side=='F':
        for ref,(a,c,e,f) in m['mating_envelopes_mm'].items():svg.append(f'<rect x="{a}" y="{c}" width="{e-a}" height="{f-c}" fill="none" stroke="#7a4fbb" stroke-width=".25" stroke-dasharray="1,.6"/>')
    a,c,e,f=m['thermal_reservation_mm'];svg.append(f'<rect x="{a}" y="{c}" width="{e-a}" height="{f-c}" fill="none" stroke="#c56825" stroke-width=".2" stroke-dasharray="1,.6"/>')
    svg.append('</g>')
svg.append('<text x="10" y="154" font-size="2.2">Purple: mating envelopes • Orange: screw-head / thermal reservations • Connector bodies may overhang</text></svg>')
out.write_text('\n'.join(svg),encoding='utf-8')
print(out)
