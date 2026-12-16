from solver import *
# Public controls are shared across presets. Distances are normalized to the longest local dimension.
C=[
('01   播放  /  Timing',[
 ('自动','B',True,None,None,'按场景帧驱动。关闭后改用进度滑块，可插关键帧。'),
 ('帧首','F',6,-100000,100000,'开始帧'),('帧长','F',62,1,100000,'溶解持续帧数'),
 ('进度','F',.45,0,1,'手动全程模式有效，0 完整 → 1 消失'),
 ('轻量预览','B',False,None,None,'仅在视图隐藏背衬、厚度、轮廓丝和粒子，保留原精度薄片、时间、切线。F12 和 UE 导出仍使用完整结果。'),
 ('重组','B',False,None,None,'反向播放完整溶解；手动空间模式请反向移动控制器。')]),
('02   扫描  /  Wavefront',[
 ('自动全程','B',True,None,None,'开启按投影范围扫完整模型。关闭后直接用起点或控制器移动波前。'),
 ('控制器','O',None,None,None,'指定空物体并开启使用控制器，局部 +Z 指向待溶解区域。'),
 ('使用控制器','B',False,None,None,'使用空物体的局部 +Z 和位置代替下面两项。'),
 ('起点','V',(0,0,0),-1e6,1e6,'物体局部坐标。平面在自动全程时自动对齐，关闭全程可手摆。'),
 ('推进','V',(-.68,.03,-1),-100,100,'从哪里扫向哪里。默认碎片向相反方向飞。'),
 ('偏移','F',0,-1e6,1e6,'以物体局部单位平移切面；球形模式下为半径。'),
 ('球形','F',0,0,1,'0 平面，1 从指定起点球形扩散，中间值为方向性弧面。'),
 ('姿态扫描','B',False,None,None,'开为当前姿势过切面，关为绑定姿势决定分离次序。')]),
('03   柔性剥离  /  Silk',[
 ('过渡宽度','F',.155,.015,.6,'逐点离体的缓冲距离，占最长边的比例。增大时，片根黏附更久，翘起更缓。'),
 ('起翘','F',.052,0,.24,'前沿先向外弯起的弧面半径。调整这里改变剥离感，不会改变后段的膨胀参数。'),
 ('回勾','F',.69,0,2.4,'卷起时片梢沿表面向根部回收的幅度。'),
 ('跟随','F',.91,0,1,'升空后片梢与片根的时序逐渐合拢。减小后更像被扯长的流动绸带。'),
 ('切线倍率','F',.92,0,3,'真实曲线沿切面连续滑动。0 关闭主体切线，仍保留碎片辉丝。')]),
('04   裂片  /  Fracture',[
 ('种子','I',19,0,100000,'改变碎裂分布与粒子随机性'),
 ('片宽','F',.252,.008,1,'相对最大边长的主片尺寸；想要更碎请减小。'),
 ('小片率','F',.174,0,1,'把部分主片进一步切成小面。'),
 ('扰动','F',.74,0,3,'撕裂边缘的细部不规则程度。'),
 ('拉丝','F',.17,-1,.88,'沿分区轴拉长裂片。'),
 ('分区轴','V',(0,0,-1),-100,100,'固定碎片在静止表面上的拉长方向。可独立给控制器旋转打关键帧，不改变分区。'),
 ('光顺','I',5,0,22,'脱离后进行的邻域平滑次数。'),
 ('厚度','F',.013,0,.12,'向内挤出断面与内衬；设为 0 可大幅降低面数。'),
 ('保留原材质','B',False,None,None,'大片正面沿用输入的 UV 和材质。未溶解部分始终沿用原材质。')]),
('05   边缘  /  Edge',[
 ('波幅','F',.062,0,.6,'主波前的噪声振幅。'),
 ('频率','F',3.7,.05,100,'波前的噪声频率。'),
 ('延迟','F',.036,0,.6,'低频起伏让相邻区域错峰揭开，贯穿大片。'),
 ('预热宽度','F',.034,0,.8,'脱离之前提前变为灼痕材质的时间占寿命的比例。'),
 ('边线半径','F',.0029,0,.035,'实际发光轮廓线半径。设为 0 关闭辉丝和主体边管。'),
 ('断续','F',.505,0,1,'越高亮线越稀疏；0 为全边勾线。'),
 ('边线频率','F',11,.1,200,'控制断续亮线沿轮廓变化的密度。'),
 ('侵蚀','F',.54,0,1,'生命末段蚀穿薄片并留下不连续的边。'),
 ('时间遮罩','F',0,0,1,'可切到属性模式并输入同名顶点组，例如 ES_Delay。'),
 ('遮罩强度','F',0,-3,3,'权重为 1 的区域延迟多少个模型长度。负数提前。')]),
('06   运动  /  Motion',[
 ('独立飞向','B',False,None,None,'开启后手动指定飞向，否则逆推进方向飞。'),
 ('飞向','V',(0,0,1),-100,100,'独立飞向的局部方向。'),
 ('放射','F',.05,0,1,'混入从起点向外的辐射速度。'),
 ('寿命','F',.84,.02,4,'相对扫描长度的拖尾时间。取大时同时在空中的碎片更多。'),
 ('预鼓','F',.009,0,.12,'前沿到达之前先鼓起。'),
 ('膨胀','F',.173,-1,1,'沿表面法线的首段冲量。'),
 ('航程','F',.78,-4,4,'主流向飞行距离。'),
 ('散射','F',.092,0,2,'随机向两侧张开的幅度。'),
 ('翻转','F',1.61,-12,12,'每块碎片的轴向旋转幅度，弧度。'),
 ('卷曲','F',1.18,-6,6,'随片内位置变化的弯曲量。'),
 ('拉伸','F',1.82,0,12,'沿流场拉长，形成卷曲长丝。'),
 ('收尖','F',.44,0,1,'片头横向收束，形成尖端。'),
 ('褶皱','F',.136,0,1,'片内细褶。'),
 ('卷流','F',.058,0,1,'飞行途中的横向摆幅。'),
 ('涡旋','F',0,-10,10,'绕起点沿飞向旋转，弧度。'),
 ('逆风','F',0,-2,2,'起飞时向主流反方向回压的程度。'),
 ('重力','V',(0,0,-.028),-5,5,'二次加速位移，沿物体局部坐标。')]),
('07   次级碎屑  /  Debris',[
 ('粒子密度','F',91,0,20000,'单位归一化面积的总发射量。0 关闭全部微片、星尘和火线。'),
 ('粒径','F',.0038,.00001,.2,'粒子半径占模型最长边的比例。'),
 ('微片比例','F',.21,0,1,'三角薄片占发射量的比例。'),
 ('火线比例','F',.17,0,1,'余下颗粒中拉成飞线的比例。'),
 ('拖长','F',5.9,1,50,'火线纵向拉长倍数。'),
 ('弹射','F',1.03,0,5,'细粒相对于主碎片的飞行距离。')]),
('08   输入  /  Mesh',[
 ('参考系锁定','B',True,None,None,'优先读取 rest_position，需在网格数据中启用静止位置属性。'),
 ('自动精度','B',True,None,None,'从输入面数估算整级线性细分，原始高模不做减面。'),
 ('目标面数','I',44000,100,1500000,'近似的细分面数；不包含内衬、轮廓与粒子。'),
 ('细分','I',2,0,8,'仅关闭自动精度后生效，密集网格建议 0。'),
 ('离体记录','O',None,None,None,'用随附工具记录每个碎片脱离瞬间的世界坐标。'),
 ('锁定离体','B',False,None,None,'使用离体记录。改变模型、动画、细分、碎裂或时间后请重新记录。'),
 ('参照尺寸','F',0,0,1e6,'0 使用模型最长边，多组件可填写一致的局部参考长度。')])]
