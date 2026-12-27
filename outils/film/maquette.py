# MAQUETTE : usine, EGS Trading, supermarché et grossiste : monde blanc, bande bordeaux, camion en vedette
from lib import *
W,H,spp,rng,out=args();V=os.environ['VAR']
s=setup(W,H,spp,.0,'AgX - Medium High Contrast');s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=next(x for x in n if x.type=='BACKGROUND');bg.inputs[0].default_value=(.80,.80,.81,1);bg.inputs[1].default_value=.85
b2=n.new('ShaderNodeBackground');b2.inputs[0].default_value=(1,1,1,1);b2.inputs[1].default_value=2.6;lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');o_=next(x for x in n if x.type=='OUTPUT_WORLD');l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);l.new(bg.outputs[0],mx.inputs[1]);l.new(b2.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o_.inputs[0])
root,wh,M,b=build(0);col=b.col;close=hinge_doors(root,col);kit=Kit(M,b,col);r=random.Random(3)
bo=Mat('bande',(.085,.006,.020),.75);wt=Mat('quai',(.70,.70,.70),.55);mu=Mat('mur',(.56,.56,.57),.6);vi=Mat('vitre',(.10,.012,.028),.35);li=Mat('trait',(.8,.8,.8),.5)
sl=bpy.data.lights.new('s','SUN');sl.energy=3.2;sl.angle=.10;so=bpy.data.objects.new('s',sl);col.objects.link(so);so.rotation_euler=Vector((-.45,.62,-.80)).to_track_quat('-Z','Y').to_euler()

from bpy_extras.object_utils import world_to_camera_view as wcv
por=H>W
close(0);bpy.context.view_layer.update()
# camion articulé : tracteur et remorque suivent chacun la ligne
SC=1.3;tra=bpy.data.objects.new('tracteur',None);rem_=bpy.data.objects.new('remorque',None);col.objects.link(tra);col.objects.link(rem_)
for o in list(root.children):
    P_=[o.matrix_world@Vector(c) for c in o.bound_box] if o.type=='MESH' else [o.matrix_world.translation];cx=sum(p.x for p in P_)/len(P_);zc=sum(p.z for p in P_)/len(P_)
    o.parent=tra if cx>-2.72 or(cx>-6.2 and zc<1.12) else rem_
tra.scale=rem_.scale=(SC,)*3
def camion(d):
    def axe(e,av,ar_):
        x0,y0,_=VA.at(max(0,d+av*SC));x1,y1,_=VA.at(max(0,d+ar_*SC));a=math.atan2(y0-y1,x0-x1);e.rotation_euler=(0,0,a);e.location=(x0-math.cos(a)*av*SC,y0-math.sin(a)*av*SC,.31)
    axe(tra,-1.4,-4.9);axe(rem_,-4.6,-13.0);spin(wh,d/SC)
so.rotation_euler=Vector((.55,.55,-.75)).to_track_quat('-Z','Y').to_euler();sl.energy=3.0;sl.angle=.06
so_=Mat('sol',(.74,.74,.745),.8);ar=Mat('arbre',(.80,.80,.80),.7);cour=Mat('cour',(.62,.62,.63),.8);toit=Mat('toit',(.70,.70,.71),.6);pl_=Mat('plateau',(.86,.86,.86),.5);vt=Mat('verre',(.22,.23,.25),.15);nr=Mat('noir',(.02,.02,.02),.6)
b.plane(so_,[(-4000,-4000,0),(4000,-4000,0),(4000,4000,0),(-4000,4000,0)])
CX=-6.0;q5=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(min(1,max(0,t)))
Y1=lambda x:24*(1-q5((x+50)/28));YA=lambda x:-6-20*q5((x-9)/36);YB=lambda x:6+20*q5((x-9)/36)
class Voie:
    def __init__(s,Y,x0,x1):
        s.t=[];n=1200;L=0;p=None
        for i in range(n+1):
            x=x0+(x1-x0)*i/n;y=Y(x)
            if p:L+=math.hypot(x-p[0],y-p[1])
            s.t.append((L,x,y));p=(x,y)
        s.L=L
    def at(s,d):
        lo,hi=0,len(s.t)-2
        while lo<hi:
            m=(lo+hi+1)//2
            if s.t[m][0]<=d:lo=m
            else:hi=m-1
        a,c=s.t[lo],s.t[lo+1];k=(d-a[0])/max(1e-9,c[0]-a[0]);return a[1]+(c[1]-a[1])*k,a[2]+(c[2]-a[2])*k,math.atan2(c[2]-a[2],c[1]-a[1])
    def ruban(s,m,o0,o1,z):
        n=int(s.L/.6);v=[];f=[];s0,s1=(s.L*.0,s.L) if s.t[0][1]>-40 or s.t[0][1]<-50 else (40,96)
        for i in range(n+1):
            x,y,a=s.at(s0+(s1-s0)*i/n);u=(-math.sin(a),math.cos(a))
            for o,zz in((o0,z),(o1,z),(o0,0),(o1,0)):v.append((x+u[0]*o,y+u[1]*o,zz))
        for i in range(n):a=i*4;f+=[(a,a+4,a+5,a+1),(a+2,a+6,a+4,a),(a+1,a+5,a+7,a+3)]
        b.mesh('ruban',v,f,m,False)
