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
    """Dalle béton photographiée, polie, avec joints de fractionnement."""
    g=pbr(Mat(name,(.2,.2,.19),.25),'hangar_concrete_floor',4.2,(2.5,2.5,2.5),(.05,.55),.55,sat=.35);c=g.add('ShaderNodeTexCoord')
    br=g.add('ShaderNodeTexBrick',_Scale=1,_Brick_Width=6.0,_Row_Height=6.0,_Mortar_Size=.012);br.offset=0;br.inputs['Color1'].default_value=(1,1,1,1);br.inputs['Color2'].default_value=(.95,.95,.95,1);br.inputs['Mortar'].default_value=(.25,.25,.25,1);g.k(c.outputs['Object'],br.inputs['Vector'])
    m=g.add('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');m.inputs['Factor'].default_value=1;g.k(g.col,m.inputs['A']);g.k(br.outputs[0],m.inputs['B']);g.k(m.outputs['Result'],g.b.inputs['Base Color'])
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
    """Enrobé photographié ; les zones mouillées (bruit entre lo et hi) deviennent sombres et lisses."""
    g=pbr(Mat('sol',col,.5),'asphalt_02',2.4,None,(.45,1),1.0,sat=.4);c=g.add('ShaderNodeTexCoord');n=g.add('ShaderNodeTexNoise',_Scale=.28,_Detail=7);g.k(c.outputs['Object'],n.inputs['Vector']);r=g.add('ShaderNodeMapRange');r.inputs['From Min'].default_value=lo;r.inputs['From Max'].default_value=hi;g.k(n.outputs[0],r.inputs['Value'])
    I=g.b.inputs
    def old(k):return I[k].links[0].from_socket
    x=g.add('ShaderNodeMix',data_type='FLOAT');g.k(r.outputs[0],x.inputs['Factor']);g.k(old('Roughness'),x.inputs['A']);x.inputs['B'].default_value=max(.03,wet);g.k(x.outputs['Result'],I['Roughness'])
    d=g.add('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');g.k(r.outputs[0],d.inputs['Factor']);g.k(old('Base Color'),d.inputs['A']);d.inputs['B'].default_value=(.42,.42,.44,1);g.k(d.outputs['Result'],I['Base Color'])
    nm=I['Normal'].links[0].from_node;iv=g.add('ShaderNodeMapRange');iv.inputs['To Min'].default_value=1;iv.inputs['To Max'].default_value=.08;g.k(r.outputs[0],iv.inputs['Value']);g.k(iv.outputs[0],nm.inputs['Strength']);return g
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

def hinge_doors(root,col):
    """Monte les portes arrière sur charnières ; renvoie une fonction angle(degrés)."""
    H={}
    for sd in(-1,1):
        h=bpy.data.objects.new('charniere',None);col.objects.link(h);h.parent=root;h.location=(-16.40,1.235*sd,0);H[sd]=h
    for o in list(root.children):
        l_=o.location;d=o.name.startswith('porteLogo')
        if d or(o.type=='MESH' and -16.51<l_.x<-16.385 and l_.z>1.3 and abs(l_.y)>.2):
            sd=(1 if o.name.startswith('porteLogo1') else -1) if d else(1 if l_.y>0 else -1);o.parent=H[sd];o.location=(l_.x+16.40,l_.y-1.235*sd,l_.z)
    def angle(a):
        for sd,h in H.items():h.rotation_euler=(0,0,-sd*math.radians(a))
    return angle
def haze(mt,colr,D,mx=.9):
    """Perspective atmosphérique : la matière se fond dans la couleur de l'horizon avec la distance."""
    out=next(x for x in mt.n if x.type=='OUTPUT_MATERIAL');src=out.inputs[0].links[0].from_socket;c=mt.add('ShaderNodeCameraData');d=mt.add('ShaderNodeMath',operation='MULTIPLY');d.inputs[1].default_value=-1/D;ex=mt.add('ShaderNodeMath',operation='EXPONENT');s1=mt.add('ShaderNodeMath',operation='SUBTRACT');s1.inputs[0].default_value=1;mn=mt.add('ShaderNodeMath',operation='MINIMUM');mn.inputs[1].default_value=mx
    e=mt.add('ShaderNodeEmission');e.inputs[0].default_value=(*colr,1);m=mt.add('ShaderNodeMixShader');mt.k(c.outputs['View Distance'],d.inputs[0]);mt.k(d.outputs[0],ex.inputs[0]);mt.k(ex.outputs[0],s1.inputs[1]);mt.k(s1.outputs[0],mn.inputs[0]);mt.k(mn.outputs[0],m.inputs[0]);mt.k(src,m.inputs[1]);mt.k(e.outputs[0],m.inputs[2]);mt.k(m.outputs[0],out.inputs[0]);return mt
