"""Ember Silk | reusable, stateless directional delamination."""
from graph import *
import graph as ng
REST='es_rest'; ID='es_piece'; CTR='es_center'; BIND='es_bind_center'
AREA='es_area'; NORMAL='es_normal'; AGE='es_age'; SMALL='es_small'
def clock():
    new('ES • 01   时间与坐标  /  Frame', [('自动','B'),('帧首','F'),('帧长','F'),('进度','F'),('重组','B'),('控制器','O'),('使用控制器','B'),('起点','V'),('推进','V'),('飞向','V'),('独立飞向','B')],
        [('进度','F'),('起点','V'),('推进','V'),('飞向','V')])
    frame=N('GeometryNodeInputSceneTime',{},1)
    t=sw('F',I('自动'),I('进度'),smooth(frame,I('帧首'),add(I('帧首'),mx(I('帧长'),1)),interp='LINEAR'))
    t=sw('F',I('重组'),t,sub(1,t))
    obj=N('GeometryNodeObjectInfo',{0:I('控制器')},None,'+Z  /  扫描法线',transform_space='RELATIVE').outputs
    org=sw('V',I('使用控制器'),I('起点'),obj['Location'])
    z=N('FunctionNodeRotateVector',{0:(0,0,1),1:obj['Rotation']})
    dr=safe(sw('V',I('使用控制器'),I('推进'),z),(0,0,-1))
    fl=sw('V',I('独立飞向'),sc(dr,-1),safe(I('飞向'),(0,0,1)))
    return finish(t,org,dr,fl)
def prepare():
    new('ES • 02   绑定与精度  /  Bind', [('输入','G'),('参考系锁定','B'),('自动精度','B'),('目标面数','I'),('细分','I'),('参照尺寸','F')],
        [('表面','G'),('尺度','F')])
    ar=N('GeometryNodeInputNamedAttribute',{0:'rest_position'},None,'骨架之前  /  Rest',data_type='FLOAT_VECTOR').outputs
    rest=sw('V',both(I('参考系锁定'),ar[1]),pos(),ar[0])
    m=write(I('输入'),REST,rest,'V','POINT')
    st=stat(m,attr(REST,'V'),'V')
    extent=mx(totalmax(minus(st['Max'],st['Min'])),1e-6)
    size=sw('F',gt(I('参照尺寸'),0),extent,I('参照尺寸'))
    count=N('GeometryNodeAttributeDomainSize',{0:m},2)
    lv=mathn('ROUND',mathn('LOGARITHM',mx(1,div(I('目标面数'),mx(1,count))),4))
    level=sw('I',I('自动精度'),I('细分'),mn(8,lv))
    subd=N('GeometryNodeSubdivideMesh',{0:m,1:level},l='保留原轮廓  /  Linear')
    subd=point(subd,NRM,norm(),'V','分片前法线  /  Pressure')
    subd=write(subd,SMOOTH_NRM,norm(),'V','CORNER','保留网格硬边  /  Custom normals')
    return finish(subd,size)
