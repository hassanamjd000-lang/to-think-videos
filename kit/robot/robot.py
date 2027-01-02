# Original channel robot "Fakkour" - Blender Cycles. robot.py OUTDIR F0 F1 STEP W SAMPLES | robot.py still T out.png
import bpy,math,sys,os,json,numpy as np
from mathutils import Vector
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import anim
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;col=S.collection;R=math.radians
lin=lambda h:[((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5)]
def mat(n,c,rough=.3,metal=0,coat=.6,em=0,ec=None,sss=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');q=b.inputs;q['Base Color'].default_value=(*lin(c),1);q['Roughness'].default_value=rough;q['Metallic'].default_value=metal;q['Coat Weight'].default_value=coat;q['Coat Roughness'].default_value=.05
    if em:q['Emission Color'].default_value=(*lin(ec or c),1);q['Emission Strength'].default_value=em
    if sss:q['Subsurface Weight'].default_value=sss;q['Subsurface Radius'].default_value=(.3,.2,.35);q['Subsurface Scale'].default_value=.15
    return m
WH=mat('shell','#ffffff',.22,0,.9,.05,'#ffffff');VI=mat('violet','#8a2bff',.22,0,1);MG=mat('mag','#ff3fc4',.25,0,1);DK=mat('dark','#140a33',.3,0,.8);GD=mat('gold','#ffc62e',.2,.25,.9,.25,'#ffa010');NE=mat('neon','#22d8ff',.4,0,0,2.2);NM=mat('neonm','#ff36dc',.4,0,0,2.2);QM=mat('qm','#ffc928',.2,.2,1,1.2,'#ffae00')
def emp(p=None):o=bpy.data.objects.new('e',None);col.objects.link(o);o.parent=p;return o
def own(o,m,p):o.data.materials.append(m);o.parent=p;return o
def sq(c,r,n,m,p):  # rounded superellipsoid; coordinates x right, y toward camera, z up
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=80);o=bpy.context.object
    for v in o.data.vertices:
        a=[abs(t)**n for t in v.co];k=sum(a)**(-1/n);v.co=(v.co.x*k*r[0],v.co.y*k*r[1],v.co.z*k*r[2])
    o.location=(c[0],-c[1],c[2]);o.data.shade_smooth();return own(o,m,p)
def cyl(c,r,d,m,p,rot=(0,0,0),bev=.06):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=d,location=(c[0],-c[1],c[2]),rotation=rot);o=bpy.context.object;q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=8;o.data.shade_smooth();return own(o,m,p)
def tor(c,A,r,m,p,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=120,minor_segments=24,major_radius=A,minor_radius=r,location=(c[0],-c[1],c[2]),rotation=rot);o=bpy.context.object;o.data.shade_smooth();return own(o,m,p)
def tube(pts,w,m,p):
    cu=bpy.data.curves.new('c','CURVE');cu.dimensions='3D';cu.bevel_depth=w;cu.bevel_resolution=8;cu.resolution_u=24;s=cu.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
    for q,a in zip(s.bezier_points,pts):q.co=(a[0],-a[1],a[2]);q.handle_left_type=q.handle_right_type='AUTO'
    o=bpy.data.objects.new('t',cu);col.objects.link(o);own(o,m,p)
    for a in(pts[0],pts[-1]):sq(a,(w,)*3,2,m,p)
