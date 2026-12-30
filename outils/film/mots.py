# MOTS : hall en lumière du jour, palettes de cartons fermés, mot géant sur le mur du fond. VAR=s (SOURCING) ou e (EXÉCUTION)
from lib import *
W,H,spp,rng,out=args();V=os.environ['VAR'];NS,NE=36,26
s=setup(W,H,spp,.30,'AgX - High Contrast');s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;world('city',.45,2.2)
M=mats();col=s.collection;b=B(M,col);kit=Kit(M,b,col);r=random.Random(9)
concrete_floor(b,-62,0,-13,13);yl=hall(kit,-62,0,-13,13,10,None)
rack(kit,-60,20,11.6,4,13);rack(kit,-60,20,-11.6,4,18)
bx=Mat('lettre',(.092,.0055,.019),.42,coat=.25)
def mot(t,cap,z):
    ws=[text(b,c,bx,cap,.22,.02) for c in t];g=cap*.13;tot=sum(w for _,w in ws)+g*(len(t)-1);y=tot/2;R=[]
    for (o,w),c in zip(ws,t):
        bb=min(v[0] for v in o.bound_box);o.rotation_euler=(pi/2,0,-pi/2);o.location=(-.30,y+bb,z);R.append((c,y-w/2));y-=w+g
    print('MOT',t,round(tot,2),R);return R

if V=='s':
    L=mot('SOURCING',2.35,5.15);ys=[-8.9,-7.6,-6.3,-5.0,5.0,6.3,7.6,8.9] if W>H else [-8.6,-7.3,-6.0,-4.7,-3.4,3.4,4.7,6.0,7.3,8.6]
    for y in ys:
        for i in range(24):
            for k in range(2 if abs(y)>(6 if W>H else 4.5) else 1):inst(kit.pal[r.randrange(3)],col,(-3.2-i*1.36,y,k*1.99),r.uniform(-.015,.015)+pi/2*0)
else:
    L=mot('EXÉCUTION',2.15,5.25)
    for i in range(11):
        for y in(-1.45,0,1.45):inst(kit.pal[r.randrange(3)],col,(-8.5-i*1.42,y,0),r.uniform(-.015,.015))
for y in((-3.9,3.9) if W>H or V=='e' else (-2.55,2.55)):b.plane(yl,[(-60,y-.06,.004),(-1,y-.06,.004),(-1,y+.06,.004),(-60,y+.06,.004)])
for k,y in enumerate((-9.6,-4.8,0,4.8,9.6)):                           # portes de quai fermées
    b.box('white',-.10,y,1.5,.08,2.7,3.0,.01)
    for z in(.6,1.2,1.8,2.4):b.box('alu',-.15,y,z,.02,2.66,.03,.004)
    b.box('black',-.12,y,3.1,.2,3.0,.25,.03)
    for q in(-1,1):b.box('black',-.12,y+q*1.45,1.5,.2,.16,3.0,.02);b.box(yl,-.5,y+q*1.7,.55,.16,.16,1.1,.03)
for y in(((-2.4,2.4) if W>H else (-1.4,1.4)) if V=='s' else (-6.2,6.2)):
    a,c=kit.agv();a.location=(-9 if y>0 else -13,y,0);a.rotation_euler=(0,0,pi/2 if y>0 else -pi/2);c.location=(0,0,.05)
for y in(-7,0,7):area((-6,y,9),(0,y,6),3,260,(1,.93,.84),1)
sunl=bpy.data.lights.new('s','SUN');sunl.energy=13;sunl.angle=.012;sunl.color=(1,.84,.66);so=bpy.data.objects.new('s',sunl);col.objects.link(so);so.rotation_euler=Vector((.34,.30,-.86)).to_track_quat('-Z','Y').to_euler()
freeze();cam=camera((0,-10,3),(0,0,2),30)
O=next(y for c,y in L if c=='O');Z=6.32 if V=='s' else 6.32
def upd(f,por):
    if V=='s':
        t=ease((f-12)/(NS-1-12)) if f>12 else 0;d=f/12*.0
        A=(-38+min(f,12)*.12,0,3.5,0,0,(4.5 if not por else 1.9),(34 if not por else 73));B=(-3.4,O,Z,0,O,Z,28)
        x=-math.exp(math.log(-A[0])*(1-t)+math.log(3.4)*t);u=min(1,t*1.25);u=u*u*(3-2*u)
        look(cam,(x,A[1]+(B[1]-A[1])*u,A[2]+(B[2]-A[2])*u),(0,A[4]+(B[4]-A[4])*u,A[5]+(B[5]-A[5])*u),A[6]+(B[6]-A[6])*t)
    else:
        t=1-(1-min(1,f/(NE-1)))**2.2
        look(cam,(-22-13*t,0,2.6+2.6*t),(0,0,(3.9-.2*t) if not por else 2.2-.6*t),(29 if not por else 55+7*t))
film(V,NS if V=='s' else NE,W,H,spp,rng(NS if V=='s' else NE),upd,cam,out)