V1,VA,VB=Voie(Y1,-68,-10),Voie(YA,-40,100),Voie(YB,0,54)
for v in(V1,VA,VB):
    v.ruban(bo,-3.9,3.9,.30)
    for z_ in(-3.5,3.5):v.ruban(li,z_-.05,z_+.05,.312)
def texte(t,x,y,z,h,m=bo):
    c=bpy.data.curves.new('txt','FONT');c.body=t;c.font=bpy.data.fonts.load(os.path.abspath('tex/o600.ttf'),check_existing=True);c.size=h;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.04;c.space_character=.96
    o=bpy.data.objects.new('txt',c);col.objects.link(o);o.location=(x,y,z);o.data.materials.append(m.m);o.rotation_euler=(0,0,math.radians(90) if por and V!='b' else 0)
# usine
b.box(cour,-72,24,.05,60,46,.12,0)
for k in range(5):
    x1=-60-k*6.6;x0=x1-6.6;w=14
    v=[(x0,24-w,0),(x1,24-w,0),(x1,24-w,6.6),(x0,24-w,9.8),(x0,24+w,0),(x1,24+w,0),(x1,24+w,6.6),(x0,24+w,9.8)]
    b.mesh('shed',v,[(0,1,2,3),(5,4,7,6),(3,2,6,7),(1,5,6,2),(4,0,3,7)],toit,False);b.box(vi,(x0+x1)/2,24-w,3.8,4.4,.10,1.6,0)
b.box(vi,-59.95,24,3.0,.16,9.4,5.6,0)
b.cyl(toit,-88,31,9,1.3,14,24) if False else None
for i in range(2):
    c=bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=1.25,depth=9,location=(-79-i*4.4,33,12));o=bpy.context.object;o.data.materials.append(toit.m)
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=1.29,depth=1.1,location=(-79-i*4.4,33,15.6));bpy.context.object.data.materials.append(vi.m)
# EGS : la marchandise y entre et en ressort marquée
b.box(cour,CX,0,.05,34,38,.12,0);b.box(pl_,CX,0,4.0,24,26,8,.10)
b.box(vi,CX-12.02,0,3.0,.16,9.0,5.6,0)
for y in(-6,6):b.box(vi,CX+12.02,y,3.0,.16,8.4,5.6,0)
b.box(bo,CX,0,7.35,24.1,26.1,.7,0);b.box(pl_,CX,0,8.02,23.4,25.4,.10,0)
k=9.6;oy=6.2
for o in [o for o in bpy.data.objects if o.name.startswith('porteLogo')]:
    o=(lambda q:(col.objects.link(q),q)[1])(bpy.data.objects.new('logoToit',o.data.copy()))
    for v in o.data.vertices:
        u,w=-v.co.y*k*1.12,(v.co.z-3.005)*k*1.12;v.co=(CX+u,w+oy,8.10) if not por or V=='b' else (CX-w-oy,u,8.10)
# supermarché
b.box(cour,66,-26,.05,52,44,.12,0);b.box(toit,66,-26,3.6,32,26,7.2,.06);b.box(vi,66,-26,6.62,32.2,26.2,.9,0);b.box(vi,49.95,-26,3.0,.16,8.6,5.6,0)
b.box(vt,66,-39.02,2.5,28,.12,4.2,0);b.box(vt,82.02,-26,2.5,.12,22,4.2,0)
for i in range(16):
    b.box(bo if i%2 else pl_,66-14+.9+i*1.76,-40.0,5.1,1.76,2.2,.16,0);b.box(bo if i%2 else pl_,83.0,-26-11+.7+i*1.42,5.1,2.2,1.42,.16,0)