def trees(b,col,n=3,hz=None):
    lf=[Mat('feuille%d'%i,q,.5) for i,q in enumerate([(.040,.072,.014),(.062,.080,.018),(.030,.055,.016)])];bk=Mat('ecorce',(.07,.05,.035),.9);T_=[]
    for m in lf:
        m.b.inputs['Subsurface Weight'].default_value=0
        if hz:haze(m,*hz)
    for k in range(n):
        R=random.Random(k+3);Hh=[11,8.5,13][k%3];n0=len(b.objs);b.tube(bk,[(0,0,-.3),(.08,.03,Hh*.35),(-.05,.08,Hh*.8)],.16);cl=[]
        for i in range(34):
            a=R.random()*6.28;z=Hh*(.22+.76*R.random());q=max(.1,(1-abs(z/Hh-.52)*1.55))*Hh*.30*R.uniform(.4,1);cl.append(((cos(a)*q,sin(a)*q,z),Hh*R.uniform(.07,.13)))
        v=[];f=[]
        for i in range(26000):
            p,q=cl[R.randrange(34)];d=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,.75))).normalized()*q*R.random()**.33;c0=Vector(p)+d;u=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized();w_=u.orthogonal().normalized();l=R.uniform(.07,.13);j=len(v);v+=[tuple(c0-u*l),tuple(c0+w_*l*.6),tuple(c0+u*l),tuple(c0-w_*l*.6)];f.append((j,j+1,j+2,j+3))
        b.mesh('feuillage',v,f,lf[k%3],False);ob=b.objs[n0:];del b.objs[n0:];T_.append(join(ob,'arbre%d'%k,col))
    return T_
