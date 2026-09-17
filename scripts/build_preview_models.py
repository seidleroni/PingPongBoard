"""Build simplified VRML placement models, in KiCad's 0.1-inch VRML units."""
from pathlib import Path
import re,json,math
root=Path(__file__).resolve().parents[1];hw=root/'hardware/ping-pong'
out=hw/'3dmodels';out.mkdir(exist_ok=True)
grey=(.65,.67,.7);black=(.08,.09,.10);gold=(.8,.6,.16)
def vec(p):return ' '.join(f'{v/2.54:.6f}' for v in p)
def box(x,y,z,dx,dy,dz,color=grey):
    return f'Transform {{ translation {vec((x,y,z))} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {" ".join(map(str,color))} }} }} geometry Box {{ size {vec((dx,dy,dz))} }} }} ] }}\n'
def cylinder(x,y,z,r,h,color=black):
    points=[(x+r*math.cos(i*math.tau/32),y+r*math.sin(i*math.tau/32),z+dz) for dz in [-h/2,h/2] for i in range(32)]
    faces=[list(reversed(range(32))),list(range(32,64))]+[[i,(i+1)%32,(i+1)%32+32,i+32] for i in range(32)]
    return 'Shape { appearance Appearance { material Material { diffuseColor '+' '.join(map(str,color))+' } } geometry IndexedFaceSet { solid FALSE coord Coordinate { point [ '+', '.join(vec(p) for p in points)+' ] } coordIndex [ '+', '.join(', '.join(map(str,f))+', -1' for f in faces)+' ] } }\n'
models={}
models['TS1187A_preview']=box(0,0,.5,5.1,5.1,1,black)+box(0,0,1.1,4.7,4.7,.2)+cylinder(0,0,1.35,1,.3)
for x in [-2.8,2.8]:
    for y in [-1.85,1.85]:models['TS1187A_preview']+=box(x,y,.1,.9,.5,.2)
models['RGB1606_preview']=box(0,0,.15,1.6,1.6,.3,(.9,.9,.85))+box(0,0,.45,1.3,1.3,.3,(.65,.8,.8))
for name,dx,dy,h in [('AP7361C_preview',3,3,.8),('LAN8742A_preview',4,4,.9),('TUSB320_preview',1.6,1.6,.4),('BQ24392_preview',1.5,2,.6)]:
    models[name]=box(0,0,h/2,dx,dy,h,black)+cylinder(-dx*.3,dy*.3,h+.005,.09,.01,grey)
models['ASE3225_preview']=box(0,0,.15,3.2,2.5,.3,black)+box(0,0,.65,3.2,2.5,.7)
# VRML +Y points toward footprint -Y. J1 mouth: footprint +Y.
models['HRO_USBC_preview']=box(0,0,.1,8.94,7.3,.2)+box(0,0,3.16,8.94,7.3,.2)
for x in [-4.37,4.37]:models['HRO_USBC_preview']+=box(x,0,1.63,.2,7.3,3.06)
models['HRO_USBC_preview']+=box(0,3.55,1.63,8.54,.2,3.06,black)+box(0,-1.1,1.63,6.8,4.3,.7,black)
# J2 anchor is pin 1; body centre x=4.44, footprint y=6.83.
models['HR911105A_preview']=box(4.44,-6.83,.15,16,21.4,.3)+box(4.44,-6.83,13.35,16,21.4,.3)
for x in [-3.41,12.29]:models['HR911105A_preview']+=box(x,-6.83,6.75,.3,21.4,13.2)
models['HR911105A_preview']+=box(4.44,3.72,6.75,15.4,.3,13.2,black)+box(4.44,-8.4,2,13,18,.8,black)
for x,c in [(-1.6,(.1,.6,.15)),(10.4,(.85,.65,.1))]:models['HR911105A_preview']+=box(x,-17.4,3,1.5,.26,1.5,c)
models['FTSH105_preview']=box(0,0,1.46,3.43,6.35,2.92,black)
for x in [-.635,.635]:
    for y in [-2.54,-1.27,0,1.27,2.54]:models['FTSH105_preview']+=box(x,y,4.445,.41,.41,3.05,gold)
mapping={**{f'SW{i}':'TS1187A_preview' for i in range(1,7)},**{f'D{i}':'RGB1606_preview' for i in range(3,6)},'J1':'HRO_USBC_preview','J2':'HR911105A_preview','J3':'FTSH105_preview','U2':'LAN8742A_preview','U3':'AP7361C_preview','U6':'TUSB320_preview','U7':'BQ24392_preview','Y2':'ASE3225_preview'}
for name,body in models.items():
    (out/(name+'.wrl')).write_text('#VRML V2.0 utf8\n# Simplified placement visualization; NOT a qualified mechanical model.\n'+body,encoding='utf-8',newline='\n')
def spans(s,token):
    for m in re.finditer(token,s):
        start=m.start();depth=0;quoted=False;escape=False
        for i in range(start,len(s)):
            c=s[i]
            if escape:escape=False;continue
            if c=='\\' and quoted:escape=True;continue
            if c=='"':quoted=not quoted
            if not quoted:
                if c=='(':depth+=1
                elif c==')':
                    depth-=1
                    if depth==0:yield start,i+1;break
p=hw/'ping-pong.kicad_pcb';original=p.read_text();s=original
for a,b in reversed(list(spans(s,r'\(footprint "'))):
    block=s[a:b];ref=re.search(r'\(property "Reference" "([^"]+)"',block)[1]
    if ref not in mapping:continue
    path='${KIPRJMOD}/3dmodels/'+mapping[ref]+'.wrl'
    if '(model ' in block:block=re.sub(r'(\(model ")[^"]+',lambda m:m[1]+path,block,count=1)
    else:block=block[:-1]+f'\t(model "{path}" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n\t)'
    s=s[:a]+block+s[b:]
p.write_text(s,encoding='utf-8',newline='\n')
(out/'assignments.json').write_text(json.dumps(mapping,indent=2)+'\n',encoding='utf-8',newline='\n')
print('Assigned',len(mapping),'component references to',len(models),'project-local preview models')
