# Plans 2 et 4 : le camion roule (VAR=b au matin, VAR=d en fin de journée)
from lib import *
V=os.environ['VAR'];W,H,spp,rng,out=args();N=40
s=setup(W,H,spp,.1,'AgX - High Contrast');s.cycles.max_bounces=5;random.seed(7)
if V=='b':sky((1,.93,.86),pi*.5,.95,'sunrise',cam=[(0,(.95,.74,.56)),(.05,(.80,.70,.66)),(.18,(.42,.52,.68)),(.45,(.16,.29,.52)),(1,(.06,.14,.33))],dust=1.05)
else:sky((1,.62,.36),pi*.5,.75,'sunset',cam=[(0,(1,.52,.22)),(.05,(1,.46,.24)),(.16,(.74,.32,.30)),(.4,(.30,.20,.34)),(1,(.09,.10,.22))],dust=1.05)
root,wh,M,b=build(0);col=b.col;M['led'].b.inputs['Emission Strength'].default_value=30
ga=Mat('herbe',(.050,.062,.018),.9).bump(5,1,.12);c=ga.add('ShaderNodeTexCoord');n=ga.add('ShaderNodeTexNoise',_Scale=.06,_Detail=8);r=ga.add('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.35;e[0].color=(.030,.045,.010,1);e[1].position=.68;e[1].color=(.120,.100,.032,1);ga.k(c.outputs['Object'],n.inputs['Vector']);ga.k(n.outputs[0],r.inputs[0]);ga.k(r.outputs[0],ga.b.inputs['Base Color'])
b.plane(ga,[(-500,-500,-.05),(700,-500,-.05),(700,500,-.05),(-500,500,-.05)])
b.plane(asphalt(.52,.66,.12 if V=='d' else .30),[(-500,-3.8,0),(700,-3.8,0),(700,7.2,0),(-500,7.2,0)])
lp=Mat('ligne',(.66,.65,.62),.6).bump(40,.4,.004)
for y in(-2.3,5.6):b.plane(lp,[(-500,y-.08,.004),(700,y-.08,.004),(700,y+.08,.004),(-500,y+.08,.004)])
for i in range(40):x=-130+i*9;b.plane(lp,[(x,1.58,.004),(x+3,1.58,.004),(x+3,1.72,.004),(x,1.72,.004)])
# glissière et balises
gl=Mat('zinc',(.50,.51,.52),.35,.9);v=[];f=[];pr=[(0,.45),(.05,.50),(.05,.55),(0,.60),(.05,.65),(.05,.70),(0,.75)]
for X in(-130,260):v+=[(X,7.9-d,z) for d,z in pr]
b.mesh('rail',v,[(i,i+7,i+8,i+1) for i in range(6)],gl,False)
for i in range(98):b.box(gl,-128+i*4,8.0,.35,.10,.06,.75,0)
for i in range(16):b.box('white',-120+i*24,-4.5,.5,.12,.10,1.05,.02);b.box('black',-120+i*24,-4.5,.86,.124,.104,.18,0)
v=[];f=[]
for i in range(90000):
    x=-60+random.random()*190;sd=random.random()<.6;y=(-3.9-random.random()**1.8*11) if sd else (7.3+random.random()**1.7*10);h=random.uniform(.06,.30);a=random.random()*pi;w=.007;lx,ly=random.uniform(-.09,.09),random.uniform(-.09,.09);k=len(v)
    v+=[(x-w*cos(a),y-w*sin(a),-.05),(x+w*cos(a),y+w*sin(a),-.05),(x+lx,y+ly,h)];f.append((k,k+1,k+2))
b.mesh('brins',v,f,Mat('brin',(.10,.11,.030),.6),False)
# arbres : troncs, branches et feuillage en petites feuilles
lf=[Mat('feuille%d'%i,q,.55) for i,q in enumerate([(.045,.075,.014),(.075,.085,.018),(.035,.058,.016)])];bk=Mat('ecorce',(.07,.05,.035),.9);tr=[]
for k in range(3):
    R=random.Random(k);Hh=[8,10,6.5][k];n0=len(b.objs);b.tube(bk,[(0,0,-.2),(.08,.03,Hh*.35),(-.05,.08,Hh*.75)],.14);cl=[]
    for i in range(16):
        a=R.random()*6.28;z=Hh*(.36+.60*R.random());q=(1-abs(z/Hh-.6)*1.5)*Hh*.26*R.uniform(.5,1);p=(cos(a)*q,sin(a)*q,z);cl.append((p,Hh*R.uniform(.10,.17)));b.tube(bk,[(0,.03,z*.72),(p[0]*.6,p[1]*.6,z*.92),p],.035)
    v=[];f=[]
    for i in range(15000):
        p,q=cl[R.randrange(16)];d=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.8))).normalized()*q*R.random()**.4;c0=Vector(p)+d;u=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized();w_=u.orthogonal().normalized();l=R.uniform(.07,.13);j=len(v);v+=[tuple(c0-u*l),tuple(c0+w_*l*.55),tuple(c0+u*l),tuple(c0-w_*l*.55)];f.append((j,j+1,j+2,j+3))
    b.mesh('feuillage',v,f,lf[k],False);ob=b.objs[n0:];del b.objs[n0:];tr.append(join(ob,'arbre%d'%k,col))
