# Plan 4 : déchargement chez le client, version courte ; tout s arrête sur les 33 palettes
from lib import *
W,H,spp,rng,out=args();N=26
s=setup(W,H,spp,.25,'AgX - High Contrast');s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;world('city',.45,2.2)
root,wh,M,b=build(0,False);col=b.col;kit=Kit(M,b,col);root.location=(16.38+.32,0,-1.21)
concrete_floor(b,-46,0,-15,17);yl=hall(kit,-46,0,-15,17,10,(0,2.7,2.95))
b.plane(asphalt(.5,.62,.1,(.09,.088,.085)),[(.1,-60,-1.22),(120,-60,-1.22),(120,60,-1.22),(.1,60,-1.22)])
rack(kit,-45,15,15.7,4,13);rack(kit,-45,15,-13.6,4,18)
# numéro du quai, niveleur, portes voisines
def label(t,x,y,z,sz,mat):
    c=bpy.data.curves.new('n','FONT');c.font=bpy.data.fonts.load(os.path.abspath('tex/o600.ttf'),check_existing=True);c.body=t;c.size=sz;c.align_x='CENTER';c.extrude=.012;o=bpy.data.objects.new('n',c);b.link(o,mat);o.location=(x,y,z);o.rotation_euler=(pi/2,0,-pi/2)
bx=Mat('bord',(.13,.010,.024),.35)
for k,y in((5,5.2),(4,0),(3,-5.2),(2,-10.4),(6,10.4)):
    label(str(k),-.09,y,3.75,1.3,bx)
    if k!=4:
        b.box('white',-.10,y,1.5,.08,2.7,3.0,.01)
        for z in(.6,1.2,1.8,2.4):b.box('alu',-.15,y,z,.02,2.66,.03,.004)
        b.box('black',-.12,y,3.1,.2,3.0,.25,.03)
        for q in(-1,1):b.box('black',-.12,y+q*1.45,1.5,.2,.16,3.0,.02);b.box(yl,-.5,y+q*1.7,.55,.16,.16,1.1,.03)
b.box('steel',-.9,0,.004,2.2,2.2,.012,.002);b.box('steel',.22,0,.006,.5,2.1,.02,.002)
for q in(-1.2,1.2):b.plane(yl,[(-2.0,q-.05,.012),(0,q-.05,.012),(0,q+.05,.012),(-2.0,q+.05,.012)])
for y in(1.75,9.0):b.plane(yl,[(-40,y-.05,.004),(-3,y-.05,.004),(-3,y+.05,.004),(-40,y+.05,.004)])
r=random.Random(9)
for j,y in enumerate((2.6,3.7,4.8,5.9,7.0,8.1)):
    for i in range(6):
        if j==0 and i<3:continue
        if j==5 and i>2:continue
        inst(kit.pal[r.randrange(3)],col,(-13.0-(i-2)*1.45 if j==0 else -13.0-(i-2)*1.45,y,0),r.uniform(-.02,.02))
DX=[-15.9+2.9*0+(-.0),-14.45+0,-13.0+0];DX=[-13.0,-11.55,-10.1]
for x in(3,7,11):area((x,0,2.62),(x,.01,0),2.2,45,(1,.92,.82),.3)
job=[]
sx0=root.location.x-3.5
for k,(i,y) in enumerate(((10,-.82),(10,.82),(10,0))):
    a,c=kit.agv();o=inst(kit.pal[(k*2+1)%3],col);job.append((a,c,o,sx0-i*1.225,y,DX[k],-9+17*k))
sunl=bpy.data.lights.new('s','SUN');sunl.energy=13;sunl.angle=.012;sunl.color=(1,.80,.58);so=bpy.data.objects.new('s',sunl);col.objects.link(so);so.rotation_euler=Vector((-.40,.36,-.84)).to_track_quat('-Z','Y').to_euler()
cam=camera((0,-10,3),(0,0,2),30,5,(0,0,2))
def upd(f,por):
    f=30+f*37/25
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
    K=[(0,(-9.5,-4.8,2.3,.5,0,1.35,27)),(22,(-14,-7.6,2.7,-3,.4,1.3,26)),(44,(-20,-9.2,3.6,-7.5,1.2,1.3,26)),(61,(-24.5,-10.2,4.9,-9,1.2,1.3,26)),(67,(-25,-10.3,5.0,-9.2,1.2,1.3,26))]
    if por:K=[(0,(-10.5,-3.6,2.3,.5,0,1.6,18)),(22,(-15,-5.6,2.9,-3,.6,1.6,17)),(44,(-20,-7.4,3.9,-7.5,1.3,1.6,17)),(61,(-25,-8.8,5.4,-9.5,1.5,1.6,17)),(67,(-25.6,-9,5.5,-9.8,1.5,1.6,17))]
    k=keys(f,K);k=k[:6]+(k[6]*(keys(f,[(0,(1.5,)),(30,(1.4,)),(67,(1.35,))])[0] if por else 1),);look(cam,k[:3],k[3:6],k[6],k[3:6],7)
film('f',N,W,H,spp,rng(N),upd,cam,out)