def partition():
    new('ES • 03   二级碎裂  /  Cells',[('表面','G'),('尺度','F'),('片宽','F'),('小片率','F'),('扰动','F'),('种子','I'),('拉丝','F'),('推进','V')])
    w=mul(I('尺度'),I('片宽'))
    p=sc(attr(REST,'V'),div(1,w))
    p=minus(p,sc(I('推进'),mul(dot(p,I('推进')),I('拉丝'))))
    p=plus(p,rand(I('种子'),127,-9,9,'V'))
    distortion=minus(noise(p,1.37,2.1,.51,True),.5)
    q=plus(p,sc(distortion,I('扰动')))
    def cell(scale):
        center=N('ShaderNodeTexVoronoi',{0:q,'Scale':scale,'Detail':0},2,'主片' if scale==1 else '次级破裂',feature='F1')
        return N('FunctionNodeHashValue',{0:center,1:int(scale*10)},data_type='VECTOR')
    coarse=cell(1)
    fine=cell(2.75)
    group=sw('I',lt(rand(coarse,38),I('小片率')),coarse,fine)
    edge=N('GeometryNodeMeshFaceSetBoundaries',{0:group})
    # Before splitting, both sides of a cut share a tangent-space guide.
    # Averaging only boundary neighbours rounds the steps of the input grid.
    rim=gt(face(edge,'F','EDGE'),0)
    v=minus(blur(pos(),3,'V',rim),pos())
    n=attr(NRM,'V')
    tangent=minus(v,sc(n,dot(n,v)))
    guide=point(I('表面'),'es_soft_seam',sc(tangent,mul(rim,.74)),'V','缝线共用切向引导')
    m=N('GeometryNodeSplitEdges',{0:guide,1:edge},l='仅断开组间边')
    index=N('GeometryNodeInputMeshIsland')
    m=write(m,ID,index,'I','FACE')
    id=attr(ID,'I')
    area=N('GeometryNodeInputMeshFaceArea')
    # Compute area on bind mesh so classification never flickers during skinning.
    restgeom=setpos(m,attr(REST,'V'))
    a=N('GeometryNodeSampleIndex',{0:restgeom,1:area,2:N('GeometryNodeInputIndex')},data_type='FLOAT',domain='FACE')
    m=write(m,'es_weight',a)
    a=attr('es_weight')
    m=write(m,AREA,acc(a,id))
    weight=div(a,mx(attr(AREA),1e-18))
    for key,source in ((BIND,attr(REST,'V')),(CTR,pos()),(NORMAL,norm())):
        val=acc(sc(source,weight),id,'V')
        m=write(m,key,unit(val) if key==NORMAL else val,'V')
    m=write(m,SMALL,lt(attr(AREA),mul(w,w,.181)),'B')
    return finish(m)

DEPTH='es_depth'
GATE='es_lift'
FINAL='es_final'
NRM='es_src_normal'
SMOOTH_NRM='es_src_corner'
def ease(x,a=0,b=1,c=0,d=1,title=''):
    return smooth(x,a,b,c,d,title,interp='SMOOTHERSTEP')
def point(m,k,x,kind='F',title=''):
    return write(m,k,x,kind,'POINT',title)
def travel():
    new('ES • 04   逐点揭离  /  Peel time',[('碎片','G'),('尺度','F'),('进度','F'),('推进','V'),('起点','V'),('球形','F'),('自动全程','B'),('偏移','F'),('波幅','F'),('频率','F'),('延迟','F'),('寿命','F'),('种子','I'),('姿态扫描','B'),('·时间遮罩','F'),('遮罩强度','F'),('过渡宽度','F'),('跟随','F'),('预热宽度','F')], [('分区','G'),('切面','F')])
    # Every copy of a shared edge has exactly the same station. Random variation
    # modulates the lifetime, never the moment an entire island starts moving.
    seed=I('种子');s=I('尺度')
    p=sw('V',I('姿态扫描'),attr(REST,'V'),pos())
    rel=minus(p,I('起点'))
    station=mix(I('球形'),dot(rel,I('推进')),length(rel))
    q=plus(sc(attr(REST,'V'),div(1,s)),rand(seed,626,-5,5,'V'))
    freq=I('频率')
    wave=mul(sub(noise(q,freq,1.35,.41),.5),I('波幅'),2.55)
    slow=mul(sub(noise(q,mul(freq,.515),1.25,.42),.5),I('延迟'),2.72)
    x=add(station,mul(add(wave,slow,mul(I('·时间遮罩'),I('遮罩强度'))),s))
    m=point(I('碎片'),'es_station',x,'F','连续切面  /  Before separation')
    st=stat(m,attr('es_station'))
    low=sub(st['Min'],mul(s,mx(.018,I('预热宽度'))))
    high=add(st['Max'],mul(s,I('寿命'),1.003))
    plane=add(sw('F',I('自动全程'),0,mix(I('进度'),low,high)),I('偏移'))
    m=point(m,DEPTH,div(sub(plane,attr('es_station')),s),'F','每个顶点离切面的有向距离')
    # Delay the root without letting the leading edge reverse at the handoff.
    # A common exit time is bounded by the last attached point plus a half life.
    dep=attr(DEPTH)
    piece=attr(ID,'I')
    bounds=N('GeometryNodeFieldMinAndMax',{0:dep,1:piece},None,'片根与片梢  /  Last & first contact',domain='POINT',data_type='FLOAT').outputs
    root= bounds[0]
    head= bounds[1]
    center=mix(.465,root,head)
    life=mul(I('寿命'),rand(piece,791,.83,1),sw('F',attr(SMALL,'B'),1,.865))
    remain=mx(sub(life,center),sub(mul(.56,life),root))
    def phase(d):
        return smooth(d,0,mx(.00001,add(remain,d)),0,1,interp='LINEAR')
    tc=phase(center)
    local=phase(dep)
    # The bending front retains free vertex times. Released vertices gradually
    # converge on the island clock, all reaching zero thickness at the same time.
    pull=mul(ease(mn(tc,local),.075,.84),I('跟随'))
    t=mix(pull,local,tc)
    gate=ease(dep,0,mn(I('过渡宽度'),mul(life,.48)),0,1,'根部黏着  /  Zero speed at contact')
    m=point(m,GATE,gate)
    m=point(m,AGE,t,'F','局部展开 → 整片漂移')
    m=point(m,FINAL,remain)
    return finish(m,plane)
