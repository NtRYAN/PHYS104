"""Blender 4.x: blender -b -P blender_scene.py -a
Open this script from disk in the Text Editor or use -P. Creates a new scene."""
import bpy as B, math as m, os,json,random
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent
D=json.loads((P/'simulation_data.json').read_text())
S=B.data.scenes.new('RLC | Rayan')
B.context.window.scene=S
S.render.engine='CYCLES'
S.cycles.samples=64
S.cycles.use_denoising=True
S.render.fps=D['fps']; S.frame_start=1; S.frame_end=len(D['frames'])
S.render.resolution_x=1600;S.render.resolution_y=900;S.render.resolution_percentage=100
S.render.film_transparent=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
S.render.filepath=str(P/'frames'/'circuit_')
S.view_layers[0].use_pass_emit=True;S.view_layers[0].use_pass_z=True
S.unit_settings.scale_length=.01
S.world=B.data.worlds.new('Softbox environment');S.world.use_nodes=True
nodes=S.world.node_tree.nodes
# Linear floating-point studio panorama, optional replacement with studio.hdr
if (P/'studio.hdr').exists():img=B.data.images.load(str(P/'studio.hdr'))
else:
    img=B.data.images.new('Studio HDR',256,128,float_buffer=True)
    pixels=[]
    for j in range(128):
        for i in range(256):
            q=.16+4*m.exp(-((i-55)/23)**4-((j-89)/17)**4)+2*m.exp(-((i-182)/35)**4-((j-75)/12)**4)
            pixels.extend((q*.86,q*.93,q,1))
    img.pixels[:]=pixels;img.pack()
env=nodes.new('ShaderNodeTexEnvironment');env.image=img
S.world.node_tree.links.new(env.outputs[0],nodes.get('Background').inputs[0])
def mat(name,col,metal=0,rough=.36):
    a=B.data.materials.new(name);a.use_nodes=True
    b=a.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*col,1)
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    return a
def socket(a,name):return a.node_tree.nodes.get('Principled BSDF').inputs[name]
white=mat('ABS',(.78,.79,.81),0,.53)
n=white.node_tree.nodes;noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=430
bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.012
white.node_tree.links.new(noise.outputs[0],bump.inputs['Height']);white.node_tree.links.new(bump.outputs[0],socket(white,'Normal'))
black=mat('Graphite',(.009,.012,.021));silver=mat('Nickel',(.64,.68,.72),.93,.19)
cu=mat('Enamel copper',(.76,.215,.05),.82,.23);red=mat('Red',(.68,.014,.019))
blue=mat('Indigo',(.025,.08,.31));gold=mat('Gold',(.82,.48,.08),.75)
tan=mat('Ceramic',(.78,.53,.28));brown=mat('Brown',(.19,.047,.015))
violet=mat('Violet',(.29,.04,.58));yellow=mat('Yellow',(.92,.7,.01))
glass=mat('LED lens',(.92,.085,.016),0,.16)
socket(glass,'Transmission Weight').default_value=.86;socket(glass,'IOR').default_value=1.49
socket(glass,'Emission Color').default_value=(1,.048,.002,1)
def finish(o,a,bevel=0):
    o.data.materials.append(a)
    if bevel:
        b=o.modifiers.new('Edge radius','BEVEL');b.width=bevel;b.segments=4
        o.modifiers.new('Normals','WEIGHTED_NORMAL')
    return o
def box(x,y,z,w,d,h,a,b=.012):
    B.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=B.context.object
    o.dimensions=(w,d,h);B.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,a,b)
def rod(start,end,r,a,b=.009):
    v=V(end)-V(start)
    B.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=v.length,location=V(start)+v/2)
    o=B.context.object;o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    return finish(o,a,b)
def wire(points,r,a,kind='BEZIER'):
    c=B.data.curves.new('Lead','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4
    sp=c.splines.new(kind);pts=sp.bezier_points if kind=='BEZIER' else sp.points
    pts.add(len(points)-1)
    for p,v in zip(pts,points):
        if kind=='BEZIER':
            p.co=v;p.handle_left_type=p.handle_right_type='AUTO'
        else:p.co=(*v,1)
    obj=B.data.objects.new('Lead',c);S.collection.objects.link(obj)
    return finish(obj,a)
def sphere(pos,r,a):
    B.ops.mesh.primitive_uv_sphere_add(radius=r,location=pos);o=B.context.object
    for face in o.data.polygons:face.use_smooth=True
    return finish(o,a)
def label(text,x,y,z,size=.12,a=black):
    c=B.data.curves.new('Silkscreen','FONT');c.body=text;c.size=size;c.align_x='CENTER';c.align_y='CENTER'
    o=B.data.objects.new(text,c);S.collection.objects.link(o);o.location=(x,y,z);finish(o,a)
box(0,0,-.34,11.9,5.4,.53,white,.1)
for sign in [-1,1]:
    box(0,sign*.93,-.12,11.85,1.58,.24,white,.045)
    box(0,sign*2.2,-.12,11.85,.84,.24,white,.05)
    for off,a in [(.33,red),(-.33,blue)]:box(0,sign*2.2+off,.004,11.3,.023,.008,a,0)
# Recessed square sockets, one mesh
verts=[];faces=[]
for i in range(-19,20):
    for y in [.3,.6,.9,1.2,1.5,2.05,2.35]:
        for sign in [-1,1]:
            if y>2 and i%6==3:continue
            x=i*.3;k=len(verts)
            for w,z in [(.079,.003),(.052,.009)]:
                for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]:verts.append((x+dx*w,sign*y+dy*w,z))
            for j in range(4):faces.append((k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j))
            faces.append((k+4,k+5,k+6,k+7))
    if (i+20)%5==0:label(str(i+20),i*.3,-1.65,.01)
