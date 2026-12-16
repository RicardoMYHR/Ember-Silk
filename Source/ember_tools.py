bl_info={"name":"Ember Silk | 柔性剥离","author":"Ember Silk","version":(2,0,0),"blender":(5,3,0),"category":"Object","location":"3D 视图 > N > Ember Silk","description":"套用溶解预设、控制器、骨骼姿态记录和 Alembic 输出"}
import bpy as b
from pathlib import Path
from mathutils import Vector, Matrix
import numpy as np
TITLES=['01 赤潮','02 霜裂','03 烬旋','04 星爆','05 归烬']
def find_fx(obj):
    return next((m for m in obj.modifiers if m.type=='NODES' and m.node_group and m.node_group.name.startswith('ES 0') and '离体记录' in m.node_group.interface.items_tree),None)
def prop(mod,key):
    return getattr(mod.properties.inputs,mod.node_group.interface.items_tree[key].identifier)
def val(mod,key):return prop(mod,key).value
def setv(mod,**values):
    for k,v in values.items():prop(mod,k).value=v
    mod.id_data.update_tag()
def load_fx(code):
    prefix='ES '+code+' '
    def existing():return next((g for g in b.data.node_groups if g.name.startswith(prefix) and '离体记录' in g.interface.items_tree),None)
    if not existing():
        fp=Path(globals().get('__file__','')).resolve().parent/'Silk_Library.blend'
        if not fp.exists():fp=fp.parent.parent/'Silk_Library.blend'
        if not fp.exists():fp=Path(b.path.abspath('//Silk_Library.blend'))
        if not fp.exists():raise RuntimeError('请从 Silk_Library.blend 追加节点组，或安装完整工具包。')
        with b.data.libraries.load(str(fp),link=False) as (available,load):
            load.node_groups=[n for n in available.node_groups if n.startswith('ES 0')]
    if not existing():raise RuntimeError('找不到对应预设')
    return existing()
def assign(o,grp):
    if o.library or o.data.library:raise RuntimeError('请先将链接对象转为本地网格')
    if find_fx(o):raise RuntimeError('已有 ES 修改器。要换预设，请在修改器标题下的节点组下拉框中选择。')
    if o.data.users>1:o.data=o.data.copy()
    if not o.data.materials:
        m=b.data.materials.get('M_ES_00_Porcelain')
        if not m:
            m=b.data.materials.new('M_ES_00_Porcelain')
            m.use_nodes=True
            pr=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            m.diffuse_color=(.583,.554,.524,1.)
            pr.inputs['Base Color'].default_value=m.diffuse_color
            pr.inputs['Roughness'].default_value=.32
            pr.inputs['Metallic'].default_value=.08
        o.data.materials.append(m)
    for key in ['灼痕','切线','大片','小片','内衬','断面','辉丝','微片','星尘','火线']:
        mat=grp.interface.items_tree[key].default_value
        if mat and mat.name not in o.data.materials:o.data.materials.append(mat)
    o.add_rest_position_attribute=True
    fx=o.modifiers.new('ES  /  柔性剥离','NODES')
    fx.node_group=grp
    if any(m.type=='ARMATURE' for m in o.modifiers):
        setv(fx,片宽=.114,厚度=.004,过渡宽度=.098,起翘=.021,回勾=.43,保留原材质=True,粒子密度=285.,寿命=.56,边线半径=.0016,航程=.48,膨胀=.1,散射=.084)
    return fx