def shell_line(c,radius,material,scale=None):
    circle=N('GeometryNodeCurvePrimitiveCircle',{0:5,'Radius':radius},mode='RADIUS')
    tube=N('GeometryNodeCurveToMesh',{0:c,1:circle,'Scale':scale,'Fill Caps':True})
    return mat(tube,material)
def skin():
    new('ES • 05   游走切线  /  Isoline',[('片层','G'),('尺度','F'),('切线','M'),('边线半径','F'),('切线倍率','F')])
    # Marching triangles in Geometry Nodes. Sort the corners of each crossed
    # triangle by signed depth to find the two exact zero-crossing points.
    d=attr(DEPTH);s=I('尺度')
    positive=face(gt(d,0),'F','POINT')
    crossing=both(gt(positive,0),lt(positive,1))
    strip=cut(I('片层'),inv(crossing))
    tri=N('GeometryNodeTriangulate',{0:strip},l='只三角化过切面的一圈')
    tri=cut(tri,inv(crossing))
    def corner(i):
        idx=N('GeometryNodeCornersOfFace',{0:N('GeometryNodeInputIndex'),1:d,2:i},l='按距离排序  /  '+str(i))
        vid=N('GeometryNodeVertexOfCorner',{0:idx})
        def get(v,kind):
            return N('GeometryNodeFieldAtIndex',{0:v,1:vid},domain='POINT',data_type=D[kind])
        return get(pos(),'V'),get(d,'F')
    pa,a=corner(0);pb,b=corner(1);pc,c=corner(2)
    def zero(p,x,q,y):
        return mix(div(x,sub(x,y)),p,q,'V')
    u=zero(pa,a,pc,c)
    v=sw('V',gt(b,0),zero(pb,b,pc,c),zero(pa,a,pb,b))
    tri=write(tri,'es_line_vec',minus(v,u),'V','FACE','零点 A → B')
    points=N('GeometryNodeMeshToPoints',{0:tri,2:u},mode='FACES')
    mesh=N('GeometryNodePointsToVertices',{0:points})
    edges=N('GeometryNodeExtrudeMesh',{0:mesh,2:attr('es_line_vec','V')},l='每个穿越三角面一条线段',mode='VERTICES')
    edges=N('GeometryNodeMergeByDistance',{0:edges,'Distance':mul(s,.00013)},l='缝合连续切线')
    crv=N('GeometryNodeMeshToCurve',{0:edges})
    crv=setpos(crv,blur(pos(),2))
    crv=N('GeometryNodeCurveSplineType',{0:crv},spline_type='CATMULL_ROM')
    crv=N('GeometryNodeSetSplineResolution',{0:crv,2:2})
    radius=mul(I('边线半径'),I('切线倍率'),s)
    result=shell_line(crv,radius,I('切线'))
    return finish(sw('G',gt(radius,0),None,result))