mesh=B.data.meshes.new('Contacts');mesh.from_pydata(verts,[],faces)
o=B.data.objects.new('Contact strips',mesh);S.collection.objects.link(o);finish(o,black)
for x in [-5.65,5.65]:
    label('+',x,2.35,.02,.2,red);label('−',x,2.05,.02,.2,blue)
def axial(x1,x2,y,z):
    wire([(x1,y,0),(x1,y,z*.74),(x1+.12,y,z),(x2-.12,y,z),(x2,y,z*.74),(x2,y,0)],.034,silver)
axial(-5.1,-3,.9,.42)
rod((-4.64,.9,.42),(-3.46,.9,.42),.18,black,.03)
rod((-3.72,.9,.42),(-3.59,.9,.42),.182,silver)
# Ferrite core, enamel winding
rod((-2.63,.9,.64),(-.36,.9,.64),.31,black)
wire([(-3,.9,0),(-3,.9,.65),(-2.53,1.31,.64)],.05,cu)
wire([(-2.53+2.06*i/900,.9+.41*m.cos(i*m.tau/50),.64+.41*m.sin(i*m.tau/50)) for i in range(901)],.051,cu,'POLY')
wire([(-.47,1.31,.64),(0,.9,.65),(0,.9,0)],.05,cu)
# Capacitor with negative stripe, one lead to the common return
for x in [0,.9]:rod((x,1.5,0),(x,1.5,.49),.034,silver)
rod((.45,1.5,.23),(.45,1.5,1.94),.59,blue,.06)
rod((.45,1.5,1.94),(.45,1.5,1.97),.52,silver)
for angle in [-.7,.7]:
    v=V((m.cos(angle),m.sin(angle),0))*.41;center=V((.45,1.5,1.974))
    rod(center-v,center+v,.008,black,0)
box(.86,1.08,1.08,.18,.023,1.55,white).rotation_euler.z=.78
axial(0,3,.3,.44)
rod((.59,.3,.44),(2.41,.3,.44),.248,tan,.09)
for x in [.85,2.15]:rod((x-.23,.3,.44),(x+.23,.3,.44),.29,tan,.09)
bands={150:(brown,mat('Green',(.01,.34,.04))),220:(red,red),330:(mat('Orange',(.99,.22,.01)),)*2,470:(yellow,violet)}
for x,r,a in zip([.91,1.28,1.58,2.13],[.292,.25,.25,.292],[*bands[D['params']['ohms']],brown,gold]):
    rod((x-.053,.3,.44),(x+.053,.3,.44),r,a,.003)
for x in [3,3.6]:rod((x,.9,0),(x,.9,.96),.034,silver)
rod((3.3,.9,.6),(3.3,.9,1.12),.346,glass)
rod((3.3,.9,.58),(3.3,.9,.69),.399,glass)
sphere((3.3,.9,1.12),.346,glass)
for x in [.9,3.6]:
    wire([(x,.6,0),(x,.57,.31),(x-.64 if x==.9 else x+.38,-.28,1.25),(x,-1.7,.4),(x,-2.05,0)],.048,black)
# Supply leads
wire([(-5.1,.6,0),(-5.1,.4,.5),(-5.45,-1,.85),(-6,-1.6,.6),(-8,-1.1,.1)],.083,red)
wire([(-4.8,-2.05,0),(-4.8,-2,.33),(-6,-2.15,.5),(-8,-1.5,.12)],.083,black)
for pos,vec,a in [((0,1.2,0),(-.6,.85,.48),red),((4.2,-2.05,0),(.94,.18,.56),black)]:
    pt=V(pos);dv=V(vec).normalized()
    for l,h,r,material in [(0,.77,.042,silver),(.77,1.35,.108,a),(1.35,1.49,.245,a),(1.49,3.5,.175,a),(3.5,3.82,.097,black)]:
        rod(pt+l*dv,pt+h*dv,r,material)
    tip=pt+3.82*dv
    wire([tip,tip+dv*.6,tip+dv+V((0,-.2,-.5)),tip+dv*2+V((0,-1,-1.4)),tip+dv*3+V(((-5 if a==red else 1),3,-1))],.065,a)
