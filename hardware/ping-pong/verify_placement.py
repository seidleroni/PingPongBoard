"""Check the unrouted placement using uv and KiCad's Python environment."""
from pathlib import Path
import json, math, xml.etree.ElementTree as ET
import pcbnew as k

base=Path(__file__).resolve().parent
board=k.LoadBoard(str(base/'ping-pong.kicad_pcb'))
manifest=json.loads((base/'capture-manifest.json').read_text())
placement=json.loads((base/'placement.json').read_text())
xml=ET.parse(base/'netlist.xml').getroot()
fps={f.GetReference():f for f in board.GetFootprints()}
assert len(fps)==108 and set(fps)=={c['ref'] for c in manifest['components']}
assert board.GetCopperLayerCount()==4 and not list(board.GetTracks())
assert all(z.GetIsRuleArea() for z in board.Zones()),'Unexpected copper zones'
assert abs(k.ToMM(board.GetDesignSettings().GetBoardThickness())-1.6)<1e-6
expected={}
for net in xml.find('nets'):
    name=net.get('name')
    for sheet in xml.find('design').findall('sheet'):
        label=sheet.get('name','').strip('/')
        if '/' in label:name=name.replace(label,label.replace('/','{slash}'))
    for node in net.findall('node'):expected[node.get('ref'),node.get('pin')]=name
for c in manifest['components']:
    ref=c['ref'];fp=fps[ref]
    assert fp.GetValue()==c['value'] and str(fp.GetFPID().GetLibNickname())+':'+str(fp.GetFPID().GetLibItemName())==c['footprint'],ref
    x,y,r,side=placement['positions'][ref]
    assert abs(k.ToMM(fp.GetPosition().x)-x)<1e-5 and abs(k.ToMM(fp.GetPosition().y)-y)<1e-5,ref
    assert fp.IsFlipped()==(side=='B'),ref
    assert abs((fp.GetOrientationDegrees()-r+180)%360-180)<1e-5,ref
    for pad in fp.Pads():
        assert pad.GetNetname()==expected.get((ref,pad.GetNumber()),''),(ref,pad.GetNumber(),pad.GetNetname())
assert not fps['J4'].IsFlipped() and not fps['J5'].IsFlipped() and not fps['J3'].IsFlipped()
assert fps['J4'].IsDNP() and fps['J5'].IsDNP()
def rect(fp):
    b=fp.GetBoundingBox(False,False)
    return [k.ToMM(b.GetLeft()),k.ToMM(b.GetTop()),k.ToMM(b.GetRight()),k.ToMM(b.GetBottom())]
edges=[i for i in board.GetDrawings() if i.GetLayer()==k.Edge_Cuts]
assert len(edges)==4
points=[pt for e in edges for pt in [e.GetStart(),e.GetEnd()]]
assert set((round(k.ToMM(pt.x),5),round(k.ToMM(pt.y),5)) for pt in points)=={(0,0),(28,0),(28,110),(0,110)}
minimum=999
for ref,xy in zip(['H1','H2','H3','H4'],[(3,3),(25,3),(3,85),(25,85)]):
    assert placement['positions'][ref][:2]==list(xy)
    hole=list(fps[ref].Pads())[0]
    assert abs(k.ToMM(hole.GetDrillSize().x)-2.8)<1e-6
    x,y=xy
    for other,fp in fps.items():
        if other.startswith('H'):continue
        a,b,c,d=rect(fp)
        clearance=math.hypot(max(a-x,0,x-c),max(b-y,0,y-d))-2.5
        assert clearance>=0,(ref,other,clearance)
        minimum=min(minimum,clearance)
for owner,envelope in [('J3',(9.5,49.5,18.5,60.5)),('J4',(19.5,50.75,26.5,69.95)),('J5',(1.5,47.93,8.5,76.93))]:
    a,b,c,d=envelope
    for ref,fp in fps.items():
        if ref==owner or fp.IsFlipped():continue
        x,y,u,v=rect(fp)
        assert not(x<c and u>a and y<d and v>b),(owner,ref,'mating envelope')
distances={}
for cap,pin in [('C1','11'),('C2','19'),('C3','28'),('C4','50'),('C5','75'),('C6','100'),('C28','6')]:
    cp=next(p for p in fps[cap].Pads() if p.GetNumber()=='1').GetPosition()
    mp=next(p for p in fps['U1'].Pads() if p.GetNumber()==pin).GetPosition()
    distance=math.hypot(k.ToMM(cp.x-mp.x),k.ToMM(cp.y-mp.y))
    assert distance<4.5,(cap,pin,distance)
    distances[cap]=round(distance,3)
drc=json.loads((base/'placement-drc.json').read_text())
assert not drc['schematic_parity']
assert len(drc['violations'])==1,drc['violations']
v=drc['violations'][0]
assert v['type']=='lib_footprint_mismatch' and any('J1' in i['description'] for i in v['items']),v
pro=json.loads((base/'ping-pong.kicad_pro').read_text())
assert not pro['board']['design_settings']['drc_exclusions']
print(json.dumps({'status':'placement checks passed; board unrouted','references':len(fps),
    'minimum_screw_head_to_component_envelope_mm':round(minimum,3),
    'mcu_bypass_pad_distance_mm':distances,'unconnected_items':len(drc['unconnected_items']),
    'warnings':['J1 board-edge silkscreen differs from stock footprint']},indent=2))