M=['灼痕','切线','大片','小片','内衬','断面','辉丝','微片','星尘','火线']
EN=['Heat','Front','Plate','Flake','Lining','Section','Filament','Chip','Dust','Spark']
C.append(('09   材质  /  UE Face Sets',[(k,'M',None,None,None,'M_ES_%02d_%s'%(i+1,en)) for i,(k,en) in enumerate(zip(M,EN))]))
PRE=[
('01   赤潮   /   Crimson Peel','Red',(1,.002,.001),dict(过渡宽度=.191,起翘=.061,回勾=.89,跟随=.867,波幅=.067,频率=4.15,延迟=.037,光顺=6,褶皱=.133,拉伸=2.21,切线倍率=.82,断续=.47,边线半径=.0031,厚度=.008,小片率=.15,粒子密度=118,粒径=.0042,片宽=.298,拉丝=.17,膨胀=.168,涡旋=.105,卷曲=1.42,种子=35,推进=(-.7,0.,-1.),航程=.77,寿命=.87,散射=.097,翻转=1.28,侵蚀=.5),'连续切线、卷起薄壳、外鼓、翻卷与熔红断边'),
('02   霜裂   /   Frost Shear','Ice',(.035,.58,1),dict(过渡宽度=.106,起翘=.027,回勾=.48,推进=(-1,.13,-.22),独立飞向=True,飞向=(1,.12,.41),片宽=.154,小片率=.45,扰动=.35,光顺=2,厚度=.010,波幅=.068,寿命=.57,膨胀=.22,翻转=3.4,拉伸=.65,收尖=.32,卷曲=.31,散射=.23,粒子密度=174,微片比例=.46,粒径=.0048,航程=.86,边线半径=.0018,种子=68,断续=.55,重力=(0,0,-.26)),'横切的硬质冰片、分层抛物线与冷蓝切口'),
('03   烬旋   /   Solar Twist','Gold',(1,.23,.012),dict(过渡宽度=.147,起翘=.047,跟随=.69,推进=(0,0,-1),片宽=.19,小片率=.33,拉丝=.4,光顺=6,波幅=.064,膨胀=.103,航程=1.17,卷曲=1.63,拉伸=3.15,涡旋=2.74,寿命=.82,收尖=.81,粒子密度=272,火线比例=.38,拖长=9,散射=.09,粒径=.0033,种子=11,断续=.51,侵蚀=.68,厚度=.007),'沿轴旋升的金色缎带与长火星'),
('04   星爆   /   Nova Bloom','Nova',(.47,.058,1),dict(过渡宽度=.123,起翘=.033,回勾=.46,推进=(0,0,-1),球形=.89,放射=.97,片宽=.205,小片率=.27,波幅=.06,延迟=.044,膨胀=.25,航程=.75,寿命=.62,散射=.18,卷流=.115,卷曲=1.8,拉伸=1.7,翻转=2.75,涡旋=-.72,粒子密度=158,粒径=.0042,微片比例=.29,火线比例=.34,种子=128,断续=.38,边线半径=.0024),'从可定位的核心向外放射，紫色弧面花瓣'),
('05   归烬   /   Reassembly','Reform',(1,.002,.001),dict(过渡宽度=.158,起翘=.046,回勾=.72,重组=True,片宽=.243,小片率=.12,膨胀=.141,厚度=.009,光顺=6,波幅=.042,延迟=.023,推进=(0.,0.,-1.),种子=19,卷曲=1.13,褶皱=.106,航程=.785,寿命=.676,粒子密度=68.,拉伸=2.18,散射=.076,翻转=1.29,边线半径=.0032,侵蚀=.49),'由下至上重组，关闭重组即可从上往下垂直剥离')]

