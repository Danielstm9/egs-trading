# Essai : une palette de lessive, vue de près
# prod = produits-palettes.py
from prod import *
W,H,spp,rng,out=args()
s=setup(W,H,spp,.0,'AgX - Medium High Contrast');s.cycles.max_bounces=8;s.cycles.transparent_max_bounces=16
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=next(x for x in n if x.type=='BACKGROUND');bg.inputs[0].default_value=(.80,.80,.81,1);bg.inputs[1].default_value=.85
b2=n.new('ShaderNodeBackground');b2.inputs[0].default_value=(1,1,1,1);b2.inputs[1].default_value=2.6;lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');o_=next(x for x in n if x.type=='OUTPUT_WORLD');l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);l.new(bg.outputs[0],mx.inputs[1]);l.new(b2.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o_.inputs[0])
root,wh,M,b=build(0);col=b.col;kit=Kit(M,b,col);r=random.Random(3)
for o in list(bpy.data.objects):o.hide_render=True
sl=bpy.data.lights.new('s','SUN');sl.energy=3.0;sl.angle=.12;so=bpy.data.objects.new('s',sl);col.objects.link(so);so.rotation_euler=Vector((-.50,.62,-.75)).to_track_quat('-Z','Y').to_euler()
bo=Mat('bande',(.085,.006,.020),.75);b.box(bo,0,0,-5,60,14,10,0)
etiquette_lessive()
corps=plastique('bleu',(.012,.105,.42),'et_lessive.png',(.115,.125,.885,.475),.26,.10);bouch=plastique('bouchon',(.80,.82,.84),rough=.34)
bid=bidon(col,corps,bouch);print('FACES',len(bid.polygons))
kr=Mat('kraft',(.40,.265,.155),.82).bump(220,.12,.0006);bl=kit.wood
n0=len(b.objs)
for y in(-.35,0,.35):
    b.box(bl,0,y,.011,1.2,.1,.022,.003)
    for x in(-.53,0,.53):b.box(bl,x,y,.066,.14,.1,.088,.004)
for x in(-.53,0,.53):b.box(bl,x,0,.110,.14,.8,.018,.002)
for i in range(7):b.box(bl,-.54+i*.18,0,.130,.125,.8,.020,.003)
N=5;PAS=.300;Z=.141
for k in range(N):
    z=Z+k*PAS;b.box(kr,0,0,z+.002,1.19,.79,.004,0)
    for tx in(-1,0,1):
        for ty in(-.5,.5):
            cx,cy=tx*.397,ty*.394;jx,jy=r.uniform(-.002,.002),r.uniform(-.002,.002);w2,d2=.392,.388
            for sx in(-1,1):b.box(kr,cx+jx+sx*w2/2,cy+jy,z+.045,.003,d2,.082,.0008)
            for sy in(-1,1):b.box(kr,cx+jx,cy+jy+sy*d2/2,z+.014,w2,.003,.020,.0008)          # devant abaissé : on voit le produit
            for ix in(-.5,.5):
                for iy in(-1,0,1):inst(bid,col,(cx+jx+ix*.194+r.uniform(-.001,.001),cy+jy+iy*.126,z+.005),(0 if ty<0 else math.pi)+r.uniform(-.02,.02))
b.box(kr,0,0,Z+N*PAS+.002,1.19,.79,.004,0)
# film étirable : enveloppe légèrement tendue entre les couches
fl=film_etirable();bm=bmesh.new();nx,nz=150,150;top=Z+N*PAS+.012;per=2*(1.206+.806)
def pt(t):
    t%=per
    for (x,y,dx,dy,L) in((-.603,-.403,1,0,1.206),(.603,-.403,0,1,.806),(.603,.403,-1,0,1.206),(-.603,.403,0,-1,.806)):
        if t<=L:return x+dx*t,y+dy*t,t/L
        t-=L
G=[]
for j in range(nz+1):
    z=.045+(top-.045)*j/nz;row=[]
    for i in range(nx*2):
        x,y,q=pt(per*i/(nx*2));c=.012*math.sin(math.pi*min(1,max(0,((z-Z)%PAS)/PAS)))*math.sin(math.pi*q)**.4 if z>Z else 0;m=1-c/.6;row.append(bm.verts.new((x*(m if abs(abs(x)-.603)<1e-6 else 1),y*(1-c/.4 if abs(abs(y)-.403)<1e-6 else 1),z)))
    G.append(row)
for j in range(nz):
    for i in range(nx*2):bm.faces.new((G[j][i],G[j][(i+1)%(nx*2)],G[j+1][(i+1)%(nx*2)],G[j+1][i]))
me=bpy.data.meshes.new('film');bm.to_mesh(me);me.materials.append(fl.m);[setattr(p,'use_smooth',True) for p in me.polygons];inst(me,col)
freeze()
V=os.environ.get('VAR','a')
if V=='a':loc,t,le=(-2.35,-4.6,1.85),(0,0,.82),88
else:loc,t,le=(-.95,-1.75,1.55),(-.16,-.35,1.22),50
cam=camera(loc,t,le,8);cam.data.sensor_fit='HORIZONTAL';s.camera=cam
os.makedirs(out,exist_ok=True);render(f'{os.path.abspath(out)}/{V}.png')
