# ENTREPÔT : travelling avant dans une allée de racks jusqu'à la porte de quai ouverte sur le jour
from prod3 import *
import prod3
W,H,spp,rng,out=args();N=int(os.environ.get('N','96'))
s=setup(W,H,spp,float(os.environ.get('EXP','0')),'AgX - Medium High Contrast');s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.transparent_max_bounces=10;s.cycles.use_light_tree=True;s.cycles.use_fast_gi=True;s.cycles.fast_gi_method='ADD';s.cycles.sample_clamp_indirect=3
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(.9,.95,1,1);bg.inputs[1].default_value=.02;w.light_settings.ao_factor=.05;w.light_settings.distance=3.5
col=bpy.data.collections.new('scene');s.collection.children.link(col);M=mats();b=B(M,col);r=random.Random(5)
mo=Mat('montant',(.30,.31,.33),.42,.75).dirt(5,.35,.6);li_=Mat('lisse',(.150,.012,.026),.38,0,.25).dirt(4,.3,.55);pr=Mat('protec',(.70,.42,.02),.5).dirt(6,.4,.7);et=Mat('etiq',(.82,.82,.80),.5);no=Mat('noir',(.02,.02,.02),.5)
mur=Mat('mur',(.62,.63,.64),.55).dirt(1.2,.45,.7);toit=Mat('toit',(.50,.51,.52),.6);ipn=Mat('ipn',(.40,.41,.43),.5).dirt(3,.4,.6);lig=Mat('ligne',(.40,.385,.35),.6).dirt(9,.35,.8);led=Mat('ledE',(1,1,1),.3,emit=(1,.975,.94),es=42);jour=Mat('jour',(1,1,1),.5,emit=(.93,.97,1),es=9);gr=Mat('grille',(.45,.46,.48),.4,.8)
BAY=2.80;NB=16;PIT=2.12;NIV=4;FACE=1.62;PROF=1.05;XF=NB*BAY+3.2
sol=beton()
for nd in sol.n:
    if nd.type=='HUE_SAT':nd.inputs['Value'].default_value=3.3