def trajectory():
    new('ES • 06   膨胀与流场  /  Advection',
        [('活动片','G'),('尺度','F'),('起点','V'),('飞向','V'),('放射','F'),('膨胀','F'),('航程','F'),('散射','F'),('涡旋','F'),('卷流','F'),('重力','V'),('逆风','F')])
    t=attr(AGE); id=attr(ID,'I'); c=attr(CTR,'V'); s=I('尺度')
    n=attr(NORMAL,'V')
    seed=unit(rand(id,42,-1,1,'V'))
    side=unit(cross(I('飞向'),seed))
    rad=safe(minus(c,I('起点')),n)
    f=safe(mix(I('放射'),I('飞向'),rad,'V'),n)
    spread=plus(sc(seed,.64),sc(side,.36))
    boost=mul(smooth(t,0,.50),sub(1,mul(.18,t)))
    # Shared tangential field. An outward pulse precedes axial acceleration.
    phase=add(rand(id,79,-1.6,1.6),mul(t,4.8))
    wobble=mul(I('卷流'),mathn('SINE',phase),smooth(t,0,.69))
    push=mul(I('膨胀'),boost,rand(id,35,.59,1.24))
    forward=mul(I('航程'),power(t,1.43),rand(id,31,.61,1.28),sw('F',attr(SMALL,'B'),1,1.18))
    travel=plus(sc(n,push),sc(f,sub(forward,mul(push,I('逆风')))),sc(spread,mul(I('散射'),power(t,1.25))),sc(side,wobble),sc(I('重力'),mul(t,t)))
    orb=minus(c,I('起点'))
    spin=mul(I('涡旋'),power(t,1.45))
    arc=minus(rot(orb,I('飞向'),spin),orb)
    drift=plus(arc,sc(rot(travel,I('飞向'),spin),s))
    m=point(I('活动片'),'es_drift',drift,'V')
    direction=unit(plus(f,sc(n,.30),sc(seed,.23),sc(side,mul(wobble,2.7)),sc(unit(cross(I('飞向'),orb)),mul(spin,.39))))
    return finish(point(m,'es_flow',direction,'V'))

