import sys, pathlib, bpy as b, time
assert b.app.background and not b.data.filepath, 'Start in a fresh --background --factory-startup process.'
src=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from solver import *
stages=[f() for f in [clock,prepare,partition,travel,skin,trajectory,curl,shell,motes,recorded]]
for x in stages:print(x.name,len(x.nodes),[l.from_node.name for l in x.links if not l.is_valid])

from presets import *
groups=[assemble(i,stages) for i in range(len(PRE))]
for gr in groups:print(gr.name,len(gr.nodes),[l.from_node.name for l in gr.links if not l.is_valid])
from studio import *

for ob in list(b.context.scene.objects):b.data.objects.remove(ob,do_unlink=True)
scn=b.context.scene
out=src.parent
scn.name=PRE[0][0]
st,cam=studio(scn)
body=setup_materials()
cube=rounded_cube(body)
mod=attach(cube,groups[0])
from showcase import setup
setup(out,groups,body,cube)