tc=sol.add('ShaderNodeTexCoord');mp=sol.add('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.045,2.6,1);sol.k(tc.outputs['Object'],mp.inputs[0]);tn=sol.add('ShaderNodeTexNoise',_Scale=2.2,_Detail=5,_Roughness=.6);sol.k(mp.outputs[0],tn.inputs['Vector'])
tr_=sol.add('ShaderNodeMapRange');[setattr(tr_.inputs[k],'default_value',v) for k,v in(('From Min',.50),('From Max',.68),('To Min',0),('To Max',.62))];sol.k(tn.outputs[0],tr_.inputs['Value'])
src=sol.b.inputs['Base Color'].links[0].from_socket;mx_=sol.add('ShaderNodeMix',data_type='RGBA');sol.k(tr_.outputs[0],mx_.inputs['Factor']);sol.k(src,mx_.inputs['A']);mx_.inputs['B'].default_value=(.035,.034,.034,1);sol.k(mx_.outputs['Result'],sol.b.inputs['Base Color'])
b.box(sol,XF/2,0,-.05,XF+30,30,.10,0)
for i in range(int((XF+20)/6)):b.box(no,-10+i*6,0,.0006,.008,2*FACE,.0012,0)
for y in(-FACE+.13,FACE-.13):b.box(lig,XF/2-4,y,.0012,XF+6,.09,.002,0)
# --- une travée de rack, fusionnée puis répétée
def travee():
    n0=len(b.objs)
    for y in(.0,PROF):
        b.box(mo,0,y,NIV*PIT/2+.55,.10,.075,NIV*PIT+1.1,.004)
        for k in range(int((NIV*PIT+.9)/.10)):
            for q in(-.026,.026):b.box(no,q,y-.0382,.12+k*.10,.013,.002,.034,0)
        b.box(mo,0,y,.006,.17,.15,.012,.003)
    b.box(pr,0,-.075,.22,.17,.02,.42,.004);[b.box(pr,q,-.03,.22,.012,.10,.42,.003) for q in(-.082,.082)]
    for k in range(7):
        z=.35+k*1.25
        if z<NIV*PIT+.6:b.box(mo,0,PROF/2,z,.035,PROF,.035,.003);a=mt.atan2(1.25,PROF);b.box(mo,0,PROF/2,z+.62,.03,mt.hypot(PROF,1.25)*.98,.03,.003,rot=(a if k%2 else -a,0,0))
    for n in range(1,NIV+1):
        z=n*PIT-.065
        for y in(.0,PROF):
            b.box(li_,BAY/2,y-.012,z,BAY-.10,.045,.125,.006)
            for x in(.07,BAY-.07):b.box(li_,x,y-.044,z,.05,.006,.20,.002)
        for i in range(3):b.box(et,BAY/2+(i-1)*.90,-.0355,z,.115,.0015,.055,0);[b.box(no,BAY/2+(i-1)*.90-.04+j*.009,-.0365,z-.004,.0045 if j%3 else .002,.001,.030,0) for j in range(9)]
        for x in(.55,1.40,2.25):b.box(gr,x,PROF/2,z+.045,.05,PROF,.03,.003)
    ob=b.objs[n0:];del b.objs[n0:];bpy.context.view_layer.update();return join(ob,'travee',col)
TR=travee()
# --- palettes de cartons fermés : trois formats, ruban et étiquette
def cartons(nom,w,d,h,nx,ny,nz,sd):
    n0=len(b.objs);q=random.Random(sd);kr=[prod3.carton() for _ in range(3)]
    for i,k in enumerate(kr):
        for nd in k.n:
            if nd.type=='VALTORGB':
                for e in nd.color_ramp.elements:c=e.color;f=(1.0,.86,1.12)[i];e.color=(c[0]*f,c[1]*f,c[2]*f,1)
    rub=Mat('ruban',(.40,.27,.15),.16,0,.3);prod3.st.euro()
    for z in range(nz):
        for i in range(nx):
            for j in range(ny):
                x=(i-(nx-1)/2)*w+q.gauss(0,.002);y=(j-(ny-1)/2)*d+q.gauss(0,.002);zz=.145+(z+.5)*h;rt=(0,0,q.gauss(0,.006))
                b.box(q.choice(kr),x,y,zz,w-.005,d-.005,h-.003,.006,rot=rt)
                if i==0:
                    b.box(rub,x-w/2+.0015,y,zz,.0014,d*.985,.05,0) if 0 else b.box(rub,x-w/2+.0018,y,zz,.0012,.05,h*.97,0)
                    if q.random()<.8:b.box(et,x-w/2+.0010,y-d*.27,zz+h*.12,.0014,.10,.07,0);[b.box(no,x-w/2+.0002,y-d*.27-.036+k_*.010,zz+h*.12-.008,.0012,.005 if k_%3 else .0025,.036,0) for k_ in range(8)]
    # film étirable autour de la charge
    X,Y=nx*w/2+.006,ny*d/2+.006;Z0,Z1=.10,.145+nz*h+.004;v=[(-X,-Y,Z0),(X,-Y,Z0),(X,Y,Z0),(-X,Y,Z0),(-X,-Y,Z1),(X,-Y,Z1),(X,Y,Z1),(-X,Y,Z1)]
    ob=b.objs[n0:];del b.objs[n0:];bpy.context.view_layer.update();me=join(ob,nom,col)
    C=bpy.data.collections.new(nom);C.objects.link(bpy.data.objects.new(nom,me))
    fm=bpy.data.meshes.new('film_'+nom);fm.from_pydata(v,[],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);u=fm.uv_layers.new();P=[0,2*X,2*X+2*Y,4*X+2*Y,4*X+4*Y]
    for k in range(4):
        for i,(a_,z_) in enumerate(((P[k],Z0),(P[k+1],Z0),(P[k+1],Z1),(P[k],Z1))):u.data[k*4+i].uv=(a_,z_)
    fm.materials.append(prod3.st.fl.m);C.objects.link(bpy.data.objects.new('film_'+nom,fm));return C
PAL=monter(b,col)
PAL['c1']=cartons('c1',.40,.40,.30,3,2,5,1);PAL['c2']=cartons('c2',.30,.40,.235,4,2,7,2);PAL['c3']=cartons('c3',.60,.40,.36,2,2,4,3)
print('CONTENU',list(PAL))
BAS=['lessive_b','choco_b','huile_b','c1','c2','c3','lessive_b','huile_b','choco_b','gel','caps'];HAUT=BAS+['sucre','c1','c2','c3','gel']
def rack(x0,face,sens,nb,vide=.05):
    """face : y de la façade ; sens=+1 : le rack s'étend vers +y."""
    for i in range(nb+1):
        if i<nb:o=inst(TR,col,(x0+i*BAY,face,0));o.scale.y=sens
        else:
            o=inst(TR,col,(x0+i*BAY,face,0));o.scale=(1,sens,1);o.hide_render=True
    for n in range(NIV+1):
        for i in range(nb):
            serie=r.choice(HAUT if n>1 else BAS)
            for k in range(3):
                if r.random()<vide*(2 if n>2 else 1):continue
                nom=serie if r.random()<.72 else r.choice(HAUT if n>1 else BAS)
                o=bpy.data.objects.new('p',None);o.instance_type='COLLECTION';o.instance_collection=PAL[nom];col.objects.link(o)
                o.location=(x0+i*BAY+BAY/2+(k-1)*.90+r.gauss(0,.012),face+sens*(PROF/2+r.gauss(-.02,.018)),n*PIT+(.0 if n else .002));o.rotation_euler=(0,0,sens*mt.pi/2+r.gauss(0,.010))
rack(-4*BAY,FACE,1,NB+4);rack(-4*BAY,-FACE,-1,NB+4);rack(0,FACE+PROF+1.35+0,1,NB,.12);rack(0,-FACE-PROF-1.35,-1,NB,.12)
# --- bâtiment
HT=NIV*PIT+3.2
for y in(-13,13):b.box(mur,XF/2-6,y,HT/2,XF+30,.2,HT,0)
b.box(toit,XF/2-6,0,HT+.12,XF+30,27,.06,0)
for i in range(int((XF+20)/.45)):b.box(toit,-12+i*.45,0,HT+.05,.16,27,.09,.01)
for i in range(int((XF+16)/5.6)+1):
    x=-9+i*5.6;b.box(ipn,x,0,HT-.12,.20,27,.03,.003);b.box(ipn,x,0,HT-.62,.20,27,.03,.003);b.box(ipn,x,0,HT-.37,.02,27,.5,0)
for y in(-6,-3,3,6):b.box(ipn,XF/2-6,y,HT-.06,XF+28,.06,.12,.004)
b.tube(ipn,[(-12,-.95,HT-.95),(XF,-.95,HT-.95)],.045);b.tube(li_,[(-12,1.05,HT-.85),(XF,1.05,HT-.85)],.038)
led.m.cycles.emission_sampling='NONE';jour.m.cycles.emission_sampling='NONE'
# éclairage réel : nappes continues sous les rampes et appoint à hauteur d'homme, face aux palettes
def nappe(x,y,z,lx,ly,p,tgt):
    l=area((x,y,z),tgt,lx,p,(1,.975,.94),ly);l.visible_camera=False;l.visible_glossy=False;return l
L0=XF+10
for q in(-1,1):
    l=nappe(XF/2-3,q*.5,HT-1.4,L0,.7,3900,(0,0,0));l.rotation_euler=(-q*mt.radians(20)*-1,0,0)
    l=nappe(XF/2-3,-q*1.15,3.6,L0,1.2,820,(0,0,0));l.rotation_euler=(q*mt.radians(74),0,0)
# rampes LED au-dessus de l'allée
for i in range(int((XF+8)/2.8)):
    x=-7+i*2.8;b.box(ipn,x,0,HT-1.20,1.62,.16,.05,.006);b.box(led,x,0,HT-1.232,1.54,.10,.012,0)
    for q in(-.6,.6):b.box(no,x+q,0,HT-.95,.006,.006,.5,0)
for y in(-4.6,4.6):
    for i in range(0,int((XF+8)/5.6)):b.box(led,-7+i*5.6,y,HT-1.0,1.54,.10,.012,0)
# mur du fond, porte de quai ouverte, jour
DW,DH=3.0,3.4
for y,l in((-(DW/2+13)/2,13-DW/2),((DW/2+13)/2,13-DW/2)):b.box(mur,XF,y,HT/2,.16,l,HT,0)
b.box(mur,XF,0,(HT+DH)/2,.16,DW,HT-DH,0)
for y in(-DW/2-.05,DW/2+.05):b.box(no,XF-.10,y,DH/2,.06,.14,DH+.1,.01);b.box(pr,XF-.6,y*1.18,.55,.14,.14,1.1,.03)
b.box(no,XF-.10,0,DH+.08,.06,DW+.3,.16,.01);b.box(gr,XF-.22,0,DH+.42,.42,DW+.1,.42,.15)
b.box(jour,XF+1.4,0,2.0,.02,9,7,0)
J=area((XF-.25,0,DH*.55),(XF-12,0,.6),DW*.92,520,(.93,.97,1),DH*.9);J.visible_camera=False;J.visible_glossy=False
n0=len(b.objs);prod3.st.euro();ob=b.objs[n0:];del b.objs[n0:];bpy.context.view_layer.update();EU=join(ob,'euro',col)
for (x,y,n) in((XF-1.6,2.35,11),(XF-1.6,-2.5,7),(XF-2.7,2.4,5)):
    for i in range(n):inst(EU,col,(x+r.gauss(0,.012),y+r.gauss(0,.012),i*.145),r.gauss(0,.018))
freeze();cam=camera((0,0,1.7),(10,0,1.7),24);cam.data.clip_start=.02;cam.data.sensor_fit='HORIZONTAL'
sm=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
from mathutils import noise as nz
def pose(f,por):
    """Caméra portée : avance régulière, balancement du pas, micro-tremblements."""
    t=f/(N-1);u=(t+.55*t**3)/1.55;x=-2.0+u*(XF+1.4);k=1-.6*t;g=lambda a,q:nz.noise(Vector((t*a,q*7.3,1.7)))
    z=1.62+.022*g(22,1)*k+.03*g(5,2);y=-.16*mt.cos(t*mt.pi)+.05*g(9,3)*k
    T=Vector((x+10,y*.55+.30*g(7,4)*k,z+.42*(1-t)+.16*g(10,5)*k));cam.location=(x,y,z);q=(T-Vector((x,y,z))).to_track_quat('-Z','Y').to_euler();q.y+=.010*g(8,6)*k;cam.rotation_euler=q;cam.data.lens=23 if not por else 25
if os.environ.get('ESSAI'):
    for (W,H),f in(((160,90),6),((960,540),6),((960,540),66),((405,720),30)):s.render.resolution_x,s.render.resolution_y=W,H;film('e%dx%d_'%(W,H),N,W,H,spp,[f],pose,cam,out)
elif os.environ.get('FMTS'):                          # FMTS=P1080x1920,L1920x1080 : une seule construction, plusieurs formats
    for x in os.environ['FMTS'].split(','):
        W,H=map(int,x[1:].split('x'));s.render.resolution_x,s.render.resolution_y=W,H;film('e',N,W,H,spp,rng(N),pose,cam,out+x[0])
else:film('e',N,W,H,spp,rng(N),pose,cam,out)
