# MAQUETTE vue d'en haut : monde blanc, bande bordeaux, camion en vedette
from lib import *
W,H,spp,rng,out=args();V=os.environ['VAR']
s=setup(W,H,spp,.0,'AgX - Medium High Contrast');s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=next(x for x in n if x.type=='BACKGROUND');bg.inputs[0].default_value=(.80,.80,.81,1);bg.inputs[1].default_value=.85
b2=n.new('ShaderNodeBackground');b2.inputs[0].default_value=(1,1,1,1);b2.inputs[1].default_value=2.6;lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');o_=next(x for x in n if x.type=='OUTPUT_WORLD');l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);l.new(bg.outputs[0],mx.inputs[1]);l.new(b2.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o_.inputs[0])
root,wh,M,b=build(0);col=b.col;close=hinge_doors(root,col);kit=Kit(M,b,col);r=random.Random(3)
bo=Mat('bande',(.085,.006,.020),.75);wt=Mat('quai',(.70,.70,.70),.55);mu=Mat('mur',(.56,.56,.57),.6);vi=Mat('vitre',(.10,.012,.028),.35);li=Mat('trait',(.8,.8,.8),.5)
sl=bpy.data.lights.new('s','SUN');sl.energy=3.2;sl.angle=.10;so=bpy.data.objects.new('s',sl);col.objects.link(so);so.rotation_euler=Vector((-.45,.62,-.80)).to_track_quat('-Z','Y').to_euler()
def remorque(root,b):
    """Intérieur réel d'une semi bâchée : plancher bois, poteaux, lattes alu, bâche translucide, arceaux, tablier avant."""
    n0=len(b.objs);x0,x1=-16.30,-2.72;L=x1-x0;c=(x0+x1)/2
    # contreplaqué filmé antidérapant : brun presque noir, mat, relief quadrillé fin, usé dans les passages de transpalette
    pl=Mat('plancher',(.030,.019,.014),.62);cc=pl.add('ShaderNodeTexCoord');co=cc.outputs['Object']
    def noise(sc,scale,det,ro=.6):m=pl.add('ShaderNodeMapping');m.inputs['Scale'].default_value=sc;pl.k(co,m.inputs[0]);z=pl.add('ShaderNodeTexNoise',_Scale=scale,_Detail=det,_Roughness=ro);pl.k(m.outputs[0],z.inputs['Vector']);return z.outputs[0]
    def ramp(v,a,b_,c0,c1):q=pl.add('ShaderNodeValToRGB');e=q.color_ramp.elements;e[0].position=a;e[0].color=(*c0,1);e[1].position=b_;e[1].color=(*c1,1);pl.k(v,q.inputs[0]);return q.outputs[0]
    def mixc(f,a,b_,t='MIX'):
        x=pl.add('ShaderNodeMix',data_type='RGBA',blend_type=t)
        if f is None:x.inputs['Factor'].default_value=1
        else:pl.k(f,x.inputs['Factor'])
        pl.k(a,x.inputs['A']);pl.k(b_,x.inputs['B']);return x.outputs['Result']
    base=ramp(noise((1,1,1),1.3,7),.32,.72,(.020,.013,.010),(.048,.032,.024))
    dust=ramp(noise((.5,1.6,1),1.1,10,.7),.50,.80,(0,0,0),(.55,.55,.55));gris=ramp(noise((1,1,1),9,4),.3,.7,(.075,.066,.058),(.105,.095,.085));c1=mixc(dust,base,gris)
    ray=ramp(noise((.10,22,1),3.0,3),.66,.72,(0,0,0),(.5,.5,.5));clair=ramp(noise((1,1,1),5,2),.3,.7,(.11,.085,.066),(.15,.12,.095));pl.k(mixc(ray,c1,clair),pl.b.inputs['Base Color'])
    wv=[]
    for ax in('X','Y'):q=pl.add('ShaderNodeTexWave',_Scale=22);q.bands_direction=ax;pl.k(co,q.inputs['Vector']);wv.append(q.outputs[0])
    mxv=pl.add('ShaderNodeMath',operation='MAXIMUM');pl.k(wv[0],mxv.inputs[0]);pl.k(wv[1],mxv.inputs[1]);bp=pl.add('ShaderNodeBump',_Strength=.45,_Distance=.002);pl.k(mxv.outputs[0],bp.inputs['Height']);pl.k(bp.outputs[0],pl.b.inputs['Normal'])
    ba=Mat('bachein',(.80,.80,.78),.62,emit=(1,.97,.92),es=.34).bump(1.6,.25,.03);to=Mat('toitin',(.82,.82,.80),.6,emit=(1,.98,.95),es=.62);al=Mat('latte',(.66,.66,.66),.36,.85);ac=Mat('poteau',(.52,.52,.52),.42,.6);ta=Mat('tablier',(.60,.60,.59),.45,.35);jo=Mat('jointp',(.05,.03,.02),.8)
    b.box(pl,c,0,1.222,L,2.44,.022,0)
    for x in(-13.8,-11.35,-8.9,-6.45,-4.0):b.box(jo,x,0,1.2335,.010,2.44,.002,0);[b.box('steel',x+q_,-1.1+t_*.44,1.2338,.016,.016,.002,0) for q_ in(-.05,.05) for t_ in range(6)]
    b.box(jo,c,0,1.2335,L,.008,.002,0)
    for y in(-1.215,1.215):b.box(al,c,y,1.245,L,.05,.05,.004)
    for sd in(-1,1):
        b.box(ba,c,sd*1.222,2.52,L,.004,2.60,0)
        for i in range(27):b.box('white',x0+.3+i*.5,sd*1.2195,2.5,.045,.002,2.5,0)
        for x in(-12.9,-9.5,-6.1):b.box(ac,x,sd*1.210,2.52,.115,.024,2.58,.008);b.box('black',x,sd*1.196,1.75,.05,.012,.16,.004)
        for z in(1.72,2.24,2.76,3.28):
            for a,e_ in((x0+.12,-12.97),(-12.83,-9.57),(-9.43,-6.17),(-6.03,x1)):b.box(al,(a+e_)/2,sd*1.210,z,e_-a,.018,.105,.006)
        b.box(al,c,sd*1.225,3.80,L,.06,.16,.01)
    b.box(to,c,0,3.885,L,2.46,.006,0)
    for i in range(20):b.box(al,x0+.35+i*.68,0,3.862,.045,2.42,.036,.004)
    b.box(ta,x1+.01,0,2.55,.03,2.46,2.66,0)
    for i in range(12):b.box(ta,x1-.012,-1.13+i*.205,2.55,.025,.10,2.62,.006)
    b.box(ac,x1-.03,0,1.50,.03,2.40,.45,.01)
    ob=b.objs[n0:];del b.objs[n0:];q=inst(join(ob,'interieur',col),col,parent=root)