ROOT=emp();HEAD=emp(ROOT);HEAD.location=(0,0,.25);Y=(0,R(90),0)
sq((0,0,0),(1.27,.98,1.0),2.7,WH,HEAD)
sq((0,.60,-.02),(1.09,.44,.80),3.0,VI,HEAD)
SC=mat('screen','#0d0530',.16,0,.12);next(x for x in SC.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=.12
sc=sq((0,.66,-.02),(1.0,.42,.715),3.0,SC,HEAD)
FW,FH=800,576;img=bpy.data.images.new('face',FW,FH,float_buffer=False);img.colorspace_settings.name='sRGB'
uv=sc.data.uv_layers.active.data if sc.data.uv_layers else sc.data.uv_layers.new().data
for l in sc.data.loops:v=sc.data.vertices[l.vertex_index].co;uv[l.index].uv=(v.x/2+.5,v.z/1.44+.5)
nt=SC.node_tree;b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED');t=nt.nodes.new('ShaderNodeTexImage');t.image=img;t_node=t;t.extension='EXTEND';nt.links.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.25
sq((0,-.05,.93),(.46,.5,.13),2.4,VI,HEAD)
for e in(-1,1):
    cyl((e*1.24,-.02,-.02),.47,.3,VI,HEAD,Y,.1);tor((e*1.38,-.02,-.02),.36,.04,NE,HEAD,Y);cyl((e*1.42,-.02,-.02),.25,.12,GD,HEAD,Y,.05)
ANT=emp(HEAD);ANT.location=(0,.05,1.0);tor((0,0,.05),.15,.05,GD,ANT);sq((0,0,.2),(.13,)*3,2,QM,ANT)
k=.56;tube([(x*k,0,.12+z*k) for x,z in[(0,.52),(0,.72),(-.28,.95),(-.34,1.24),(-.05,1.47),(.29,1.34),(.37,1.1)]],.092,QM,ANT)
BODY=emp(ROOT);BODY.location=(0,0,-1.37);cyl((0,0,.46),.3,.34,DK,BODY,(0,0,0),.05)
sq((0,0,-.12),(.80,.66,.62),2.3,WH,BODY);sq((0,0,-.42),(.72,.6,.42),2.2,VI,BODY);tor((0,0,-.95),.34,.055,NM,BODY);tor((0,0,-1.12),.22,.04,NE,BODY)
# chest: small golden puzzle piece
P=emp(BODY);P.location=(0,-.615,-.06);sq((0,0,0),(.19,.07,.19),5,GD,P);sq((0,0,.235),(.082,.06,.082),2.4,GD,P);sq((.235,0,0),(.082,.06,.082),2.4,GD,P)
def hand(e):
    h=emp(ROOT);sq((0,0,.05),(.27,.19,.29),2.3,VI,h)
    for i,(x,z,l) in enumerate([(-.16,.27,.17),(0,.33,.19),(.16,.27,.17)]):
        o=sq((x,0,z),(.1,.1,l),2.2,VI,h);o.rotation_euler=(0,(x)*1.1,0)
    o=sq((-e*.28,.03,.06),(.095,.1,.18),2.2,VI,h);o.rotation_euler=(0,-e*.85,0);tor((0,0,-.24),.19,.075,WH,h);tor((0,0,-.33),.12,.03,NE,h);return h
HL,HR=hand(-1),hand(1)
def area(loc,tgt,size,e,c):
    l=bpy.data.lights.new('l','AREA');l.size=size;l.energy=e;l.color=lin(c);o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();col.objects.link(o)
area((-3.2,-5.2,4),(0,0,0),3,470,'#fffaf5');area((3.6,-4.6,.6),(0,0,-.3),3,190,'#ffeefb');area((3.9,2.4,1.5),(0,0,0),2.4,900,'#ff3fe0');area((-3.9,2.4,1.1),(0,0,0),2.4,900,'#2f8dff');area((0,1.6,4.8),(0,0,0),2,260,'#b98aff');area((0,-2.6,-4),(0,0,-1),3,110,'#8a3dff')
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(*lin('#a58cff'),1);bg.inputs[1].default_value=.3
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);col.objects.link(cam);S.camera=cam;cam.location=(0,-15,.1);cam.rotation_euler=(R(90),0,0);cd.lens=93;cd.sensor_width=36;cd.shift_y=-.02
# ---- face
fq=ImageFont.truetype('B.ttf',640);fl=ImageFont.truetype('L.ttf',640);CY=(120,244,255);K=2
def face(p):
    W,H=FW*K//2*1,FH*K//2*1;Z=2;im=Image.new('RGB',(W*Z,H*Z),(0,0,0));d=ImageDraw.Draw(im);X=lambda x:(.5+x/2)*W*Z;Yy=lambda z:(.5-z/1.44)*H*Z;u=W*Z/2
    def el(x,z,a,b,c):d.ellipse([X(x)-a*u,Yy(z)-b*u,X(x)+a*u,Yy(z)+b*u],fill=c)
    if p['mode']=='sym':
        f=fq if p['s']=='؟' else fl;f=f.font_variant(size=int(max(4,640*p.get('k',1)*Z*W/800*.72)));c=p.get('c',(255,214,60));q=d.textbbox((0,0),p['s'],font=f);d.text((W*Z/2-(q[0]+q[2])/2,H*Z/2-(q[1]+q[3])/2),p['s'],font=f,fill=c)
        if 'ring' in p:
            r=.60*u;d.arc([W*Z/2-r,H*Z/2-r,W*Z/2+r,H*Z/2+r],-90,-90+360*p['ring'],fill=(255,73,200),width=int(.055*u))
    elif p['mode']=='load':
        for i in range(3):
            b=max(0,math.sin(p['t']*9-i*1.0));el(-.36+.36*i,.0+.12*b,.1+.03*b,.1+.03*b,CY)
    else:
        lx,lz=p['lx'],p['lz'];o=p['open'];ty=p['eye']
        for e in(-1,1):
            x=e*.43+lx*.15;z=.13+lz*.13
            if ty=='happy':
                r=.21;w=int(.085*u);d.arc([X(x)-r*u,Yy(z-.06)-r*u,X(x)+r*u,Yy(z-.06)+r*u],200,340,fill=CY,width=w)
                for a in(200,340):el(x+math.cos(R(a))*(r-.042),z-.06-math.sin(R(a))*(r-.042),.0425,.0425,CY)
            else:
                a,b=(.19,.26) if ty=='open' else (.235,.275);b=max(.022,b*o);el(x,z,a,b,CY)
                if o>.5:el(x-.06+lx*.02,z+.1,.06,.072,(255,255,255));el(x+.07,z-.1,.028,.033,(255,255,255))
            el(e*.69,-.17,.1,.062,(255,70,150))
        m=p['mouth'];mx=lx*.08
        if p['mt']=='o':el(mx,-.3,.075+.03*m,.085+.06*m,CY);el(mx,-.3,.045+.03*m,.05+.055*m,(40,6,70))
        elif m<.08:
            r=.17;d.arc([X(mx)-r*u,Yy(-.16)-r*u,X(mx)+r*u,Yy(-.16)+r*u],28,152,fill=CY,width=int(.05*u))
            for a in(28,152):el(mx+math.cos(R(a))*(r-.025),-.16-math.sin(R(a))*(r-.025),.025,.025,CY)
        else:
            w=.21+.03*m;h=.1+.24*m;d.pieslice([X(mx-w),Yy(-.22)-h*u,X(mx+w),Yy(-.22)+h*u],0,180,fill=CY);w-=.035;h-=.035;d.pieslice([X(mx-w),Yy(-.235)-h*u,X(mx+w),Yy(-.235)+h*u],0,180,fill=(60,8,90))
            if m>.35:el(mx,-.225-h*.78,.07,.04*m+.012,(255,90,140))
    im=im.resize((FW,FH),Image.LANCZOS);g=np.asarray(im.filter(ImageFilter.GaussianBlur(20)),dtype='f4')/255;a=np.asarray(im,dtype='f4')/255;yy,xx=np.mgrid[0:FH,0:FW];base=np.stack([.05+.03*yy/FH,.012+0*yy,.16+.07*yy/FH],-1);a=np.clip(base+a+.55*g,0,1);a*=(1-.05*(yy%6<2))[...,None]
    out=np.ones((FH,FW,4),'f4');out[...,:3]=a[::-1];
    global img
    n=bpy.data.images.new('face',FW,FH,float_buffer=False);n.colorspace_settings.name='sRGB';n.pixels.foreach_set(out.ravel());n.update();old=img;t_node.image=n;img=n;bpy.data.images.remove(old)
