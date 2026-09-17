"""Measure RMII paths and check their ground references; run with uv/KiCad."""
from pathlib import Path
from collections import defaultdict
import argparse,json,math,heapq,hashlib
import pcbnew as k
ap=argparse.ArgumentParser();ap.add_argument('board',type=Path,nargs='?',default=Path(__file__).with_name('ping-pong.kicad_pcb'));ap.add_argument('--output',type=Path);args=ap.parse_args()
b=k.LoadBoard(str(args.board));fps={f.GetReference():f for f in b.GetFootprints()}
def xy(p):return (k.ToMM(p.x),k.ToMM(p.y))
def node(p,l):return (*[round(v,4) for v in p],int(l))
def pad(ref,pin):return next(p for p in fps[ref].Pads() if p.GetNumber()==pin)
critical=lambda n: n.startswith('/RMII_') or n.rsplit('/',1)[-1] in {'PHY_REF_CLK','PHY_TXD0','PHY_TXD1','PHY_TX_EN','PHY_RXD0','PHY_RXD1','PHY_CRS_DV','PHY_MDIO','PHY_MDC'}
tracks=[t for t in b.GetTracks() if critical(t.GetNetname())]
groundpoints=[xy(t.GetPosition()) for t in b.GetTracks() if t.Type()==k.PCB_VIA_T and t.GetNetname()=='/GND']
groundpoints += [xy(p.GetPosition()) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()=='/GND' and p.GetDrillSize().x>0]
vias=[t for t in tracks if t.Type()==k.PCB_VIA_T]
returns=[{'net':t.GetNetname(),'position_mm':xy(t.GetPosition()),'nearest_ground_mm':round(min(math.dist(xy(t.GetPosition()),q) for q in groundpoints),3)} for t in vias]
assert all(v['nearest_ground_mm']<=2 for v in returns),returns
planes={z.GetLayer():z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if not z.GetIsRuleArea() and z.GetLayer() in [k.In1_Cu,k.In2_Cu]}
allvias=[xy(t.GetPosition()) for t in b.GetTracks() if t.Type()==k.PCB_VIA_T]
miss=[];tested=0;exempt=0
for t in tracks:
    if t.Type()==k.PCB_VIA_T:continue
    assert t.GetLayer() in [k.F_Cu,k.B_Cu]
    assert abs(k.ToMM(t.GetWidth())-.15)<1e-6
    a,c=xy(t.GetStart()),xy(t.GetEnd());length=math.dist(a,c)
    if length<1e-6:continue
    normal=(-(c[1]-a[1])/length,(c[0]-a[0])/length)
    poly=planes[k.In1_Cu if t.GetLayer()==k.F_Cu else k.In2_Cu]
    for i in range(max(1,math.ceil(length/.1))+1):
        f=i/max(1,math.ceil(length/.1))
        for off in [-.075,0,.075]:
            q=(a[0]+f*(c[0]-a[0])+off*normal[0],a[1]+f*(c[1]-a[1])+off*normal[1])
            if any(math.dist(q,v)<.65 for v in allvias):exempt+=1;continue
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
    g=graphs[a.GetNetname()];aa=node(xy(a.GetPosition()),a.GetLayer());cc=node(xy(c.GetPosition()),c.GetLayer())
    # Pad-centre rounding only; paths retain every copper segment and via.
    aa=min(g,key=lambda p:math.dist(p[:2],aa[:2])+(0 if p[2]==aa[2] else 1000))
    cc=min(g,key=lambda p:math.dist(p[:2],cc[:2])+(0 if p[2]==cc[2] else 1000))
    assert math.dist(aa[:2],xy(a.GetPosition()))<.01 and math.dist(cc[:2],xy(c.GetPosition()))<.01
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
'REF_CLK':[(('U2','14'),('R11','1')),(('R11','2'),('U1','24'))],
'TX_EN':[(('U1','48'),('U9','2')),(('U9','18'),('U2','16'))],
'TXD0':[(('U1','51'),('U9','3')),(('U9','17'),('U2','17'))],
'TXD1':[(('U1','52'),('U9','4')),(('U9','16'),('U2','18'))],
'RXD0':[(('U2','8'),('R9','1')),(('R9','2'),('U1','33'))],
'RXD1':[(('U2','7'),('R10','1')),(('R10','2'),('U1','34'))],
'CRS_DV':[(('U2','11'),('R8','1')),(('R8','2'),('U1','32'))],
'MDC':[(('U1','16'),('U9','5')),(('U9','15'),('U2','13'))],
'MDIO':[(('U1','25'),('U9','6')),(('U9','14'),('U2','12'))]}
results={}
for name,parts in paths.items():
    d=[distance(a,c) for a,c in parts];results[name]={'planar_mm':round(sum(x[0] for x in d),3),'signal_vias':sum(x[1] for x in d)}
assert results['REF_CLK']['planar_mm']<25 and results['REF_CLK']['signal_vias']==0
assert all(results[n]['planar_mm']<40 for n in ['TX_EN','TXD0','TXD1'])
assert all(results[n]['planar_mm']<20 for n in ['RXD0','RXD1','CRS_DV'])
assert all(results[n]['signal_vias']==0 for n in ['RXD0','RXD1'])
assert results['CRS_DV']['signal_vias']<=2
result={'board_sha256':hashlib.sha256(args.board.read_bytes()).hexdigest(),'paths':results,
        'length_definition':'Planar pad-centre track paths; excludes component internal paths and vertical via lengths.',
        'return_vias':returns,'ground_reference_samples':tested,'samples_near_via_antipads_exempted':exempt,
        'reference_check':'Track centre and edges every <=0.1 mm, except within 0.65 mm of a via; adjacent inner GND layer.',
        'status':'Geometry and connectivity only; worst-case timing and SI remain unqualified.'}
if args.output:args.output.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'paths':results,'maximum_ground_stitch_distance_mm':max(v['nearest_ground_mm'] for v in returns),'ground_reference_samples':tested},indent=2))