import math
def copie(o,p=None):
    q=o.copy();col.objects.link(q);q.parent=p
    for c in o.children:copie(c,q)
    return q
so.rotation_euler=Vector((.55,.55,-.75)).to_track_quat('-Z','Y').to_euler();sl.energy=3.0;sl.angle=.06
so_=Mat('sol',(.74,.74,.745),.8);ar=Mat('arbre',(.80,.80,.80),.7);cour=Mat('cour',(.60,.60,.61),.8);toit=Mat('toit',(.70,.70,.71),.6)
b.plane(so_,[(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)])
D=22.0;sm=lambda t:t*t*t*(t*(6*t-15)+10)
def Y(x):
    if x<-44:return D
    if x<-18:return D*(1-sm((x+44)/26))
    if x<4:return 0
    if x<30:return -D*sm((x-4)/26)
    return -D
def ruban(m,x0,x1,o0,o1,z,h=0):
    n=max(2,int((x1-x0)/.5)+1);L=[]
    for i in range(n):
        x=x0+(x1-x0)*i/(n-1);d=(Y(x+.05)-Y(x-.05))/.1;k=math.hypot(1,d);L.append(((x,Y(x)),(-d/k,1/k)))
    v=[];f=[]
    for (p,q) in L:v+=[(p[0]+q[0]*o0,p[1]+q[1]*o0,z),(p[0]+q[0]*o1,p[1]+q[1]*o1,z),(p[0]+q[0]*o0,p[1]+q[1]*o0,0),(p[0]+q[0]*o1,p[1]+q[1]*o1,0)]
    for i in range(n-1):a=i*4;f+=[(a,a+4,a+5,a+1),(a+2,a+6,a+4,a),(a+1,a+5,a+7,a+3)]
    b.mesh('ruban',v,f,m,False)
