# Plan 1 : dans l'usine, les palettes entrent dans la remorque par le quai
from lib import *
W,H,spp,rng,out=args();N=52
s=setup(W,H,spp,.25,'AgX - High Contrast');s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;world('city',.45,2.2)
root,wh,M,b=build(0,False);col=b.col;kit=Kit(M,b,col);root.location=(16.38+.32,0,-1.21)
concrete_floor(b,-46,0,-15,17);yl=hall(kit,-46,0,-15,17,10,(0,2.7,2.95))
root.location.x=16.38+.32
b.plane(asphalt(.5,.62,.1,(.09,.088,.085)),[(.1,-60,-1.22),(120,-60,-1.22),(120,60,-1.22),(.1,60,-1.22)])
rack(kit,-45,15,15.7,4,13);rack(kit,-45,15,-13.6,4,18)
# numéro du quai, niveleur, portes voisines
def label(t,x,y,z,sz,mat):
    c=bpy.data.curves.new('n','FONT');c.font=bpy.data.fonts.load(os.path.abspath('tex/o600.ttf'),check_existing=True);c.body=t;c.size=sz;c.align_x='CENTER';c.extrude=.012;o=bpy.data.objects.new('n',c);b.link(o,mat);o.location=(x,y,z);o.rotation_euler=(pi/2,0,-pi/2)
bx=Mat('bord',(.13,.010,.024),.35)
for k,y in(('E',5.2),('D',0),('C',-5.2),('B',-10.4),('F',10.4)):
    label(str(k),-.09,y,3.75,1.3,bx)
    if k!='D':
        b.box('white',-.10,y,1.5,.08,2.7,3.0,.01)
        for z in(.6,1.2,1.8,2.4):b.box('alu',-.15,y,z,.02,2.66,.03,.004)
        b.box('black',-.12,y,3.1,.2,3.0,.25,.03)
        for q in(-1,1):b.box('black',-.12,y+q*1.45,1.5,.2,.16,3.0,.02);b.box(yl,-.5,y+q*1.7,.55,.16,.16,1.1,.03)
b.box('steel',-.9,0,.004,2.2,2.2,.012,.002);b.box('steel',.22,0,.006,.5,2.1,.02,.002)
for q in(-1.2,1.2):b.plane(yl,[(-2.0,q-.05,.012),(0,q-.05,.012),(0,q+.05,.012),(-2.0,q+.05,.012)])
for y in(1.75,9.0):b.plane(yl,[(-40,y-.05,.004),(-3,y-.05,.004),(-3,y+.05,.004),(-40,y+.05,.004)])
r=random.Random(9)
for i in range(10):
    for y in(-.82,0,.82):inst(kit.pal[r.randrange(3)],col,(root.location.x-3.5-i*1.225,y,0),0)
# SOURCING, en grand au-dessus des quais
lm=Mat('enseigne',(.13,.008,.020),.28,.2,.8);ws=[text(b,c,lm,1.75,.18,.014) for c in 'SOURCING'];tot=sum(w for _,w in ws)+.34*7;y=tot/2
for o,w in ws:bb=min(v[0] for v in o.bound_box);o.location=(-.16,y+bb,5.55);o.rotation_euler=(pi/2,0,-pi/2);y-=w+.34
# ligne de production : convoyeur, cartons, deux robots palettiseurs
CY=7.4;n0=len(b.objs);b.box('steel',-24,CY-.36,.86,34,.05,.14,.01);b.box('steel',-24,CY+.36,.86,34,.05,.14,.01)
for x in range(-41,-6,3):
    for q in(-.34,.34):b.box('steel',x,CY+q,.40,.08,.06,.80,.005)
