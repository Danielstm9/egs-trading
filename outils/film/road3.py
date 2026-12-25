# Plans 2 et 4 : autoroute 2 x 3 voies, ville au loin, circulation, flou de vitesse (VAR=b jour, VAR=d tombée de la nuit)
from lib import *
V=os.environ['VAR'];W,H,spp,rng,out=args();N=40;NIGHT=V=='d'
s=setup(W,H,spp,.05 if not NIGHT else .35,'AgX - High Contrast');s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;random.seed(7)
if not NIGHT:sky((1,.97,.93),pi*.5,1.0,'sunrise',cam=[(0,(.88,.80,.72)),(.05,(.66,.70,.74)),(.18,(.32,.48,.68)),(.45,(.12,.27,.52)),(1,(.05,.13,.33))],dust=1.05)
else:sky((.80,.36,.30),pi*.5,.42,'sunset',cam=[(0,(1,.46,.20)),(.04,(.86,.34,.22)),(.12,(.42,.18,.24)),(.3,(.12,.10,.22)),(1,(.03,.04,.11))],dust=.62)
root,wh,M,b=build(0);col=b.col;M['led'].b.inputs['Emission Strength'].default_value=90 if NIGHT else 40
X0,X1=-260,420;L=X1-X0;cx=(X0+X1)/2
def strip(mat,y0,y1,z=0):b.plane(mat,[(X0,y0,z),(X1,y0,z),(X1,y1,z),(X0,y1,z)])
ga=Mat('herbe',(.050,.062,.018),.9).bump(3,1,.15);c=ga.add('ShaderNodeTexCoord');n=ga.add('ShaderNodeTexNoise',_Scale=.09,_Detail=9);r=ga.add('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.35;e[0].color=(.024,.040,.010,1);e[1].position=.68;e[1].color=(.080,.080,.028,1);ga.k(c.outputs['Object'],n.inputs['Vector']);ga.k(n.outputs[0],r.inputs[0]);ga.k(r.outputs[0],ga.b.inputs['Base Color'])
b.plane(ga,[(-900,-900,-.5),(1100,-900,-.5),(1100,900,-.5),(-900,900,-.5)])
# enrobé : grain fin, traces de roulement, joints
ro=Mat('enrobe',(.05,.05,.052),.6);c=ro.add('ShaderNodeTexCoord');sp=ro.add('ShaderNodeSeparateXYZ');ro.k(c.outputs['Object'],sp.inputs[0]);wv=ro.add('ShaderNodeMath',operation='SINE');mu=ro.add('ShaderNodeMath',operation='MULTIPLY_ADD');mu.inputs[1].default_value=2*pi/1.8;mu.inputs[2].default_value=2.0;ro.k(sp.outputs[1],mu.inputs[0]);ro.k(mu.outputs[0],wv.inputs[0])
nz=ro.add('ShaderNodeTexNoise',_Scale=.35,_Detail=9);ro.k(c.outputs['Object'],nz.inputs['Vector']);ad=ro.add('ShaderNodeMath',operation='MULTIPLY_ADD');ad.inputs[1].default_value=.13;ro.k(wv.outputs[0],ad.inputs[0]);ro.k(nz.outputs[0],ad.inputs[2]);rp=ro.add('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].position=.3;e[0].color=(.026,.026,.028,1);e[1].position=.75;e[1].color=(.066,.065,.066,1);ro.k(ad.outputs[0],rp.inputs[0]);ro.k(rp.outputs[0],ro.b.inputs['Base Color'])
mr=ro.add('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.3;mr.inputs['From Max'].default_value=.75;mr.inputs['To Min'].default_value=.32 if NIGHT else .36;mr.inputs['To Max'].default_value=.62;ro.k(ad.outputs[0],mr.inputs['Value']);ro.k(mr.outputs[0],ro.b.inputs['Roughness'])
vo=ro.add('ShaderNodeTexVoronoi',_Scale=90);bp=ro.add('ShaderNodeBump',_Strength=.45,_Distance=.005);ro.k(c.outputs['Object'],vo.inputs['Vector']);ro.k(vo.outputs[0],bp.inputs['Height']);ro.k(bp.outputs[0],ro.b.inputs['Normal'])
strip(ro,-5.6,26.6)
lp=Mat('ligne',(.74,.74,.72),.5).bump(40,.4,.004)
for y in(-2.25,8.75,12.05,23.05):strip(lp,y-.11,y+.11,.005)
v=[];f=[]
for y in(1.45,5.05,15.75,19.35):
    x=X0
    while x<X1:k=len(v);v+=[(x,y-.075,.005),(x+3,y-.075,.005),(x+3,y+.075,.005),(x,y+.075,.005)];f.append((k,k+1,k+2,k+3));x+=13
b.mesh('tirets',v,f,lp,False)
# séparateur béton, glissières
cn=Mat('beton',(.36,.35,.33),.8).bump(9,.35,.01);cn.dirt(1.2,.6,.9)
def prism(mat,pr,name='prism'):b.mesh(name,[(x,y,z) for x in(X0,X1) for y,z in pr],[(i,i+len(pr),i+len(pr)+1,i+1) for i in range(len(pr)-1)],mat,False)
prism(cn,[(10.05,0),(10.05,.08),(10.22,.33),(10.30,.95),(10.50,.95),(10.58,.33),(10.75,.08),(10.75,0)])
gl=Mat('zinc',(.55,.56,.57),.32,.95);gl.dirt(3,.25,.5)
for y,q in((-5.95,1),(27.0,-1)):
    prism(gl,[(y,.45),(y+.05*q,.50),(y+.05*q,.55),(y,.60),(y+.05*q,.65),(y+.05*q,.70),(y,.75)])
    po=b.box(gl,X0,y-.10*q,.30,.10,.06,.90,0);m=po.modifiers.new('a','ARRAY');m.use_relative_offset=False;m.use_constant_offset=True;m.constant_offset_displace=(4,0,0);m.count=int(L/4)
# écrans acoustiques vitrés côté opposé
gs=Mat('verre',(.55,.70,.70),.05,0);gs.b.inputs['Alpha'].default_value=.28;gs.b.inputs['Specular IOR Level'].default_value=1
b.plane(gs,[(X0,29.5,.9),(X1,29.5,.9),(X1,29.5,3.8),(X0,29.5,3.8)]);b.box(cn,cx,29.5,.35,L,.25,1.2,0)
po=b.box('chassis',X0,29.5,2.0,.16,.18,3.9,0);m=po.modifiers.new('a','ARRAY');m.use_relative_offset=False;m.use_constant_offset=True;m.constant_offset_displace=(4,0,0);m.count=int(L/4);b.box('chassis',cx,29.5,3.85,L,.2,.1,0)
# lampadaires doubles
hl=Mat('lampe',(1,1,1),emit=(1,.80,.55),es=140 if NIGHT else 1.5);mt=Mat('mat',(.30,.31,.33),.4,.8);n0=len(b.objs)
b.lathe(mt,[(.12,0),(.10,1),(.06,12.4),(.0001,12.4)],20,'z',None,(0,10.4,.9))
for q in(-1,1):b.tube(mt,[(0,10.4,12.6),(0,10.4+q*1.2,13.25),(0,10.4+q*2.6,13.45)],.04);b.box(mt,0,10.4+q*3.0,13.45,.32,.95,.10,.03);b.box(hl,0,10.4+q*3.0,13.39,.24,.75,.02,0)
ob=b.objs[n0:];del b.objs[n0:];lm=join(ob,'lampadaire',col)
for x in range(X0+15,X1,38):
    inst(lm,col,(x,0,0))
    if NIGHT and -90<x<190:
        for q in(-1,1):area((x,10.4+q*3.2,13.2),(x,10.4+q*5,0),.7,900,(1,.74,.46))
# portiques avec panneaux
def panel(path,lines,arrow=True):
    im=Image.new('RGB',(1500,900),(255,255,255));d=ImageDraw.Draw(im);d.rounded_rectangle((14,14,1485,885),50,fill=(9,58,150));F=ImageFont.truetype('tex/o600.ttf',190)
    for i,t in enumerate(lines):d.text((110,70+i*225),t,(255,255,255),font=F)
    x=1270;d.rectangle((x-26,520,x+26,740),fill=(255,255,255));d.polygon([(x-110,720),(x+110,720),(x,850)],fill=(255,255,255));im.save(path)
from PIL import Image,ImageDraw,ImageFont
panel('tex/p1.png',['Paris','Lille']);panel('tex/p2.png',['Lyon','Marseille']);panel('tex/p3.png',['Bordeaux','Toulouse'])
def sign(x,y,t):
    m=Mat('pan'+t,(.5,.5,.5),.35);i=m.add('ShaderNodeTexImage',image=img(t));c=m.add('ShaderNodeTexCoord');m.k(c.outputs['UV'],i.inputs[0]);m.k(i.outputs[0],m.b.inputs['Base Color']);m.k(i.outputs[0],m.b.inputs['Emission Color']);m.b.inputs['Emission Strength'].default_value=.55 if NIGHT else .12
    return m
SM=[sign(0,0,t) for t in('p1.png','p2.png','p3.png')]
n0=len(b.objs)
for z in(6.6,7.8):
    for x in(-.5,.5):b.tube(mt,[(x,-7,z),(x,10.4,z)],.075)
for k in range(15):y=-7+k*1.16;s_=1 if k%2 else -1;b.tube(mt,[(-.5,y,7.2-.6*s_),(-.5,y+1.16,7.2+.6*s_)],.035);b.tube(mt,[(.5,y,7.2-.6*s_),(.5,y+1.16,7.2+.6*s_)],.035);b.tube(mt,[(-.5,y,7.8),(.5,y,7.8)],.03)
for y in(-7,10.4):b.box(mt,0,y,3.9,.45,.40,8.2,.02)
for y,m in((-.35,SM[0]),(3.25,SM[1]),(6.85,SM[2])):
    b.box('steel',-.64,y,7.25,.06,3.35,2.05,0);b.plane(m,[(-.675,y+1.67,6.23),(-.675,y-1.67,6.23),(-.675,y-1.67,8.27),(-.675,y+1.67,8.27)])
ob=b.objs[n0:];del b.objs[n0:];ob[0:0]=[];pg=join(ob,'portique',col)
for x in((44,150,290) if not NIGHT else (75,185,300)):inst(pg,col,(x,0,0))
# pont au-dessus de l'autoroute
bx=215 if not NIGHT else 235
b.box(cn,bx,10,8.0,11,95,1.1,.05);b.box(cn,bx,10,7.2,8,95,.7,.05);b.box(gl,bx-5.4,10,9.1,.06,95,1.0,0);b.box(gl,bx+5.4,10,9.1,.06,95,1.0,0)
for y in(-8.5,10.4,29):b.box(cn,bx,y,3.4,1.2,1.2,7.0,.10)
# arbres et talus
lf=[Mat('feuille%d'%i,q,.55) for i,q in enumerate([(.040,.070,.014),(.060,.075,.018)])];bk=Mat('ecorce',(.07,.05,.035),.9);tr=[]
for k in range(2):
    R=random.Random(k);Hh=[9,7][k];n0=len(b.objs);b.tube(bk,[(0,0,-.2),(.08,.03,Hh*.35),(-.05,.08,Hh*.75)],.14);cl=[]
    for i in range(18):a=R.random()*6.28;z=Hh*(.32+.62*R.random());q=(1-abs(z/Hh-.6)*1.5)*Hh*.26*R.uniform(.5,1);cl.append(((cos(a)*q,sin(a)*q,z),Hh*R.uniform(.10,.17)))
    v=[];f=[]
    for i in range(15000):
        p,q=cl[R.randrange(18)];d=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.8))).normalized()*q*R.random()**.4;c0=Vector(p)+d;u=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized();w_=u.orthogonal().normalized();l=R.uniform(.07,.13);j=len(v);v+=[tuple(c0-u*l),tuple(c0+w_*l*.55),tuple(c0+u*l),tuple(c0-w_*l*.55)];f.append((j,j+1,j+2,j+3))
    b.mesh('feuillage',v,f,lf[k],False);ob=b.objs[n0:];del b.objs[n0:];tr.append(join(ob,'arbre%d'%k,col))