def release(o,scene,start,end):
    """Record one world-space position per split vertex. No handlers, simulation or frame cache."""
    fx=find_fx(o)
    if not fx:raise RuntimeError('请先套用 ES')
    if not o.add_rest_position_attribute or not val(fx,'参考系锁定'):
        raise RuntimeError('请先开启静止位置属性和参考系锁定')
    if end<=start:raise RuntimeError('请在时间轴设置完整动画范围')
    frame=scene.frame_current
    subframe=scene.frame_subframe
    probe=o.copy()
    probe.name='ES Temp | Sample'
    scene.collection.objects.link(probe)
    tree=fx.node_group.copy()
    tree.use_fake_user=False
    try:
        probe.hide_render=True
        probe.hide_viewport=False
        probe.hide_set(False)
        idx=o.modifiers.find(fx.name)
        for m in list(probe.modifiers)[idx+1:]:probe.modifiers.remove(m)
        m=probe.modifiers[idx]
        m.node_group=tree;m.show_viewport=True
        wave=next(n for n in tree.nodes if n.type=='GROUP' and n.node_tree.name.startswith('ES • 04 '))
        out=next(n for n in tree.nodes if n.type=='GROUP_OUTPUT')
        age=tree.nodes.new('GeometryNodeInputNamedAttribute')
        age.data_type='FLOAT';age.inputs['Name'].default_value='es_depth'
        a=tree.nodes.new('GeometryNodeStoreNamedAttribute')
        a.data_type='FLOAT';a.domain='POINT';a.inputs['Name'].default_value='es_read'
        tree.links.new(wave.outputs[0],a.inputs[0]);tree.links.new(age.outputs[0],a.inputs['Value'])
        tree.links.new(a.outputs[0],out.inputs[0])
        # A tree swap normally preserves input values by socket identifier.
        for socket in tree.interface.items_tree:
            if socket.item_type!='SOCKET' or socket.in_out!='INPUT' or socket.socket_type=='NodeSocketGeometry':continue
            orig=prop(fx,socket.name);dest=prop(m,socket.name)
            dest.value=orig.value
            if hasattr(orig,'attribute_name'):
                dest.attribute_name=orig.attribute_name
                dest.type=orig.type
        probe.update_tag()
        for f in range(start,end+1):
            scene.frame_set(f)
            evaluated=probe.evaluated_get(b.context.evaluated_depsgraph_get())
            mesh=evaluated.data
            n=len(mesh.vertices)
            if not n or 'es_read' not in mesh.attributes:raise RuntimeError('没有可采样的网格面。')
            rest=np.empty((n,3),np.float32)
            mesh.attributes['es_rest'].data.foreach_get('vector',rest.ravel())
            if f==start:
                original=rest.copy()
                contact=np.full(n,np.nan,dtype=np.float32)
                xyz=np.zeros((n,3),np.float32)
                co=np.empty_like(xyz)
                ageval=np.empty(n,np.float32)
            if original.shape!=rest.shape or not np.allclose(original,rest,rtol=1e-5,atol=1e-6):
                raise RuntimeError('裂片拓扑发生变化。请关闭重拓扑、动画种子或动画细分后重试。')
            mesh.attributes['es_read'].data.foreach_get('value',ageval)
            mesh.vertices.foreach_get('co',co.ravel())
            mat=np.array(evaluated.matrix_world)
            current=co@mat[:3,:3].T+mat[:3,3]
            # Locate the zero crossing separately at each vertex. Linear
            # interpolation avoids a whole frame of stepping on running limbs.
            if f>start:
                take=((before<=0)!=(ageval<=0))&np.isnan(contact)
                if take.any():
                    fraction=before[take]/(before[take]-ageval[take])
                    xyz[take]=previous[take]+fraction[:,None]*(current[take]-previous[take])
                    contact[take]=(f-1)+fraction
            previous=current
            before=ageval.copy()
        if np.any(np.isnan(contact)):raise RuntimeError('部分顶点始终在切面同一侧。请将时间轴扩展到包含完整的剥离或聚合，并检查偏移。')
    finally:
        b.data.objects.remove(probe,do_unlink=True)
        b.data.node_groups.remove(tree,do_unlink=True)
        scene.frame_set(frame,subframe=subframe)
    me=b.data.meshes.new('ES Release | '+o.name)
    me.vertices.add(n);me.vertices.foreach_set('co',xyz.ravel())
    me.attributes.new('es_frame','FLOAT','POINT').data.foreach_set('value',contact)
    me.update()
    anchor=b.data.objects.new(me.name,me)
    scene.collection.objects.link(anchor)
    anchor.hide_render=True;anchor.hide_set(True);anchor.hide_select=True
    anchor.display_type='WIRE'
    anchor['Source']=o.name;anchor['Recorded']=str((start,end))
    setv(fx,离体记录=anchor,锁定离体=True)
    return anchor
