# FILM, style épuré : monde blanc, bande bordeaux, palettes de cartons en vedette (sans camion). VAR=s (défilé) ou r (approche de l'étiquette)
from lib import *
W,H,spp,rng,out=args();V=os.environ['VAR']
s=setup(W,H,spp,.0,'AgX - Medium High Contrast');s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=next(x for x in n if x.type=='BACKGROUND');bg.inputs[0].default_value=(.80,.80,.81,1);bg.inputs[1].default_value=.85
b2=n.new('ShaderNodeBackground');b2.inputs[0].default_value=(1,1,1,1);b2.inputs[1].default_value=2.6;lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');o_=next(x for x in n if x.type=='OUTPUT_WORLD');l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);l.new(bg.outputs[0],mx.inputs[1]);l.new(b2.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o_.inputs[0])
root,wh,M,b=build(0);col=b.col;close=hinge_doors(root,col);kit=Kit(M,b,col);r=random.Random(3)
bo=Mat('bande',(.085,.006,.020),.75);wt=Mat('quai',(.70,.70,.70),.55);mu=Mat('mur',(.56,.56,.57),.6);vi=Mat('vitre',(.10,.012,.028),.35);li=Mat('trait',(.8,.8,.8),.5)
sl=bpy.data.lights.new('s','SUN');sl.energy=3.2;sl.angle=.10;so=bpy.data.objects.new('s',sl);col.objects.link(so);so.rotation_euler=Vector((-.45,.62,-.80)).to_track_quat('-Z','Y').to_euler()
b.box(bo,0,0,-20,500,6.6,40,0)                       # la route : une bande dont la tranche porte les textes
n0=len(b.objs)
for i in range(-14,15):b.box(li,i*6,-2.75,.004,2.6,.10,.006,0)
tr=b.objs[n0:];del b.objs[n0:];tr=inst(join(tr,'traits',col),col);tr.hide_render=True
# Bâtiment au bout du quai : usine à toits en dents de scie (chargement) ou entrepôt à toit plat (livraison)
bat=bpy.data.objects.new('bat',None);col.objects.link(bat);n0=len(b.objs)
X=-23.0
if V!='d':
    for k in range(9):
        x1=X-k*5.2;x0=x1-5.2;v=[(x0,-3,0),(x1,-3,0),(x1,-3,5.2),(x0,-3,7.6),(x0,3,0),(x1,3,0),(x1,3,5.2),(x0,3,7.6)]
        b.mesh('shed',v,[(0,1,2,3),(5,4,7,6),(3,2,6,7),(1,5,6,2),(4,0,3,7)],mu,False)
        b.box(vi,x0+.04,0,6.55,.10,5.4,1.5,0);b.box(vi,(x0+x1)/2,-3.0,3.4,3.6,.04,1.1,0)
else:
    b.box(mu,X-25,0,3.3,50,6,6.6,.04);b.box(vi,X-25,0,6.75,50.1,6.1,.34,0)
    for k in range(9):b.box(vi,X-3.2-k*5.2,-3.0,1.75,3.0,.05,3.5,0);
b.box(vi,X+.02,0,2.6,.06,2.9,2.8,0)
ob=b.objs[n0:];del b.objs[n0:]
for o in ob:
    if o.parent is None:o.parent=bat
for o in list(root.children_recursive):o.hide_render=True              # aucun camion dans ces plans
for o in list([o for o in bpy.data.objects if o.name.startswith(('w','spin')) and o.type=='EMPTY']):
    for c in o.children_recursive:c.hide_render=True
PAS=1.62;file=bpy.data.objects.new('file',None);col.objects.link(file);R1=[]
for i in range(60):R1.append(inst(kit.pal[r.randrange(3)],col,(-i*PAS,0,.003),r.uniform(-.012,.012),file))
freeze();cam=camera((0,-64,4.6),(0,0,0),80);cam.data.clip_end=6000;cam.data.clip_start=.005
sm=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
def pose(loc,tgt,lens):cam.location=loc;cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
def cote(cx,w,z):pose((cx,-64,4.6),(cx,0,z),36*64/w)
NS,NR=54,34;P=H>W
# étiquette EGS sur la palette visée (face avant de la palette de tête)
tete=R1[0];pa=Mat('papier',(.9,.9,.9),.6,emit=(1,1,1),es=.75);en=Mat('encre',(.085,.006,.020),.6);fx=.607;y0,z0=0,1.17
def pan(m,y,z,w,h,d):q=b.plane(m,[(fx+d,y-w/2,z-h/2),(fx+d,y+w/2,z-h/2),(fx+d,y+w/2,z+h/2),(fx+d,y-w/2,z+h/2)]);q.parent=file;return q
tete.rotation_euler=(0,0,0);pan(pa,y0,z0,.30,.21,0)
for o in [o for o in bpy.data.objects if o.name.startswith('porteLogo')]:
    m=o.data.copy()
    for v in m.vertices:v.co=(fx+.0007,y0-.085-v.co.y*.048,z0+.076+(v.co.z-3.005)*.048)
    q=bpy.data.objects.new('logoPapier',m);col.objects.link(q);q.parent=file;q.hide_render=False
for i,w in enumerate((.25,.25,.16)):pan(en,y0-.125+w/2,z0-.050-i*.018,w,.005,.0006)
L_=Vector((fx,y0+.005,z0+.018))
def x_(f):return -6.5+.46*f                                          # la file sort de l'usine et avance
WS=8.6 if P else 15.5;ZS=-.28 if P else .50
def cx_(f):return keys(f,[(0,(-11.2 if P else -12.0,)),(14,(-9.4 if P else -9.6,)),(NS-1,(x_(NS-1)-(2.6 if P else 5.2),))])[0]
def s_(f,por):file.location.x=x_(f);bat.location.x=9.0;cote(cx_(f),keys(f,[(0,(WS*1.12,)),(NS-1,(WS,))])[0],ZS)
def r_(f,por):
    bat.location.x=9.0;t=min(f,12);xh=x_(NS-1)+.46*t-.46*t*t/24;file.location.x=xh
    u=sm(f/17);an=math.radians(-90+84*u);A=Vector((cx_(NS-1),0,ZS));B=Vector((xh+.4,0,1.05));T=A.lerp(B,u)
    R=math.exp(math.log(64)*(1-u)+math.log(6.4 if not por else 6.8)*u);l0=36*64/WS;l1=36 if not por else 40;l=math.exp(math.log(l0)*(1-u)+math.log(l1)*u)
    R1_=6.4 if not por else 6.8;P0=Vector((T.x+R*math.cos(an),T.y+R*math.sin(an),4.6*(1-u)+1.95*u))
    if f>18:
        q_=(f-18)/(NR-1-18);v=.45*q_+.55*q_*q_*(3-2*q_);g=.16*(.5 if not por else .4)*l1/36;D=math.exp(math.log(R1_)*(1-v)+math.log(g)*v);k=1-(D-g)/(R1_-g)
        LL=L_+Vector((xh,0,0));T=B.lerp(LL,min(1,k*1.02));dr=(P0-B).normalized().lerp(Vector((1,0,0)),k);P0=T+dr.normalized()*D
    pose(P0,T,l)
N,u=dict(s=(NS,s_),r=(NR,r_))[V]
film(V,N,W,H,spp,rng(N),u,cam,out)
