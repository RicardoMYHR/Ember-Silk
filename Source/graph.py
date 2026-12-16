"""Small node-building helpers. Run inside Blender 5.3, no third party modules."""
import bpy as b
from mathutils import Vector
from collections import defaultdict
from math import pi
K={'G':'NodeSocketGeometry','V':'NodeSocketVector','F':'NodeSocketFloat','I':'NodeSocketInt','B':'NodeSocketBool','M':'NodeSocketMaterial','O':'NodeSocketObject','R':'NodeSocketRotation'}
D={'G':'GEOMETRY','V':'FLOAT_VECTOR','F':'FLOAT','I':'INT','B':'BOOLEAN','M':'MATERIAL','R':'ROTATION'}
CLR=[(.16,.29,.42),(.36,.19,.15),(.12,.32,.28),(.32,.16,.30),(.36,.24,.09)]
def sock(g,key,kind,out=False,parent=None,default=None,lo=None,hi=None,info=''):
    s=g.interface.new_socket(name=key,in_out='OUTPUT' if out else 'INPUT',socket_type=K[kind],parent=parent)
    if not out and kind not in ('G','O','M','R'): s.force_non_field=True
    if default is not None:s.default_value=default
    if lo is not None:s.min_value=lo
    if hi is not None:s.max_value=hi
    s.description=info
    return s
def new(title,ins,outs=(('Mesh','G'),)):
    global g,gi,go
    g=b.data.node_groups.new(title,'GeometryNodeTree')
    g.color_tag='GEOMETRY'
    for key,k in outs:sock(g,key,k,True)
    for key,k in ins:
        s=sock(g,key,k)
        if key.startswith('·') and k not in ('G','O','M'):s.force_non_field=False
    gi=node('NodeGroupInput')
    go=node('NodeGroupOutput')
    return g
def node(t,title='',**props):
    n=g.nodes.new(t)
    if title:n.label=title
    for k,v in props.items():setattr(n,k,v)
    n.width=185
    if t in ('ShaderNodeMath','ShaderNodeVectorMath','FunctionNodeBooleanMath','FunctionNodeIntegerMath'):
        n.width=160
        if not title:n.hide=True
    if t=='NodeGroupOutput':n.width=210
    return n
def link(v,s):
    if v is None:return
    if isinstance(v,b.types.NodeSocket):g.links.new(v,s)
    elif s.type=='VECTOR' and isinstance(v,(float,int)):s.default_value=(v,)*3
    else:s.default_value=v
def plug(n,d):
    for k,v in d.items():link(v,n.inputs[k])
    return n
def N(t,d={},o=0,l='',**kw):
    n=plug(node(t,l,**kw),d)
    return n.outputs[o] if o!=None else n
def I(key):return gi.outputs[key]
def call(group,inputs,title='',color=0):
    n=node('GeometryNodeGroup',title,node_tree=group)
    n.width=245;n.use_custom_color=True;n.color=CLR[color%len(CLR)]
    return plug(n,inputs).outputs
def finish(*outputs):
    for i,v in enumerate(outputs):link(v,go.inputs[i])
    # Place a local input node beside each consumer. Hide unrelated sockets.
    by=defaultdict(list)
    for l in list(g.links):
        if l.from_node==gi:by[l.to_node].append((l.from_socket.name,l.to_socket))
    for dest,pairs in by.items():
        src=node('NodeGroupInput')
        used=set()
        for k,s in pairs:link(src.outputs[k],s);used.add(k)
        for so in src.outputs:so.hide=so.name not in used
        src.width=204
    g.nodes.remove(gi)
    edges=defaultdict(list)
    for l in g.links:edges[l.from_node].append(l.to_node)
    depth={}
    def stage(n):
        if n not in depth:depth[n]=max((stage(d)+1 for d in edges[n]),default=0)
        return depth[n]
    layers=defaultdict(list)
    for n in g.nodes:layers[stage(n)].append(n)
    def h(n):
        if n.hide:return 92
        if n.type=='GROUP_INPUT':return 116+29*sum(1 for s in n.outputs if not s.hide)
        return 176+sum(74 if s.type in ('VECTOR','ROTATION') and not s.is_linked else 29 for s in n.inputs if s.enabled and not s.hide)+28*sum(s.enabled and not s.hide for s in n.outputs)+(150 if n.type.startswith('TEX_') else 0)
    coords={}
    for col in sorted(layers):
        def ideal(n):return sum(coords[d] for d in edges[n])/max(1,len(edges[n]))
        ns=sorted(layers[col],key=ideal,reverse=True)
        total=sum(h(n) for n in ns)
        y=total*.5
        for n in ns:
            coords[n]=y-h(n)*.5;n.location=(-col*(343 if g.is_modifier else 295),y)
            n.select=False;y-=h(n)
    g.nodes.active=go
    return g
