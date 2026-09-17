"""Check every physical component resolves to a 3D model. Run with uv."""
from pathlib import Path
import re
import pcbnew
base=Path(__file__).resolve().parents[1]
path=base/'ping-pong.kicad_pcb';text=path.read_text()
embedded=set(re.findall(r'\(name "([^"]+)"',text.split('(embedded_files',1)[1]))
board=pcbnew.LoadBoard(str(path));count=0
for fp in board.GetFootprints():
    ref=fp.GetReference()
    if ref.startswith('H'):continue
    models=list(fp.Models());assert models,(ref,'no models assigned')
    for model in models:
        name=model.m_Filename
        if name.startswith('kicad-embed://'):
            assert name.split('://',1)[1] in embedded,(ref,name)
        else:
            p=Path(name.replace('${KIPRJMOD}',str(base)))
            assert p.is_file(),(ref,name)
            assert p.read_text().startswith('#VRML V2.0'),(ref,name)
    count+=1
assert count==104,count
print('PASS: all 104 component references have resolvable 3D models; four mounting holes have no component bodies.')