def material(name,albedo,rough=.38,metal=.1,emit=(0,0,0),strength=0):
    m=b.data.materials.new(name);m.use_nodes=True
    nt=m.node_tree
    pr=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    for k,v in [('Base Color',(*albedo,1)),('Metallic',metal),('Roughness',rough),('Emission Color',(*emit,1)),('Emission Strength',strength)]:
        pr.inputs[k].default_value=v
    m.diffuse_color=(*(min(1,c+e*strength*.64) for c,e in zip(albedo,emit)),1)
    m.metallic=metal;m.roughness=rough
    return m
def palette(p):
    title,tag,em,values,description=PRE[p]
    body=[(.64,.59,.56),(.24,.53,.69),(.154,.058,.022),(.26,.13,.45),(.64,.59,.56)][p]
    dark=tuple(x*.29 for x in em)
    hot=tuple(v*.90+.1 for v in em)
    vals=[(tuple(x*.91 for x in body),.34,.15,em,.065),(dark,.32,.14,em,2.4),
          (body,.36,.12 if p in (0,4) else .46,em,.018),(tuple(x*.72 for x in body),.26,.3,em,.27),
          (dark,.4,.21,em,.20),(dark,.27,.12,em,1.04),(em,.32,.01,em,7.8),
          (dark,.22,.39,em,.52),(em,.33,.12,hot,6.5),(em,.3,.1,em,9)]
    pal={k:material('M_ES_%02d_%s_%s'%(j+1,en,tag),*v) for j,(k,en,v) in enumerate(zip(M,EN,vals))}
    # A face set is discrete. Blend its response at the vertices so an advancing
    # strip of preheat or a newly opening flake cannot expose the input grid.
    for key,attrname,col,low in [('灼痕','es_warm',(.583,.554,.524),0),('小片','es_lift',body,.018)]:
        tree=pal[key].node_tree
        bsdf=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        bsdf.location=(-20,220)
        at=tree.nodes.new('ShaderNodeAttribute');at.attribute_name=attrname;at.location=(-665,170)
        at.label='切面上的连续过渡'
        t=tree.nodes.new('ShaderNodeMixRGB');t.location=(-362,180)
        t.inputs[1].default_value=(*col,1.)
        t.inputs[2].default_value=bsdf.inputs['Base Color'].default_value
        strength=tree.nodes.new('ShaderNodeMath');strength.operation='MULTIPLY_ADD';strength.location=(-346,-160)
        strength.inputs[1].default_value=bsdf.inputs['Emission Strength'].default_value-low;strength.inputs[2].default_value=low
        tree.links.new(at.outputs['Fac'],t.inputs[0])
        tree.links.new(at.outputs['Fac'],strength.inputs[0])
        tree.links.new(t.outputs[0],bsdf.inputs['Base Color'])
        tree.links.new(strength.outputs[0],bsdf.inputs['Emission Strength'])
    return pal
