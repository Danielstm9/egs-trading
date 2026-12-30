# FILM, style épuré : monde blanc, bande bordeaux, camion en vedette
from prod3 import *
import prod3
W,H,spp,rng,out=args();V=os.environ['VAR']
SY=1 if V=='d' else -1                                  # livraison filmée de l'autre côté : le client est à droite, on va de A vers B
s=setup(W,H,spp,.0,'AgX - Medium High Contrast');s.cycles.max_bounces=8;s.cycles.transparent_max_bounces=20;s.cycles.diffuse_bounces=3
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=next(x for x in n if x.type=='BACKGROUND');bg.inputs[0].default_value=(.80,.80,.81,1);bg.inputs[1].default_value=.85
b2=n.new('ShaderNodeBackground');b2.inputs[0].default_value=(1,1,1,1);b2.inputs[1].default_value=2.6;lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');o_=next(x for x in n if x.type=='OUTPUT_WORLD');l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);l.new(bg.outputs[0],mx.inputs[1]);l.new(b2.outputs[0],mx.inputs[2]);
te=n.new('ShaderNodeTexEnvironment');te.image=bpy.data.images.load(D+'wh.hdr');b3=n.new('ShaderNodeBackground');b3.inputs[1].default_value=.6;l.new(te.outputs[0],b3.inputs[0]);mg=n.new('ShaderNodeMixShader');l.new(lp.outputs['Is Glossy Ray'],mg.inputs[0]);l.new(mx.outputs[0],mg.inputs[1]);l.new(b3.outputs[0],mg.inputs[2]);l.new(mg.outputs[0],o_.inputs[0])   # reflets : entrepôt réel
root,wh,M,b=build(0);col=b.col;close=hinge_doors(root,col);kit=Kit(M,b,col);r=random.Random(3)
bo=Mat('bande',(.085,.006,.020),.75);wt=Mat('quai',(.70,.70,.70),.55);mu=Mat('mur',(.56,.56,.57),.6);vi=Mat('vitre',(.10,.012,.028),.35);li=Mat('trait',(.8,.8,.8),.5)
sl=bpy.data.lights.new('s','SUN');sl.energy=3.2;sl.angle=.10;so=bpy.data.objects.new('s',sl);col.objects.link(so);so.rotation_euler=Vector((-.45,-.62*SY,-.80)).to_track_quat('-Z','Y').to_euler()
def remorque(root,b):
    """Intérieur réel d'une semi bâchée : plancher bois, poteaux, lattes alu, bâche translucide, arceaux, tablier avant."""
    n0=len(b.objs);x0,x1=-16.30,-2.72;L=x1-x0;c=(x0+x1)/2
    # contreplaqué filmé antidérapant : brun presque noir, mat, relief quadrillé fin, usé dans les passages de transpalette
    pl=Mat('plancher',(.030,.019,.014),.62);cc=pl.add('ShaderNodeTexCoord');co=cc.outputs['Object']
    def noise(sc,scale,det,ro=.6):m=pl.add('ShaderNodeMapping');m.inputs['Scale'].default_value=sc;pl.k(co,m.inputs[0]);z=pl.add('ShaderNodeTexNoise',_Scale=scale,_Detail=det,_Roughness=ro);pl.k(m.outputs[0],z.inputs['Vector']);return z.outputs[0]
    def ramp(v,a,b_,c0,c1):q=pl.add('ShaderNodeValToRGB');e=q.color_ramp.elements;e[0].position=a;e[0].color=(*c0,1);e[1].position=b_;e[1].color=(*c1,1);pl.k(v,q.inputs[0]);return q.outputs[0]
    def mixc(f,a,b_,t='MIX'):
        x=pl.add('ShaderNodeMix',data_type='RGBA',blend_type=t)
        if f is None:x.inputs['Factor'].default_value=1
        else:pl.k(f,x.inputs['Factor'])
        pl.k(a,x.inputs['A']);pl.k(b_,x.inputs['B']);return x.outputs['Result']
    base=ramp(noise((1,1,1),1.3,7),.32,.72,(.020,.013,.010),(.048,.032,.024))
    dust=ramp(noise((.5,1.6,1),1.1,10,.7),.50,.80,(0,0,0),(.55,.55,.55));gris=ramp(noise((1,1,1),9,4),.3,.7,(.075,.066,.058),(.105,.095,.085));c1=mixc(dust,base,gris)
    ray=ramp(noise((.10,22,1),3.0,3),.66,.72,(0,0,0),(.5,.5,.5));clair=ramp(noise((1,1,1),5,2),.3,.7,(.11,.085,.066),(.15,.12,.095));pl.k(mixc(ray,c1,clair),pl.b.inputs['Base Color'])
    wv=[]
    for ax in('X','Y'):q=pl.add('ShaderNodeTexWave',_Scale=22);q.bands_direction=ax;pl.k(co,q.inputs['Vector']);wv.append(q.outputs[0])
    mxv=pl.add('ShaderNodeMath',operation='MAXIMUM');pl.k(wv[0],mxv.inputs[0]);pl.k(wv[1],mxv.inputs[1]);bp=pl.add('ShaderNodeBump',_Strength=.45,_Distance=.002);pl.k(mxv.outputs[0],bp.inputs['Height']);pl.k(bp.outputs[0],pl.b.inputs['Normal'])
    ba=Mat('bachein',(.80,.80,.78),.62,emit=(1,.97,.92),es=.34).bump(1.6,.25,.03);to=Mat('toitin',(.82,.82,.80),.6,emit=(1,.98,.95),es=.62);al=Mat('latte',(.66,.66,.66),.36,.85);ac=Mat('poteau',(.52,.52,.52),.42,.6);ta=Mat('tablier',(.60,.60,.59),.45,.35);jo=Mat('jointp',(.05,.03,.02),.8)
    b.box(pl,c,0,1.222,L,2.44,.022,0)
    for x in(-13.8,-11.35,-8.9,-6.45,-4.0):b.box(jo,x,0,1.2335,.010,2.44,.002,0);[b.box('steel',x+q_,-1.1+t_*.44,1.2338,.016,.016,.002,0) for q_ in(-.05,.05) for t_ in range(6)]
    b.box(jo,c,0,1.2335,L,.008,.002,0)
    for y in(-1.215,1.215):b.box(al,c,y,1.245,L,.05,.05,.004)
    for sd in(-1,1):
        b.box(ba,c,sd*1.222,2.52,L,.004,2.60,0)
        for i in range(27):b.box('white',x0+.3+i*.5,sd*1.2195,2.5,.045,.002,2.5,0)
        for x in(-12.9,-9.5,-6.1):b.box(ac,x,sd*1.210,2.52,.115,.024,2.58,.008);b.box('black',x,sd*1.196,1.75,.05,.012,.16,.004)
        for z in(1.72,2.24,2.76,3.28):
            for a,e_ in((x0+.12,-12.97),(-12.83,-9.57),(-9.43,-6.17),(-6.03,x1)):b.box(al,(a+e_)/2,sd*1.210,z,e_-a,.018,.105,.006)
        b.box(al,c,sd*1.225,3.80,L,.06,.16,.01)
    b.box(to,c,0,3.885,L,2.46,.006,0)
    for i in range(20):b.box(al,x0+.35+i*.68,0,3.862,.045,2.42,.036,.004)
    b.box(ta,x1+.01,0,2.55,.03,2.46,2.66,0)
    for i in range(12):b.box(ta,x1-.012,-1.13+i*.205,2.55,.025,.10,2.62,.006)
    b.box(ac,x1-.03,0,1.50,.03,2.40,.45,.01)
    ob=b.objs[n0:];del b.objs[n0:];q=inst(join(ob,'interieur',col),col,parent=root)