ruban(bo,-60.5,46.5,-4.2,4.2,.30)
x=-58
while x<44:x+=5
for z_ in(-3.8,3.8):ruban(li,-60,46,z_-.05,z_+.05,.311)
def usine(X,y,s,plat):
    """Bâtiment dont le quai est à X ; s=-1 vers la gauche, +1 vers la droite"""
    b.box(cour,X+s*8,y,.05,56,44,.12,0)
    if not plat:
        for k in range(5):
            a=X+s*(6+k*6.4);c=a+s*6.4;x0,x1=min(a,c),max(a,c);w=13
            v=[(x0,y-w,0),(x1,y-w,0),(x1,y-w,6),(x0,y-w,9),(x0,y+w,0),(x1,y+w,0),(x1,y+w,6),(x0,y+w,9)]
            b.mesh('shed',v,[(0,1,2,3),(5,4,7,6),(3,2,6,7),(1,5,6,2),(4,0,3,7)],toit,False)
            b.box(vi,(x0+x1)/2,y-w,3.6,4.2,.10,1.5,0);b.box(vi,x0-.02,y,7.6,.10,2*w-1.6,1.9,0)
    else:
        b.box(toit,X+s*24,y,4,36,26,8,.05);b.box(vi,X+s*24,y,7.6,36.12,26.12,.55,0)
        for k in range(5):b.box(vi,X+s*(10+k*7),y-13,2.2,4,.1,4.2,0);b.box(mu,X+s*(11+k*6.6),y+3,8.4,2.6,2.6,.8,.05)
    b.box(wt,X+s*3.4,y,.75,6.2,12,1.5,.04);b.box(vi,X+s*6,y,3.0,.2,9,3.0,0)
    for i in range(2):
        for yy in(-4.6,-3.4,3.4,4.6):inst(kit.pal[r.randrange(3)],col,(X+s*(2.2+i*1.6),y+yy,1.5),0)
        for yy in(-.8,0,.8):inst(kit.pal[r.randrange(3)],col,(X+s*(1.6+i*2.1),y+yy,1.5),0)
usine(-60.5,D,-1,False);usine(47.0,-D,1,True)
# EGS au centre : le plateau où l'accord se fait
CX=-7;b.box(mu,CX,0,.55,33,20,1.1,.12);b.box(pa_:=Mat('plateau',(.86,.86,.86),.5),CX,0,1.16,32.2,19.2,.14,.04)
for o in [o for o in bpy.data.objects if o.name.startswith('porteLogo')]:
    m=o.data.copy()
    for v in m.vertices:v.co=(CX-v.co.y*13.5,(v.co.z-3.005)*13.5,1.245)
    q=bpy.data.objects.new('logoSol',m);col.objects.link(q)
# la marchandise suit la ligne, du producteur à l'acheteur
def pal(x,k=1.9):
    a=math.atan((Y(x+.05)-Y(x-.05))/.1)
    for t in(-1.25,1.25):
        q=inst(kit.pal[r.randrange(3)],col,(x-math.sin(a)*t,Y(x)+math.cos(a)*t,.31),0);q.scale=(k,k,k);q.rotation_euler=(0,0,a)
for x in(-56,-50.5,-45,-40,-36,-32.7,-29.6,17.6,20.8,24,28.5,34,39.5):pal(x)
# un camion neutre, sans marque, à quai chez l'acheteur
bl=Mat('neutre',(.72,.72,.72),.45).m
for o in list(bpy.data.objects):
    if o.name.startswith('porteLogo'):bpy.data.objects.remove(o,do_unlink=True)
for o in root.children_recursive:
    if o.type=='MESH':
        for i,m in enumerate(o.data.materials):
            c=next((n.inputs['Base Color'] for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m else None
            if c and (o.name.startswith('curtain') or c.is_linked or (c.default_value[0]>.06 and c.default_value[0]>2.5*c.default_value[1])) and not ('feu' in m.name.lower() or 'light' in m.name.lower()):o.data.materials[i]=bl
close(268);root.location=(46.8-16.4,-D+8.2,.12);root.rotation_euler=(0,0,math.pi)
for i in range(150):
    x=r.uniform(-120,110);y=r.uniform(-80,90)
    if abs(y-Y(x))<11 or(-30<x<16 and abs(y)<20)or(x<-44 and abs(y-D)<24)or(x>28 and abs(y+D)<24):continue
    h=r.uniform(3.4,6.2);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1,location=(x,y,h*.62));o=bpy.context.object;o.scale=(h*.27,h*.27,h*.42);o.data.materials.append(ar.m)
    for p in o.data.polygons:p.use_smooth=True
    b.box(ar,x,y,h*.12,.22,.22,h*.3,0)
freeze();por=H>W
az,el,R=(math.radians(-68),math.radians(37),230) if not por else (math.radians(-28),math.radians(44),260)
T=Vector((-3,3.5,0)) if not por else Vector((-8,-1,0))
cam=camera(tuple(T+Vector((R*math.cos(el)*math.cos(az),R*math.cos(el)*math.sin(az),R*math.sin(el)))),tuple(T),56 if not por else 92);cam.data.clip_end=6000
film('q',1,W,H,spp,rng(1),lambda f,p:None,cam,out)