def curl():
    new('ES • 07   起翘与收尖  /  Silk',[('片层','G'),('尺度','F'),('光顺','I'),('翻转','F'),('卷曲','F'),('拉伸','F'),('收尖','F'),('侵蚀','F'),('褶皱','F'),('过渡宽度','F'),('起翘','F'),('回勾','F'),('预鼓','F')])
    m=I('片层');s=I('尺度')
    id=attr(ID,'I');t=attr(AGE); ctr=attr(CTR,'V'); flow=attr('es_flow','V')
    normal=attr(NORMAL,'V');randv=unit(rand(id,355,-1,1,'V'))
    radius=mx(mathn('SQRT',attr(AREA)),mul(s,.0002))
    soften=ease(t,0,.215)
    start=mix(ease(t,0,.125),pos(),blur(pos(),I('光顺')),'V')
    rel=minus(start,ctr)
    hinge=safe(cross(plus(normal,sc(randv,.4)),flow),randv)
    spin=mul(I('翻转'),power(t,1.53),rand(id,69,-1,1),sw('F',attr(SMALL,'B'),1,1.63))
    rel=rot(rel,randv,spin)
    u=div(dot(rel,flow),radius)
    amp=mul(I('卷曲'),ease(t,.025,.67),rand(id,298,.60,1.22))
    bend=mul(amp,mn(1.29,mx(-1.29,u)))
    rel=rot(rel,hinge,bend)
    shrink=smooth(t,.15,1,1,0)
    tip=smooth(u,-.35,.55)
    taper=sub(1,mul(ease(t,.055,.62),tip,I('收尖')))
    stretch=mul(I('拉伸'),ease(t,.05,.78),rand(id,641,.62,1.32))
    radial=mul(shrink,taper)
    axial=mul(add(1,stretch),smooth(t,.50,1,1,0))
    stretchedRel=plus(sc(rel,radial),sc(flow,mul(dot(rel,flow),sub(axial,radial))))
    arc=mul(I('卷曲'),ease(t,.09,.84),u,rand(id,270,-.77,.77))
    stretchedRel=rot(stretchedRel,hinge,arc)
    flowpos=plus(ctr,attr('es_drift','V'),stretchedRel)
    undulate=minus(noise(sc(flowpos,div(1,s)),2.8,1,.43,True),.5)
    gust=sc(undulate,mul(radius,soften,shrink,I('褶皱'),2.45))
    ripple=sub(noise(sc(attr(REST,'V'),div(1,s)),9.4,1.2),.5)
    wrinkles=sc(normal,mul(ripple,I('褶皱'),radius,soften,shrink))
    target=plus(flowpos,wrinkles,gust)
    # A travelling strip of pressure and a cylindrical roll. At contact the
    # swept point has zero rotation, zero relative displacement and velocity.
    gate=attr(GATE)
    d=attr(DEPTH)
    width=I('过渡宽度')
    n=unit(attr(NRM,'V'))
    tipdir=minus(flow,sc(n,dot(flow,n)))
    pre=mul(I('预鼓'),ease(d,mul(width,-.82),mul(width,.18)),ease(d,mul(width,.18),mul(width,1.45),1,0))
    angle=mul(1.67,smooth(d,0,mul(width,1.20),0,1,interp='LINEAR'))
    amp=mul(I('起翘'),ease(t,.09,.55,1,0),ease(t,.7,.98,1,0))
    lip=mul(amp,sub(1,mathn('COSINE',angle)))
    tuck=mul(amp,sub(angle,mathn('SINE',angle)),neg(I('回勾')))
    delta=plus(sc(n,add(pre,lip)),sc(tipdir,tuck))
    seam=mul(ease(d,mul(width,-.33),0),ease(gate,0,.63,1,0),smooth(I('光顺'),0,2))
    dest=plus(mix(gate,pos(),target,'V'),sc(delta,s),sc(attr('es_soft_seam','V'),seam))
    m=setpos(m,dest)
    # A boundary-only curve fairing pass softens a grid stair without pulling
    # the entire moving surface off the input, or touching attached vertices.
    edge=face(lt(N('GeometryNodeInputMeshEdgeNeighbors'),2),'F','EDGE')
    rim=gt(edge,0)
    # Delete only interior edges and retain all input points in their original
    # order. Blurring the remaining wire follows the outer rim, not grid chords.
    wire=N('GeometryNodeDeleteGeometry',{0:m,1:gt(N('GeometryNodeInputMeshEdgeNeighbors'),1)},domain='EDGE',mode='EDGE_FACE',l='保留边界连线和全部顶点')
    boundary=N('GeometryNodeSampleIndex',{0:wire,1:blur(pos(),mn(I('光顺'),7)),2:N('GeometryNodeInputIndex')},domain='POINT',data_type='FLOAT_VECTOR',l='独立沿缝线光顺')
    relax=mul(ease(d,0,mul(width,.30)),rim,.965)
    m=setpos(m,mix(relax,pos(),boundary,'V'))
    # Gently distribute the edge displacement into one ring of neighbours.
    m=setpos(m,mix(mul(gate,.34,smooth(I('光顺'),0,2)),pos(),blur(pos(),1),'V'))
    # Preserve hard normals on the anchored region. Blend into the bent
    # sheets only behind the front, where the edges actually open.
    m=N('GeometryNodeSetShadeSmooth',{0:m,1:gt(gate,.025)},domain='FACE')
    sharp=unit(mix(ease(d,0,mul(width,.74)),attr(SMOOTH_NRM,'V'),norm(),'V'))
    m=N('GeometryNodeSetMeshNormal',{0:m,1:sharp},l='未揭离处保留原法线',domain='CORNER',mode='FREE')
    burn=mul(smooth(t,.64,1),I('侵蚀'))
    bite=noise(sc(attr(REST,'V'),div(1,s)),16,1.1)
    m=cut(m,both(gt(gate,.95),lt(bite,burn)))
    return finish(m)
