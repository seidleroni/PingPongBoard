"""Measure Ethernet MDI paths and check their ground references; run with uv/KiCad."""
from pathlib import Path
from collections import defaultdict
import argparse,json,math,heapq,hashlib
import pcbnew as k
ap=argparse.ArgumentParser();ap.add_argument('board',type=Path,nargs='?',default=Path(__file__).with_name('ping-pong.kicad_pcb'));ap.add_argument('--output',type=Path);args=ap.parse_args()
b=k.LoadBoard(str(args.board));fps={f.GetReference():f for f in b.GetFootprints()}
def xy(p):return (k.ToMM(p.x),k.ToMM(p.y))
def node(p,l):return (*[round(v,4) for v in p],int(l))
def pad(ref,pin):return next(p for p in fps[ref].Pads() if p.GetNumber()==pin)
critical=lambda n: n.rsplit('/',1)[-1] in {'MDI_RX_N','MDI_RX_P','MDI_TX_N','MDI_TX_P'}
tracks=[t for t in b.GetTracks() if critical(t.GetNetname())]
groundpoints=[xy(t.GetPosition()) for t in b.GetTracks() if t.Type()==k.PCB_VIA_T and t.GetNetname()=='/GND']
groundpoints += [xy(p.GetPosition()) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()=='/GND' and p.GetDrillSize().x>0]
vias=[t for t in tracks if t.Type()==k.PCB_VIA_T]
returns=[{'net':t.GetNetname(),'position_mm':xy(t.GetPosition()),'nearest_ground_mm':round(min(math.dist(xy(t.GetPosition()),q) for q in groundpoints),3)} for t in vias]
assert all(v['nearest_ground_mm']<=2 for v in returns),returns
planes={z.GetLayer():z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if not z.GetIsRuleArea() and z.GetLayer() in [k.In1_Cu,k.In2_Cu]}
allvias=[xy(t.GetPosition()) for t in b.GetTracks() if t.Type()==k.PCB_VIA_T]
pth=[p for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSize().x>0]
miss=[];tested=0;exempt=0;pth_exempt=0
for t in tracks:
    if t.Type()==k.PCB_VIA_T:continue
    assert t.GetLayer() in [k.F_Cu,k.B_Cu]
    assert abs(k.ToMM(t.GetWidth())-.1321)<1e-6
    a,c=xy(t.GetStart()),xy(t.GetEnd());length=math.dist(a,c)
    if length<1e-6:continue
    normal=(-(c[1]-a[1])/length,(c[0]-a[0])/length)
    poly=planes[k.In1_Cu if t.GetLayer()==k.F_Cu else k.In2_Cu]
    for i in range(max(1,math.ceil(length/.1))+1):
        f=i/max(1,math.ceil(length/.1))
        for off in [-.06605,0,.06605]:
            q=(a[0]+f*(c[0]-a[0])+off*normal[0],a[1]+f*(c[1]-a[1])+off*normal[1])
            if any(math.dist(q,v)<.65 for v in allvias):exempt+=1;continue
            if any(p.GetNetname()==t.GetNetname() and math.dist(q,xy(p.GetPosition()))<1.1 for p in pth):pth_exempt+=1;continue
            tested+=1
            if not poly.Contains(k.VECTOR2I(k.FromMM(q[0]),k.FromMM(q[1]))):miss.append((t.GetNetname(),q))
assert not miss,miss[:20]

graphs={}
for name in sorted({t.GetNetname() for t in tracks}):
    ts=[t for t in tracks if t.GetNetname()==name];points=set();edges=[]
    for t in ts:
        if t.Type()==k.PCB_VIA_T:
            a=node(xy(t.GetPosition()),k.F_Cu);c=node(xy(t.GetPosition()),k.B_Cu)
            points.update([a,c]);edges.append((a,c,0,1))
        else:points.update([node(xy(t.GetStart()),t.GetLayer()),node(xy(t.GetEnd()),t.GetLayer())])
    for t in ts:
        if t.Type()==k.PCB_VIA_T:continue
        a=node(xy(t.GetStart()),t.GetLayer());c=node(xy(t.GetEnd()),t.GetLayer());dx,dy=c[0]-a[0],c[1]-a[1];length=math.hypot(dx,dy)
        if length<1e-6:continue
        on=[]
        for p in points:
            if p[2]!=a[2]:continue
            along=((p[0]-a[0])*dx+(p[1]-a[1])*dy)/length
            across=abs((p[0]-a[0])*dy-(p[1]-a[1])*dx)/length
            if -.00015<=along<=length+.00015 and across<.00015:on.append((along,p))
        on.sort()
        for (_,u),(_,v) in zip(on,on[1:]):edges.append((u,v,math.dist(u[:2],v[:2]),0))
    g=defaultdict(list)
    for a,c,mm,nv in edges:g[a].append((c,mm,nv));g[c].append((a,mm,nv))
    graphs[name]=g

