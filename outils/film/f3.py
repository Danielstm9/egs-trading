# Plan 3 : les documents arrivent à la file, signature, tampon
from lib import *
# échelle : contrat 1.04 x .58 (unités libres : 1 = 40 cm)
W,H,SPP,rng,out=args();N=64;OX,OY,CAP=map(float,open('o.txt').read().split())
s=setup(W,H,SPP,.15);world('interior',.16,1.2)
col=bpy.data.collections.new('d');s.collection.children.link(col);M=mats();b=B(M,col)
w=Mat('noyer',(.1,.05,.03),.35,0,.25);c=w.add('ShaderNodeTexCoord');m=w.add('ShaderNodeMapping');m.inputs['Scale'].default_value=(.9,9,1);n=w.add('ShaderNodeTexNoise',_Scale=2.2,_Detail=10,_Roughness=.62,_Distortion=1.3);r=w.add('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.32;e[0].color=(.030,.013,.007,1);e[1].position=.72;e[1].color=(.150,.068,.032,1)
w.k(c.outputs['Object'],m.inputs[0]);w.k(m.outputs[0],n.inputs['Vector']);w.k(n.outputs[0],r.inputs[0]);w.k(r.outputs[0],w.b.inputs['Base Color']);bp=w.add('ShaderNodeBump',_Strength=.15,_Distance=.003);w.k(n.outputs[0],bp.inputs['Height']);w.k(bp.outputs[0],w.b.inputs['Normal'])
b.plane(w,[(-14,-6,0),(14,-6,0),(14,30,0),(-14,30,0)])
def sheet(tex,cx,cy,w_,h_,rot,z,curl=.02,seed=0,mat=None):
    p=mat or Mat('p'+tex,(.9,.9,.9),.62)
    if not mat:
        tc=p.add('ShaderNodeTexCoord');it=p.add('ShaderNodeTexImage',image=img(tex));p.k(tc.outputs['UV'],it.inputs[0]);p.k(it.outputs[0],p.b.inputs['Base Color']);q=p.add('ShaderNodeTexNoise',_Scale=420,_Detail=3);bb=p.add('ShaderNodeBump',_Strength=.12,_Distance=.0006);p.k(tc.outputs['UV'],q.inputs['Vector']);p.k(q.outputs[0],bb.inputs['Height']);p.k(bb.outputs[0],p.b.inputs['Normal'])
    n=60;v=[];f=[];uv=[]
    for i in range(n+1):
        for j in range(n+1):
            u,t=i/n,j/n;d=curl*(max(0,abs(u-.5)*2-.55)**2*2.2*(1 if (u>.5)==(seed%2==0) else .35)+max(0,abs(t-.5)*2-.6)**2*1.6)+.0025*sin(u*7+seed)*sin(t*5)+.0025
            v.append(((u-.5)*w_,(t-.5)*h_,d));uv.append((u,t))
    for i in range(n):
        for j in range(n):a=i*(n+1)+j;f.append((a,a+n+1,a+n+2,a+1))
    o=b.mesh('sheet',v,f,p);o.location=(cx,cy,z);o.rotation_euler=(0,0,math.radians(rot));L=o.data.uv_layers.new()
    for l in o.data.loops:L.data[l.index].uv=uv[l.vertex_index]
    return o
docs=[sheet('devis.png',-1.62,.62,1.05,1.485,14,.004,.010,1),sheet('bdc.png',1.72,.70,1.05,1.485,-11,.004,.010,2),sheet('fac.png',.25,1.35,1.05,1.485,4,.003,.006,3)]
CW,CH=3.0,3.0*2900/5200
con=sheet('contrat.png',0,-.12,CW,CH,0,.02,.02,4)
sx,sy=(OX-.5)*CW,(OY-.5)*CH-.12;cap=CAP*CW
st=Mat('encre',(.12,.008,.022),.45);tc=st.add('ShaderNodeTexCoord');it=st.add('ShaderNodeTexImage',image=img('stamp.png'));st.k(tc.outputs['UV'],it.inputs[0]);st.k(it.outputs['Alpha'],st.b.inputs['Alpha'])
q=cap*.60;b.plane(st,[(sx-q,sy-q,.0285),(sx+q,sy-q,.0285),(sx+q,sy+q,.0285),(sx-q,sy+q,.0285)]);mark=b.objs[-1];mark.visible_shadow=False
# tampon : poignée bois tournée, bague laiton
tw=Mat('bois2',(.10,.018,.022),.18,0,1);br=Mat('laiton',(.75,.50,.22),.18,1)
P=[(.0001,0),(.150,0),(.156,.006),(.156,.055),(.150,.062),(.07,.075),(.045,.10),(.038,.16),(.048,.24),(.075,.31),(.083,.37),(.070,.43),(.035,.465),(.0001,.47)]
stp=bpy.data.objects.new('stp',None);col.objects.link(stp);b.lathe(tw,P[4:],96,'z',stp);b.lathe(br,P[:5],96,'z',stp)
# stylo plume
pn=bpy.data.objects.new('pen',None);col.objects.link(pn);pl=Mat('laque',(.10,.008,.02),.08,0,1)
b.lathe(pl,[(.0001,-.50),(.022,-.495),(.030,-.45),(.034,-.1),(.034,.10),(.031,.16)],64,'x',pn);b.lathe(br,[(.0345,-.02),(.0365,-.015),(.0365,.015),(.0345,.02)],64,'x',pn);b.lathe('gloss',[(.030,.16),(.026,.30),(.027,.315),(.021,.325)],64,'x',pn);b.lathe(br,[(.018,.32),(.014,.38),(.004,.455),(.0001,.46)],48,'x',pn);b.box(br,-.30,0,.04,.32,.014,.007,.003,parent=pn)
pn.location=(-.62,-.86,.066);pn.rotation_euler=(0,math.radians(2),math.radians(24))
# signature
K=[(-1.28,-.74),(-1.20,-.60),(-1.13,-.56),(-1.12,-.66),(-1.17,-.78),(-1.10,-.76),(-1.03,-.69),(-1.01,-.74),(-.96,-.69),(-.94,-.75),(-.88,-.70),(-.84,-.60),(-.86,-.74),(-.79,-.74),(-.73,-.70),(-.70,-.745),(-.62,-.70),(-.50,-.71),(-.98,-.80),(-.70,-.80)]
f=[]
for i in range(len(K)-1):
    p=[K[max(0,min(len(K)-1,i+q))] for q in(-1,0,1,2)]
    for t in[q/14 for q in range(14)]:f.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t+(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in(0,1))+(.0262,));SG=f
