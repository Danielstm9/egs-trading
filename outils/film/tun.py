# Tunnel rouge : le camion y roule seul. VAR=t (avant les documents), VAR=u (vers la lumière, avant la livraison)
from lib import *
W,H,spp,rng,out=args();V=os.environ.get('VAR','t');N=24 if V=='t' else 20
s=setup(W,H,spp,-.25,'AgX - Medium High Contrast');s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.sample_clamp_indirect=6
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;next(x for x in w.node_tree.nodes if x.type=='BACKGROUND').inputs[0].default_value=(.02,.001,.004,1)
root,wh,M,b=build(0);col=b.col;R=7.6;CZ=3.6;SEG=9.0
wa=Mat('paroi',(.24,.004,.020),.38,.0,.25);rib=Mat('nervure',(.10,.003,.010),.22,.3,1);fl=Mat('solr',(.16,.004,.012),.13,0,1).bump(5,.04,.004)
lw=Mat('ligne',(1,1,1),emit=(1,.86,.80),es=15);lr=Mat('ligner',(1,.1,.1),emit=(1,.035,.05),es=7)
a0=-math.asin(CZ/R);A=[a0+(pi-2*a0)*i/30 for i in range(31)]
def ring(r,x0,x1,mat,lip=0,a=A):
    v=[];f=[]
    for t in a:
        for x in(x0,x1):v.append((x,r*cos(t),CZ+r*sin(t)))
    b.mesh('anneau',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(a)-1)],mat,True)
n0=len(b.objs)
for i in range(0,15,3):                   # panneaux cintrés, joint creux entre deux
    ring(R,0,SEG,wa,a=[A[2*i]+.006]+A[2*i+1:2*i+6]+[A[2*i+6]-.006])
ring(R+.10,0,SEG,rib);ring(R-.16,-.28,.28,rib)
for q in(-.28,.28):
    v=[(q,r*cos(t),CZ+r*sin(t)) for t in A for r in(R-.16,R+.1)];b.mesh('joue',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(30)],rib,False)
ring(R-.165,-.035,.035,lw)
for q in(-1,1):b.box(lr,SEG/2,q*(R*cos(a0)-.10),.10,SEG,.05,.05,0)
ob=b.objs[n0:];del b.objs[n0:];sg=join(ob,'segment',col)
for i in range(-10,40):inst(sg,col,(i*SEG,0,0))
b.plane(fl,[(-90,-R,0),(400,-R,0),(400,R,0),(-90,R,0)])
for q in(-1,1):b.plane(lw if 0 else Mat('trait%d'%q,(.9,.75,.72),.4),[(-90,q*2.6-.05,.006),(400,q*2.6-.05,.006),(400,q*2.6+.05,.006),(-90,q*2.6+.05,.006)])
rig=[area((9,-4.8,5.8),(1,0,1.8),2.5,900,(1,.92,.88),1.0),area((-6,-6.2,4.6),(-7,0,2.2),7,800,(1,.90,.86),1.2),area((-7,0,9.6),(-7,0,3),10,420,(1,.80,.76),2)]
if V=='u':rig+=[area((-20,1.5,7.5),(-16,0,2.4),3,420,(1,.88,.84),1.5)]
for o in rig:
    o.visible_camera=False;o.parent=root
    try:o.data.cycles.is_portal=False
    except Exception:pass
if V=='u':
    XL=118;ex=Mat('jour',(1,1,1),emit=(1,.96,.93),es=4.5);b.box(ex,XL,0,CZ,.1,30,30,0);area((XL-.3,0,CZ),(0,0,2),11,5000,(1,.95,.92)).visible_camera=False
freeze();cam=camera((30,0,2),(0,0,2),30,None);s.render.use_motion_blur=True;s.render.motion_blur_shutter=.7
def state(f,por,t):
    if V=='t':
        d=2.0*f;root.location=(d,0,0)
        K=[(0,(21,-2.6,1.0,3,.1,2.5,31)),(9,(13.5,-4.6,1.25,1.2,0,2.2,28)),(23,(6.2,-6.7,2.0,-4.6,.2,2.2,21))]
        if por:K=[(0,(27,-2.0,1.2,4,0,2.9,20)),(9,(17,-3.6,1.4,1.5,0,2.6,20)),(23,(12.5,-5.2,1.8,-1,0,2.6,18))]
    else:
        d=1.0*f+.105*f*f*1.6;root.location=(d,0,0)
        K=[(0,(-24.5,-4.6,2.9,2,.4,2.3,25)),(10,(-27,-2.8,3.0,6,0,2.5,28)),(19,(-29,-.4,3.1,10,0,2.8,34))]
        if por:K=[(0,(-28,-2.6,3.8,4,.2,2.8,18)),(19,(-30,-.3,3.9,10,0,3.2,24))]
    spin(wh,d);k=list(keys(f,K));k[0]+=d;k[3]+=d;look(cam,k[:3],k[3:6],k[6])
    for o in [root,cam]+[q[0] for q in wh]:
        o.keyframe_insert('location',frame=t);o.keyframe_insert('rotation_euler',frame=t)
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
def upd(f,por):state(f-.5,por,0);state(f+.5,por,2);s.frame_set(1)
film(V,N,W,H,spp,rng(N),upd,cam,out)
