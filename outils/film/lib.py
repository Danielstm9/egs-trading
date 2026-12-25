import sys;sys.path.insert(0,'.')
from common import *;from truck import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
def join(objs,name,col):
    """Fusionne des objets en un seul maillage, réutilisable sans surcoût."""
    dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update();dg.update()
    import bmesh
    V=[];F=[];MI=[];UV=[];SM=[];mats=[]
    for o in objs:
        e=o.evaluated_get(dg);m=e.to_mesh();mw=o.matrix_world;k=len(V);V+=[tuple(mw@v.co) for v in m.vertices];mp=[]
        for t in o.data.materials:
            if t not in mats:mats.append(t)
            mp.append(mats.index(t))
        u=m.uv_layers.active
        for p in m.polygons:
            F.append([k+i for i in p.vertices]);MI.append(mp[p.material_index] if mp else 0);SM.append(p.use_smooth);UV+=[tuple(u.data[i].uv) if u else (0,0) for i in p.loop_indices]
        e.to_mesh_clear()
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.polygons.foreach_set('material_index',MI);me.polygons.foreach_set('use_smooth',SM);l=me.uv_layers.new();l.data.foreach_set('uv',[c for q in UV for c in q])
    for t in mats:me.materials.append(t)
    me.set_sharp_from_angle(angle=math.radians(38));me.update()
    for o in objs:bpy.data.objects.remove(o)
    return me
def inst(me,col,loc=(0,0,0),rot=0,parent=None):
    o=bpy.data.objects.new(me.name,me);col.objects.link(o);o.location=loc;o.rotation_euler=(0,0,rot);o.parent=parent;return o