def control(objects,scene):
    # One shared world plane for all selected mesh components.
    if not objects:raise RuntimeError('请选择已套用 ES 的网格')
    o=objects[0];mod=find_fx(o)
    dr=Vector(val(mod,'推进'))
    if dr.length<1e-6:dr=Vector((0,0,-1))
    world=(o.matrix_world.to_quaternion()@dr).normalized()
    pts=[]
    for mesh in objects:
        if not find_fx(mesh):raise RuntimeError('请先为所有网格套用 ES')
        lo=np.empty((len(mesh.data.vertices),3),np.float32)
        mesh.data.vertices.foreach_get('co',lo.ravel())
        import itertools
        pts.extend(mesh.matrix_world@Vector(v) for v in itertools.product(*zip(lo.min(0),lo.max(0))))
    c=sum(pts,Vector())/len(pts)
    z=max((x-c).length for x in pts)
    ob=b.data.objects.new('ES   /   Wave +Z',None)
    scene.collection.objects.link(ob)
    ob.empty_display_type='SINGLE_ARROW';ob.empty_display_size=max(z*.86,.01)
    ob.show_in_front=True
    ob.location=c
    ob.rotation_euler=world.to_track_quat('Z','Y').to_euler()
    for obj in objects:
        mod=find_fx(obj)
        setv(mod,控制器=ob,使用控制器=True,自动全程=False,偏移=0.,锁定离体=False)
    return ob
def leading_marker(o,first):
    # UE 5.6 rejects a track with an empty first sample. Preserve the original
    # mesh ID: a primitive made by a separate node can create a second ABC track.
    fx=find_fx(o)
    if not fx:raise RuntimeError('非 ES 网格在首帧为空，请选择有面的起始帧')
    marker=o.copy()
    b.context.scene.collection.objects.link(marker)
    tmp=fx.node_group.copy();tmp.use_fake_user=False
    try:
        newfx=marker.modifiers[o.modifiers.find(fx.name)]
        newfx.node_group=tmp
        for item in tmp.interface.items_tree:
            if item.item_type!='SOCKET' or item.in_out!='INPUT' or item.socket_type=='NodeSocketGeometry':continue
            a=prop(fx,item.name);d=prop(newfx,item.name);d.value=a.value
            if hasattr(a,'attribute_name'):
                d.type=a.type;d.attribute_name=a.attribute_name
        raw=tmp.nodes.new('NodeGroupInput')
        out=next(n for n in tmp.nodes if n.type=='GROUP_OUTPUT')
        original=out.inputs[0].links[0].from_socket
        step=tmp.nodes.new('GeometryNodeInputSceneTime')
        cond=tmp.nodes.new('ShaderNodeMath');cond.operation='LESS_THAN'
        tmp.links.new(step.outputs['Frame'],cond.inputs[0]);cond.inputs[1].default_value=first+.25
        idx=tmp.nodes.new('GeometryNodeInputIndex')
        trim=tmp.nodes.new('GeometryNodeDeleteGeometry');trim.domain='FACE'
        tmp.links.new(raw.outputs[0],trim.inputs[0]);tmp.links.new(idx.outputs[0],trim.inputs[1])
        tri=tmp.nodes.new('GeometryNodeTriangulate')
        tmp.links.new(trim.outputs[0],tri.inputs[0])
        one=tmp.nodes.new('GeometryNodeDeleteGeometry');one.domain='FACE'
        tmp.links.new(tri.outputs[0],one.inputs[0]);tmp.links.new(idx.outputs[0],one.inputs[1])
        size=tmp.nodes.new('ShaderNodeVectorMath');size.operation='NORMALIZE'
        pos=tmp.nodes.new('GeometryNodeInputPosition');tmp.links.new(pos.outputs[0],size.inputs[0])
        radius=tmp.nodes.new('ShaderNodeVectorMath');radius.operation='SCALE'
        tmp.links.new(size.outputs[0],radius.inputs[0])
        radius.inputs[3].default_value=.000005/max(max(abs(x) for x in o.matrix_world.to_scale()),1e-8)
        small=tmp.nodes.new('GeometryNodeSetPosition')
        tmp.links.new(one.outputs[0],small.inputs[0]);tmp.links.new(radius.outputs[0],small.inputs[2])
        gate=tmp.nodes.new('GeometryNodeSwitch');gate.input_type='GEOMETRY'
        tmp.links.new(cond.outputs[0],gate.inputs[0])
        tmp.links.new(original,gate.inputs[1]);tmp.links.new(small.outputs[0],gate.inputs[2])
        tmp.links.new(gate.outputs[0],out.inputs[0])
    except Exception:
        b.data.objects.remove(marker,do_unlink=True)
        b.data.node_groups.remove(tmp)
        raise
    return marker,tmp