R=random.Random(4)
for i in range(330):
    sd=R.random()<.5;x=R.uniform(-150,420);y=(-R.uniform(17,75) if sd else R.uniform(15,90))
    if i>210:y=R.uniform(100,190)*(1 if sd else -1)
    o=inst(tr[R.randrange(3)],col,(x,y,-.05),R.random()*6.28);q=R.uniform(.7,1.35);o.scale=(q,q,q*R.uniform(.9,1.15))
for q,(D,Hh,cc) in enumerate(((330,16,(.10,.12,.10)),(520,40,(.17,.19,.24)))):
    v=[];f=[];n=240
    for i in range(n+1):
        a=i/n*6.2832;hh=Hh*(.55+.25*sin(a*7+q)+.16*sin(a*17+2*q)+.06*sin(a*43));v+=[(60+D*cos(a),D*sin(a),-2),(60+D*cos(a),D*sin(a),max(1,hh))]
    b.mesh('hill',v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],Mat('coll%d'%q,cc,1,emit=cc if V=='b' else (.50,.22,.16),es=.35),True)
sl=bpy.data.lights.new('s','SUN');sl.energy=3.6 if V=='b' else 3.2;sl.angle=.012;sl.color=(1,.86,.70) if V=='b' else (1,.62,.34);so=bpy.data.objects.new('s',sl);col.objects.link(so);so.rotation_euler=Vector((-.55,.62,-.42) if V=='b' else (-.80,.42,-.20)).to_track_quat('-Z','Y').to_euler()
cam=camera((0,-10,3),(0,0,2),30,8,(0,0,2));WX=wh[0][0].matrix_world.translation
print('roue',[tuple(round(c,2) for c in w.matrix_world.translation) for w,_ in wh][:12])
VX=1.15
def upd(f,por):
    d=f*VX;root.location=(d,-.35,0);spin(wh,d);z=.012*sin(f*1.7);root.location.z=z*.4
    if V=='b':
        K=[(0,(24,-6.5,1.5,2,0,2.5,30)),(14,(14,-9.0,1.8,-2,0,2.2,27)),(27,(-2,-11.5,2.1,-6,0,2.0,28)),(39,(-11.96,-6.2,.62,-11.96,0,.53,44))]
        if por:K=[(0,(26,-6.0,1.5,2,0,3.0,24)),(14,(16,-10,1.8,-1,0,2.6,19)),(27,(-1,-14,2.1,-6,0,2.4,19)),(39,(-11.96,-6.2,.62,-11.96,0,.53,30))]
    else:
        K=[(0,(-34,-7,7.5,0,0,2.2,30)),(15,(-14,-15,6.0,-3,0,1.8,27)),(28,(9,-10,2.2,-1,0,2.0,27)),(39,(19,-4.6,1.2,2,0,2.3,30))]
        if por:K=[(0,(-36,-7,9,0,0,2.6,22)),(15,(-14,-18,7,-4,0,2,18)),(28,(11,-11,2.2,-1,0,2.4,18)),(39,(21,-4.6,1.2,2,0,2.8,23))]
    k=keys(f,K);k=k[:6]+(k[6]*(keys(f,([(0,(1.9,)),(14,(1.8,)),(27,(1.6,)),(39,(1.4,))] if V=='b' else [(0,(1.8,)),(15,(1.6,)),(28,(1.7,)),(39,(1.8,))]))[0] if por else 1),);look(cam,(k[0]+d,k[1],k[2]),(k[3]+d,k[4],k[5]),k[6],(k[3]+d,-1.3,1.5),7)
film(V,N,W,H,spp,rng(N),upd,cam,out)