def buildings(b,col,night,hz):
    """Immeubles modélisés : dalles, montants, vitrages en retrait, balcons, édicules. Une dizaine de modèles réutilisés."""
    def glass(i,bay):
        g=Mat('vitrage%d'%i,(.03,.04,.05),.06,0);c=g.add('ShaderNodeTexCoord');oi=g.add('ShaderNodeObjectInfo');sc=g.add('ShaderNodeVectorMath',operation='DIVIDE');sc.inputs[1].default_value=(bay,bay,3.5);fl=g.add('ShaderNodeVectorMath',operation='FLOOR');ad=g.add('ShaderNodeVectorMath',operation='ADD');ad.inputs[1].default_value=(.02,.02,.0);wn=g.add('ShaderNodeTexWhiteNoise',noise_dimensions='4D')
        g.k(c.outputs['Object'],sc.inputs[0]);g.k(sc.outputs[0],ad.inputs[0]);g.k(ad.outputs[0],fl.inputs[0]);g.k(fl.outputs[0],wn.inputs['Vector']);rm=g.add('ShaderNodeMath',operation='MULTIPLY');rm.inputs[1].default_value=97;g.k(oi.outputs['Random'],rm.inputs[0]);g.k(rm.outputs[0],wn.inputs['W'])
        r=g.add('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';E=r.color_ramp.elements;E[0].color=(.015,.022,.030,1);E[1].position=.62;E[1].color=(.055,.065,.075,1);x=E.new(.86);x.color=(.10,.10,.095,1);g.k(wn.outputs['Value'],r.inputs[0]);g.k(r.outputs[0],g.b.inputs['Base Color'])
        if night:
            q=g.add('ShaderNodeValToRGB');q.color_ramp.interpolation='CONSTANT';E=q.color_ramp.elements;E[0].color=(0,0,0,1);E[1].position=.72;E[1].color=(.22,.12,.06,1)
            for p_,k_ in((.81,(.62,.38,.18)),(.90,(.95,.68,.40)),(.97,(.6,.68,.8))):x=E.new(p_);x.color=(*k_,1)
            g.k(wn.outputs['Value'],q.inputs[0]);g.k(q.outputs[0],g.b.inputs['Emission Color']);g.b.inputs['Emission Strength'].default_value=.75
        return haze(g,*hz)
    walls=[haze(Mat('mur%d'%i,q,.75).bump(.6,.1,.02),*hz) for i,q in enumerate([(.50,.48,.44),(.34,.33,.32),(.30,.17,.12),(.62,.61,.59)])];met=haze(Mat('montant',(.20,.21,.22),.35,.6),*hz);out=[]
    def quadbox(V,F,M_,x0,x1,y0,y1,z0,z1,m):
        k=len(V);V+=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];F+=[tuple(k+i for i in q) for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3))];M_+=[m]*5
    spec=[('g',26,26,24,1.6,0),('g',34,22,17,3.2,0),('g',22,30,32,1.6,0),('r',38,15,8,3.4,0),('r',30,16,11,3.6,2),('r',46,14,6,3.2,3),('r',24,18,15,3.4,1),('o',42,24,7,2.7,3),('o',30,22,10,2.7,1),('o',56,20,5,2.7,0)]
    for i,(ty,w,d,fl_,bay,wi) in enumerate(spec):
        V=[];F=[];Mi=[];H_=fl_*3.5;R=random.Random(i);wm=walls[wi];ms=[wm,met,glass(i,bay)]
        quadbox(V,F,Mi,-w/2+.35,w/2-.35,-d/2+.35,d/2-.35,-2,H_,2)
        th={'g':.35,'r':1.25,'o':1.35}[ty]
        for k in range(fl_+1):quadbox(V,F,Mi,-w/2+(.22 if ty=='g' else 0),w/2-(.22 if ty=='g' else 0),-d/2+(.22 if ty=='g' else 0),d/2-(.22 if ty=='g' else 0),k*3.5-th*.55,k*3.5+th*.45,1 if ty=='g' else 0)
        for ax,(A_,B_) in enumerate(((w,d),(d,w))):
            n=max(2,round(A_/bay));st=A_/n;pw={'g':.05,'r':.95,'o':.16}[ty]
            for k in range(n+1):
                x=-A_/2+k*st;x=max(-A_/2+pw/2,min(A_/2-pw/2,x))
                for sg in(-1,1):
                    y0,y1=sorted((sg*(B_/2+(.06 if ty=='g' else -.02)),sg*(B_/2-.40)));q=(x-pw/2,x+pw/2,y0,y1) if ax==0 else(y0,y1,x-pw/2,x+pw/2);quadbox(V,F,Mi,*q,0,H_,1 if ty=='g' else 0)
            if ty=='r' and ax==0:
                for k in range(n):
                    if k%3==1:continue
                    for z in range(1,fl_):
                        for sg in(-1,1):
                            y0,y1=sorted((sg*B_/2,sg*(B_/2+1.35)));x=-A_/2+(k+.5)*st;quadbox(V,F,Mi,x-st*.46,x+st*.46,y0,y1,z*3.5-.12,z*3.5+.06,0);y2,y3=sorted((sg*(B_/2+1.30),sg*(B_/2+1.35)));quadbox(V,F,Mi,x-st*.46,x+st*.46,y2,y3,z*3.5,z*3.5+1.0,1)
        quadbox(V,F,Mi,-w/2,w/2,-d/2,d/2,H_,H_+.9,0 if ty!='g' else 1)
        for k in range(4):x,y=R.uniform(-w*.3,w*.3),R.uniform(-d*.25,d*.25);q=R.uniform(1.2,3.5);quadbox(V,F,Mi,x-q,x+q,y-q*.7,y+q*.7,H_+.9,H_+R.uniform(1.8,4.2),1)
        me=bpy.data.meshes.new('immeuble%d'%i);me.from_pydata(V,[],F)
        for m in ms:me.materials.append(m.m)
        me.polygons.foreach_set('material_index',Mi);me.update();out.append(me)
    return out