remorque(root,b)
b.box(bo,0,0,-20,500,6.6,40,0)                       # la route : une bande dont la tranche porte les textes
tr=None;n0=len(b.objs)
for i in range(-14,15):b.box(li,i*6,2.75*SY,.004,2.6,.10,.006,0)
tr=b.objs[n0:];del b.objs[n0:];tr=inst(join(tr,'traits',col),col)
# Bâtiment au bout du quai : usine à toits en dents de scie (chargement) ou entrepôt à toit plat (livraison)
bat=bpy.data.objects.new('bat',None);col.objects.link(bat);n0=len(b.objs)
b.box(bo,-16.85-30,0,.60,60,3.4,1.20,.03);b.box('black',-16.72,0,.60,.12,2.6,.5,.02)
X=-23.0
if V!='d':
    for k in range(9):
        x1=X-k*5.2;x0=x1-5.2;v=[(x0,-3,0),(x1,-3,0),(x1,-3,5.2),(x0,-3,7.6),(x0,3,0),(x1,3,0),(x1,3,5.2),(x0,3,7.6)]
        b.mesh('shed',v,[(0,1,2,3),(5,4,7,6),(3,2,6,7),(1,5,6,2),(4,0,3,7)],mu,False)
        b.box(vi,x0+.04,0,6.55,.10,5.4,1.5,0);b.box(vi,(x0+x1)/2,-3.0,3.4,3.6,.04,1.1,0)