R=random.Random(4)
for i in range(420):
    sd=R.random()<.45;o=inst(tr[R.randrange(2)],col,(R.uniform(X0,X1+120),-R.uniform(13,46) if sd else R.uniform(34,75),-.5),R.random()*6.28);q=R.uniform(.6,1.2);o.scale=(q,q,q)
# ville : tours vitrées aux fenêtres éclairées
def tower(k):
    m=Mat('tour%d'%k,(.10,.12,.15),.12,.3);c=m.add('ShaderNodeTexCoord');mp=m.add('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.9,1.0,1);br=m.add('ShaderNodeTexBrick',_Scale=1,_Brick_Width=[1.6,2.4,3.2][k],_Row_Height=3.4,_Mortar_Size=.16,_Bias=-.55 if NIGHT else -.9);br.offset=0;br.inputs['Color1'].default_value=(.05,.07,.09,1);br.inputs['Color2'].default_value=(.9,.62,.34,1) if NIGHT else (.35,.42,.48,1);br.inputs['Mortar'].default_value=(.10,.10,.11,1)
    m.k(c.outputs['UV'],mp.inputs[0]);m.k(mp.outputs[0],br.inputs['Vector']);m.k(br.outputs[0],m.b.inputs['Base Color'])
    if NIGHT:
        sb=m.add('ShaderNodeMath',operation='GREATER_THAN');sb.inputs[1].default_value=.34;bw=m.add('ShaderNodeRGBToBW');m.k(br.outputs[0],bw.inputs[0]);m.k(bw.outputs[0],sb.inputs[0]);ml=m.add('ShaderNodeMath',operation='MULTIPLY');ml.inputs[1].default_value=5;m.k(sb.outputs[0],ml.inputs[0]);m.k(ml.outputs[0],m.b.inputs['Emission Strength']);m.b.inputs['Emission Color'].default_value=(1,.68,.36,1)
    return m
TW=[tower(k) for k in range(3)]
def building(x,y,w,d,h,m):
    v=[(x-w/2,y-d/2,-1),(x+w/2,y-d/2,-1),(x+w/2,y+d/2,-1),(x-w/2,y+d/2,-1)];v+=[(a,c_,h) for a,c_,_ in v];F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)];o=b.mesh('tour',v,F,m,False);u=o.data.uv_layers.new()
    for i,(a,q) in enumerate(((w,h),(d,h),(w,h),(d,h),(.1,.1))):
        for j,(p,t) in enumerate(((0,0),(a,0),(a,q),(0,q))):u.data[i*4+j].uv=(p+x,t)