def light(name,loc,power,size,color=(1,1,1),kind='AREA'):
    a=B.data.lights.new(name,kind);a.energy=power;a.color=color
    if kind=='AREA':a.shape='DISK';a.size=size
    else:a.shadow_soft_size=size
    o=B.data.objects.new(name,a);S.collection.objects.link(o);o.location=loc
    o.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler();return a
light('Key',(-4,-5,9),750,5)
light('Fill',(5,-1,5),300,4,(.74,.81,1))
light('Rim',(1,6,5),660,4,(1,.86,.75))
lamp=light('LED',(3.3,.9,1.5),0,.32,(1,.038,.001),'POINT')
cam=B.data.cameras.new('Macro');o=B.data.objects.new('Camera',cam);S.collection.objects.link(o)
S.camera=o;o.location=(4,-16,14);target=V((0,0,.5))
o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
cam.lens=52;cam.dof.use_dof=True;cam.dof.focus_distance=(target-o.location).length;cam.dof.aperture_fstop=1.1
B.context.view_layer.update()
def uv(pt):
    p=world_to_camera_view(S,o,V(pt));return [p.x,1-p.y]
(P/'anchors.json').write_text(json.dumps({k:uv(v) for k,v in dict(led=(3.3,.9,1.14),R=(1.5,.3,.44),start=(0,.3,.44),end=(3,.3,.44),diode=(-4.1,.9,.42),coil=(-1.5,.9,.64),C=(.45,1.5,1.62)).items()}))
def key(a,name,value,f):
    setattr(a,name,value);a.keyframe_insert(data_path=name,frame=f)
def scorch(tan,frames):
    tree=tan.node_tree
    grain=tree.nodes.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value=42
    grain.inputs['Detail'].default_value=4
    ash=tree.nodes.new('ShaderNodeBump')
    ash.inputs['Distance'].default_value=.024
    bsdf=tree.nodes.get('Principled BSDF')
    tree.links.new(grain.outputs[0],ash.inputs['Height'])
    tree.links.new(ash.outputs[0],bsdf.inputs['Normal'])
    for v in frames:
        for node,name,base,factor in [(ash,'Strength',0,.68),(bsdf,'Roughness',.36,.53)]:
            inp=node.inputs[name]
            inp.default_value=base+factor*v['char']
            inp.keyframe_insert(data_path='default_value',frame=v['frame'])
scorch(tan,D['frames'])
for v in D['frames']:
    f=v['frame'];q=v['char'];g=v['glow']
    key(socket(glass,'Emission Strength'),'default_value',g*12,f)
    key(lamp,'energy',g*16,f)
    key(socket(tan,'Base Color'),'default_value',tuple(x*(1-q)+.013*q for x in (.78,.53,.28))+(1,),f)
if 'smoke' in D['events']:
    fog=B.data.materials.new('Vapour');fog.use_nodes=True
    tree=fog.node_tree;tree.nodes.remove(tree.nodes.get('Principled BSDF'))
    volume=tree.nodes.new('ShaderNodeVolumePrincipled');volume.inputs['Density'].default_value=.53
    tree.links.new(volume.outputs[0],tree.nodes.get('Material Output').inputs['Volume'])
    rng=random.Random(104)
    for j in range(32):
        t=D['events']['smoke']+.043*j
        if t>D['events'].get('open',99)+.5:break
        start=m.ceil(t*D['fps'])+1
        puff=sphere((1.5,.3,.69),1,fog)
        for age,r in [(-1,.0001),(0,.032),(12,.098),(32,.19),(52,.24),(78,.0001)]:
            key(puff,'scale',(r,r,r*1.52),start+age)
            key(puff,'location',(1.5+.17*m.sin(j*.41+age*.12)+.003*age,.3+rng.uniform(-.09,.09),.69+age*.043),start+age)
S.frame_set(1)

if os.getenv('RLC_SAVE'):B.ops.wm.save_as_mainfile(filepath=str(P/'circuit.blend'))
if os.getenv('RLC_PREVIEW'):
    S.cycles.samples=int(os.getenv('RLC_SAMPLES','6'));S.render.resolution_percentage=65
    for f in map(int,os.environ['RLC_PREVIEW'].split(',')):
        S.frame_set(f);S.render.filepath=str(P/('view%d.png'%f))
        B.ops.render.render(write_still=True,scene=S.name)
