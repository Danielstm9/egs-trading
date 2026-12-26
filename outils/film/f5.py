# Plan 5 : arrivée chez le client, marche arrière à quai
from lib import *
W,H,spp,rng,out=args();N=58
s=setup(W,H,spp,-.35,'AgX - Medium High Contrast');s.cycles.max_bounces=5;root,wh,M,b=build(0);random.seed(3)
def ground(lo,hi,wet,col=(.045,.044,.046)):
    g=Mat('sol',col,.5);c=g.add('ShaderNodeTexCoord');n=g.add('ShaderNodeTexNoise',_Scale=.28,_Detail=7);r=g.add('ShaderNodeMapRange');r.inputs['From Min'].default_value=lo;r.inputs['From Max'].default_value=hi;r.inputs['To Min'].default_value=.55;r.inputs['To Max'].default_value=wet
    g.k(c.outputs['Object'],n.inputs['Vector']);g.k(n.outputs[0],r.inputs['Value']);g.k(r.outputs[0],g.b.inputs['Roughness']);f=g.add('ShaderNodeTexVoronoi',_Scale=75);f2=g.add('ShaderNodeTexNoise',_Scale=240,_Detail=3);bp=g.add('ShaderNodeBump',_Distance=.007);b2=g.add('ShaderNodeBump',_Distance=.003)
    for x in(f,f2):g.k(c.outputs['Object'],x.inputs['Vector'])
    g.k(f.outputs[0],bp.inputs['Height']);g.k(r.outputs[0],bp.inputs['Strength']);g.k(f2.outputs[0],b2.inputs['Height']);g.k(r.outputs[0],b2.inputs['Strength']);g.k(bp.outputs[0],b2.inputs['Normal']);g.k(b2.outputs[0],g.b.inputs['Normal']);return g
warm=Mat('neon',(1,1,1),emit=(1,.72,.42),es=14);clad=Mat('bardage',(.055,.050,.055),.45,.4);clad.dirt(2,.35,.6);conc=Mat('beton',(.25,.24,.23),.8).bump(14,.3,.01)
def cladding(x0,x1,z0,z1,y,mat=clad,face=-1,axis='x'):
    n=int((x1-x0)/.30);v=[];f=[]
    for i in range(n):
        X=x0+i*.30
        for dx,d in((0,0),(.09,0),(.12,.04),(.27,.04),(.30,0)):
            for z in(z0,z1):v.append((X+dx,y+face*d,z) if axis=='x' else (y+face*d,X+dx,z))
    for k in range(n*5-1):q=(2*k,2*k+2,2*k+3,2*k+1);f.append(q)
    return b.mesh('clad',v,f,mat,False)
photosky('belfast_sunset_puresky',-146,1.0)
ga=Mat('herbe',(.030,.034,.012),.9).bump(5,1,.12);b.plane(ga,[(-300,-400,-.04),(700,-400,-.04),(700,400,-.04),(-300,400,-.04)])
X=105;wy=33;TY=13.0
b.plane(asphalt(.50,.62,.06,(.055,.053,.052)),[(38,-120,0),(X,-120,0),(X,120,0),(38,120,0)])
lp=Mat('ligne',(.62,.60,.57),.6).bump(40,.4,.004);yl=Mat('jaune',(.62,.36,.03),.6)
docks=[-28.6+5.2*k for k in range(12)]
# places à quai, sens de circulation, bordures
for y in[d-2.6 for d in docks]+[docks[-1]+2.6]:b.plane(lp,[(X-19,y-.07,.004),(X-1,y-.07,.004),(X-1,y+.07,.004),(X-19,y+.07,.004)])
for k in range(-14,15):b.plane(lp,[(74,k*7-1.5,.004),(74.14,k*7-1.5,.004),(74.14,k*7+1.5,.004),(74,k*7+1.5,.004)])
for y in(-52,50):b.box(conc,X-14,y,.08,46,.3,.16,.03);b.plane(ga,[(X-37,y,.1),(X+9,y,.1),(X+9,y+60*(1 if y>0 else -1),.1),(X-37,y+60*(1 if y>0 else -1),.1)])
# bâtiment
mc=Mat('bard2',(.085,.020,.032),.42,.3);mc.dirt(1,.35,.55);cladding(-wy,wy,1.0,11,X,mc,-1,'y');b.box(conc,X+.1,0,.5,.4,2*wy,1.0,.02);b.box('black',X+15,0,11.2,31,2*wy+.6,.6,.03);b.box('black',X+16,0,5.5,28,2*wy-.2,10.8,0)
inn=Mat('int',(1,.8,.6),.8,emit=(1,.68,.38),es=1.8)
for k,y in enumerate(docks):
    op=abs(y-TY)<.1 or k in(2,)
    b.box(inn if op else 'white',X-.10,y,2.75,.1,2.9,3.1,.02)
    b.box('black',X-.35,y,4.55,.7,3.7,.6,.05);b.box('black',X-.35,y-1.7,2.7,.7,.42,3.5,.05);b.box('black',X-.35,y+1.7,2.7,.7,.42,3.5,.05)
    for q in(-1,1):b.box('black',X-.25,y+q*1.2,.85,.25,.3,.5,.03);b.tube(yl,[(X-3,y+q*1.75,.16),(X-.6,y+q*1.75,.16)],.07)
    b.box(warm,X-.40,y,5.5,.25,1.3,.10,.02)
    c=bpy.data.curves.new('n','FONT');c.font=bpy.data.fonts.load(os.path.abspath('tex/o600.ttf'),check_existing=True);c.body=str(12-k);c.size=1.5;c.align_x='CENTER';c.extrude=.01;o=bpy.data.objects.new('n',c);b.link(o,'white');o.location=(X-.16,y,6.15);o.rotation_euler=(pi/2,0,-pi/2)
