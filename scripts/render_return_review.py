"""Plot actual inner GND fills beneath outer-layer critical routing."""
from pathlib import Path
import json,math
import pcbnew as k
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1]
board=root/'hardware/ping-pong/ping-pong.kicad_pcb'
b=k.LoadBoard(str(board));audit=json.loads((board.parent/'return-path-audit.json').read_text())
def xy(p):return k.ToMM(p.x),k.ToMM(p.y)
def plot(area,outer,out):
 x0,y0,x1,y1=area;scale=90;im=Image.new('RGB',(round((x1-x0)*scale),round((y1-y0)*scale)), '#17202b');d=ImageDraw.Draw(im)
 def pt(p):
  x,y=xy(p) if hasattr(p,'x') else p;return ((x-x0)*scale,(y-y0)*scale)
 inner=k.In1_Cu if outer==k.F_Cu else k.In2_Cu
 for z in b.Zones():
  if z.GetIsRuleArea() or z.GetLayer()!=inner:continue
  polys=z.GetFilledPolysList(inner)
  for n in range(polys.OutlineCount()):
   p=polys.COutline(n);d.polygon([pt(p.CPoint(i)) for i in range(p.PointCount())],fill='#2d6956')
   for j in range(polys.HoleCount(n)):
    p=polys.CHole(n,j);d.polygon([pt(p.CPoint(i)) for i in range(p.PointCount())],fill='#17202b')
 for t in b.GetTracks():
  if t.Type()==k.PCB_VIA_T:
   x,y=pt(t.GetPosition());r=.3*scale;d.ellipse((x-r,y-r,x+r,y+r),outline='#96efc9' if t.GetNetname()=='/GND' else '#b8b1a1',width=2)
  elif t.GetLayer()==outer:
   d.line([pt(t.GetStart()),pt(t.GetEnd())],fill='#f4c57b',width=max(1,round(k.ToMM(t.GetWidth())*scale)))
 for n,item in enumerate(audit['foreign_edge_clips'],1):
  if item['layer']!=b.GetLayerName(outer):continue
  x,y=item['hole_position_mm'];px,py=pt((x,y))
  if not x0<=x<=x1 or not y0<=y<=y1:continue
  r=.65*scale;d.ellipse((px-r,py-r,px+r,py+r),outline='#ff6565',width=3);d.text((px+r,py-r),str(n)+' '+item['net'],fill='white')
 d.rectangle((0,0,im.width,32),fill='#17202b');d.text((10,10),b.GetLayerName(outer)+' routes over '+b.GetLayerName(inner)+' GND; red rings = reviewed edge clips',fill='white')
 im.save(root/'docs'/out)
plot((32,24,48,42),k.F_Cu,'return-phy-top.png')
plot((29,42,48,56),k.F_Cu,'return-mcu-top.png')
plot((36,33,44,44),k.B_Cu,'return-phy-bottom.png')