R=random.Random(12)
for i in range(230):
    a=R.uniform(-.55,.55);bk_=i>=110;D=R.uniform(520,900);D=D*(.85 if bk_ else 1);x=(60+D*cos(a)) if not bk_ else -40-D*cos(a);y=10+D*sin(a)*1.2;c_=math.exp(-((a-(.16 if not bk_ else .22))/.20)**2);h=R.uniform(14,40)+c_*R.uniform(20,130)
    building(x,y,R.uniform(16,34),R.uniform(16,34),h,TW[R.randrange(3)])
for i in range(70):
    sd=1 if R.random()<.6 else -1;building(R.uniform(-250,480),10+sd*R.uniform(95,330),R.uniform(18,50),R.uniform(16,40),R.uniform(8,30),TW[R.randrange(3)])
# voitures : carrosserie lissée, vitrages, feux
def car(k,colr,kind):
    n0=len(b.objs);Lc=[4.6,4.75,4.4][kind];hh=[1.45,1.66,1.48][kind];pt=Mat('carro%d'%k,colr,.25,.4,1);gg=Mat('vitre%d'%k,(.008,.009,.011),.04,0,1)
    st=[(0,.42,.60,.60,.70),(.03,.30,.74,.74,.82),(.10,.24,.80,.80,.88),(.24,.22,.92,.94,.91),(.30,.22,.95,1.00,.92),(.42,.22,.96,hh-.08,.92),(.52,.22,.97,hh,.92),(.68,.22,.98,hh-.02,.92),(.82,.22,1.0,hh-.16 if kind!=0 else hh-.24,.91),(.93,.26,1.0,1.06 if kind!=1 else hh-.45,.88),(.985,.32,.92,.94,.82),(1,.42,.80,.80,.74)]
    v=[];f=[];mi=[];m=11
    for t,z0,zb,zr,hw in st:
        x=Lc/2-t*Lc;roof=zr-zb;rw=hw*(.76 if roof>.2 else .90)
        for y,z in((-hw*.90,z0),(-hw,z0+.16),(-hw*1.0,zb-.12),(-hw*.965,zb),(-rw,zr-.05*min(1,roof*3)),(0,zr+.02),(rw,zr-.05*min(1,roof*3)),(hw*.965,zb),(hw,zb-.12),(hw,z0+.16),(hw*.90,z0)):v.append((x,y,z))
    for i in range(len(st)-1):
        for j in range(m-1):
            f.append((i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j));side=j in(3,6);mid=j in(4,5);mi.append(1 if (side and 4<=i<=8) or(mid and i in(4,)) or(mid and i==(8 if kind!=1 else 8)) else 0)
    f+=[tuple(range(m)),tuple(range((len(st)-1)*m,len(st)*m))[::-1]];mi+=[0,0]
    o=b.mesh('car',v,f,pt);o.data.materials.append(gg.m);o.data.polygons.foreach_set('material_index',mi);q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=2
    for x in(Lc*.315,-Lc*.30):
        for y in(-.80,.80):b.cyl('rubber',.34,.24,(x,y,.34),'y',40,None,.03);b.cyl('alu',.235,.25,(x,y,.34),'y',30);b.cyl('black',.40,.20,(x,y*.98,.37),'y',36)
    for y in(-.62,.62):b.box('led',Lc/2-.13,y,.70,.10,.30,.07,.02);b.box('tail',-Lc/2+.05,y,.86,.08,.36,.07,.02)
    ob=b.objs[n0:];del b.objs[n0:];return join(ob,'voiture%d'%k,col)
