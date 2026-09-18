from pathlib import Path
import pcbnew as k
from PIL import Image,ImageDraw

def plot(file,area,layer,out):
    b=k.LoadBoard(file); x0,y0,x1,y1=area; scale=65
    im=Image.new('RGB',(round((x1-x0)*scale),round((y1-y0)*scale)), '#171e28');d=ImageDraw.Draw(im)
    def pt(p):return ((k.ToMM(p.x)-x0)*scale,(k.ToMM(p.y)-y0)*scale)
    for z in b.Zones():
        if z.IsOnLayer(layer) and not z.GetIsRuleArea():
            polys=z.GetFilledPolysList(layer)
            for n in range(polys.OutlineCount()):
                outline=polys.COutline(n); d.polygon([pt(outline.CPoint(i)) for i in range(outline.PointCount())],fill={'/GND':'#254a43','/+3V3':'#532a32','/+3V3_PHY':'#3d3155','/+3V3_ETH_A':'#254752','/VBUS':'#514126'}.get(z.GetNetname(),'#263e42'))
                for j in range(polys.HoleCount(n)):
                    hole=polys.CHole(n,j);d.polygon([pt(hole.CPoint(i)) for i in range(hole.PointCount())],fill='#171e28')
    for t in b.GetTracks():
        via=t.Type()==k.PCB_VIA_T
        if via or t.GetLayer()==layer:
            a=pt(t.GetStart());c=pt(t.GetEnd());w=k.ToMM(t.GetWidth(layer) if via else t.GetWidth())*scale
            name=t.GetNetname()
            color=('#50ce9c' if name=='/GND' else '#ffd365' if 'CLK' in name or 'OSC25' in name else '#68bfff' if 'RXD' in name else '#bd95f0' if 'CRS_DV' in name else '#ed8b91' if name== '/+3V3' else '#c598ef' if name=='/+3V3_PHY' else '#ffc567' if name=='/VBUS' else '#ee9968')
            d.line([a,c],fill=color,width=max(1,round(w)))
            for x,y in [a,c]:d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=color)
            if via:
                x,y=a;r=k.ToMM(t.GetDrill())*scale/2;d.ellipse((x-r,y-r,x+r,y+r),fill='#171e28')
    for f in b.GetFootprints():
        for p in f.Pads():
            if not p.IsOnLayer(layer):continue
            bb=p.GetBoundingBox();a=pt(bb.GetOrigin());s=bb.GetSize();r=(a[0],a[1],a[0]+k.ToMM(s.x)*scale,a[1]+k.ToMM(s.y)*scale)
            d.rectangle(r,fill='#b6b6b6',outline='#ffffff')
            d.text(pt(p.GetPosition()),p.GetNumber(),fill='black',anchor='mm')
        if f.GetLayer()==layer:
            x,y=pt(f.GetPosition())
            d.text((x,y-25),f.GetReference(),fill='white',anchor='mm')
    im.save(out)



root=Path(__file__).resolve().parents[1]
board=str(root/'hardware/ping-pong/ping-pong.kicad_pcb')
plot(board,(24, 42, 50, 66),k.F_Cu,str(root/'docs/power-mcu.png'))
plot(board,(24, 97, 48, 120),k.B_Cu,str(root/'docs/power-input.png'))
plot(board,(25, 22, 49, 42),k.B_Cu,str(root/'docs/power-phy.png'))

plot(board,(27,16,47,38),k.F_Cu,str(root/'docs/ethernet-power-top.png'))
plot(board,(27,16,47,38),k.B_Cu,str(root/'docs/ethernet-power-bottom.png'))

plot(board,(23,3,51,43),k.F_Cu,str(root/'docs/phy-control-top.png'))
plot(board,(23,3,51,43),k.B_Cu,str(root/'docs/phy-control-bottom.png'))