def carton_tex():
    r=random.Random(2);W=1024;im=Image.new('RGB',(W,W),(171,128,84));n=Image.effect_noise((W,W),26).convert('L');st=Image.effect_noise((W//2,8),60).resize((W,W)).convert('L')
    from PIL import ImageChops
    im=ImageChops.multiply(im,Image.merge('RGB',[n.point(lambda v:min(255,v+108))]*3));im=ImageChops.multiply(im,Image.merge('RGB',[st.point(lambda v:min(255,int(v*.25+205)))]*3));d=ImageDraw.Draw(im,'RGBA')
    d.rectangle((0,470,W,548),fill=(205,172,128,150));d.line((0,470,W,470),fill=(120,85,50,90),width=3);d.line((0,548,W,548),fill=(120,85,50,90),width=3)
    d.rectangle((640,640,910,850),fill=(240,237,231,255));l=Image.open('tex/logo.png').convert('RGBA');l=l.crop(l.getbbox());l=l.resize((150,int(150*l.height/l.width)));im.paste(l,(660,660),l);x=662
    while x<885:q=r.choice([2,3,5,7]);d.rectangle((x,730,x+q,815),fill=(30,28,28,255));x+=q+r.choice([3,4,6])
    for x in(90,150):d.polygon([(x,800),(x+20,765),(x+40,800)],fill=(70,45,28,190));d.rectangle((x+14,800,x+26,840),fill=(70,45,28,190))
    im.save('tex/carton2.png')
class Kit:
    def __init__(s,M,b,col):
        s.M,s.b,s.col=M,b,col;random.seed(5);carton_tex()
        ca=Mat('carton',(.4,.27,.16),.78);tc=ca.add('ShaderNodeTexCoord');it=ca.add('ShaderNodeTexImage',image=img('carton2.png'));ca.k(tc.outputs['UV'],it.inputs[0]);hs=ca.add('ShaderNodeHueSaturation',_Value=.95,_Saturation=.92);ca.k(it.outputs[0],hs.inputs['Color']);ca.k(hs.outputs[0],ca.b.inputs['Base Color']);bp=ca.add('ShaderNodeBump',_Strength=.25,_Distance=.002);ca.k(it.outputs[0],bp.inputs['Height']);ca.k(bp.outputs[0],ca.b.inputs['Normal'])
        s.wood=Mat('bois',(.36,.23,.125),.82).bump(28,.5,.004);fl=Mat('film',(1,1,1),.10);fl.b.inputs['Alpha'].default_value=.07;fl.b.inputs['Specular IOR Level'].default_value=.9;fl.bump(7,.6,.03);s.film=fl;s.ca=ca
        s.pal=[s.pallet(v) for v in range(3)]
    def pallet(s,var):
        b=s.b;n0=len(b.objs);w=s.wood
        for y in(-.35,0,.35):
            b.box(w,0,y,.011,1.2,.1,.022,.003)
            for x in(-.53,0,.53):b.box(w,x,y,.066,.14,.1,.088,.004)
        for x in(-.53,0,.53):b.box(w,x,0,.110,.14,.8,.018,.002)
        for i in range(7):b.box(w,-.54+i*.18,0,.130,.125,.8,.020,.003)
        nx,ny,nz,h=[(3,2,5,.36),(2,2,6,.30),(3,2,6,.30)][var];dx,dy=1.18/nx,.785/ny
        for z in range(nz):
            for x in range(nx):
                for y in range(ny):
                    q=b.box(s.ca,(x-(nx-1)/2)*dx+random.uniform(-.004,.004),(y-(ny-1)/2)*dy+random.uniform(-.004,.004),.141+h/2+z*(h+.002),dx-.004,dy-.004,h,.006);q.rotation_euler=(0,0,random.uniform(-.008,.008));u=q.data.uv_layers.new();f=random.random()<.5
                    for l in q.data.loops:
                        p=q.data.vertices[l.vertex_index].co;nn=q.data.polygons[l.index//4].normal;a=(p.y/dy if abs(nn.x)>.5 else p.x/dx)*(-1 if nn.y>.5 or nn.x<-.5 else 1);u.data[l.index].uv=(a+.5,(p.y/dy if abs(nn.z)>.5 else p.z/h)+.5)
        H=nz*(h+.002);b.box(s.film,0,0,.14+H/2,1.20,.81,H+.01,.02)
        ob=b.objs[n0:];del b.objs[n0:];return join(ob,'palette%d'%var,s.col)
    def agv(s):
        """Chariot autonome : fourches vers +y. Renvoie (racine, tablier mobile)."""
        b=s.b;M=s.M;root=bpy.data.objects.new('agv',None);s.col.objects.link(root);car=bpy.data.objects.new('car',None);s.col.objects.link(car);car.parent=root
        wh=Mat('agvw',(.78,.77,.75),.28,0,.8);bg=Mat('agvb',(.13,.010,.024),.28,.2,1);led=Mat('agvl',(1,1,1),emit=(.45,.8,1),es=9)
        n0=len(b.objs)
        b.box(bg,0,-1.05,.62,1.08,1.25,.78,.14);b.box(wh,0,-1.12,1.16,1.0,1.05,.42,.13);b.box('black',0,-1.05,.24,1.12,1.32,.22,.05);b.box(led,0,-1.05,.985,1.092,1.262,.022,.005)
        b.box('black',0,-.38,.62,1.0,.12,.9,.02);b.box('gloss',0,-1.655,1.16,.6,.03,.22,.01)
        b.cyl('black',.09,.10,(0,-1.1,1.43),'z',40);b.cyl('gloss',.075,.06,(0,-1.1,1.51),'z',40);b.cyl('amber',.035,.09,(.36,-1.4,1.42),'z',24)
        for x in(-.46,.46):
            b.cyl('rubber',.25,.17,(x,-.52,.25),'x',48);b.cyl('alu',.13,.18,(x,-.52,.25),'x',32);b.cyl('rubber',.21,.16,(x*.9,-1.5,.21),'x',48);b.cyl('alu',.10,.17,(x*.9,-1.5,.21),'x',32)
            b.box(led,x*.85,-1.69,.78,.14,.02,.05,.006)
        for x in(-.33,.33):
            b.box('chassis',x,-.26,1.35,.09,.13,2.5,.01);b.box('steel',x*.78,-.22,1.4,.05,.10,2.4,.008);b.cyl('chrome',.028,1.9,(x*.5,-.25,1.2),'z',20);b.tube('black',[(x*.3,-.24,.4),(x*.3,-.24,2.5)],.014)
        for z in(.2,1.4,2.56):b.box('chassis',0,-.28,z,.72,.09,.10,.01)
        ob=b.objs[n0:];del b.objs[n0:];inst(join(ob,'agv',s.col),s.col,parent=root)
        for z in(.10,.50):b.box('chassis',0,-.13,z,.86,.05,.11,.01)
        for x in(-.38,-.13,.13,.38):b.box('chassis',x,-.10,.75,.03,.03,1.1,.006)
        b.box('chassis',0,-.10,1.28,.8,.03,.04,.006)
        for x in(-.27,.27):b.box('steel',x,.0-.08,.32,.11,.045,.62,.008);b.box('steel',x,.46,.045,.11,1.08,.038,.008)
        ob=b.objs[n0:];del b.objs[n0:];inst(join(ob,'fourches',s.col),s.col,parent=car);return root,car
def concrete_floor(b,x0,x1,y0,y1,name='sol'):
    g=Mat(name,(.2,.2,.19),.25);c=g.add('ShaderNodeTexCoord');n=g.add('ShaderNodeTexNoise',_Scale=.45,_Detail=9,_Roughness=.62);r=g.add('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.33;e[0].color=(.15,.148,.142,1);e[1].position=.72;e[1].color=(.29,.285,.27,1)
    g.k(c.outputs['Object'],n.inputs['Vector']);g.k(n.outputs[0],r.inputs[0]);br=g.add('ShaderNodeTexBrick',_Scale=1,_Brick_Width=6.0,_Row_Height=6.0,_Mortar_Size=.012);br.offset=0;br.inputs['Color1'].default_value=(1,1,1,1);br.inputs['Color2'].default_value=(.90,.90,.90,1);br.inputs['Mortar'].default_value=(.25,.25,.25,1);g.k(c.outputs['Object'],br.inputs['Vector'])
    m=g.add('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');m.inputs['Factor'].default_value=1;g.k(r.outputs[0],m.inputs['A']);g.k(br.outputs[0],m.inputs['B']);g.k(m.outputs['Result'],g.b.inputs['Base Color'])
    mr=g.add('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.35;mr.inputs['From Max'].default_value=.7;mr.inputs['To Min'].default_value=.12;mr.inputs['To Max'].default_value=.36;n2=g.add('ShaderNodeTexNoise',_Scale=1.7,_Detail=8);g.k(c.outputs['Object'],n2.inputs['Vector']);g.k(n2.outputs[0],mr.inputs['Value']);g.k(mr.outputs[0],g.b.inputs['Roughness'])
    b.plane(g,[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)]);return g
def rack(kit,x0,bays,y,levels=4,seed=1,depth=1.0):
    """Rayonnage à palettes chargé de cartons, le long de x."""
    b=kit.b;r=random.Random(seed);n0=len(b.objs);W=2.7;H=levels*2.05+.2;up=Mat('montant',(.055,.060,.075),.4,.3);be=Mat('lisse',(.42,.055,.02),.4,.1)
    for i in range(bays+1):
        x=x0+i*W
        for yy in(-depth/2,depth/2):b.box(up,x,y+yy,H/2,.10,.07,H,0)
        for k in range(int(H/.9)):b.box(up,x,y,.5+k*.9,.03,depth,.04,0,rot=(math.radians(35 if k%2 else -35),0,0))
    for l in range(1,levels):
        for yy in(-depth/2-.02,depth/2+.02):b.box(be,x0+bays*W/2,y+yy,l*2.05,bays*W,.05,.12,0)
    ob=b.objs[n0:];del b.objs[n0:];inst(join(ob,'rack',kit.col),kit.col)
    for i in range(bays):
        for l in range(levels):
            for k in(-.64,.64):
                if r.random()<.90:o=inst(kit.pal[r.randrange(3)],kit.col,(x0+(i+.5)*W+k,y+r.uniform(-.03,.03),l*2.05+(.07 if l else 0)),pi*r.randrange(2)+r.uniform(-.015,.015));o.scale=(1,1,r.choice([.72,.72,.84,.84]) if l<levels else .8)
def hall(kit,x0,x1,y0,y1,H=11,gate=None,sun=True):
    """Grande halle : portiques acier, bardage, verrières, luminaires."""
    b=kit.b;n0=len(b.objs);w=Mat('panneau',(.62,.61,.59),.55);st=Mat('acier',(.50,.50,.49),.45,.1);dk=Mat('sombre',(.045,.045,.05),.5);yl=Mat('jaune',(.75,.42,.02),.45)
    L=x1-x0;cx=(x0+x1)/2;cy=(y0+y1)/2
    n=int(L/1.2)
    for i in range(n):b.box(w,x0+(i+.5)*L/n,y1+.05,H/2,L/n-.012,.10,H,.006);b.box(w,x0+(i+.5)*L/n,y0-.05,H/2,L/n-.012,.10,H,.006)
    b.box(dk,cx,y1-.02,.55,L,.05,1.1,.0)
    for X,g in((x0,None),(x1,gate)):
        if g is None:b.box(w,X,cy,H/2,.12,y1-y0,H,0)
        else:
            gy,gw,gh=g;b.box(w,X,(y0+gy-gw/2)/2,H/2,.12,gy-gw/2-y0,H,0);b.box(w,X,(y1+gy+gw/2)/2,H/2,.12,y1-gy-gw/2,H,0);b.box(w,X,gy,(H+gh)/2,.12,gw,H-gh,0)
            for q in(-1,1):b.box(dk,X-.08,gy+q*(gw/2+.1),gh/2,.25,.2,gh,.02);b.box(yl,X-.5,gy+q*(gw/2+.35),.55,.16,.16,1.1,.03)
            b.box(dk,X-.15,gy,gh+.25,.5,gw+.4,.5,.04)
    x=x0+3.5
    while x<x1-1:
        for y in(y0+.35,y1-.35):
            for q in(-.14,.14):b.box(st,x,y+q,H/2,.26,.022,H,0)
            b.box(st,x,y,H/2,.016,.28,H,0);b.box(yl,x,y,.6,.30,.33,1.2,.02)
        # poutre treillis
        for z in(H-.35,H-1.35):b.box(st,x,cy,z,.14,y1-y0-.6,.10,0)
        k=y0+.6;s=1
        while k<y1-1:b.tube(st,[(x,k,H-.35 if s>0 else H-1.35),(x,k+1.1,H-1.35 if s>0 else H-.35)],.032);k+=1.1;s=-s
        x+=7
    for y in(y0+3.5,cy,y1-3.5):b.tube('alu',[(x0,y,H-1.55),(x1,y,H-1.55)],.045)
    b.box('alu',cx,cy+2.2,H-1.75,L,.35,.08,.01)
    y=y0+.8
    while y<y1:b.box(st,cx,y,H-.2,L,.07,.16,0);y+=1.6
    # toiture avec bandes translucides
    ys=[y0,y0+(y1-y0)*.22,y0+(y1-y0)*.34,y0+(y1-y0)*.62,y0+(y1-y0)*.74,y1]
    sk=Mat('verriere',(1,1,1),.6,emit=(1,.93,.82),es=1.5)
    for i in range(0,5,2):b.box(dk,cx,(ys[i]+ys[i+1])/2,H-.02,L,ys[i+1]-ys[i],.03,0)
    ob=b.objs[n0:];del b.objs[n0:];inst(join(ob,'halle',kit.col),kit.col)
    for i in(1,3):q=b.box(sk,cx,(ys[i]+ys[i+1])/2,H-.02,L,ys[i+1]-ys[i],.03,0);q.visible_shadow=False
    nl=Mat('led',(1,1,1),emit=(1,.93,.84),es=22);x=x0+3.5
    while x<x1:
        for y in(y0+(y1-y0)*.28,y0+(y1-y0)*.68):
            b.box('alu',x,y,H-1.9,2.6,.26,.08,.02);b.box(nl,x,y,H-1.945,2.5,.18,.02,0);area((x,y,H-2.05),(x,y,0),2.6,190,(1,.90,.76),.5)
        x+=7
    return yl
def asphalt(lo,hi,wet,col=(.045,.044,.046)):
    g=Mat('sol',col,.5);c=g.add('ShaderNodeTexCoord');n=g.add('ShaderNodeTexNoise',_Scale=.28,_Detail=7);r=g.add('ShaderNodeMapRange');r.inputs['From Min'].default_value=lo;r.inputs['From Max'].default_value=hi;r.inputs['To Min'].default_value=.62;r.inputs['To Max'].default_value=wet
    g.k(c.outputs['Object'],n.inputs['Vector']);g.k(n.outputs[0],r.inputs['Value']);g.k(r.outputs[0],g.b.inputs['Roughness']);f=g.add('ShaderNodeTexVoronoi',_Scale=75);bp=g.add('ShaderNodeBump',_Distance=.006);g.k(c.outputs['Object'],f.inputs['Vector']);g.k(f.outputs[0],bp.inputs['Height']);g.k(r.outputs[0],bp.inputs['Strength']);g.k(bp.outputs[0],g.b.inputs['Normal']);return g
def cladding(b,x0,x1,z0,z1,y,mat,face=-1,axis='x'):
    n=int((x1-x0)/.30);v=[];f=[]
    for i in range(n):
        X=x0+i*.30
        for dx,d in((0,0),(.09,0),(.12,.04),(.27,.04),(.30,0)):
            for z in(z0,z1):v.append((X+dx,y+face*d,z) if axis=='x' else (y+face*d,X+dx,z))
    return b.mesh('clad',v,[(2*k,2*k+2,2*k+3,2*k+1) for k in range(n*5-1)],mat,False)
def look(cam,loc,tgt,lens=None,focus=None,f=None):
    cam.location=loc;cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if lens:cam.data.lens=lens
    if f:cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=f;cam.data.dof.focus_distance=(Vector(focus or tgt)-Vector(loc)).length
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def seg(f,a,b):return ease((f-a)/(b-a))
def lin(f,a,b):return max(0,min(1,(f-a)/(b-a)))
def mixv(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def keys(f,K):
    """Interpolation Catmull-Rom sur des clés (image, (valeurs...))."""
    if f<=K[0][0]:return K[0][1]
    for i in range(len(K)-1):
        if f<=K[i+1][0]:
            a,b=K[i],K[i+1];t=(f-a[0])/(b[0]-a[0]);p=K[max(0,i-1)];n=K[min(len(K)-1,i+2)];h=b[0]-a[0];o=[]
            for k in range(len(a[1])):
                m0=(b[1][k]-p[1][k])/max(1,b[0]-p[0])*h if i else 0;m1=(n[1][k]-a[1][k])/max(1,n[0]-a[0])*h if i+2<len(K) else 0
                o.append((2*t**3-3*t*t+1)*a[1][k]+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*b[1][k]+(t**3-t*t)*m1)
            return tuple(o)
    return K[-1][1]
def film(shot,N,W,H,spp,frames,update,cam,out):
    s=bpy.context.scene;s.render.image_settings.file_format='JPEG' if out.endswith('J') else 'PNG';os.makedirs(out,exist_ok=True);por=H>W
    for f in frames:
        p=f'{out}/{shot}{f:03d}.png'
        if os.path.exists(p):continue
        update(f,por);cam.data.sensor_fit='HORIZONTAL';render(p)
def args():
    a=sys.argv;W,H,spp=int(a[1]),int(a[2]),int(a[3]);fr=a[4];out=a[5]
    def rng(N):
        if ',' in fr or fr.isdigit():return [int(x) for x in fr.split(',')]
        x=fr.split(':');return range(int(x[0] or 0),N,int(x[1]))
    return W,H,spp,rng,out
def freeze():
    """Applique une fois pour toutes les modificateurs (découpes, biseaux) : même forme, plus rien à recalculer."""
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    L=[o for o in bpy.data.objects if o.type=='MESH' and len(o.modifiers) and not o.hide_render]
    new=[(o,bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)) for o in L]
    for o,m in new:o.modifiers.clear();o.data=m
    bpy.context.view_layer.update()
_build=build
def build(*a,**k):
    x=_build(*a,**k);freeze();return x
