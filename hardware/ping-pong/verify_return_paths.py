from pathlib import Path
import pcbnew as k,math,json,hashlib
from collections import defaultdict,Counter
import argparse
ap=argparse.ArgumentParser();ap.add_argument('board',type=Path,nargs='?',default=Path(__file__).with_name('ping-pong.kicad_pcb'));ap.add_argument('--output',type=Path);args=ap.parse_args()
b=k.LoadBoard(str(args.board));b.BuildConnectivity();cn=b.GetConnectivity()
def xy(p):return k.ToMM(p.x),k.ToMM(p.y)
def vec(p):return k.VECTOR2I(k.FromMM(p[0]),k.FromMM(p[1]))
def leaf(t):return t.GetNetname().rsplit('/',1)[-1]
ns={'HSE_IN','HSE_OUT','OSC25_OUT','PHY_CLK25','RMII_REF_CLK','PHY_REF_CLK','RMII_TX_EN','RMII_TXD0','RMII_TXD1','RMII_RXD0','RMII_RXD1','RMII_CRS_DV','RMII_MDC','RMII_MDIO','PHY_TX_EN','PHY_TXD0','PHY_TXD1','PHY_RXD0','PHY_RXD1','PHY_CRS_DV','PHY_MDC','PHY_MDIO','USB_N','USB_P','USB_CONN_N','USB_CONN_P','MDI_RX_N','MDI_RX_P','MDI_TX_N','MDI_TX_P'}
planes={z.GetLayer():z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if not z.GetIsRuleArea() and z.GetLayer() in [k.In1_Cu,k.In2_Cu]}
vs=[t for t in b.GetTracks() if t.Type()==k.PCB_VIA_T];ps=[p for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSize().x>0]
holes=[(v,xy(v.GetPosition()),.65,'via') for v in vs]+[(p,xy(p.GetPosition()),max(k.ToMM(p.GetSize().x),k.ToMM(p.GetSize().y))/2+.3,'pad') for p in ps]
miss=[];counts=Counter();runs=[]
for t in b.GetTracks():
 if t.Type()==k.PCB_VIA_T or leaf(t) not in ns:continue
 a,c=xy(t.GetStart()),xy(t.GetEnd());length=math.dist(a,c)
 if length<1e-6:continue
 layer=t.GetLayer();plane=planes[k.In1_Cu if layer==k.F_Cu else k.In2_Cu];steps=max(1,math.ceil(length/.05));normal=(-(c[1]-a[1])/length,(c[0]-a[0])/length);w=k.ToMM(t.GetWidth())/2
 run=[]
 for i in range(steps+1):
  f=i/steps;hasmiss=False
  for off in [-w,0,w]:
   q=(a[0]+f*(c[0]-a[0])+normal[0]*off,a[1]+f*(c[1]-a[1])+normal[1]*off);counts['samples']+=1
   if plane.Contains(vec(q)):counts['ground_covered']+=1;continue
   h=sorted([(math.dist(q,p),o,p,r,kind) for o,p,r,kind in holes if math.dist(q,p)<=r],key=lambda v:v[0])
   if h:
    d,o,p,r,kind=h[0];category=('own_' if o.GetNetname()==t.GetNetname() else 'foreign_')+kind;who=leaf(o);pos=p
   else:category='unexplained';who='';pos=None
   counts[category]+=1;miss.append({'net':leaf(t),'layer':b.GetLayerName(layer),'q':q,'offset_mm':off,'category':category,'hole_net':who,'hole_pos':pos})
   if category.startswith('foreign') or category=='unexplained':hasmiss=True
  if hasmiss:run.append(i)
  elif run:runs.append({'net':leaf(t),'layer':b.GetLayerName(layer),'length_mm':round((len(run))*length/steps,3),'start':(a[0]+run[0]/steps*(c[0]-a[0]),a[1]+run[0]/steps*(c[1]-a[1]))});run=[]
 if run:runs.append({'net':leaf(t),'layer':b.GetLayerName(layer),'length_mm':round(len(run)*length/steps,3),'start':(a[0]+run[0]/steps*(c[0]-a[0]),a[1]+run[0]/steps*(c[1]-a[1]))})

assert not any(m['category']=='unexplained' for m in miss),'Unexplained reference-plane gap'
assert not any(m['offset_mm']==0 and m['category'].startswith('foreign') for m in miss),'Unrelated antipad crosses trace centre'
assert all(r['length_mm']<=.4 for r in runs),'Edge clip exceeds reviewed 0.4 mm segment bound'
ground=next(p for f in b.GetFootprints() if f.GetReference()=='J1' for p in f.Pads() if p.GetNumber()=='SH');ids={i.m_Uuid.AsString() for i in cn.GetConnectedItems(ground)}|{ground.m_Uuid.AsString()}
gpoints=[]
for o in vs+[p for p in ps if p.GetNetname()=='/GND']:
 if o.GetNetname()!='/GND' or o.m_Uuid.AsString() not in ids:continue
 q=xy(o.GetPosition());touches=[]
 for l,poly in planes.items():
  hits=sum(poly.Contains(vec((q[0]+r*math.cos(math.radians(d)),q[1]+r*math.sin(math.radians(d))))) for r in [.25,.35,.45] for d in range(0,360,45))
  touches.append(hits>0)
 if all(touches):gpoints.append(q)
returns=[{'net':leaf(v),'position_mm':xy(v.GetPosition()),'nearest_both_plane_ground_mm':round(min(math.dist(xy(v.GetPosition()),g) for g in gpoints),3)} for v in vs if leaf(v) in ns]
assert all(r['nearest_both_plane_ground_mm']<=2 for r in returns),'Critical signal via lacks nearby verified reference-plane connection'
for l,poly in planes.items():
 z=next(z for z in b.Zones() if not z.GetIsRuleArea() and z.GetLayer()==l);assert z.GetNetname()=='/GND'
assert not any(t.Type()!=k.PCB_VIA_T and t.GetLayer() in [k.In1_Cu,k.In2_Cu] for t in b.GetTracks())
foreign=Counter((m['net'],m['layer'],m['hole_net'],tuple(m['hole_pos'])) for m in miss if m['category'].startswith('foreign'))
result={'board_sha256':hashlib.sha256(args.board.read_bytes()).hexdigest(),'sample_spacing_mm':.05,'sample_positions':'Trace centre and both edges; no samples excluded before testing actual filled ground geometry.','sample_counts':dict(counts),'foreign_edge_clips':[{'net':n,'layer':l,'hole_net':hn,'hole_position_mm':hp,'missing_edge_samples':count} for (n,l,hn,hp),count in sorted(foreign.items())],'edge_clip_runs_by_track_segment':sorted(runs,key=lambda r:-r['length_mm']),'critical_signal_vias':returns,'verified_ground_transitions':len(gpoints),'limits':'The 0.4 mm edge-clip bound and 2 mm ground-transition distance are geometric review limits, not signal-integrity acceptance specifications. Own signal-via and same-net connector antipads remain discontinuities.','status':'Prototype geometry review passes; impedance, timing, EMI and hardware operation remain unqualified.'}
if args.output:args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'sample_counts':dict(counts),'foreign_edge_clip_locations':len(foreign),'signal_vias':len(returns),'max_return_distance_mm':max(r['nearest_both_plane_ground_mm'] for r in returns)},indent=2))