def export_filter(normals=False):
    """Remove the solver's private columns after evaluation, only during export."""
    tree=b.data.node_groups.new('ES | Alembic · 临时精简属性','GeometryNodeTree')
    tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    tree.interface.new_socket(name='Track',in_out='INPUT',socket_type='NodeSocketString')
    src=tree.nodes.new('NodeGroupInput')
    geo=src.outputs[0]
    internal=('rest src_normal soft_seam station depth lift age final drift flow piece weight area '
              'bind_center center normal small src_corner warm live life line_vec').split()
    discard=['es_'+k for k in internal]+['rest_position']
    if not normals:discard.append('custom_normal')
    for name in discard:
        node=tree.nodes.new('GeometryNodeRemoveAttribute')
        node.inputs['Name'].default_value=name
        tree.links.new(geo,node.inputs[0])
        geo=node.outputs[0]
    rename=tree.nodes.new('GeometryNodeSetGeometryName')
    tree.links.new(geo,rename.inputs[0])
    tree.links.new(src.outputs['Track'],rename.inputs['Name'])
    tree.links.new(rename.outputs[0],tree.nodes.new('NodeGroupOutput').inputs[0])
    return tree
def export_cache(objects,path,start,end,normals=False):
    if not objects:raise RuntimeError('请至少选择一个网格')
    path=Path(path).resolve()
    if path.exists():raise RuntimeError('已存在同名文件，请换一个文件名。')
    old=list(b.context.selected_objects)
    scene=b.context.scene;frame=scene.frame_current;subframe=scene.frame_subframe
    temp=[];filters=[];clean=None
    try:
        scene.frame_set(start)
        dg=b.context.evaluated_depsgraph_get()
        empty=[o for o in objects if len(o.evaluated_get(dg).data.polygons)==0]
        for o in empty:temp.append(leading_marker(o,start))
        selected=[o for o in objects if o not in empty]+[item[0] for item in temp]
        clean=export_filter(normals)
        for obj in selected:
            if not find_fx(obj):continue
            active=obj.modifiers.active
            filt=obj.modifiers.new('ES | Export only','NODES')
            filters.append((obj,filt,active))
            filt.node_group=clean
            setv(filt,Track=obj.data.name)
        for ob in old:ob.select_set(False)
        for o in selected:o.select_set(True)
        result=b.ops.wm.alembic_export(filepath=str(path),start=start,end=end,selected=True,flatten=True,
            uvs=True,normals=normals,vcolors=True,orcos=False,face_sets=True,triangulate=True,global_scale=100.,
            use_instancing=False,export_hair=False,export_particles=False,as_background_job=False,
            init_scene_frame_range=False,evaluation_mode='RENDER')
        if 'FINISHED' not in result or not path.is_file():raise RuntimeError('Alembic 导出未完成。')
    finally:
        for obj,filt,active in filters:
            obj.modifiers.remove(filt)
            if active:obj.modifiers.active=active
        if clean:b.data.node_groups.remove(clean)
        for o,tmp in temp:
            b.data.objects.remove(o,do_unlink=True)
            b.data.node_groups.remove(tmp)
        for o in objects:o.select_set(False)
        for ob in old:ob.select_set(True)
        scene.frame_set(frame,subframe=subframe)
def meshes(c):return [o for o in c.selected_objects if o.type=='MESH']
class ES_OT_apply(b.types.Operator):
    bl_idname='es.apply_fx';bl_label='添加预设';bl_options={'REGISTER','UNDO'}
    preset:b.props.StringProperty()
    def execute(self,c):
        objects=meshes(c)
        if not objects or any(find_fx(o) for o in objects):
            self.report({'ERROR'},'请选择尚未套用 ES 的网格。已有预设请用修改器的节点组下拉菜单切换。');return {'CANCELLED'}
        try:
            grp=load_fx(self.preset)
            for o in objects:assign(o,grp)
        except Exception as e:self.report({'ERROR'},str(e));return {'CANCELLED'}
        return {'FINISHED'}
class ES_OT_plane(b.types.Operator):
    bl_idname='es.wave_plane';bl_label='创建共享扫描箭头';bl_options={'REGISTER','UNDO'}
    def execute(self,c):
        try:
            ob=control(meshes(c),c.scene)
            for o in c.selected_objects:o.select_set(False)
            ob.select_set(True);c.view_layer.objects.active=ob
            if c.area and c.area.type=='VIEW_3D':c.space_data.overlay.show_overlays=True
        except Exception as e:self.report({'ERROR'},str(e));return {'CANCELLED'}
        return {'FINISHED'}
