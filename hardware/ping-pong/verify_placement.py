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
assert placement['width_mm']==72 and placement['length_mm']==125
assert placement['outline']['handle_width_mm']==24
segments=placement['outline']['segments']
assert len(edges)==len(segments)==12
def xy(v):return (round(k.ToMM(v.x),5),round(k.ToMM(v.y),5))
actual={xy(e.GetStart()):e for e in edges}
polygon=[]
for i,(kind,*pts) in enumerate(segments):
    assert pts[-1]==segments[(i+1)%len(segments)][1], 'Open contour'
    edge=actual[tuple(pts[0])]
    assert xy(edge.GetEnd())==tuple(pts[-1])
    if kind=='bezier':
        assert edge.GetShape()==k.SHAPE_T_BEZIER
        assert xy(edge.GetBezierC1())==tuple(pts[1]) and xy(edge.GetBezierC2())==tuple(pts[2])
        for j in range(100):
            t=j/100
            polygon.append(tuple((1-t)**3*pts[0][axis]+3*(1-t)**2*t*pts[1][axis]+3*(1-t)*t*t*pts[2][axis]+t**3*pts[3][axis] for axis in [0,1]))
    else:
        assert edge.GetShape()==k.SHAPE_T_SEGMENT
        polygon.append(tuple(pts[0]))
assert min(x for x,y in polygon)==0 and max(x for x,y in polygon)==72
assert min(y for x,y in polygon)==0 and max(y for x,y in polygon)==125
def inside(x,y):
    result=False
    for (ax,ay),(bx,by) in zip(polygon,polygon[1:]+polygon[:1]):
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax:result=not result
    return result
# Connector bodies may overhang; all remaining footprint geometry stays inside.
for ref,fp in fps.items():
    if ref in ['J1','J2']:continue
    a,b,c,d=rect(fp)
    assert all(inside(x,y) for x,y in [(a,b),(c,b),(c,d),(a,d)]),(ref,'outside outline')
minimum=999
for ref,xy in placement['screw_centres_mm'].items():
    assert placement['positions'][ref][:2]==list(xy)
    hole=list(fps[ref].Pads())[0]
    assert abs(k.ToMM(hole.GetDrillSize().x)-2.8)<1e-6
    x,y=xy
    assert all(inside(x+2.5*math.cos(a*math.tau/72),y+2.5*math.sin(a*math.tau/72)) for a in range(72)),(ref,'screw overhang')
    for other,fp in fps.items():
        if other.startswith('H'):continue
        a,b,c,d=rect(fp)
        clearance=math.hypot(max(a-x,0,x-c),max(b-y,0,y-d))-2.5
        assert clearance>=0,(ref,other,clearance)
        minimum=min(minimum,clearance)
for owner,envelope in placement['mating_envelopes_mm'].items():
    a,b,c,d=envelope
    assert all(inside(x,y) for x,y in [(a,b),(c,b),(c,d),(a,d)]),(owner,'mating envelope overhang')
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