def mathn(op,x,y=None,z=None,l=''):return N('ShaderNodeMath',{0:x,1:y,2:z},0,l,operation=op)
def add(*args):
    x=args[0]
    for v in args[1:]:x=mathn('ADD',x,v)
    return x
def mul(*args):
    x=args[0]
    for v in args[1:]:x=mathn('MULTIPLY',x,v)
    return x
def sub(x,y):return mathn('SUBTRACT',x,y)
def div(x,y):return mathn('DIVIDE',x,y)
def power(x,y):return mathn('POWER',x,y)
def mx(x,y):return mathn('MAXIMUM',x,y)
def mn(x,y):return mathn('MINIMUM',x,y)
def lt(x,y):return mathn('LESS_THAN',x,y)
def gt(x,y):return mathn('GREATER_THAN',x,y)
def neg(x):return sub(0,x)
def ab(x):return mathn('ABSOLUTE',x)
def both(x,y):return N('FunctionNodeBooleanMath',{0:x,1:y},operation='AND')
def inv(x):return N('FunctionNodeBooleanMath',{0:x},operation='NOT')
def vmath(op,x,y=None,z=None,l=''):return N('ShaderNodeVectorMath',{0:x,1:y,3:z},1 if op in ('LENGTH','DOT_PRODUCT','DISTANCE') else 0,l,operation=op)
def plus(*args):
    x=args[0]
    for a in args[1:]:x=vmath('ADD',x,a)
    return x
def minus(x,y):return vmath('SUBTRACT',x,y)
def sc(x,a):return vmath('SCALE',x,None,a)
def unit(x):return vmath('NORMALIZE',x)
def length(x):return vmath('LENGTH',x)
def dot(x,y):return vmath('DOT_PRODUCT',x,y)
def cross(x,y):return vmath('CROSS_PRODUCT',x,y)
def vec(x,y,z):return N('ShaderNodeCombineXYZ',{0:x,1:y,2:z})
def rot(v,axis,ang):return N('ShaderNodeVectorRotate',{0:v,2:axis,3:ang},rotation_type='AXIS_ANGLE')
def sw(k,test,a,c,l=''):return N('GeometryNodeSwitch',{0:test,1:a,2:c},0,l,input_type='VECTOR' if k=='V' else D[k])
def smooth(val,a=0,b=1,c=0,d=1,l='',interp='SMOOTHSTEP'):
    return N('ShaderNodeMapRange',{0:val,1:a,2:b,3:c,4:d},0,l,interpolation_type=interp,clamp=True)
def mix(t,a,c,kind='F'):
    ind=2 if kind=='F' else 4
    return N('ShaderNodeMix',{0:t,ind:a,ind+1:c},0 if kind=='F' else 1,data_type='FLOAT' if kind=='F' else 'VECTOR')
def attr(key,k='F'):return N('GeometryNodeInputNamedAttribute',{0:key},0,key,data_type=D[k])
def write(mesh,key,v,k='F',dom='FACE',title=''):
    return N('GeometryNodeStoreNamedAttribute',{0:mesh,2:key,3:v},0,title or key,domain=dom,data_type=D[k])
def stat(mesh,x,k='F',dom='POINT'):
    return N('GeometryNodeAttributeStatistic',{0:mesh,2:x},None,'',data_type=D[k],domain=dom).outputs
def setpos(mesh,v,offset=False):return N('GeometryNodeSetPosition',{0:mesh,3 if offset else 2:v})
def pos():return N('GeometryNodeInputPosition')
def norm():return N('GeometryNodeInputNormal')
def noise(p,f=1,d=2,r=.55,color=False):return N('ShaderNodeTexNoise',{0:p,2:f,3:d,4:r},1 if color else 0,noise_dimensions='3D')
def rand(id,seed,a=0,b=1,k='F'):
    return N('FunctionNodeRandomValue',{'Min':a,'Max':b,'ID':id,'Seed':seed},data_type=D[k])
def join(*args):
    n=node('GeometryNodeJoinGeometry')
    for a in reversed(args):link(a,n.inputs[0])
    return n.outputs[0]
def mat(mesh,m,sel=None):return N('GeometryNodeSetMaterial',{0:mesh,1:sel,2:m})
def cut(mesh,sel,dom='FACE'):
    return N('GeometryNodeDeleteGeometry',{0:mesh,1:sel},domain=dom,mode='ALL')
def blur(v,it=2,k='V',w=1):return N('GeometryNodeBlurAttribute',{0:v,1:it,2:w},data_type=D[k])
def acc(x,id,k='F',dom='FACE'):return N('GeometryNodeAccumulateField',{0:x,1:id},2,domain=dom,data_type=D[k])
def face(x,k='F',dom='FACE'):return N('GeometryNodeFieldOnDomain',{0:x},domain=dom,data_type=D[k])
def totalmax(v):
    s=N('ShaderNodeSeparateXYZ',{0:v},None).outputs
    return mx(mx(s[0],s[1]),s[2])
def safe(v,fall):return sw('V',lt(length(v),.0001),unit(v),fall)