def robot(kit,name='robot'):
    """Bras palettiseur six axes. Renvoie une fonction pose(cible, lacet)."""
    b=kit.b;col=kit.col;wh=Mat(name+'w',(.80,.79,.77),.28,0,.8);bg=Mat(name+'b',(.15,.010,.026),.28,.2,1);root=bpy.data.objects.new(name,None);col.objects.link(root)
    def part(par,build_):
        e=bpy.data.objects.new(name+'e',None);col.objects.link(e);e.parent=par;n0=len(b.objs);build_();ob=b.objs[n0:];del b.objs[n0:];inst(join(ob,name,col),col,parent=e);return e
    def base():b.cyl('black',.55,.10,(0,0,.05),'z',48);b.cyl(wh,.42,.55,(0,0,.36),'z',48);b.cyl(bg,.44,.10,(0,0,.60),'z',48)
    def tur():b.box(wh,0,0,.92,.70,.62,.62,.12);b.cyl(bg,.30,.80,(.10,0,1.05),'y',48);b.cyl('black',.17,.86,(.10,0,1.05),'y',32);b.box('black',-.36,0,.98,.26,.40,.40,.06)
    def up():b.box(wh,0,0,.70,.30,.26,1.40,.10);b.cyl(wh,.25,.34,(0,0,0),'y',40);b.cyl(wh,.21,.36,(0,0,1.40),'y',40);b.cyl(bg,.14,.40,(0,0,1.40),'y',32);b.tube('black',[(-.18,.12,.1),(-.24,.14,.7),(-.18,.12,1.35)],.028)
    def fo():b.box(wh,.60,0,.05,1.25,.22,.24,.08);b.box(bg,-.18,0,.06,.30,.30,.34,.06);b.cyl(wh,.13,.26,(1.25,0,.03),'y',32);b.tube('black',[(-.1,.13,.22),(.5,.15,.26),(1.1,.10,.16)],.022)
    def gr():
        b.cyl('steel',.07,.26,(0,0,-.10),'z',24);b.box('chassis',0,0,-.25,.52,.40,.05,.01)
        for x in(-.2,0,.2):
            for y in(-.13,.13):b.cyl('rubber',.035,.08,(x,y,-.31),'z',16)
    ba=part(root,base);t=part(root,tur);u=part(t,up);u.location=(.10,0,1.05);f=part(u,fo);f.location=(0,0,1.40);g=part(f,gr);g.location=(1.25,0,.03)
    def pose(p,yaw=0):
        d=Vector(p)-root.location;a=math.atan2(d.y,d.x)-root.rotation_euler.z;R=math.hypot(d.x,d.y)-.10;Z=d.z+.35-1.05;A,B_=1.40,1.25;D=min(A+B_-.01,math.hypot(R,Z));c=math.acos(max(-1,min(1,(A*A+D*D-B_*B_)/(2*A*D))));e=math.atan2(Z,R);th=e+c;k=math.acos(max(-1,min(1,(A*A+B_*B_-D*D)/(2*A*B_))))
        t.rotation_euler=(0,0,a);u.rotation_euler=(0,pi/2-th,0);f.rotation_euler=(0,pi/2-k,0) if 0 else (0,(th-(th-(pi-k)))-pi/2,0);g.rotation_euler=(0,-(pi/2-th)-((pi-k)-pi/2),0)
    return root,pose
