# Plan 1 : une usine en production ; les cartons fermés sortent des machines, sont palettisés puis chargés dans la remorque à quai
from lib import *
W,H,spp,rng,out=args();N=32
s=setup(W,H,spp,.25,'AgX - High Contrast');s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;world('city',.45,2.2)
root,wh,M,b=build(0,False);col=b.col;kit=Kit(M,b,col);root.location=(16.38+.32,0,-1.21)
concrete_floor(b,-46,0,-15,17);yl=hall(kit,-46,0,-15,17,10,(0,2.7,2.95))
root.location.x=16.38+.32
b.plane(asphalt(.5,.62,.1,(.09,.088,.085)),[(.1,-60,-1.22),(120,-60,-1.22),(120,60,-1.22),(.1,60,-1.22)])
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
# machines : carters fermés, on ne voit jamais le produit
ss=Mat('inox',(.60,.60,.61),.24,1);wm=Mat('carter',(.78,.77,.75),.30,0,.6);bg=Mat('carterb',(.15,.008,.024),.28,.1,1);vi=Mat('hublot',(.02,.022,.025),.05,0,1);sc=Mat('ecran',(.1,.3,.5),.2,emit=(.35,.62,.85),es=2.2);gr=Mat('voyant',(.1,1,.3),emit=(.15,1,.35),es=9);li=Mat('ligneled',(1,1,1),emit=(1,.94,.88),es=14)
def machine(x0,x1,y,h=2.7,d=2.3):
    L=x1-x0;c=(x0+x1)/2
    b.box(wm,c,y,.55+h/2,L,d,h,.10);b.box('chassis',c,y,.28,L-.3,d-.3,.56,.02);b.box(bg,c,y,h+.62,L-.5,d-.5,.34,.08);b.box(li,c,y-d/2-.004,h+.30,L-.5,.03,.05,0)
    n=max(2,int(L/1.9))
    for i in range(n):
        x=x0+(i+.5)*L/n;b.box('alu',x,y-d/2-.012,1.75,L/n-.30,.05,1.30,.05);b.box(vi,x,y-d/2-.030,1.75,L/n-.42,.04,1.18,.04);b.box('steel',x+L/n/2-.28,y-d/2-.09,1.75,.035,.05,.42,.01)
    for q,e in((x0,-1),(x1,1)):b.box(bg,q+e*.05,y,1.22,.16,1.05,.86,.04);b.box('black',q+e*.09,y,1.16,.12,.80,.62,.02)
    b.box(wm,x1-.55,y-d/2-.42,1.30,.62,.16,.46,.04);b.box(sc,x1-.55,y-d/2-.505,1.31,.52,.01,.34,0);b.box('steel',x1-.55,y-d/2-.36,.62,.07,.07,1.2,.01)
    b.cyl('steel',.03,.5,(x1-.5,y,h+1.0),'z',16);b.cyl(gr,.055,.12,(x1-.5,y,h+1.30),'z',20);b.cyl('orange' if 'orange' in M else yl,.055,.10,(x1-.5,y,h+1.19),'z',20)
def cuve(x,y,r=1.15,h=4.6):
    b.lathe(ss,[(0,h+.55),(r*.35,h+.50),(r*.75,h+.30),(r,h),(r,1.1),(r*.7,.75),(r*.15,.45),(0,.45)],64,'z',loc=(x,y,0))
    for a in range(4):b.cyl('steel',.06,1.2,(x+r*.8*cos(a*pi/2+.78),y+r*.8*sin(a*pi/2+.78),.6),'z',16)
    for z in(1.6,h-.5):b.lathe(ss,[(r+.0,z-.05),(r+.045,z-.05),(r+.045,z+.05),(r,z+.05)],64,'z',loc=(x,y,0))
    b.cyl(vi,.20,.08,(x,y-r-.01,2.5),'y',32);b.tube(ss,[(x,y,h+.5),(x,y,7.2),(x+3,y,7.2)],.09)
n0=len(b.objs)
machine(-41,-33.6,7.4);machine(-31.2,-25.4,7.4,2.9);machine(-42,-34,-11.6,2.9,2.6);machine(-32,-26,-11.6,2.6,2.6);machine(-23.5,-16,-11.6,2.9,2.6)
for i in range(9):cuve(-41+i*3.5,13.6,1.15,4.3+.5*(i%2))
for z,r_ in((7.2,.11),(7.55,.08),(7.9,.14)):b.tube(ss,[(-45,13.6-(z-7.2)*1.2,z),(-5,13.6-(z-7.2)*1.2,z)],r_)
b.tube(bg,[(-45,11.4,8.1),(-5,11.4,8.1)],.17)
b.cyl('alu',.42,40,(-25,-11.8,7.3),'x',48)
for x in(-38,-29,-20):b.cyl('alu',.24,3.6,(x,-11.8,5.4),'z',32)
b.box('steel',-24,10.6,4.1,38,1.1,.08,.01)
for y in(10.05,11.15):
    for z in(4.7,5.15):b.tube(yl,[(-43,y,z),(-5,y,z)],.028)
    for x in range(-43,-4,2):b.box(yl,x,y,4.65,.05,.05,1.05,0)
for x in range(-42,-4,6):b.box('steel',x,10.6,2.05,.16,.16,4.1,.01)
ob=b.objs[n0:];del b.objs[n0:];inst(join(ob,'machines',col),col)
for x in(-37,-28,-19):area((x,5.0,6.2),(x,8.2,1.6),3.5,260,(1,.95,.90),.4)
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
DX=[-13.0,-11.55,-10.1]
for x in(3,7,11):area((x,0,2.62),(x,.01,0),2.2,45,(1,.92,.82),.3)
job=[];TT=60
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
    f=TT-f0*1.82  # le déchargement joué à l'envers : chaque chariot prend sa palette et la pousse dans la remorque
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
    K=[(0,(-36.5,-1.8,3.0,-22,8.2,1.5,22)),(9,(-26.0,-1.6,2.5,-14.5,6.0,1.6,22)),(20,(-15.0,-3.6,2.3,-3,1.6,1.9,24)),(31,(-8.6,-2.2,1.95,1.5,-.05,1.75,27))]
    if por:K=[(0,(-36,-1.0,3.2,-23,7.8,1.9,16)),(9,(-26,-1.2,2.7,-15,6.0,2.0,16)),(20,(-15.5,-3.4,2.4,-3,1.0,2.2,16)),(31,(-9.4,-1.6,2.0,1.5,0,1.9,17))]
    k=keys(f,K);look(cam,k[:3],k[3:6],k[6],k[3:6],7)
film('a',N,W,H,spp,rng(N),upd,cam,out)
