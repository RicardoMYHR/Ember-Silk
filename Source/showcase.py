"""Demo scenes and presentation. Runs only in a new background file."""
from studio import *
from ember_tools import release,control
def layout(tree):
    groups=[n for n in tree.nodes if n.type=='GROUP']
    order={0:(-4100,-720),1:(-4100,545),2:(-3350,305),3:(-2600,305),9:(-1830,230),5:(-1020,285),6:(-205,285),4:(610,895),7:(610,200),8:(610,-745)}
    for n in groups:
        idx=9 if n.node_tree.name.startswith('ES • 04b') else int(n.node_tree.name.split('• ')[1][:2])-1
        x,y=order[idx]
        n.location=(x,y);n.width=310
        for inp in n.inputs:
            for link in inp.links:
                if link.from_node.type=='GROUP_INPUT':link.from_node.location=(x-275,y-141)
    def align(n,x,y):
        n.location=(x,y)
        for inp in n.inputs:
            for link in inp.links:
                if link.from_node.type=='GROUP_INPUT':link.from_node.location=(x-252,y-45)
    def ops(t):return [n for n in tree.nodes if n.bl_idname=={'NAMED_ATTRIBUTE':'GeometryNodeInputNamedAttribute','MATH':'ShaderNodeMath','DELETE_GEOMETRY':'GeometryNodeDeleteGeometry','JOIN_GEOMETRY':'GeometryNodeJoinGeometry','BOOLEAN_MATH':'FunctionNodeBooleanMath','SWITCH':'GeometryNodeSwitch','GROUP_OUTPUT':'NodeGroupOutput','GROUP_INPUT':'NodeGroupInput'}[t]]
    v=next(n for n in tree.nodes if n.bl_idname=='ShaderNodeVectorMath')
    align(v,-3790,946)
    align(ops('NAMED_ATTRIBUTE')[0],-1890,966)
    align(ops('MATH')[0],-1610,913)
    align(ops('DELETE_GEOMETRY')[0],-1415,411)
    align(ops('JOIN_GEOMETRY')[0],1100,255)
    align(ops('JOIN_GEOMETRY')[1],1100,568)
    align(next(n for n in tree.nodes if n.bl_idname=='GeometryNodeIsViewport'),958,1162)
    for n,xy in zip(ops('MATH')[1:],[(-1300,-1520),(-1040,-1520),(-740,-1800),(-740,-2000)]):align(n,*xy)
    for n,xy in zip(ops('BOOLEAN_MATH'),[(1262,949),(-618,-1585),(1330,-1600),(1650,-1840)]):align(n,*xy)
    for n,xy in zip(ops('SWITCH'),[(1505,438),(1895,248),(2240,248)]):align(n,*xy)
    align(ops('GROUP_OUTPUT')[0],2590,248)
    for n in ops('GROUP_INPUT'):
        for so in n.outputs:
            for l in so.links:
                if l.to_node.type=='SWITCH':n.location=(1540,-88)
                if l.to_node==ops('BOOLEAN_MATH')[1]:n.location=(-1030,-1660)
    for n in tree.nodes:n.select=False
def scene_view(s,active,f):
    win=b.context.window
    win.scene=s
    b.ops.object.select_all(action='DESELECT')
    active.select_set(True);b.context.view_layer.objects.active=active
    s.frame_set(f)
    s.render.filepath='//Preview/'+s.name[:2]+'_'+'####'
    s.sync_mode='NONE'  # Always show adjacent stages of the peel on slow viewports.
    s.timeline_markers.new('起始',frame=1)
    s.timeline_markers.new('分离' if not s.name.startswith('05') else '聚合',frame=6)
    s.timeline_markers.new('定格',frame=f)
    s.timeline_markers.new('结束',frame=s.frame_end)
    s.camera.data.passepartout_alpha=1.
def screens(txt):
    for screen in b.data.screens:
        for a in screen.areas:
            sp=a.spaces.active
            if a.type=='VIEW_3D':
                sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=3
                sp.overlay.show_overlays=False
                sp.shading.type='SOLID';sp.shading.light='STUDIO'
                sp.shading.color_type='MATERIAL'
                sp.shading.show_cavity=True
                sp.shading.cavity_type='WORLD';sp.shading.curvature_ridge_factor=1.1
                sp.shading.show_specular_highlight=True
                sp.shading.background_type='WORLD'
                sp.show_gizmo=False
            if a.type=='PROPERTIES':
                try:sp.context='MODIFIER'
                except:pass
            if a.type=='TEXT_EDITOR':
                sp.text=txt;sp.show_word_wrap=True;sp.show_line_numbers=False
            if a.type=='NODE_EDITOR' and 'Geometry' in screen.name:sp.show_region_ui=False