else:
    b.box(mu,X-25,0,3.3,50,6,6.6,.04);b.box(vi,X-25,0,6.75,50.1,6.1,.34,0)
    for k in range(9):b.box(vi,X-3.2-k*5.2,3.0*SY,1.75,3.0,.05,3.5,0);
b.box(vi,X+.02,0,2.6,.06,2.9,2.8,0)
ob=b.objs[n0:];del b.objs[n0:]
for o in ob:
    if o.parent is None:o.parent=bat
PAL=monter(b,col);Q=random.Random(6);NOMS=['lessive','choco','huile','gel','caps','sucre']
FRONT=['caps','sucre','gel','choco','lessive','huile','lessive','choco','gel','caps','huile_b']      # rang visible de côté
def rangee(p,i):
    for k,y in enumerate((-.795,0,.795)):
        nom=(FRONT[i] if k==1+SY else ('choco_b' if k==1 else 'lessive_b') if i==10 else Q.choice(NOMS));o=bpy.data.objects.new('i',None);o.instance_type='COLLECTION';o.instance_collection=PAL[nom];o.location=(0,y,1.235);o.parent=p;col.objects.link(o)
IN=[]
for i in range(11):
    e=bpy.data.objects.new('rang',None);col.objects.link(e);e.parent=root;e.location=(-3.5-i*1.225,0,0);rangee(e,i);IN.append(e)
LA=area((-23.5,-1.0,4.4),(-16.3,0,2.2),2.4,1,(1,.98,.95),1.6);LA.visible_camera=False;LA.visible_glossy=False;LA.data.energy=0
K1=area((-22.5,7.5*SY,5.2),(-19.5,1.2*SY,2.0),3.2,1,(1,.985,.96),1.2);K1.visible_camera=False;K1.visible_glossy=False;K1.data.energy=0   # lumière douce sur les palettes
freeze();cam=camera((0,-64,4.6),(0,0,0),80);cam.data.clip_end=6000;cam.data.clip_start=.005
sm=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
def pose(loc,tgt,lens):cam.location=loc;cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
def cote(cx,w,z):pose((cx,64*SY,4.6),(cx,0,z),36*64/w)
from bpy_extras.object_utils import world_to_camera_view as wcv
def ligne(cx,w,R,hc,pt,cible):
    """Hauteur visée pour que le point pt tombe à la hauteur cible (0 en haut) de l'image."""
    lo,hi=-12,12
    for _ in range(26):
        z=(lo+hi)/2;pose((cx,-R,hc),(cx,0,z),36*R/w);bpy.context.view_layer.update();v=1-wcv(s,cam,Vector((cx,)+pt)).y
        if v<cible:lo=z
        else:hi=z
    return z
def rouler(d):spin(wh,d);tr.location.x=-(d%6)
# étiquette du carton visé
close(268);bpy.context.view_layer.update();ok,hit,*_=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((-17.5,.13,2.36)),Vector((1,0,0)))
fx=(hit.x if ok else -16.35)-.017;print('FACE',ok,hit)
pa=Mat('papier',(.9,.9,.9),.6,emit=(1,1,1),es=.75);en=Mat('encre',(.085,.006,.020),.6);y0,z0=.13,2.36
def pan(m,y,z,w,h,d):q=b.plane(m,[(fx-d,y+w/2,z-h/2),(fx-d,y-w/2,z-h/2),(fx-d,y-w/2,z+h/2),(fx-d,y+w/2,z+h/2)]);q.parent=root;q.matrix_parent_inverse.identity();return q
pan(pa,y0,z0,.30,.21,0);
for o in [o for o in bpy.data.objects if o.name.startswith('porteLogo')]:   # vrai logo sur la pochette
    m=o.data.copy();print('LOGO',o.name,[tuple(round(c,2) for c in v.co) for v in m.vertices])
    for v in m.vertices:v.co=(fx-.0007,y0+.085+v.co.y*.048,z0+.076+(v.co.z-3.005)*.048)
    q=bpy.data.objects.new('logoPapier',m);col.objects.link(q);q.parent=root
