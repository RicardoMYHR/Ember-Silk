from presets import *
import math, pathlib, sys
from mathutils import Vector, Euler
def setup_materials():
    return material('M_ES_00_Porcelain',(.583,.554,.524),.32,.08)
def softbox(name,ob,origin,energy,size,col,target=(0,0,.3)):
    data=b.data.lights.new(name,'AREA')
    data.energy=energy;data.shape='DISK';data.size=size;data.color=col
    lamp=b.data.objects.new(name,data)
    ob.objects.link(lamp);lamp.location=origin
    lamp.rotation_euler=(Vector(target)-lamp.location).to_track_quat('-Z','Y').to_euler()
    return lamp
def camera_view(cam,aim=(.205,0,.57),distance=13.8,az=.57,elev=.117,lens=54):
    cam.location=Vector(aim)+Vector((math.sin(az)*math.cos(elev),-math.cos(az)*math.cos(elev),math.sin(elev)))*distance
    cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
def studio(s):
    coll=b.data.collections.new('STAGE   /   灯光与摄影')
    s.collection.children.link(coll)
    c=b.data.cameras.new('ES Lens')
    cam=b.data.objects.new('ES Camera',c);coll.objects.link(cam)
    camera_view(cam)
    s.camera=cam
    softbox('A   /   Key',coll,(-3,-4.5,5.5),487,5,(1,.91,.86))
    softbox('B   /   Rim',coll,(1,3.4,4.5),269,4,(.75,.84,1))
    softbox('C   /   Return',coll,(4.7,-1.1,2.7),192,4,(.76,.83,1))
    # Ground with a dark horizon.
    me=b.data.meshes.new('Slate')
    me.from_pydata([(-45,-32,-1.08),(45,-32,-1.08),(45,15,-1.08),(-45,15,-1.08)],[],[(0,1,2,3)])
    floor=b.data.objects.new('Slate   /   接影面',me);coll.objects.link(floor)
    floor.data.materials.append(material('Studio Slate',(.49,.48,.49),.57,.12))
    floor.rotation_euler[2]=.57
    floor.location.z=-.083
    s.world=b.data.worlds.new('Dark studio')
    s.world.use_nodes=True
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.047,.042,.047,1)
    bg.inputs[1].default_value=.7
    s.render.engine='CYCLES';s.cycles.samples=20
    s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
    s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True
    s.cycles.sample_clamp_indirect=3
    s.render.resolution_x=1440;s.render.resolution_y=900;s.render.resolution_percentage=100
    s.render.fps=24;s.frame_start=1;s.frame_end=76
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-1
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.film_transparent=False
    c=b.data.node_groups.new('ES   /   Lens Bloom','CompositorNodeTree')
    s.compositing_node_group=c
    c.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    layers=c.nodes.new('CompositorNodeRLayers');layers.location=(-500,150);layers.scene=s
    output=c.nodes.new('NodeGroupOutput');output.location=(225,150)
    gl=c.nodes.new('CompositorNodeGlare');gl.location=(-150,150);gl.width=234
    gl.inputs['Type'].default_value='Fog Glow'
    gl.inputs['Quality'].default_value='High'
    gl.inputs['Threshold'].default_value=.56;gl.inputs['Strength'].default_value=6.7
    gl.inputs['Saturation'].default_value=1.25
    gl.inputs['Size'].default_value=.835
    c.links.new(layers.outputs[0],gl.inputs[0])
    wide=c.nodes.new('CompositorNodeGlare');wide.location=(175,150);wide.width=223
    wide.inputs['Type'].default_value='Bloom';wide.inputs['Quality'].default_value='High'
    wide.inputs['Size'].default_value=.82;wide.inputs['Threshold'].default_value=1.13
    wide.inputs['Strength'].default_value=.62
    wide.inputs['Saturation'].default_value=1.35
    output.location=(480,150)
    c.links.new(gl.outputs[0],wide.inputs[0]);c.links.new(wide.outputs[0],output.inputs[0])
    return coll,cam
def gpu(s):
    prefs=b.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type='OPTIX'
        devs=prefs.get_devices_for_type('OPTIX')
        for d in devs:d.use=d.type=='OPTIX'
        if any(d.use for d in devs):s.cycles.device='GPU'
    except Exception as e:print(e)
def rounded_cube(body):
    b.ops.mesh.primitive_cube_add()
    cube=b.context.object;cube.name='ES 01   /   赤潮'
    b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT')
    b.ops.mesh.subdivide(number_cuts=15)
    b.ops.object.mode_set(mode='OBJECT')
    # Distribute support loops evenly away from the rounded corners.
    for vert in cube.data.vertices:
        v=vert.co.copy()
        q=Vector(max(-.904,min(.904,x)) for x in v)
        vert.co=q+(v-q).normalized()*.096
    for p in cube.data.polygons:p.use_smooth=True
    cube.data.materials.append(body)
    return cube
def save(path):
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
def render(s,path,f,w=840,h=525,samples=5):
    s.frame_set(f);s.render.resolution_x=w;s.render.resolution_y=h
    s.cycles.samples=samples
    s.render.filepath=str(path)
    b.ops.render.render(write_still=True)

