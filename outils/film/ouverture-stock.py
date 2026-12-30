# FILM, style épuré : monde blanc, bande bordeaux, camion en vedette
from lib import *
W,H,spp,rng,out=args();V=os.environ['VAR']
s=setup(W,H,spp,.0,'AgX - Medium High Contrast');s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=next(x for x in n if x.type=='BACKGROUND');bg.inputs[0].default_value=(.80,.80,.81,1);bg.inputs[1].default_value=.85
b2=n.new('ShaderNodeBackground');b2.inputs[0].default_value=(1,1,1,1);b2.inputs[1].default_value=2.6;lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');o_=next(x for x in n if x.type=='OUTPUT_WORLD');l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);l.new(bg.outputs[0],mx.inputs[1]);l.new(b2.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o_.inputs[0])
SY=1 if V=='d' else -1                                  # livraison filmée de l'autre côté : le client est à droite, on va de A vers B
root,wh,M,b=build(0);col=b.col;close=hinge_doors(root,col);kit=Kit(M,b,col);r=random.Random(3)
bo=Mat('bande',(.085,.006,.020),.75);wt=Mat('quai',(.70,.70,.70),.55);mu=Mat('mur',(.56,.56,.57),.6);vi=Mat('vitre',(.10,.012,.028),.35);li=Mat('trait',(.8,.8,.8),.5)
sl=bpy.data.lights.new('s','SUN');sl.energy=3.2;sl.angle=.10;so=bpy.data.objects.new('s',sl);col.objects.link(so);so.rotation_euler=Vector((-.45,-.62*SY,-.80)).to_track_quat('-Z','Y').to_euler()

for o in list(bpy.data.objects):
    if o is not so and o.type!="LIGHT":o.hide_render=True
# Ouverture : la marchandise d'abord. Un stock de palettes sur la même bande bordeaux, aucun camion.
b.box(bo,0,29,-20,500,60,40,0)
por=W<H;n0=0
PX,PY=(1.62,1.75)
def pile(x,y,n):
    for q in range(n):inst(kit.pal[r.randrange(3)],col,(x+r.uniform(-.03,.03),y+r.uniform(-.03,.03),q*HP),r.choice((0,math.pi))+r.uniform(-.012,.012))
HP=max(v.co.z for m in kit.pal for v in m.vertices)+.004
print('HAUTEUR',HP)
for iy in range(11):
    for ix in range(-24,25):
        if W>H and ix%8==4:continue                                   # allées
        n=1 if iy<2 else (3 if iy>4 and W<H else 2)
        if iy in(2,3) and r.random()<.22:n=1
        pile(ix*PX,iy*PY+.4,n)
print('SOLEIL',so.hide_render,so.type,sl.energy,tuple(so.rotation_euler),[ (o.name,o.type,o.hide_render) for o in bpy.data.objects if o.type=='LIGHT'],[(o.name,tuple(round(x,1) for x in o.dimensions)) for o in bpy.data.objects if not o.hide_render and max(o.dimensions)>20]);freeze();cam=camera((0,-64,4.6),(0,0,0),80);cam.data.clip_end=6000;cam.data.clip_start=.05
def pose(loc,tgt,lens):cam.location=loc;cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
def u(f,p):
    # largeur visible, position de l'arête bordeaux (part de la hauteur), recul latéral
    q=W/H;w,e,dx=(8.0,.47,6.0) if q<.6 else ((11.2,.54,8.0) if q<1 else (21,.56,7.5))
    h=w/q;D=42;pose((-dx,-D,6.4),(-dx,0,6.4),36*(D-1)/w);cam.data.shift_x=dx/w;cam.data.shift_y=((e-.5)*h-6.4)/w
    print('BANDE',e)
film('o',1,W,H,spp,rng(1),u,cam,out)