# camion reculé à quai
root.rotation_euler=(0,0,pi);root.location=(X-.75-16.38,TY,0)
# palettes déchargées
lm=Mat('enseigne',(.10,.010,.022),.3,.2,.6);cap=8;word='EXÉCUTION';ws=[]
for ch in word:ws.append(text(b,ch,lm,cap,.9,.06))
gap=.95;tot=sum(w for _,w in ws)+gap*8;y=tot/2
for (o,w),ch in zip(ws,word):
    if o:bb=min(v[0] for v in o.bound_box);o.location=(X+1.5,y+bb,12.6);o.rotation_euler=(pi/2,0,-pi/2);[b.box('black',X+1.8,y-w*q,12,.25,.25,1.6,.02) for q in(.25,.75)]
    y-=w+gap
b.box('black',X+1.8,0,12.45,.3,tot,.3,.03)
sl=bpy.data.lights.new('s','SUN');sl.energy=1.6;sl.angle=.03;sl.color=(1,.62,.34);so=bpy.data.objects.new('s',sl);b.col.objects.link(so);so.rotation_euler=Vector((.80,.54,-.16)).to_track_quat('-Z','Y').to_euler()
# collines lointaines
v=[];f=[];n=160
for i in range(n+1):y=-420+i*840/n;v+=[(420,y,-1),(420,y,9+9*sin(i*.07)+5*sin(i*.19+1)+1.5*sin(i*.9))]
for i in range(n):f.append((2*i,2*i+2,2*i+3,2*i+1))
b.mesh('hill',v,f,Mat('coll',(.20,.09,.08),1,emit=(.55,.24,.17),es=.45))
area((66,-6,9),(90,TY,1.5),8,2600,(1,.74,.56));area((70,24,7),(92,TY,2),5,900,(.75,.72,1))

M['led'].b.inputs['Emission Strength'].default_value=26
XE=X-.75-16.38
HZ=((.30,.24,.30),2400,.55);R=random.Random(8);col=b.col
phototrees(b,col,R,[(R.uniform(X+34,X+70),R.uniform(-150,190),-.1) for _ in range(90)]+[(R.uniform(X-60,X+30),R.choice([-1,1])*R.uniform(95,135),-.1) for _ in range(70)],(.7,1.1))
bd=buildings(b,col,True,HZ)
for i in range(70):k=R.choice([3,4,5,6,7,8,9]);inst(bd[k],col,(R.uniform(X+90,X+420),R.uniform(-420,460),0),R.uniform(-.3,.3)+R.choice([0,pi/2]))
# trajectoire : arrive par la droite, tourne à gauche, puis recule tout droit
pts=[];RAD=10;x0=79.0
for i in range(4000):
    q=i*.02;L1=TY-1.5-RAD+42
    if q<L1:p=(x0,-42+q)
    elif q<L1+RAD*pi/2:a=(q-L1)/RAD;p=(x0-RAD+RAD*cos(a),TY-1.5-RAD+RAD*sin(a))
    else:p=(x0-RAD-(q-L1-RAD*pi/2),TY-1.5+1.5*min(1,(q-L1-RAD*pi/2)/9))
    pts.append(p)
SQ=L1+RAD*pi/2+13;tail=(x0,-42-11.0);PO=[]
for p in pts[:int(SQ/.02)]:
    dx,dy=p[0]-tail[0],p[1]-tail[1];l=math.hypot(dx,dy);tail=(p[0]-dx/l*11,p[1]-dy/l*11);PO.append((p[0],p[1],math.atan2(dy,dx)))
PE=PO[-1]
cam=camera((60,-1,2),(X,0,7),23.5,None);S0=22.0
def upd(f,por):
    if f<=27:
        q=S0+(SQ-S0)*(1-(1-f/27)**1.7);x,y,h=PO[min(len(PO)-1,int(q/.02))];d=q
    else:
        t=ease((f-29)/21);x=PE[0]+(XE-PE[0])*t;u=ease(t*1.5);y=PE[1]+(TY-PE[1])*u;h=PE[2]+(pi-PE[2])*u;d=SQ-(XE-PE[0])*t
    root.location=(x,y,0);root.rotation_euler=(0,0,h);spin(wh,d)
    K=[(0,(55,-13,1.7,79,-13,3.0,24)),(13,(52,-10,2.0,80,1,3.6,23)),(27,(46,-9,2.8,76,8.5,3.4,23)),(42,(66.5,1.5,1.9,96,12,2.6,24)),(57,(60.5,-1.2,2.0,X,-.6,7.0,23.5))]
    if por:K=[(0,(50,-14,1.8,79,-13,4.0,17)),(13,(48,-8,2.2,82,2,4.4,16)),(27,(46,-4,2.8,84,10,4,16)),(42,(62,3,1.9,96,12.5,3.2,16)),(57,(37,-1.0,2.4,X,-.4,8.2,17.5))]
    k=keys(f,K);k=k[:6]+(k[6]*(keys(f,[(0,(1.6,)),(14,(1.8,)),(27,(1.7,)),(42,(1.6,)),(57,(1.85,))])[0] if por else 1),);look(cam,k[:3],k[3:6],k[6])
film('e',N,W,H,spp,rng(N),upd,cam,out)