class ES_OT_freeze(b.types.Operator):
    bl_idname='es.release';bl_label='记录离体姿态';bl_options={'REGISTER','UNDO'}
    def execute(self,c):
        try:
            if not meshes(c):raise RuntimeError('请选择带 ES 的网格')
            for o in meshes(c):release(o,c.scene,c.scene.frame_start,c.scene.frame_end)
        except Exception as e:self.report({'ERROR'},str(e));return {'CANCELLED'}
        self.report({'INFO'},'记录完毕。更换动画、细分、波前或时间后需重录。')
        return {'FINISHED'}
class ES_OT_abc(b.types.Operator):
    bl_idname='es.cache';bl_label='导出所选网格到 UE'
    filepath:b.props.StringProperty(subtype='FILE_PATH')
    filter_glob:b.props.StringProperty(default='*.abc',options={'HIDDEN'})
    def invoke(self,c,event):
        self.filepath=b.path.abspath('//ES_Cache.abc')
        c.window_manager.fileselect_add(self);return {'RUNNING_MODAL'}
    def execute(self,c):
        try:export_cache(meshes(c),b.path.ensure_ext(self.filepath,'.abc'),c.scene.frame_start,c.scene.frame_end)
        except Exception as e:self.report({'ERROR'},str(e));return {'CANCELLED'}
        return {'FINISHED'}
class ES_PT_tools(b.types.Panel):
    bl_label='Ember Silk   /   柔性剥离';bl_idname='ES_PT_tools'
    bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Ember Silk'
    def draw(self,c):
        lay=self.layout
        fx=find_fx(c.object) if c.object and c.object.type=='MESH' else None
        if fx:
            box=lay.box()
            box.label(text='当前网格  /  柔性剥离',icon='MOD_CLOTH')
            for name in ('过渡宽度','起翘','回勾','跟随','切线倍率'):
                if name in fx.node_group.interface.items_tree:
                    box.prop(prop(fx,name),'value',text=name,slider=True)
            if '轻量预览' in fx.node_group.interface.items_tree:
                box.prop(prop(fx,'轻量预览'),'value',text='轻量预览')
            box.label(text='其余参数见修改器')
        lay.label(text='向新网格添加预设')
        grid=lay.grid_flow(columns=2,even_columns=True)
        for name in TITLES:grid.operator('es.apply_fx',text=name).preset=name[:2]
        lay.separator()
        lay.operator('es.wave_plane',icon='EMPTY_SINGLE_ARROW')
        lay.label(text='G 移动切面，R 调整推进方向')
        lay.operator('es.release',icon='ARMATURE_DATA')
        lay.label(text='记录范围取场景帧首至帧尾')
        lay.separator()
        lay.operator('es.cache',icon='EXPORT')
        lay.label(text='Geometry Cache  /  ×100 cm')
classes=(ES_OT_apply,ES_OT_plane,ES_OT_freeze,ES_OT_abc,ES_PT_tools)
def register():
    if getattr(b.types,'ES_PT_tools',None) is None:
        for cls in classes:b.utils.register_class(cls)
def unregister():
    for cls in reversed(classes):
        if cls.is_registered:b.utils.unregister_class(cls)
def show_sidebar():
    # Only used when launched by Open_Silk.cmd or from the text editor.
    # No global load handlers and no preferences are saved.
    attempts=[0]
    def reveal():
        attempts[0]+=1
        if attempts[0]>12:return None
        if not b.context.window_manager.windows:return .25
        window=b.context.window_manager.windows[0]
        views=[a for a in window.screen.areas if a.type=='VIEW_3D']
        if not views:return None
        area=max(views,key=lambda a:a.width*a.height)
        if not area.spaces.active.show_region_ui:
            area.spaces.active.show_region_ui=True
            area.tag_redraw()
            return .36
        ui=next((r for r in area.regions if r.type=='UI'),None)
        if not ui or ui.width<24:return .28
        try:
            with b.context.temp_override(window=window,area=area,region=ui):
                ui.active_panel_category='Ember Silk'
                area.tag_redraw()
        except (TypeError,RuntimeError,AttributeError):return .25
        return None
    b.app.timers.register(reveal,first_interval=.44)
if __name__=='__main__':
    register()
    if not b.app.background:show_sidebar()


