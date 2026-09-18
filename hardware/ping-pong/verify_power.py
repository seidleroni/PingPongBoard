"""Verify routed supply and decoupling networks with KiCad's copper connectivity."""
from pathlib import Path
from collections import Counter,defaultdict
import argparse,json,hashlib,math
import pcbnew as k
ap=argparse.ArgumentParser();ap.add_argument('board',type=Path,nargs='?',default=Path(__file__).with_name('ping-pong.kicad_pcb'));ap.add_argument('--drc',type=Path);ap.add_argument('--output',type=Path);args=ap.parse_args()
b=k.LoadBoard(str(args.board));b.BuildConnectivity();cn=b.GetConnectivity();fps={f.GetReference():f for f in b.GetFootprints()}
drcpath=args.drc or args.board.with_name('placement-drc.json');drc=json.loads(drcpath.read_text())
assert not drc['schematic_parity']
assert len(drc['violations'])==1 and drc['violations'][0]['type']=='lib_footprint_mismatch'
def pad(ref,pin):return next(p for p in fps[ref].Pads() if p.GetNumber()==pin)
def ident(p):return p.m_Uuid.AsString()
def component(p):return {ident(p)}|{ident(i) for i in cn.GetConnectedItems(p)}
def leaf(p):return p.GetNetname().rsplit('/',1)[-1]
sources={'VBUS':('J1','A4'),'+3V3':('U3','1'),'+3V3_PHY':('U8','6'),'VDDA':('FB1','2'),'VCAP1':('U1','49'),'VCAP2':('U1','73'),'VDDCR':('U2','6'),'+3V3_ETH_A':('FB2','2'),'PHY_RESET_N':('U1','86'),'PHY_RBIAS':('U2','24')}
counts={}
for name,src in sources.items():
 source=pad(*src);assert leaf(source)==name;connected=component(source)
 targets=[p for f in b.GetFootprints() for p in f.Pads() if leaf(p)==name]
 assert all(ident(p) in connected for p in targets),(name,'Disconnected supply pads')
 assert not any('/'+name+']' in i['description'] for u in drc['unconnected_items'] for i in u['items']),name
 counts[name]=len(targets)
ground=component(pad('J1','SH'));groundpads=[]
for f in b.GetFootprints():
 if not f.GetReference().startswith(('C','U','Y','J')):continue
 for p in f.Pads():
  if leaf(p)=='GND':
   assert ident(p) in ground,(f.GetReference(),p.GetNumber(),'Ground disconnected')
   groundpads.append(f.GetReference()+'.'+p.GetNumber())
for ref in ['R3','R46']:
 assert ident(pad(ref,'2')) in ground,(ref,'Ground disconnected')
for a,c in [(('U2','1'),('C16','1')),(('U2','19'),('C17','1'))]:
 assert ident(pad(*c)) in component(pad(*a)),(a,c)
zones=[z for z in b.Zones() if not z.GetIsRuleArea()]
assert len(zones)==8
for layer in [k.In1_Cu,k.In2_Cu]:
 zz=[z for z in zones if z.GetLayer()==layer];assert len(zz)==1 and zz[0].GetNetname()=='/GND'
 assert zz[0].GetFilledPolysList(layer).OutlineCount()>0
assert {(z.GetNetname(),z.GetLayer()) for z in zones if z.GetNetname()!='/GND'}=={('/+3V3',k.F_Cu),('/+3V3_PHY',k.B_Cu),('/VBUS',k.B_Cu),('/+3V3_ETH_A',k.B_Cu)}
lengths=defaultdict(float);vias=Counter()
for t in b.GetTracks():
 name=leaf(t)
 if name not in ['VCAP1','VCAP2','VDDA','VDDCR']:continue
 if t.Type()==k.PCB_VIA_T:vias[name]+=1
 else:lengths[name]+=k.ToMM(t.GetLength())
for name in ['VCAP1','VCAP2']:
 assert lengths[name]<6 and vias[name]==1,(name,lengths[name],vias[name])
result={'board_sha256':hashlib.sha256(args.board.read_bytes()).hexdigest(),'drc_sha256':hashlib.sha256(drcpath.read_bytes()).hexdigest(),
 'connected_pad_counts':counts,'checked_ground_pads':len(groundpads),
 'local_net_total_planar_copper_mm':{n:round(v,3) for n,v in lengths.items()},'local_net_vias':dict(vias),
 'filled_zones':len(zones),'unconnected_items_elsewhere':len(drc['unconnected_items']),
 'verification':'Native KiCad copper connectivity including filled zones; supply sources reach every pad on each listed net, and all C/U/Y/J ground pads reach J1 shield ground.',
 'limitations':['PHY straps, isolation/power control and remaining ordinary signals require routing','DC drop, regulator temperature, USB inrush/suspend and hardware operation are not qualified']}
if args.output:args.output.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