b.box('rubber',-24,CY,.89,34,.64,.03,0)
ob=b.objs[n0:];del b.objs[n0:];inst(join(ob,'convoyeur',col),col)
n0=len(b.objs);q=b.box(kit.ca,0,0,.18,.42,.40,.36,.006);u=q.data.uv_layers.new()
for l in q.data.loops:
    p=q.data.vertices[l.vertex_index].co;nn=q.data.polygons[l.index//4].normal;u.data[l.index].uv=((p.y if abs(nn.x)>.5 else p.x)/.42+.5,(p.y if abs(nn.z)>.5 else p.z)/.38+.5)
ob=b.objs[n0:];del b.objs[n0:];bxm=join(ob,'cartonseul',col);belt=[inst(bxm,col,(0,CY,.905)) for _ in range(26)]
rob=[]
for k,x in enumerate((-12.5,-20.0)):
    rr_,pose=robot(kit,'robot%d'%k);rr_.location=(x,CY-1.75,0);pl=[];inst(kit.pal[0],col,(x-1.9,CY-1.9,0),pi/2) if k else None
    for z in range(3 if k else 2):
        for a in range(2):
            for c in range(2):pl.append(inst(bxm,col,(x+1.75+(a-.5)*.43,CY-1.95+(c-.5)*.41,.02+z*.365)))
    ho=inst(bxm,col);rob.append((x,pose,ho,3 if k else 2));b.box(yl,x+.4,CY-3.05,.50,5.2,.05,.06,.01)
    for q in(-2.2,.4,3.0):b.box(yl,x+q,CY-3.05,.26,.06,.06,.52,.01)
for x in(-16,-24,-30):
    for z in range(2):inst(kit.pal[z],col,(x+z*1.35,-7.6,0),0)
DX=[-13.0,-11.55,-10.1]
for x in(3,7,11):area((x,0,2.62),(x,.01,0),2.2,45,(1,.92,.82),.3)
job=[];TT=62
sx0=root.location.x-3.5
for k,(i,y) in enumerate(((10,-.82),(10,.82),(10,0))):
    a,c=kit.agv();o=inst(kit.pal[(k*2+1)%3],col);job.append((a,c,o,sx0-i*1.225,y,DX[k],-9+17*k))
sunl=bpy.data.lights.new('s','SUN');sunl.energy=13;sunl.angle=.012;sunl.color=(1,.80,.58);so=bpy.data.objects.new('s',sunl);col.objects.link(so);so.rotation_euler=Vector((-.40,.36,-.84)).to_track_quat('-Z','Y').to_euler()
cam=camera((0,-10,3),(0,0,2),30,5,(0,0,2))
def upd(f0,por):
    f=f0
    for i,o in enumerate(belt):o.location.x=-41+((i*1.32+f0*.16)%33.5)
    for k,(x,pose,ho,z) in enumerate(rob):
        t=((f0+k*9)%22)/22;A=Vector((x,CY,1.32));B_=Vector((x+1.75-.215,CY-1.95-.205,.02+z*.365+.37));u=ease(t/.4) if t<.4 else(1 if t<.55 else 1-ease((t-.55)/.45));p_=A.lerp(B_,u)+Vector((0,0,.75*sin(pi*u)));p_.y=CY-1.75+(p_.y-CY+1.75)*(1);d_=p_-Vector((x,CY-1.75,p_.z));l_=max(1.0,math.hypot(d_.x,d_.y));an=pi/2+(math.atan2(B_.y-CY+1.75,B_.x-x)-pi/2)*u;p_=Vector((x+l_*cos(an),CY-1.75+l_*sin(an),p_.z));pose(p_)
        ho.location=(p_.x,p_.y,p_.z-.37);ho.rotation_euler=(0,0,an-pi/2);ho.hide_render=t>=.45
    f=TT-f0*1.12  # le déchargement joué à l'envers : chaque chariot prend sa palette et la pousse dans la remorque
    for k,(a,c,o,sx,y,dx,t0) in enumerate(job):
        p=f-t0;Y=2.6;yt=y;y=max(-.65,min(.65,y));KS=[(-5,-5.2,-7.6,0),(4,-4.2,y,0),(9,sx-.62,y,0),(11,sx-.62,y,0),(17,-4.6,y,0),(23,-6.6,Y,180),(31,dx+.62,Y,180),(33,dx+.62,Y,180),(37,dx+2.6,Y,180),(46,-3.6-k*2.5,-8.2,180)]
        x,yy,h=KS[0][1:]
        if p>=KS[-1][0]:x,yy,h=KS[-1][1:]
        elif p>-5:
            for u,v in zip(KS,KS[1:]):
                if u[0]<=p<v[0]:x,yy,h=mixv(u[1:],v[1:],ease((p-u[0])/(v[0]-u[0])))
        a.location=(x,yy,0);a.rotation_euler=(0,0,-pi/2+math.radians(h));z=.02+.16*seg(p,9,11)-.16*seg(p,31,33);c.location=(0,0,z-.02)
        q=math.radians(h)
        if p<=9:o.location=(sx,yt,0);o.rotation_euler=(0,0,0)
        elif p<31:o.location=(x+.62*cos(q),yy+.62*sin(q)+(yt-y)*(1-seg(p,9,11)),z-.02);o.rotation_euler=(0,0,q)
        else:o.location=(dx,Y,max(0,z-.02));o.rotation_euler=(0,0,pi)
    f=f0
    K=[(0,(-27,-6.4,4.3,-10,4.2,1.7,24)),(16,(-21,-7.2,3.4,-6,1.6,2.2,24)),(34,(-14.5,-6.0,2.6,-1.5,.3,2.6,25)),(51,(-9.0,-2.2,2.0,1.5,-.05,1.75,27))]
    if por:K=[(0,(-27,-6.4,4.6,-9,2.6,2.2,20)),(16,(-21,-6.6,3.8,-5,1.0,2.7,20)),(34,(-15,-5.0,2.9,-1.5,.2,3.0,20)),(51,(-9.0,-1.8,2.1,1.5,0,1.9,24))]
    k=keys(f,K);k=k[:6]+(k[6]*(keys(f,[(0,(1.5,)),(30,(1.4,)),(67,(1.35,))])[0] if por else 1),);look(cam,k[:3],k[3:6],k[6],k[3:6],7)
film('a',N,W,H,spp,rng(N),upd,cam,out)