def shell():
    new('ES • 08   薄壳与渐亮边线  /  Film',[('片层','G'),('尺度','F'),('保留原材质','B'),('大片','M'),('小片','M'),('内衬','M'),('断面','M'),('辉丝','M'),('厚度','F'),('边线半径','F'),('断续','F'),('边线频率','F'),('预热宽度','F'),('灼痕','M')],[('完整','G'),('薄片','G')])
    m=I('片层');s=I('尺度')
    t=attr(AGE);d=attr(DEPTH);gate=attr(GATE)
    hot=both(gt(d,neg(I('预热宽度'))),lt(d,0))
    heat=ease(d,neg(mx(I('预热宽度'),.00001)),0)
    outer=mat(point(m,'es_warm',heat),I('灼痕'),hot)
    out=gt(d,0)
    outer=sw('G',I('保留原材质'),mat(outer,I('大片'),out),outer)
    outer=mat(outer,I('小片'),both(out,attr(SMALL,'B')))
    # The inside of the film is continuous. Starting the back at a row of
    # existing faces would leave a stair-stepped border visible through holes.
    k=mul(mix(gate,.046,1),smooth(t,.35,1,1,0),mix(gate,1,sw('F',attr(SMALL,'B'),1,.68)))
    thick=mul(s,I('厚度'),k)
    ex=N('GeometryNodeExtrudeMesh',{0:m,'Offset Scale':neg(thick),'Individual':False},None,'沿波前逐点展厚',mode='FACES').outputs
    lining=mat(ex[0],I('内衬'))
    lining=mat(lining,I('断面'),ex['Side'])
    lining=cut(lining,both(ex['Side'],lt(gate,.008)))
    lining=N('GeometryNodeFlipFaces',{0:lining})
    boundary=lt(N('GeometryNodeInputMeshEdgeNeighbors'),2)
    q=sc(attr(REST,'V'),div(1,s))
    pattern=noise(q,I('边线频率'),1.7)
    edge=both(boundary,gt(pattern,I('断续')))
    curve=N('GeometryNodeMeshToCurve',{0:m,1:edge})
    curve=setpos(curve,blur(pos(),2))
    width=mul(gate,smooth(t,.47,.995,1,0),smooth(pattern,.25,.76,.21,1.50))
    tube=shell_line(curve,mul(I('边线半径'),s),I('辉丝'),width)
    tube=cut(tube,lt(attr(GATE),.001))
    return finish(join(outer,sw('G',gt(I('厚度'),0),None,lining),sw('G',gt(I('边线半径'),0),None,tube)),outer)