def pose(t):
    p=anim.state(t);ROOT.location=(0,0,p['bob']);ROOT.rotation_euler=(0,R(p['lean']),0);HEAD.rotation_euler=(R(p['pitch']),R(p['roll']),R(p['yaw']));BODY.rotation_euler=(0,R(-p['lean']*.6),R(p['yaw']*.45));ANT.rotation_euler=(R(p['ax']),R(p['ay']),0)
    for h,q in((HL,p['L']),(HR,p['R'])):h.location=(q[0],-q[1],q[2]);h.rotation_euler=(R(q[3]),R(q[4]),R(q[5]));h.scale=(1.14,)*3
    face(p['face'])
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.05;S.cycles.caustics_reflective=S.cycles.caustics_refractive=False;S.render.film_transparent=True;S.render.use_persistent_data=True;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.image_settings.compression=30;S.cycles.seed=3
S.view_settings.view_transform='Khronos PBR Neutral'
def go(out,W,smp):S.render.resolution_x=W;S.render.resolution_y=int(W*1.1);S.cycles.samples=smp;S.render.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    if sys.argv[1]=='still':
        for t,o in zip(sys.argv[2].split(','),sys.argv[3].split(',')):pose(float(t));go(o,int(sys.argv[4]),int(sys.argv[5]))
    else:
        d,a,b,st,W,smp=sys.argv[1],*map(int,sys.argv[2:7]);os.makedirs(d,exist_ok=True)
        for f in range(a,b,st):
            o=f'{d}/{f:05d}.png'
            if os.path.exists(o):continue
            pose(f/30);go(d+'/tmp%d.png'%a,W,smp);os.replace(d+'/tmp%d.png'%a,o)
