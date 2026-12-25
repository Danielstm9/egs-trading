# Plan 2 : devant l'usine, le camion avance, les portes se ferment, il part
from lib import *
W,H,spp,rng,out=args();N=45
s=setup(W,H,spp,.1);s.cycles.max_bounces=5;root,wh,M,b=build(0);random.seed(3)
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
HZ=((.60,.66,.74),1500,.8);sky((1,.97,.93),pi*.5,1.0,'sunrise',cam=[(0,(.88,.80,.72)),(.05,(.66,.70,.74)),(.18,(.32,.48,.68)),(.45,(.12,.27,.52)),(1,(.05,.13,.33))],dust=1.05)
ga=Mat('herbe',(.030,.034,.012),.9).bump(5,1,.12);b.plane(ga,[(-300,-400,-.04),(700,-400,-.04),(700,400,-.04),(-300,400,-.04)])
X=105;wy=33;TY=13.0
b.plane(ground(.50,.62,.06,(.055,.053,.052)),[(38,-120,0),(X,-120,0),(X,120,0),(38,120,0)])
lp=Mat('ligne',(.62,.60,.57),.6).bump(40,.4,.004);yl=Mat('jaune',(.62,.36,.03),.6)
docks=[-28.6+5.2*k for k in range(12)]
# places à quai, sens de circulation, bordures
for y in[d-2.6 for d in docks]+[docks[-1]+2.6]:b.plane(lp,[(X-19,y-.07,.004),(X-1,y-.07,.004),(X-1,y+.07,.004),(X-19,y+.07,.004)])
for k in range(-14,15):b.plane(lp,[(74,k*7-1.5,.004),(74.14,k*7-1.5,.004),(74.14,k*7+1.5,.004),(74,k*7+1.5,.004)])
for y in(-52,50):b.box(conc,X-14,y,.08,46,.3,.16,.03);b.plane(ga,[(X-37,y,.1),(X+9,y,.1),(X+9,y+60*(1 if y>0 else -1),.1),(X-37,y+60*(1 if y>0 else -1),.1)])
# bâtiment
mc=Mat('bard2',(.42,.42,.41),.42,.3);mc.dirt(1,.35,.55);cladding(-wy,wy,1.0,11,X,mc,-1,'y');b.box(conc,X+.1,0,.5,.4,2*wy,1.0,.02);b.box('black',X+15,0,11.2,31,2*wy+.6,.6,.03);b.box('black',X+16,0,5.5,28,2*wy-.2,10.8,0)
inn=Mat('int',(1,.8,.6),.8,emit=(1,.68,.38),es=1.8)
for k,y in enumerate(docks):
    op=abs(y-TY)<.1 or k in(2,)
    b.box(inn if op else 'white',X-.10,y,2.75,.1,2.9,3.1,.02)
    b.box('black',X-.35,y,4.55,.7,3.7,.6,.05);b.box('black',X-.35,y-1.7,2.7,.7,.42,3.5,.05);b.box('black',X-.35,y+1.7,2.7,.7,.42,3.5,.05)
    for q in(-1,1):b.box('black',X-.25,y+q*1.2,.85,.25,.3,.5,.03);b.tube(yl,[(X-3,y+q*1.75,.16),(X-.6,y+q*1.75,.16)],.07)
    b.box(warm,X-.40,y,5.5,.25,1.3,.10,.02)
    c=bpy.data.curves.new('n','FONT');c.font=bpy.data.fonts.load(os.path.abspath('tex/o600.ttf'),check_existing=True);c.body='ABCDEFGHIJKL'[11-k];c.size=1.5;c.align_x='CENTER';c.extrude=.01;o=bpy.data.objects.new('n',c);b.link(o,'white');o.location=(X-.16,y,6.15);o.rotation_euler=(pi/2,0,-pi/2)
# camion reculé à quai
root.rotation_euler=(0,0,pi);root.location=(X-.75-16.38,TY,0)
# palettes déchargées
sl=bpy.data.lights.new('s','SUN');sl.energy=4.2;sl.angle=.01;sl.color=(1,.90,.78);so=bpy.data.objects.new('s',sl);b.col.objects.link(so);so.rotation_euler=Vector((.62,.42,-.55)).to_track_quat('-Z','Y').to_euler()
# collines lointaines
v=[];f=[];n=160
for i in range(n+1):y=-420+i*840/n;v+=[(420,y,-1),(420,y,9+9*sin(i*.07)+5*sin(i*.19+1)+1.5*sin(i*.9))]
for i in range(n):f.append((2*i,2*i+2,2*i+3,2*i+1))
b.mesh('hill',v,f,Mat('coll',(.20,.09,.08),1,emit=(.55,.24,.17),es=.45))
area((66,-6,9),(90,TY,1.5),8,2600,(1,.74,.56));area((70,24,7),(92,TY,2),5,900,(.75,.72,1))

M['led'].b.inputs['Emission Strength'].default_value=26
XE=X-.75-16.38
close=hinge_doors(root,b.col);col=b.col
kit=Kit(M,b,col);r=random.Random(3)
for i in range(11):
    for y in(-.82,0,.82):
        if i>7 or y<0:inst(kit.pal[r.randrange(3)],col,(-3.5-i*1.225,y,1.215),0,root)
area((-9.5,0,3.9),(-9.5,0,0),2.2,40,(1,.94,.86),2.0).parent=root
# clôture, arbres, immeubles au loin
tr=trees(b,col,3,HZ);R=random.Random(8)
for i in range(170):y=R.uniform(-120,150);o=inst(tr[R.randrange(3)],col,(R.uniform(-10,32),y,-.1),R.random()*6.28);q=R.uniform(.5,1.0);o.scale=(q,q,q)
bd=buildings(b,col,False,HZ)
for i in range(60):k=R.choice([3,4,5,6,7,8,9,7,9]);inst(bd[k],col,(R.uniform(-420,-60),R.uniform(-330,360),0),R.uniform(-.3,.3)+R.choice([0,pi/2]))
for i in range(75):b.box('steel',36,-110+i*3,1.0,.05,.05,2.0,0)
for z in(.3,.8,1.3,1.9):b.tube('steel',[(36,-110,z),(36,112,z)],.014)
haze(ga,*HZ);freeze()
cam=camera((60,-1,2),(X,0,7),23.5,None);cam.data.clip_end=6000;s.cycles.max_bounces=6
def upd(f,por):
    d=5.2*seg(f,1,11)+(0 if f<27 else 34*((f-27)/17)**1.9);root.location=(XE-d,TY,0);spin(wh,d);close(262*(1-seg(f,12,24)))
    K=[(0,(X-20,TY-15,3.4,X-9,TY+1,2.7,25)),(11,(X-3.4,TY-7.4,2.5,X-7.0,TY-.2,2.4,23)),(25,(X-1.6,TY-5.0,2.3,X-7.6,TY-.1,2.4,23)),(44,(X-1.6,TY-3.6,2.3,X-34,TY-.2,2.5,28))]
    if por:K=[(0,(X-22,TY-17,3.6,X-9,TY+1,3.2,22)),(11,(X-2.6,TY-6.6,2.6,X-7.0,TY,2.5,23)),(25,(X-1.4,TY-4.4,2.4,X-7.6,TY,2.5,24)),(44,(X-1.4,TY-3.4,2.4,X-34,TY-.2,3.0,28))]
    k=keys(f,K);look(cam,k[:3],k[3:6],k[6])
film('g',N,W,H,spp,rng(N),upd,cam,out)