def motes():
    new('ES • 09   火星与微片  /  Ejecta',[('分区','G'),('尺度','F'),('起点','V'),('飞向','V'),('放射','F'),('粒子密度','F'),('微片比例','F'),('粒径','F'),('弹射','F'),('散射','F'),('航程','F'),('卷流','F'),('涡旋','F'),('重力','V'),('种子','I'),('微片','M'),('星尘','M'),('火线','M'),('火线比例','F'),('拖长','F')])
    s=I('尺度')
    m=write(I('分区'),'es_live',pos(),'V','POINT')
    m=setpos(m,attr(REST,'V'))
    points=N('GeometryNodeDistributePointsOnFaces',{0:m,'Density':div(I('粒子密度'),mul(s,s)),'Seed':I('种子')},distribute_method='RANDOM')
    i=N('GeometryNodeInputID')
    age=div(sub(mul(attr(AGE),smooth(attr(GATE),0,.66)),rand(i,486,0,.24)),rand(i,886,.32,.725))
    points=write(points,'es_life',age,'F','POINT')
    t=attr('es_life')
    points=cut(points,inv(both(gt(t,0),lt(t,1))),'POINT')
    src=attr('es_live','V')
    n=attr(NORMAL,'V')
    ray=unit(rand(i,622,-1,1,'V'))
    f=unit(mix(I('放射'),I('飞向'),unit(minus(src,I('起点'))),'V'))
    side=unit(cross(f,ray))
    sway=mul(mathn('SINE',add(rand(i,256,0,6.28),mul(t,5.7))),I('卷流'),t)
    v=plus(sc(ray,mul(I('散射'),1.92)),sc(n,rand(i,910,.08,.31)),sc(f,mul(I('航程'),rand(i,234,.42,1.25))))
    orb=minus(src,I('起点'))
    spin=mul(I('涡旋'),power(t,1.4))
    offset=plus(sc(v,t),sc(I('重力'),mul(t,t)),sc(side,sway))
    dest=plus(I('起点'),rot(plus(orb,sc(offset,mul(I('弹射'),s))),I('飞向'),spin))
    points=setpos(points,dest)
    radius=mul(I('粒径'),s,rand(i,432,.26,1.36),smooth(t,0,.13),smooth(t,.25,1,1,0))
    choice=rand(i,324)
    chip=lt(choice,I('微片比例'))
    streak=both(inv(chip),lt(rand(i,732),I('火线比例')))
    grain=N('GeometryNodeMeshIcoSphere',{'Radius':1,'Subdivisions':1})
    wedge=N('GeometryNodeMeshCone',{'Vertices':3,'Radius Top':.12,'Radius Bottom':1,'Depth':1.8},fill_type='NGON')
    axes=N('FunctionNodeAlignRotationToVector',{'Vector':rot(v,I('飞向'),spin)},axis='Z')
    twist=N('FunctionNodeEulerToRotation',{0:plus(rand(i,727,-3,3,'V'),sc(ray,mul(7,t)))})
    def instance(sel,template,rotat,scale,material):
        unitmesh=mat(template,material)
        return N('GeometryNodeInstanceOnPoints',{0:points,1:sel,2:unitmesh,'Rotation':rotat,'Scale':sc(scale,radius)})
    pieces=instance(chip,wedge,twist,(2.8,.39,4.2),I('微片'))
    grains=instance(both(inv(chip),inv(streak)),grain,axes,(.78,.78,1.32),I('星尘'))
    sparks=instance(streak,grain,axes,vec(.48,.48,mul(I('拖长'),rand(i,372,.45,1.4))),I('火线'))
    allpoints=N('GeometryNodeRealizeInstances',{0:join(pieces,grains,sparks)})
    return finish(sw('G',gt(I('粒子密度'),0),None,allpoints))

def recorded():
    new('ES • 04b   离体姿态  /  Release',[('分区','G'),('离体记录','O'),('锁定离体','B')])
    m=I('分区')
    cache=N('GeometryNodeObjectInfo',{0:I('离体记录')},'Geometry','离体时刻  /  World',transform_space='RELATIVE')
    n=N('GeometryNodeAttributeDomainSize',{0:cache},0)
    count=N('GeometryNodeAttributeDomainSize',{0:m},0)
    ok=both(I('锁定离体'),lt(ab(sub(n,count)),.1))
    p=N('GeometryNodeSampleIndex',{0:cache,1:pos(),2:N('GeometryNodeInputIndex')},domain='POINT',data_type='FLOAT_VECTOR')
    glue=ease(attr(DEPTH),0,.068)
    release=setpos(m,mix(glue,pos(),p,'V'))
    weight=div(attr('es_weight'),mx(attr(AREA),1e-18))
    id=attr(ID,'I')
    c=acc(sc(pos(),weight),id,'V')
    no=unit(acc(sc(norm(),weight),id,'V'))
    release=write(release,CTR,c,'V')
    release=write(release,NORMAL,no,'V')
    return finish(sw('G',ok,m,release,'缺省或点数不符时直通'))