def distance(start,end):
    a=pad(*start);c=pad(*end);assert a.GetNetname()==c.GetNetname()
    g=graphs[a.GetNetname()];aa=node(xy(a.GetPosition()),fps[start[0]].GetLayer());cc=node(xy(c.GetPosition()),(fps[end[0]].GetLayer() if c.GetDrillSize().x==0 else (k.F_Cu if c.GetNetname().startswith("/MDI_RX") else k.B_Cu)))
    # Pad-centre rounding only; paths retain every copper segment and via.
    aa=min(g,key=lambda p:math.dist(p[:2],aa[:2])+(0 if p[2]==aa[2] else 1000))
    cc=min(g,key=lambda p:math.dist(p[:2],cc[:2])+(0 if p[2]==cc[2] else 1000))
    assert math.dist(aa[:2],xy(a.GetPosition()))<.01 and math.dist(cc[:2],xy(c.GetPosition()))<.01,(start,end,xy(a.GetPosition()),xy(c.GetPosition()),aa,cc)
    heap=[(0,aa,0,0)];seen=set()
    while heap:
        w,u,mm,nv=heapq.heappop(heap)
        if u in seen:continue
        seen.add(u)
        if u==cc:return mm,nv
        for v,d,n in g[u]:
            if v not in seen:heapq.heappush(heap,(w+d+n*1.5642,v,mm+d,nv+n))
    raise AssertionError(('Disconnected path',start,end))
paths={
'RX_P':[(('U2','23'),('J2','3'))],
'RX_N':[(('U2','22'),('J2','6'))],
'TX_P':[(('U2','21'),('J2','1'))],
'TX_N':[(('U2','20'),('J2','2'))]}
results={}
for name,parts in paths.items():
 d=[distance(a,c) for a,c in parts];results[name]={'planar_mm':round(sum(x[0] for x in d),3),'signal_vias':sum(x[1] for x in d)}

for name in ['RX','TX']:
 assert results[name+'_P']['signal_vias']==results[name+'_N']['signal_vias']
 assert abs(results[name+'_P']['planar_mm']-results[name+'_N']['planar_mm'])<.5
 assert max(results[name+'_P']['planar_mm'],results[name+'_N']['planar_mm'])<20
# Verify the ESD and termination branches, not just the PHY-to-jack paths.
branches={}
for name,pin,ep,r in [('RX_P','23','4','R6'),('RX_N','22','6','R7'),('TX_P','21','1','R4'),('TX_N','20','3','R5')]:
 for label,end in [('ESD',('U5',ep)),('termination',(r,'2'))]:
  branches[name+'_'+label]=round(distance(('U2',pin),end)[0],3)
result={'board_sha256':hashlib.sha256(args.board.read_bytes()).hexdigest(),'paths':results,
 'pair_mismatch_mm':{n:round(abs(results[n+'_P']['planar_mm']-results[n+'_N']['planar_mm']),3) for n in ['RX','TX']},
 'phy_to_branch_pad_mm':branches,
 'return_vias':returns,'ground_reference_samples':tested,'samples_near_via_antipads_exempted':exempt,'samples_near_same_net_pth_antipads_exempted':pth_exempt,
 'reference_check':'Track centres and edges sampled every <=0.1 mm against adjacent inner GND; excludes <=0.65 mm around vias and <=1.1 mm around same-net PTH connector pads.',
 'length_definition':'Shortest planar pad-centre copper paths; excludes vertical via lengths, pad spreading and component internal paths.',
 'status':'Prototype geometry and connectivity verified; package/connector/via fanouts are locally uncoupled. Impedance and Ethernet signal integrity remain unqualified.'}
if args.output:args.output.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
