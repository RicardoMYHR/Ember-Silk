import bpy as b, numpy as np, pathlib,sys,time
from mathutils import Vector,Matrix
assert b.app.background and not b.data.filepath, 'Run in a fresh --background --factory-startup process.'
root=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'Source'))
import ember_tools as e
b.ops.wm.open_mainfile(filepath=str(root/'EmberVeil_Silk.blend'),load_ui=False)
print('OPEN',b.context.scene.name,b.context.object.name,'FILE',b.data.filepath)
for tree in b.data.node_groups:
 if tree.bl_idname=='GeometryNodeTree':
    assert all(l.is_valid for l in tree.links)
    for n in tree.nodes:
        for i in n.inputs:
            if i.is_linked and not i.enabled:print('unused',tree.name,n.name,i.name)
for s in b.data.scenes:
 b.context.window.scene=s
 obj=next(o for o in s.objects if o.type=='MESH' and e.find_fx(o))
 print('scene',s.name,'sel',b.context.object and b.context.object.name,'frame',s.frame_current,'mats',len(obj.material_slots))
 first=s.frame_current
 peak=0; bounds=[];faces=[];times=[]; mats=set(); leaks=[]; warnings=[]
 for f in range(1,s.frame_end+1):
    tic=time.time()
    s.frame_set(f)
    dg=b.context.evaluated_depsgraph_get()
    ev=obj.evaluated_get(dg)
    times.append(time.time()-tic)
    cam=s.camera
    m=ev.data
    meshmat=np.array(cam.calc_matrix_camera(dg,x=1440,y=900)@cam.matrix_world.inverted()@ev.matrix_world)
    faces.append(len(m.polygons))
    warnings.extend([w.message for w in ev.modifiers[-1].node_warnings])
    if not len(m.vertices):continue
    mats.update(mat.name for mat in m.materials if mat)
    xyz=np.empty((len(m.vertices),3),np.float32)
    m.vertices.foreach_get('co',xyz.ravel());assert np.isfinite(xyz).all()
    ndc=xyz@meshmat[:,:3].T+meshmat[:,3]
    p=ndc[:,:2]/ndc[:,3,None]
    bounds.append(np.r_[p.min(0),p.max(0)])
    leaks.append((f,int((abs(p)>1).any(axis=1).sum())))
    peak=max(peak,len(m.vertices))
 a=np.array(bounds);print('screen bounds',np.round(np.r_[a.min(0)[:2],a.max(0)[2:]],4),'peak faces',max(faces),'peak verts',peak,'materials',len(mats),'ms',int(1000*np.mean(times)),'start/end',faces[0],faces[-1], 'max clip',max(leaks,key=lambda x:x[1]),'warnings',set(warnings),flush=True)
 s.frame_set(first)
 assert not warnings and max(v for _,v in leaks)==0
 assert (faces[0]==0 and faces[-1]>0) if s.name.startswith("05") else (faces[0]>0 and faces[-1]==0)


