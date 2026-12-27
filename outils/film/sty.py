# Style épuré : monde blanc, bande bordeaux, camion en vedette
from lib import *
W,H,spp,rng,out=args();V=os.environ.get('VAR','1')
s=setup(W,H,spp,.0,'AgX - Medium High Contrast');s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=next(x for x in n if x.type=='BACKGROUND');bg.inputs[0].default_value=(.80,.80,.81,1);bg.inputs[1].default_value=.85
b2=n.new('ShaderNodeBackground');b2.inputs[0].default_value=(1,1,1,1);b2.inputs[1].default_value=2.6;lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');o_=next(x for x in n if x.type=='OUTPUT_WORLD');l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);l.new(bg.outputs[0],mx.inputs[1]);l.new(b2.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o_.inputs[0])
root,wh,M,b=build(0);col=b.col;close=hinge_doors(root,col);kit=Kit(M,b,col);r=random.Random(3)
bo=Mat('bande',(.085,.006,.020),.75);wt=Mat('quai',(.74,.74,.74),.5);li=Mat('trait',(.8,.8,.8),.5)
sl=bpy.data.lights.new('s','SUN');sl.energy=3.2;sl.angle=.10;so=bpy.data.objects.new('s',sl);col.objects.link(so);so.rotation_euler=Vector((-.45,.62,-.80)).to_track_quat('-Z','Y').to_euler()
if V in '12':
    b.box(bo,0,8,-6,400,22,12,0)          # sol dont la tranche forme la bande de texte
if V=='1':
    close(268);b.box(wt,-16.75-20,0,.60,40,3.4,1.20,.03);b.box('black',-16.62,0,.60,.12,2.6,.5,.02)
    for i in range(8):
        for y in(-.82,0,.82):inst(kit.pal[r.randrange(3)],col,(-3.5-i*1.225,y,1.215),0,root)
    for i in range(6):
        for y in(-.82,.0,.82):inst(kit.pal[r.randrange(3)],col,(-15.0-i*2.9,y,1.215),0)
    cam=camera((-9.5,-64,4.6),(-9.5,0,1.2),82)
if V=='2':
    close(0);cam=camera((-7.5,-64,4.6),(-7.5,0,.2),88)
if V in '34':
    b.plane(bo,[(-300,-5.5,0),(600,-5.5,0),(600,5.5,0),(-300,5.5,0)])
    for i in range(-30,70):b.plane(li,[(i*9,3.1,.006),(i*9+4,3.1,.006),(i*9+4,3.22,.006),(i*9,3.22,.006)])
    # intérieur de la remorque : le tunnel rouge
    inr=Mat('interieur',(.20,.004,.016),.55);led=Mat('ledr',(1,.1,.1),emit=(1,.05,.06),es=9);x0,x1=-16.25,-2.75;c=(x0+x1)/2;L=x1-x0
    for q in(b.box(inr,c,-1.225,2.55,L,.02,2.62,0),b.box(inr,c,1.225,2.55,L,.02,2.62,0),b.box(inr,c,0,3.84,L,2.46,.02,0),b.box(inr,c,0,1.225,L,2.46,.02,0),b.box(inr,x1,0,2.55,.02,2.46,2.62,0)):q.parent=root
    for y in(-1.19,1.19):
        for z in(1.25,3.81):q=b.box(led,c,y,z,L,.022,.022,0);q.parent=root
    for i in range(1,9):
        x=x0+i*L/9
        for q in(b.box(led,x,-1.208,2.53,.018,.012,2.5,0),b.box(led,x,1.208,2.53,.018,.012,2.5,0),b.box(led,x,0,3.822,.018,2.38,.012,0)):q.parent=root
if V=='3':close(250);cam=camera((-27.5,-2.2,2.9),(-10,.2,2.2),30)
if V=='4':close(262);cam=camera((-4.4,.12,2.55),(-16,0,2.45),20)
freeze();cam.data.clip_end=6000
def upd(f,por):pass
film('s'+V,1,W,H,spp,rng(1),upd,cam,out)