PH='/tmp/claude-0/s/530656030001/scratchpad/ph/'
def pbr(mt,name,size,tint=None,rough=(0,1),nor=.8,box=False,mix=True,sat=1):
    """Matière photographiée ; size = mètres par motif. Deux échelles mélangées pour casser la répétition."""
    c=mt.add('ShaderNodeTexCoord');I=mt.b.inputs
    def im(k,sc,rot,data):
        i=bpy.data.images.load(PH+f'tex/{name}_{k}.jpg',check_existing=True)
        if data:i.colorspace_settings.name='Non-Color'
        m=mt.add('ShaderNodeMapping');m.inputs['Scale'].default_value=(1/sc,)*3;m.inputs['Rotation'].default_value=(0,0,rot);mt.k(c.outputs['Object'],m.inputs[0]);t=mt.add('ShaderNodeTexImage',image=i)
        if box:t.projection='BOX';t.projection_blend=.25
        mt.k(m.outputs[0],t.inputs[0]);return t.outputs[0]
    ns=mt.add('ShaderNodeTexNoise',_Scale=.55/size,_Detail=3);mt.k(c.outputs['Object'],ns.inputs['Vector']);cr=mt.add('ShaderNodeMapRange');cr.inputs['From Min'].default_value=.42;cr.inputs['From Max'].default_value=.58;mt.k(ns.outputs[0],cr.inputs['Value'])
    def two(k,data):
        a=im(k,size,0,data)
        if not mix:return a
        x=mt.add('ShaderNodeMix',data_type='RGBA');mt.k(cr.outputs[0],x.inputs['Factor']);mt.k(a,x.inputs['A']);mt.k(im(k,size*1.37,0,data),x.inputs['B']);return x.outputs['Result']
    d=two('diff',False);h=mt.add('ShaderNodeHueSaturation',_Saturation=sat);mt.k(d,h.inputs['Color']);d=h.outputs[0]
    if tint:x=mt.add('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');x.inputs['Factor'].default_value=1;x.inputs['B'].default_value=(*tint,1);mt.k(d,x.inputs['A']);d=x.outputs['Result']
    r=two('rough',True);mr=mt.add('ShaderNodeMapRange');mr.inputs['To Min'].default_value,mr.inputs['To Max'].default_value=rough;mt.k(r,mr.inputs['Value']);mt.k(mr.outputs[0],I['Roughness']);mt.k(d,I['Base Color'])
    if box:bw=mt.add('ShaderNodeBump',_Strength=nor*.5,_Distance=.01);mt.k(d,bw.inputs['Height']);mt.k(bw.outputs[0],I['Normal'])
    else:nm=mt.add('ShaderNodeNormalMap',_Strength=nor);mt.k(two('nor',True),nm.inputs['Color']);mt.k(nm.outputs[0],I['Normal'])
    mt.col=d;return mt
def photosky(name,az,strength=1,sun=1):
    """Ciel photographié en haute dynamique : il éclaire la scène ; az = direction voulue du soleil (degrés)."""
    import numpy as np
    w=bpy.data.worlds.new('ciel');bpy.context.scene.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;b=next(x for x in n if x.type=='BACKGROUND');i=bpy.data.images.load(PH+'hdr/'+name+'.hdr')
    f=PH+'hdr/'+name+'.sun'
    if os.path.exists(f):ta,el=map(float,open(f).read().split())
    else:
        a=np.empty(len(i.pixels),np.float32);i.pixels.foreach_get(a);W_,H_=i.size;L_=a.reshape(H_,W_,4)[...,:3].sum(2);k=int(L_.argmax());v,u=divmod(k,W_);ta=(.5-(u+.5)/W_)*360;el=((v+.5)/H_-.5)*180;open(f,'w').write(f'{ta} {el}')
    e=n.new('ShaderNodeTexEnvironment');e.image=i;c=n.new('ShaderNodeTexCoord');m=n.new('ShaderNodeMapping');m.inputs['Rotation'].default_value=(0,0,math.radians(ta-az));l.new(c.outputs['Generated'],m.inputs[0]);l.new(m.outputs[0],e.inputs[0]);l.new(e.outputs[0],b.inputs[0]);b.inputs[1].default_value=strength;w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=4096;print('soleil',round(ta),round(el));return el
def photomodel(name,pick=None):
    """Charge un modèle 3D scanné et renvoie ses maillages."""
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=PH+f'mod/{name}/{name}.gltf');R_=[]
    for o in [o for o in bpy.data.objects if o not in a]:
        if o.type=='MESH' and(not pick or pick in o.name):
            me=o.data;me.transform(o.matrix_world);z=min(v.co.z for v in me.vertices) if len(me.vertices)<5e4 else 0;c=me.vertices[0].co if len(me.vertices)<5e4 else None
            if c is not None:
                cx=sum(v.co.x for v in me.vertices)/len(me.vertices);cy=sum(v.co.y for v in me.vertices)/len(me.vertices);me.transform(Matrix.Translation((-cx,-cy,-z)))
            R_.append(me)
        bpy.data.objects.remove(o)
    return R_

def phototrees(b,col,R,pts,scale=(.7,1.15)):
    """Arbres scannés posés aux points donnés."""
    tr=[(m,k) for n_,k in(('jacaranda_tree',.62),('tree_small_02',2.5),('island_tree_01',2.0)) for m in photomodel(n_)]
    for x,y,z in pts:
        m,k=tr[R.choice([0,1,1,2,2])];o=inst(m,col,(x,y,z),R.random()*6.28);q=k*R.uniform(*scale);o.scale=(q,q,q*R.uniform(.9,1.1))