def hero(s,group,exchange):
    # The mesh and animation are local FBX imports into this empty scene.
    b.ops.import_scene.fbx(filepath=str(exchange/'SK_Aurora.fbx'),use_anim=True,ignore_leaf_bones=True)
    arm=next(ob for ob in b.context.selected_objects if ob.type=='ARMATURE')
    o=next(ob for ob in b.context.selected_objects if ob.type=='MESH')
    b.ops.import_scene.fbx(filepath=str(exchange/'A_Stride.fbx'),use_anim=True,ignore_leaf_bones=True)
    temp=next(ob for ob in b.context.selected_objects if ob.type=='ARMATURE')
    arm.animation_data_create()
    arm.animation_data.action=temp.animation_data.action
    arm.animation_data.action_slot=arm.animation_data.action.slots[0]
    arm.animation_data.action.name='ES   /   Stride'
    b.data.objects.remove(temp,do_unlink=True)
    arm.name='ES   /   Armature';o.name='ES 06   /   Aurora • Stride'
    s.render.fps=24;s.render.fps_base=1.
    s.frame_end=40
    mod=attach(o,group,过渡宽度=.098,起翘=.021,回勾=.43,帧首=5.,帧长=33.,推进=(-.69,.07,.95),片宽=.126,厚度=.0045,保留原材质=True,
            粒子密度=267.,寿命=.56,边线半径=.00132,航程=.5,膨胀=.119,散射=.102,独立飞向=True,飞向=(.83,.25,.56),放射=.012,光顺=2)
    release(o,s,1,40)
    arm.hide_set(True)
    for f,aim,distance in [(1,(.08,0,.97),5.83),(12,(.195,0,1.02),6.42),(21,(.345,0,1.24),7.2),(30,(.54,0,1.56),8.44),(40,(.6,0,1.63),8.44)]:
        camera_view(s.camera,(aim[0],aim[1],aim[2]-.048),distance*(1.035 if f<20 else 1.12),.69,.043)
        s.camera.keyframe_insert('location',frame=f)
    floor=next(ob for ob in s.objects if 'Slate' in ob.name)
    floor.location.z=1.055
    return o
def example_arrow(s,group,body):
    b.ops.mesh.primitive_torus_add(major_segments=128,minor_segments=40,major_radius=.87,minor_radius=.26)
    o=b.context.object
    o.name='ES 07   /   手动切面 • Torus'
    o.rotation_euler=(1.225,.32,-.51)
    b.ops.object.transform_apply(location=False,rotation=True,scale=True)
    o.data.materials.append(body)
    for p in o.data.polygons:p.use_smooth=True
    mod=attach(o,group,过渡宽度=.11,起翘=.033,目标面数=22000,片宽=.113,膨胀=.139,粒子密度=245.,寿命=.51,拉伸=1.47,厚度=.008,飞向=(.7,0,1),独立飞向=True)
    arrow=control([o],s)
    dr=Vector((-.92,.11,-.49)).normalized()
    arrow.rotation_euler=dr.to_track_quat('Z','Y').to_euler()
    arrow.empty_display_size=.86
    for frame,d in ((5,-1.52),(69,2.65)):
        arrow.location=dr*d
        arrow.keyframe_insert('location',frame=frame)
    for fc in arrow.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
    camera_view(s.camera,(.45,0,.774),13.1,.14,.15)
    return o
def setup(root,groups,body,first):
    for idx,grp in enumerate(groups):
        layout(grp)
        preview=root/'Preview'/('%02d.png'%(idx+1))
        if preview.exists():
            with b.context.temp_override(id=grp):
                b.ops.ed.lib_id_load_custom_preview(filepath=str(preview))
    starts=[24,29,24,32,45,15,25]
    scene_view(b.context.scene,first,starts[0])
    for i in range(1,7):
        if i==5 and not (root.parent/'XIII/Exchange/SK_Aurora.fbx').exists():continue
        name=PRE[i][0] if i<5 else ('06   骨骼   /   Animated Mesh' if i==5 else '07   箭头   /   Live Plane')
        s=b.data.scenes.new(name)
        b.context.window.scene=s
        stage,cam=studio(s)
        if i<5:
            o=rounded_cube(body)
            o.name='ES '+name
            mod=attach(o,groups[i])
            if i==1:camera_view(cam,(.53,0,.02),14.11,.41,.147)
            elif i==2:camera_view(cam,(0,0,1.36),17.4,.59,.105)
            elif i==3:
                camera_view(cam,(0,0,-.045),19.9,.52,.19)
                for glare in s.compositing_node_group.nodes:
                    if glare.type=='GLARE':glare.inputs['Strength'].default_value*=.62
                next(ob for ob in s.objects if 'Slate' in ob.name).location.z=-2.08
            else:camera_view(cam,(0,0,.665),14.9,.53,.115)
        elif i==5:o=hero(s,groups[0],root.parent/'XIII/Exchange')
        else:o=example_arrow(s,groups[0],body)
        scene_view(s,o,starts[i])
    b.context.window.scene=first.users_scene[0]
    camera_view(b.context.scene.camera,(.205,0,.757),13.95,.57,.117)
    b.context.scene.world.color=(.02,.017,.026)
    for s in b.data.scenes:
        s.world.color=(.022,.021,.024)
        s.use_preview_range=False
    text=b.data.texts.new('00   /   快速开始')
    guide=root/'使用说明.md'
    text.write(guide.read_text(encoding='utf8') if guide.exists() else 'Ember Silk')
    text.cursor_set(0)
    embedded=b.data.texts.new('ES_Tools.py')
    embedded.write((root/'Source/ember_tools.py').read_text(encoding='utf8'))
    embedded.cursor_set(0)
    embedded.use_module=False
    screens(text)
    b.context.view_layer.update()
    b.data.libraries.write(str(root/'Silk_Library.blend'),set(groups),fake_user=True,compress=True)
    save(root/'EmberVeil_Silk.blend')