CR=[car(0,(.55,.56,.57),0),car(1,(.012,.013,.016),1),car(2,(.04,.075,.14),2),car(3,(.70,.70,.68),1),car(4,(.13,.13,.135),0)]
R=random.Random(21);cars=[]
for y,v_,n,x0,x1 in((3.25,1.32,8,-150,200),(6.85,1.62,7,-170,190),(13.9,-1.35,9,-60,420),(17.5,-1.5,9,-60,430),(21.1,-1.15,7,-60,400),(-.35,1.12,3,70,230)):
    for i in range(n):
        x=x0+(x1-x0)*(i+R.uniform(.1,.7))/n
        if y==3.25 and -26<x<14:continue
        cars.append((inst(CR[R.randrange(5)],col,(x,y,0),0 if v_>0 else pi),x,v_))
sl=bpy.data.lights.new('s','SUN');sl.energy=4.2 if not NIGHT else .7;sl.angle=.01;sl.color=(1,.90,.78) if not NIGHT else (1,.50,.28);so=bpy.data.objects.new('s',sl);col.objects.link(so);so.rotation_euler=Vector((-.62,.55,-.50) if not NIGHT else (-.85,.36,-.14)).to_track_quat('-Z','Y').to_euler()
if NIGHT:
    for y in(-.95,.95):
        q=bpy.data.lights.new('ph','SPOT');q.energy=350;q.spot_size=1.0;q.spot_blend=.8;q.color=(1,.95,.88);q.shadow_soft_size=.08;o=bpy.data.objects.new('ph',q);col.objects.link(o);o.parent=root;o.location=(.12,y,.86);o.rotation_euler=Vector((1,0,-.10)).to_track_quat('-Z','Y').to_euler()