for i,w in enumerate((.25,.25,.16)):pan(en,y0+.125-w/2,z0-.050-i*.018,w,.005,.0006)
best=(0,Vector((fx,y0-.005,z0+.018)),.16,.07);L_=best[1]
NS,NR,ND=54,34,30
DEP=26                                               # le camion démarre
def dist(f):t=max(0,f-DEP);return .035*t*t if t<14 else .035*196+.98*(t-14)
def fin(por):return(-5.2,15.5,-.6) if por else(-7.6,30,.4)
def s_(f,por):
    K1.data.energy=620*(1-sm((f-16)/8))
    k=min(1,max(0,(f-2)/17));k=k*k*(1.6-.6*k) if k<1 else 1
    for i,e in enumerate(IN):
        x=-3.5-i*1.225
        if i>4:x=min(x,-17.62-(i-5)*1.42+k*9.3)
        e.location.x=x
    close(268*(1-sm((f-20)/5)));d=dist(f);rouler(d);bat.location.x=-d*1.0
    a=(-18.4,14,-.4) if por else(-14.5,34,.6);m=(-11.5,17.5,-.5) if por else(-9,31,.5);z=fin(por)
    q=keys(f,[(0,a),(16,a),(30,m),(NS-1,z)]);u=sm((f-2)/15);tr.scale.y=sm((f-8)/8)
    if u>=1:return cote(*q)
    # ouverture : gros plan sur les palettes, puis la caméra recule jusqu'au camion
    c0,w0=(-18.95,3.0) if por else(-19.85,6.7);R0=9 if not por else 8;c=.495 if por else .545;g=lambda A,B:mt.exp(mt.log(A)*(1-u)+mt.log(B)*u)
    w=g(w0,q[1]);R=g(R0,64);kk=(w-w0)/(q[1]-w0);cx=c0+(q[0]-c0)*kk;hc=2.35+(4.6-2.35)*u
    z0=ligne(cx,w,R,hc,(-1.7,1.2),c);z1=q[2] if u>.999 else ligne(cx,w,R,hc,(-3.3,0),c);z=z0+(z1-z0)*kk;pose((cx,-R,hc),(cx,0,z),36*R/w)
def r_(f,por):
    K1.data.energy=0
    bat.location.x=-400;d0=dist(NS-1);t=min(f,13);rouler(d0+.98*t-.98*t*t/26);close(262*sm((f-9)/9))
    cx,w,z=fin(por);u=sm(f/17);an=math.radians(-90-83*u);A=Vector((cx,0,z));B=Vector((-16,.0,2.25));T=A.lerp(B,u)
    R=math.exp(math.log(64)*(1-u)+math.log(11.5 if not por else 9)*u);l0=36*64/w;l1=36 if not por else 40;l=math.exp(math.log(l0)*(1-u)+math.log(l1)*u)
    h=4.6*(1-u)+2.75*u;P0=Vector((T.x+R*math.cos(an),T.y+R*math.sin(an),h))
    if f>18:
        q_=(f-18)/(NR-1-18);v=.45*q_+.55*q_*q_*(3-2*q_);lw=(best[2] if best else .15);g=(lw*.5 if not por else lw*.4)*l1/36
        D=math.exp(math.log(11.5 if not por else 9)*(1-v)+math.log(g)*v);k=1-(D-g)/((11.5 if not por else 9)-g)
        T=B.lerp(L_,min(1,k*1.02));dr=(P0-B).normalized().lerp(Vector((-1,0,0)),k);P0=T+dr.normalized()*D
    pose(P0,T,l)
    LA.data.energy=650*sm((f-8)/10)
def d_(f,por):
    K1.data.energy=620
    t=sm(f/11);rec=9.5*(1-t);bat.location.x=-rec;spin(wh,rec);tr.location.x=-(rec%6);close(268)
    for i,e in enumerate(IN):
        x=-3.5-i*1.225
        if i>4:x=max(-26.5,x-max(0,(f-11)*.80-(10-i)*1.05))
        e.location.x=x
    a=(-9,17.5,-.5) if por else(-9,31,.5);m=(-18.0,14,-.4) if por else(-14.5,34,.6);z=(-18.6,9.5,-.35) if por else(-17.2,23,.35);cote(*keys(f,[(0,a),(12,m),(17,m),(ND-1,z)]))
PLANS=dict(s=(NS,s_),r=(NR,r_),d=(ND,d_));RX={'P':(1215,2160),'L':(2240,1260)}
# TOUT=1 : les deux formats, images paires d'abord (le film est montrable à mi-calcul), une seule construction de la scène
if os.environ.get('TOUT'):
    for pas in[int(os.environ.get('PAS','0'))]:
        for F_x in os.environ.get('FMT','PL'):
            W,H=RX[F_x];s.render.resolution_x,s.render.resolution_y=W,H
            for v in('sr' if V!='d' else 'd'):
                N,u=PLANS[v]
                if v!='s':
                    for i,e in enumerate(IN):e.location.x=-3.5-i*1.225
                    tr.scale.y=1
                LA.data.energy=0;film(v,N,W,H,spp,sorted(set(range(pas,N,2))|({N-1} if not pas else set())),u,cam,'V4'+F_x)
        print('MOITIE',pas,V,flush=True)
else:
    N,u=PLANS[V];film(V,N,W,H,spp,rng(N),u,cam,out)