def assemble(p,stages):
    title,tag,em,values,description=PRE[p]
    pal=palette(p)
    values=dict(values,分区轴=values['推进'])
    group=new('ES '+title,[('Geometry','G')],[('Geometry','G')])
    group.is_modifier=True
    group.description=description
    # Blender retains matching socket IDs on a group swap. Dedicate disjoint
    # ranges to these presets so previous motion/material values cannot leak.
    for _ in range(100*p):
        group.interface.remove(group.interface.new_socket(name='Reserved',in_out='INPUT',socket_type='NodeSocketFloat'))
    for j,(name,items) in enumerate(C):
        panel=group.interface.new_panel(name,default_closed=j not in (0,2))
        for key,k,deflt,lo,hi,desc in items:
            socket=sock(group,key,k,False,panel,values.get(key,pal.get(key,deflt)),lo,hi,desc)
            if key=='时间遮罩':socket.force_non_field=False
    def stage(i,links={}):
        tree=stages[i]
        ins={}
        for it in tree.interface.items_tree:
            if it.item_type!='SOCKET' or it.in_out!='INPUT':continue
            k=it.name
            ins[k]=links[k] if k in links else I(k.lstrip('·'))
        return call(tree,ins,tree.name.split('• ')[1],i)
    time=stage(0)
    raw=stage(1,{'输入':I('Geometry')})
    s=raw[1]; org=time[1]; f=time[3]
    split=stage(2,{'表面':raw[0],'尺度':s,'推进':unit(I('分区轴'))})[0]
    wave=stage(3,{'碎片':split,'尺度':s,'起点':org,'进度':time[0],'推进':time[2]})[0]
    wave=stage(9,{'分区':wave})[0]
    active=cut(wave,lt(attr(FINAL),.00003))
    path=stage(5,{'活动片':active,'尺度':s,'起点':org,'飞向':f})[0]
    petals=stage(6,{'片层':path,'尺度':s})[0]
    base=stage(4,{'片层':petals,'尺度':s})[0]
    flakes=stage(7,{'片层':petals,'尺度':s})[0]
    sparks=stage(8,{'分区':wave,'尺度':s,'起点':org,'飞向':f})[0]
    # Blender uses the leading mesh's name for Alembic tracks. The contour is
    # transient, so it must never take the source mesh's place in the join.
    main=join(flakes,base,sparks)
    light=both(I('轻量预览'),N('GeometryNodeIsViewport'))
    result=sw('G',light,main,join(flakes.node.outputs[1],base),'仅视图  /  保留主片运动')
    # The source mesh bypass avoids subdivision cost and preserves exact normals at rest.
    auto=both(I('自动全程'),lt(ab(I('偏移')),1e-8))
    result=sw('G',both(auto,lt(time[0],.000001)),result,I('Geometry'),'完整帧直通')
    result=sw('G',both(auto,gt(time[0],.999999)),result,None,'末帧清空')
    finish(result)
    group.asset_mark();group.asset_data.description=description
    group.asset_data.author='Ember Silk'
    for a in ('Silk','Geometry Nodes','UE','柔性剥离'):group.asset_data.tags.new(a)
    group.use_fake_user=True
    return group
def setval(mod,**kwargs):
    for key,v in kwargs.items():getattr(mod.properties.inputs,mod.node_group.interface.items_tree[key].identifier).value=v
    mod.id_data.update_tag()
def attach(ob,grp,**kwargs):
    ob.add_rest_position_attribute=True
    if not ob.data.materials:
        ob.data.materials.append(b.data.materials.get('M_ES_00_Porcelain') or material('M_ES_00_Porcelain',(.58,.56,.54)))
    for key in M:
        m=grp.interface.items_tree[key].default_value
        if m.name not in ob.data.materials:ob.data.materials.append(m)
    mod=ob.modifiers.new('ES  /  柔性剥离','NODES')
    mod.node_group=grp
    setval(mod,**kwargs)
    return mod



