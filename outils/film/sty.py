# Style épuré : monde blanc, bande bordeaux, camion en vedette
from lib import *
W,H,spp,rng,out=args();V=os.environ.get('VAR','1')
s=setup(W,H,spp,.0,'AgX - Medium High Contrast');s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=next(x for x in n if x.type=='BACKGROUND');bg.inputs[0].default_value=(.80,.80,.81,1);bg.inputs[1].default_value=.85
b2=n.new('ShaderNodeBackground');b2.inputs[0].default_value=(1,1,1,1);b2.inputs[1].default_value=2.6;lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');o_=next(x for x in n if x.type=='OUTPUT_WORLD');l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);l.new(bg.outputs[0],mx.inputs[1]);l.new(b2.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o_.inputs[0])
root,wh,M,b=build(0);col=b.col;close=hinge_doors(root,col);kit=Kit(M,b,col);r=random.Random(3)
bo=Mat('bande',(.085,.006,.020),.75);wt=Mat('quai',(.74,.74,.74),.5);li=Mat('trait',(.8,.8,.8),.5)
sl=bpy.data.lights.new('s','SUN');sl.energy=3.2;sl.angle=.10;so=bpy.data.objects.new('s',sl);col.objects.link(so);so.rotation_euler=Vector((-.45,.62,-.80)).to_track_quat('-Z','Y').to_euler()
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
    remorque(root,b)
    full=V!='4'
    for i in range(11):
        for y in(-.795,0,.795):
            if full or i<4 or(i==4 and y<.5):inst(kit.pal[r.randrange(3)],col,(-3.5-i*1.225,y,1.235),0,root)
if V=='3':close(250);cam=camera((-25.5,-3.0,2.7),(-14,.1,2.35),32)
if V=='4':close(262);cam=camera((-16.0,-.25,2.62),(-6,.10,2.36),20)
freeze();cam.data.clip_end=6000
def upd(f,por):pass
film('s'+V,1,W,H,spp,rng(1),upd,cam,out)
