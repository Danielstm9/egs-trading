# STUDIO : le camion présenté comme une voiture neuve, sol laqué bordeaux, lumières en bandeaux
from lib import *
W,H,spp,rng,out=args();V=os.environ['VAR'];os.makedirs(out,exist_ok=True)
s=setup(W,H,spp,.0,'AgX - Medium High Contrast');s.cycles.max_bounces=6
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(.10,.010,.024,1);bg.inputs[1].default_value=.30
nt=w.node_tree;N=nt.nodes.new;K=nt.links.new                         # fond sans bord : lueur à l'horizon, noir bordeaux en haut
tc=N('ShaderNodeTexCoord');sp=N('ShaderNodeSeparateXYZ');K(tc.outputs['Generated'],sp.inputs[0]);rp=N('ShaderNodeValToRGB');rp.color_ramp.interpolation='EASE';e=rp.color_ramp.elements
e[0].position=0;e[0].color=(.190,.018,.044,1);e[1].position=.62;e[1].color=(.010,.0012,.003,1);q=e.new(.20);q.color=(.075,.007,.018,1);K(sp.outputs[2],rp.inputs[0])
dt=N('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';dt.inputs[1].default_value=(-.35,.94,0);K(tc.outputs['Generated'],dt.inputs[0]);mr=N('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=.1;mr.inputs[2].default_value=1;mr.inputs[3].default_value=.30;mr.inputs[4].default_value=1.25
K(dt.outputs['Value'],mr.inputs[0]);K(rp.outputs[0],bg.inputs[0]);K(mr.outputs[0],bg.inputs[1])
root,wh,M,b=build(0);col=b.col;close=hinge_doors(root,col);close(268)
so=Mat('sol',(.070,.005,.016),.16,coat=.4);so.bump(3,.03,.01);b.box(so,0,0,-.05,4000,900,.1,0)
def bande(loc,tgt,sx,sy,p,c=(1,1,1)):
    o=area(loc,tgt,sx,p,c,sy);o.visible_camera=False;return o
bande((-8,0,9.5),(-8,0,0),20,1.6,1500,(1,.96,.93))                  # grand bandeau au-dessus
bande((-6,-15,7),(-7,0,1.8),16,3,2900,(1,.95,.92))                  # face
bande((10,-7,5),(-1,0,1.6),4,3,520,(1,.96,.94))                     # cabine
bande((9,9,6),(-1,0,2.4),5,2,900,(1,.55,.55))                       # contre-jour
C=dict(hL=((8.2,-9.6,1.05),(-6.6,-1.2,1.75),29),hP=((7.6,-5.9,1.25),(-2.1,-.35,.45),45),cL=((-8,-34,2.2),(-8,0,1.3),52),cP=((-8,-34,2.2),(-8,0,-1.5),52),nL=((6.4,-4.2,1.5),(-1.5,-.6,1.9),40))
bpy.data.objects['a'].visible_glossy=False
for k in V.split(','):
    loc,t,l=C[k];cam=camera(loc,t,l);s.camera=cam;p=k.endswith('P');s.render.resolution_x,s.render.resolution_y=(H,W) if p else (W,H)
    render(f'{os.path.abspath(out)}/{k}.png')