# tasse
cp=(-1.93,-.50,0);ce=Mat('ceram',(.75,.73,.70),.12,0,1);b.lathe(ce,[(.0001,.012),(.12,.012),(.24,.03),(.31,.055),(.315,.062),(.24,.045),(.12,.03),(.0001,.03)],96,'z',None,cp);b.lathe(ce,[(.0001,.035),(.09,.035),(.13,.06),(.165,.14),(.178,.23),(.174,.235),(.166,.23),(.152,.14),(.115,.07),(.0001,.06)],96,'z',None,cp);b.lathe(Mat('cafe',(.030,.011,.004),.06),[(.0001,.195),(.1665,.195)],64,'z',None,cp)
b.tube(ce,[(cp[0]-.165-.085*sin(t*pi/12),cp[1]-.0,.15+.055*cos(t*pi/12)) for t in range(13)],.013)
# soleil bas à travers une fenêtre à lames
D=Vector((.80,-.42,-.50)).normalized();l=bpy.data.lights.new('s','SUN');l.energy=5.2;l.angle=.012;l.color=(1,.77,.54);o=bpy.data.objects.new('s',l);col.objects.link(o);o.rotation_euler=D.to_track_quat('-Z','Y').to_euler()
e=bpy.data.objects.new('g',None);col.objects.link(e);e.location=Vector((.1,-.1,0))-D*5;e.rotation_euler=D.to_track_quat('-Z','Y').to_euler()
for i in range(-9,10):b.box('black',0,i*.34,0,9,.13,.01,0,parent=e)
for x in(-2.35,-.55,1.25):b.box('black',x,0,0,.10,9,.01,0,parent=e)
area((2.5,-1.5,3.5),(0,0,0),3,34,(.70,.82,1))
camera((.15,-2.25,3.35),(.02,-.10,0),46,3.2,(.3,-.12,.02));bpy.context.scene.camera.data.sensor_width=36

