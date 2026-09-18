"""Check PHY strap, power-control and jack LED copper connectivity."""
from pathlib import Path
import argparse,hashlib,json
import pcbnew as k
ap=argparse.ArgumentParser();ap.add_argument('board',type=Path,nargs='?',default=Path(__file__).with_name('ping-pong.kicad_pcb'));ap.add_argument('--drc',type=Path);ap.add_argument('--output',type=Path);args=ap.parse_args()
b=k.LoadBoard(str(args.board));b.BuildConnectivity();cn=b.GetConnectivity();fps={f.GetReference():f for f in b.GetFootprints()}
def pad(r,n):return next(p for p in fps[r].Pads() if p.GetNumber()==n)
def ident(p):return p.m_Uuid.AsString()
def comp(p):return {ident(p)}|{ident(i) for i in cn.GetConnectedItems(p)}
def leaf(p):return p.GetNetname().rsplit('/',1)[-1]
def linked(a,c):
 pa,pc=pad(*a),pad(*c);assert pa.GetNetCode()==pc.GetNetCode() and ident(pc) in comp(pa),(a,c,'not connected')
sources={'PHYAD0':('U2','10'),'PHY_LED2':('U2','2'),'PHY_LED1':('U2','3'),'PHY_BUS_OE_N':('U1','97'),'PHY_PWR_EN':('U1','85'),'GREEN_K':('J2','10'),'YELLOW_K':('J2','11')}
counts={};lengths={};vias={}
for name,src in sources.items():
 p=pad(*src);assert leaf(p)==name;connected=comp(p);targets=[p2 for f in b.GetFootprints() for p2 in f.Pads() if leaf(p2)==name]
 assert all(ident(p2) in connected for p2 in targets),(name,'open')
 counts[name]=len(targets);ts=[t for t in b.GetTracks() if leaf(t)==name]
 assert all(t.Type()==k.PCB_VIA_T or t.GetLayer() in [k.F_Cu,k.B_Cu] for t in ts)
 lengths[name]=round(sum(k.ToMM(t.GetLength()) for t in ts if t.Type()!=k.PCB_VIA_T),3);vias[name]=sum(t.Type()==k.PCB_VIA_T for t in ts)
# Pull directions and values determine reset-time strap/control levels.
for ref,value,n1,n2 in [('R13','10k','+3V3_PHY','PHY_RXD0'),('R14','10k','+3V3_PHY','PHY_RXD1'),('R15','10k','+3V3_PHY','PHY_CRS_DV'),('R16','10k','GND','PHYAD0'),('R17','10k','GND','PHY_LED2'),('R12','1.5k','+3V3_PHY','PHY_MDIO'),('R32','10k','+3V3_PHY','PHY_REF_CLK'),('R45','100k','PHY_PWR_EN','GND'),('R48','100k','+3V3_PHY','PHY_BUS_OE_N'),('R19','270R','GREEN_K','GND'),('R20','270R','YELLOW_K','GND')]:
 assert fps[ref].GetValue()==value and leaf(pad(ref,'1'))==n1 and leaf(pad(ref,'2'))==n2,ref
 for pin in ['1','2']:
  p=pad(ref,pin);net=leaf(p)
  if net=='GND':linked((ref,pin),('J1','SH'))
  elif net=='+3V3_PHY':linked((ref,pin),('U8','6'))
for pin,ref in [('7','R14'),('8','R13'),('11','R15'),('12','R12'),('14','R32')]:linked(('U2',pin),(ref,'2'))
for a,c in [(('U2','10'),('R16','2')),(('U2','2'),('R17','2')),(('U1','85'),('U8','3')),(('U1','97'),('U9','19'))]:linked(a,c)
drcpath=args.drc or args.board.with_name('placement-drc.json');drc=json.loads(drcpath.read_text())
assert not drc['schematic_parity'];assert len(drc['violations'])==1 and drc['violations'][0]['type']=='lib_footprint_mismatch'
for name in sources:assert not any('/'+name+']' in i['description'] for u in drc['unconnected_items'] for i in u['items']),name
result={'board_sha256':hashlib.sha256(args.board.read_bytes()).hexdigest(),'drc_sha256':hashlib.sha256(drcpath.read_bytes()).hexdigest(),'connected_pad_counts':counts,'total_planar_copper_mm':lengths,'vias':vias,'strap_targets':{'MODE[2:0]':'111','PHYAD0':'0','nINTSEL':'0','REGOFF':'internal pull-down; no external pull-up'},'unconnected_items_elsewhere':len(drc['unconnected_items']),'limitations':['Copper connectivity does not validate strap sampling, rail sequencing, powered-off isolation or firmware operation.','Remaining USB detection/CC and ordinary signals require routing.']}
if args.output:args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