freeze();cam=camera((0,-10,3),(0,0,2),30,8,(0,0,2));VX=1.4
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.8
if not NIGHT:
    K=[(0,(17,-4.3,1.25,1,-.1,2.3,27)),(13,(12.5,-8.8,3.0,-2.5,0,2.0,25)),(26,(-4,-12.5,3.6,-6.5,.5,1.8,25)),(39,(-11.96,-4.9,.75,-11.96,0,.56,34))]
    KP=[(0,(17,-4.3,1.25,1,-.1,2.6,30)),(13,(13,-9,3.2,-1.5,0,2.2,28)),(26,(-3,-14,4,-6,.5,2.0,26)),(39,(-11.96,-4.9,.75,-11.96,0,.56,34))]
else:
    K=[(0,(-44,-8,13,8,3,1.5,27)),(14,(-22,-13,9,2,2,1.4,25)),(27,(8,-10.5,3.4,-3,.2,1.9,25)),(39,(15,-3.9,1.15,1,-.1,2.35,28))]
    KP=[(0,(-44,-6,13,8,2,1.5,30)),(14,(-22,-12,9,2,1,1.6,28)),(27,(9,-10.5,3.6,-2,.2,2.1,27)),(39,(15.5,-3.9,1.15,1,-.1,2.6,30))]
def state(f,por,key,f0):
    d=f*VX;root.location=(d,-.35,.004*sin(f*1.7));spin(wh,d)
    for o,x,v_ in cars:o.location.x=x+v_*f*(VX/1.15)*.95;o.keyframe_insert('location',frame=key)
    k=keys(f0,KP if por else K);look(cam,(k[0]+d,k[1],k[2]),(k[3]+d,k[4],k[5]),k[6],(k[3]+d,-1.3,1.5),7)
    root.keyframe_insert('location',frame=key);cam.keyframe_insert('location',frame=key);cam.keyframe_insert('rotation_euler',frame=key)
    for w,_ in wh:w.keyframe_insert('rotation_euler',frame=key)
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
def upd(f,por):state(f-.5,por,0,f);state(f+.5,por,2,f);s.frame_set(1)
film(V,N,W,H,spp,rng(N),upd,cam,out)