# grossiste
b.box(cour,66,26,.05,52,40,.12,0);b.box(toit,66,26,5.4,32,26,10.8,.06);b.box(vi,49.95,26,3.0,.16,8.6,5.6,0);b.box(vi,66,26,10.3,32.2,26.2,.5,0)
for i in range(5):b.box(vi,54+i*6,12.98,2.4,3.8,.12,4.4,0);b.box(vi,82.02,16+i*5,2.4,.12,3.4,4.4,0)
texte('Supermarché',66,-26,7.26,4.6 if not por else 3.9);texte('Grossiste',66,26,10.86,5.4 if not por else 4.8)
# marchandise : cartons bruts jusqu'à EGS, bande bordeaux ensuite
nb=len(b.objs);b.box(bo,0,0,1.18,1.245,.845,.42,.004);bm=join(b.objs[nb:],'bande',col);del b.objs[nb:]
PAS=6.0;NB=40;R_=[]
for v,egs in((V1,0),(VB,1)):
    for j in range(int(v.L/PAS)):
        for t in(-1.35,1.35):
            q=inst(kit.pal[r.randrange(3)],col,(0,0,0),0);q.scale=(2,2,2);R_.append((v,j,t,q))
            if egs:e=inst(bm,col,(0,0,0),0,q)
def avance(ph):
    for v,j,t,q in R_:
        x,y,a=v.at((j+ph)*PAS);q.location=(x-math.sin(a)*t,y+math.cos(a)*t,.31);q.rotation_euler=(0,0,a)
# caméra : (cible, azimut, hauteur, distance, focale)
if not por:C=dict(o=((6,-2,0),-68,37,280,52),f=((-52,14,2),-64,30,118,46),g=((CX,-7.0,8.1),-88,89,9.5,50),b=((28,-19,2),-66,28,100,50))
else:C=dict(o=((-15,30,0),-26,46,285,60),f=((-84,34,2),-32,44,140,54),g=((CX+5.0,0,8.1),-2,89,7.5,50),b=((27,-3,2),-66,34,86,54))
def vue(k):
    (T,az,el,R,l)=k;az,el=math.radians(az),math.radians(el);T=Vector(T);cam.location=T+Vector((R*math.cos(el)*math.cos(az),R*math.cos(el)*math.sin(az),R*math.sin(el)));cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=l*(.81 if por else 1)
def entre(a,c,t):
    u=t*t*(3-2*t);L=lambda x,y:x+(y-x)*u;g=lambda x,y:math.exp(L(math.log(x),math.log(y)));return(tuple(L(x,y) for x,y in zip(a[0],c[0])),L(a[1],c[1]),L(a[2],c[2]),g(a[3],c[3]),L(a[4],c[4]))
cam=camera((0,-64,4.6),(0,0,0),50);cam.data.clip_end=6000;cam.data.sensor_fit='HORIZONTAL'
# arbres, sauf là où se posent les textes
def libre(x,y):
    for n in 'ofb':
        vue(C[n]);bpy.context.view_layer.update();p=wcv(bpy.context.scene,cam,Vector((x,y,2)))
        if por and -.1<p.x<1.1 and .62<p.y<1.05:return False
        if not por and p.x<.56 and p.y<.36:return False
        if p.y>.86 and not por and -.05<p.x<1.05:return False
    return True
ico=None
for i in range(260):
    x=r.uniform(-130,120);y=r.uniform(-90,100)
    if x<-40 and abs(y-24)<27 or abs(x-CX)<20 and abs(y)<22 or x>36 and abs(y)<50 or any(math.hypot(x-c[1],y-c[2])<7.5 for v in(V1,VA,VB) for c in v.t[::12]) or not libre(x,y):continue
    h=r.uniform(3.6,6.4)
    if ico is None:bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1);o=bpy.context.object;ico=o.data;ico.materials.append(ar.m);[setattr(p,'use_smooth',True) for p in ico.polygons];bpy.data.objects.remove(o,do_unlink=True)
    o=inst(ico,col,(x,y,h*.62),0);o.scale=(h*.27,h*.27,h*.42);b.box(ar,x,y,h*.12,.22,.22,h*.3,0)
freeze()
NT,NG,NL=28,30,80
D0,D1=40+4.0,40+92.0-6
def cam_(f):camion(D0+(D1-D0)*((f/NL)%1))
def u_o(f,p):avance((f/NB)%1);cam_(f);vue(C['o'])
def u_t(f,p):avance((f/NB)%1);cam_(f+30);vue(entre(C['o'],C['f'],(f+1)/(NT+1)))
def u_f(f,p):avance(f/NB);cam_(0);vue(C['f'])
def u_g(f,p):avance((f/NB)%1);cam_(0);vue(entre(C['f'],C['g'],(f+1)/NG))
def u_b(f,p):avance((f/NB)%1);cam_(f);vue(C['b'])
N,u=dict(o=(NL,u_o),t=(NT,u_t),f=(NB,u_f),g=(NG,u_g),b=(NL,u_b))[V]
film(V,N,W,H,spp,rng(N),u,cam,out)