cu=bpy.data.curves.new('sig','CURVE');cu.dimensions='3D';cu.bevel_depth=.0032;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(len(SG)-1)
for p,c in zip(sp.points,SG):p.co=(*c,1)
so=bpy.data.objects.new('sig',cu);b.link(so,Mat('enc2',(.02,.02,.07),.3));cam=bpy.context.scene.camera
L=[0]
for i in range(1,len(SG)):L.append(L[-1]+(Vector(SG[i])-Vector(SG[i-1])).length)
from mathutils import Euler
HOME=[(o.location.copy(),o.rotation_euler.z) for o in docs];CH0=(con.location.copy(),con.rotation_euler.z);PR=(pn.location.copy(),pn.rotation_euler.to_quaternion())
dv=Vector((-.52,.42,-.74)).normalized();Zp=Vector((0,0,1));yy=Zp.cross(dv).normalized();WQ=Matrix((dv,yy,dv.cross(yy))).transposed().to_quaternion()
def slide(o,h,f,a,b_,src,spin_,lift):
    t=1-(1-lin(f,a,b_))**3;o.location=Vector(mixv(src,h[0],t));o.location.z=h[0].z+lift*(1-t)*(1 if t<1 else 0);o.rotation_euler=(0,math.radians(spin_*.4)*(1-t),h[1]+math.radians(spin_)*(1-t))
def upd(f,por):
    slide(docs[0],HOME[0],f,-3,7,(-6,2.2,0),-55,.5);slide(docs[2],HOME[2],f,4,14,(1.5,6,0),40,.5);slide(docs[1],HOME[1],f,11,21,(6,2.0,0),60,.5)
    slide(con,CH0,f,18,29,(-.6,-4.4,0),-22,.45)
    g=lin(f,30,42);so.hide_render=f<=30;cu.bevel_factor_mapping_end='SPLINE';cu.bevel_factor_end=max(.001,g);d=g*L[-1];i=max(j for j in range(len(L)) if L[j]<=d+1e-9);tip=Vector(SG[i])
    if i+1<len(SG):tip=tip.lerp(Vector(SG[i+1]),(d-L[i])/max(1e-9,L[i+1]-L[i]))
    wl=tip-dv*.462
    a0=Vector((-.2,-2.6,1.2))
    if f<30:t=seg(f,24,30);pn.location=a0.lerp(wl,t);pn.rotation_mode='QUATERNION';pn.rotation_quaternion=WQ
    elif f<=42:pn.rotation_mode='QUATERNION';pn.location=wl;pn.rotation_quaternion=WQ
    else:t=seg(f,42,47);pn.location=wl.lerp(PR[0],t)+Vector((0,0,.25*sin(pi*t)));pn.rotation_quaternion=WQ.slerp(PR[1],t)
    pn.hide_render=False
    up=Vector((sx+.9,sy-1.6,1.5));ab=Vector((sx,sy,.42));dn=Vector((sx,sy,.03));rs=Vector((sx+.17,sy-.50,.03))
    if f<48:p=up.lerp(ab,seg(f,42,48))
    elif f<51:p=ab.lerp(dn,lin(f,48,51)**2)
    elif f<53:p=dn
    else:t=seg(f,53,58);p=dn.lerp(rs,t)+Vector((0,0,.30*sin(pi*t)))
    stp.location=p;stp.rotation_euler=(math.radians(16)*(1-seg(f,43,48)),0,.4*(1-seg(f,42,48)));mark.hide_render=f<51
    K=[(0,(-1.7,-1.3,2.9,-1.55,.72,0,38)),(7,(-1.45,-1.25,2.9,-1.35,.78,0,38)),(14,(.2,-.75,2.9,.25,1.25,0,38)),(21,(1.45,-1.25,2.9,1.45,.72,0,38)),(29,(.12,-2.35,3.7,.02,-.05,0,42)),(38,(-.75,-2.35,1.75,-.72,-.52,0,40)),(49,(.60,-2.35,2.0,.72,-.22,.05,40)),(57,(.15,-2.25,3.35,.02,-.10,0,46)),(63,(sx,sy-.62,.98,sx,sy,.02,52))]
    if por:K=[(0,(-1.7,-1.3,3.2,-1.6,.62,0,28)),(7,(-1.5,-1.3,3.2,-1.45,.68,0,28)),(14,(.2,-.8,3.2,.25,1.2,0,28)),(21,(1.6,-1.3,3.2,1.6,.68,0,28)),(29,(.05,-2.9,6.4,0,.05,0,26)),(38,(-.85,-2.5,2.3,-.82,-.55,0,26)),(49,(.75,-2.5,2.5,.86,-.2,.05,26)),(57,(.05,-2.9,6.0,0,.02,0,26)),(63,(sx,sy-.62,.98,sx,sy,.02,34))]
    k=keys(f,K);k=k[:6]+(k[6]*(keys(f,[(0,(1.75,)),(21,(1.75,)),(29,(1.9,)),(38,(1.5,)),(49,(1.5,)),(57,(1.8,)),(63,(1.0,))])[0] if por else 1),);look(cam,k[:3],k[3:6],k[6],k[3:6],4.5)
film('c',N,W,H,SPP,rng(N),upd,cam,out)

