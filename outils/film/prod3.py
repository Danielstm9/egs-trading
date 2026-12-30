# Une palette en conditions réelles : lumière d'entrepôt captée, matières photographiées, film étirable
from prod2 import *
D='../dl/';D=os.path.abspath(D)+'/'
def im_(m,f,uv,cs='sRGB',**k):i=m.add('ShaderNodeTexImage',image=bpy.data.images.load(D+f,check_existing=True),**k);i.image.colorspace_settings.name=cs;m.k(uv,i.inputs[0]);return i
def bois():
    m=Mat('boisP',(.6,.45,.3),.8);c=m.add('ShaderNodeTexCoord').outputs['UV'];a=im_(m,'raw_plank_wall_diff.jpg',c);h=m.add('ShaderNodeHueSaturation',_Saturation=.82,_Value=.80);m.k(a.outputs[0],h.inputs['Color']);oi=m.add('ShaderNodeObjectInfo');m.k(h.outputs[0],m.b.inputs['Base Color']);r=im_(m,'raw_plank_wall_rough.jpg',c,'Non-Color');m.k(r.outputs[0],m.b.inputs['Roughness']);q=im_(m,'raw_plank_wall_nor_gl.jpg',c,'Non-Color');nm=m.add('ShaderNodeNormalMap',_Strength=1.3);m.k(q.outputs[0],nm.inputs['Color']);m.k(nm.outputs[0],m.b.inputs['Normal']);return m
def carton():
    m=Mat('cartonR',(.36,.225,.125),.88);c=m.add('ShaderNodeTexCoord')
    a=m.add('ShaderNodeTexNoise',_Scale=7,_Detail=6);b=m.add('ShaderNodeTexNoise',_Scale=420,_Detail=3);m.k(c.outputs['Object'],a.inputs['Vector']);mp=m.add('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.12,.12,1);m.k(c.outputs['Object'],mp.inputs[0]);m.k(mp.outputs[0],b.inputs['Vector'])
    r=m.add('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.3;e[0].color=(.27,.165,.088,1);e[1].position=.72;e[1].color=(.42,.27,.155,1);ad=m.add('ShaderNodeMath',operation='MULTIPLY_ADD');m.k(b.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=.45;su=m.add('ShaderNodeMath',operation='MULTIPLY');m.k(a.outputs[0],su.inputs[0]);su.inputs[1].default_value=.6;m.k(su.outputs[0],ad.inputs[2]);m.k(ad.outputs[0],r.inputs[0]);m.k(r.outputs[0],m.b.inputs['Base Color'])
    bp=m.add('ShaderNodeBump',_Strength=.35,_Distance=.004);m.k(a.outputs[0],bp.inputs['Height']);m.k(bp.outputs[0],m.b.inputs['Normal']);return m
def beton():
    m=Mat('beton',(.3,.3,.3),.5);c=m.add('ShaderNodeTexCoord');mp=m.add('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.33,.33,1);m.k(c.outputs['Object'],mp.inputs[0]);a=im_(m,'hangar_concrete_floor_diff.jpg',mp.outputs[0]);g=m.add('ShaderNodeHueSaturation',_Saturation=.9,_Value=6.5);m.k(a.outputs[0],g.inputs['Color']);m.k(g.outputs[0],m.b.inputs['Base Color']);r=im_(m,'hangar_concrete_floor_rough.jpg',mp.outputs[0],'Non-Color');mr=m.add('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.12;mr.inputs['To Max'].default_value=.62;m.k(r.outputs[0],mr.inputs[0]);m.k(mr.outputs[0],m.b.inputs['Roughness']);q=im_(m,'hangar_concrete_floor_nor_gl.jpg',mp.outputs[0],'Non-Color');nm=m.add('ShaderNodeNormalMap',_Strength=.6);m.k(q.outputs[0],nm.inputs['Color']);m.k(nm.outputs[0],m.b.inputs['Normal']);return m
def film_reel():
    """Film étirable : plis tendus horizontaux, spires qui se recouvrent, reflets francs, léger voile."""
    M=bpy.data.materials.new('filmR');M.use_nodes=True;n=M.node_tree.nodes;l=M.node_tree.links;n.clear()
    def N(t,**k):
        q=n.new(t)
        for a,v in k.items():
            if a[0]=='_':q.inputs[a[1:].replace('_',' ')].default_value=v
            else:setattr(q,a,v)
        return q
    c=N('ShaderNodeTexCoord')
    def bruit(sc,rot,scale,det,dist=0):mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=sc;mp.inputs['Rotation'].default_value=(0,0,rot);l.new(c.outputs['UV'],mp.inputs[0]);t=N('ShaderNodeTexNoise',_Scale=scale,_Detail=det,_Roughness=.55,_Distortion=dist);l.new(mp.outputs[0],t.inputs['Vector']);return t.outputs[0]
    def ma(op,a,b=None,c_=None):
        q=N('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b,c_)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:l.new(v,q.inputs[i])
        return q.outputs[0]
    crete=lambda x,p:ma('POWER',ma('SUBTRACT',1,ma('MULTIPLY',ma('ABSOLUTE',ma('SUBTRACT',x,.5)),2.6)),p)
    f1=crete(bruit((.55,9,1),.06,3.2,3,.35),9);f2=crete(bruit((.8,13,1),-.10,4.1,2,.5),12);f3=crete(bruit((2.2,3.2,1),.62,2.1,2,.8),16);fin=bruit((1.2,60,1),.03,3,3);ond=bruit((1.6,2.6,1),.2,2.2,2)
    hau=ma('ADD',ma('ADD',ma('MULTIPLY',f1,.8),ma('MULTIPLY',f2,.55)),ma('ADD',ma('MULTIPLY',f3,.5),ma('ADD',ma('MULTIPLY',fin,.22),ma('MULTIPLY',ond,1.5))))
    bp=N('ShaderNodeBump',_Strength=.6,_Distance=.0065);l.new(hau,bp.inputs['Height'])
    # spires de 50 cm posées en hélice : recouvrement = voile un peu plus dense, bord marqué
    sx=N('ShaderNodeSeparateXYZ');l.new(c.outputs['UV'],sx.inputs[0]);h=ma('FRACT',ma('ADD',ma('MULTIPLY',sx.outputs[1],3.1),ma('ADD',ma('MULTIPLY',sx.outputs[0],.247*3.1*.32),ma('MULTIPLY',ond,.10))))
    bord=ma('LESS_THAN',h,.018);dens=ma('MULTIPLY',.65,ma('ADD',.004,ma('ADD',ma('MULTIPLY',ma('LESS_THAN',h,.42),.012),ma('ADD',ma('MULTIPLY',bord,.07),ma('MULTIPLY',ma('ADD',f1,ma('ADD',f2,f3)),.06)))))
    tr=N('ShaderNodeBsdfTransparent');gl=N('ShaderNodeBsdfGlossy',_Roughness=.07);l.new(bp.outputs[0],gl.inputs['Normal']);df=N('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(.85,.87,.88,1);l.new(bp.outputs[0],df.inputs['Normal'])
    m1=N('ShaderNodeMixShader');l.new(dens,m1.inputs[0]);l.new(tr.outputs[0],m1.inputs[1]);l.new(df.outputs[0],m1.inputs[2])
    fr=N('ShaderNodeFresnel',_IOR=1.62);l.new(bp.outputs[0],fr.inputs['Normal']);m2=N('ShaderNodeMixShader');l.new(ma('MINIMUM',ma('MULTIPLY',fr.outputs[0],.85),.8),m2.inputs[0]);l.new(m1.outputs[0],m2.inputs[1]);l.new(gl.outputs[0],m2.inputs[2]);o=N('ShaderNodeOutputMaterial');l.new(m2.outputs[0],o.inputs[0]);
    class F:m=M
    return F
def planche(cx,cy,cz,lx,ly,lz,axe):
    """Planche avec sa propre lame photographiée, arêtes usées."""
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=(v.co.x*lx,v.co.y*ly,v.co.z*lz)
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=R.uniform(.0015,.004),segments=2,affect='EDGES');me=bpy.data.meshes.new('pl');bm.to_mesh(me);u=me.uv_layers.new();k=R.choice((1,3,5,7,8,10,11,12,14,15,16));v0=(k*21.3+12)/400;u0=R.random()
    L,T=(0,1) if axe=='x' else (1,0)
    for p in me.polygons:
        n=[abs(q) for q in p.normal];t=2 if n[T]>max(n[L],n[2]) else T
        for i in p.loop_indices:
            c=me.vertices[me.loops[i].vertex_index].co;dim=(lx,ly,lz)[t];lo=c[L]/2.0 if n[L]<.7 else c[T]/2.0;u.data[i].uv=(u0+lo,1-(v0+(c[t]/dim*.036)*min(1,dim/.09)))
    me.materials.append(bo.m);o=bpy.data.objects.new('pl',me);col.objects.link(o);o.location=(cx,cy,cz);o.rotation_euler=(R.uniform(-.004,.004),R.uniform(-.003,.003),R.uniform(-.006,.006));b.objs.append(o)
class S2(Stock):
    def euro(s):
        for y in(-.35,0,.35):
            planche(0,y,.011,1.2,.1,.022,'x')
            for x in(-.5275,0,.5275):planche(x,y,.061,.145,.1,.078,'x')
        for x in(-.5275,0,.5275):planche(x,0,.111,.145,.8,.022,'y')
        for i,w in enumerate((.145,.1,.145,.1,.145,.1,.145)):planche(0,0,0,0.001,.001,.001,'x') if 0 else None
        for y,w in((-.3275,.145),(-.187,.1),(0,.145),(.187,.1),(.3275,.145)):planche(0,y,.133,1.2,w,.022,'x')
    def barq(s,cx,cy,z,w,d,cote,devant):
        if getattr(s,'bout',False) and cx<-.2:             # barquette tournée : bord bas côté portes, plein côté flancs
            b=s.b;b.box(s.kr,cx,cy,z+.0015,w,d,.003,0)
            for q in(-1,1):b.box(s.kr,cx+q*w/2,cy,z+devant/2,.003,d,devant,.0008);b.box(s.kr,cx,cy+q*d/2,z+cote/2,w,.003,cote,.0008)
        else:Stock.barq(s,cx,cy,z,w,d,cote,devant)
    def pose(s,me,x,y,z,rot):
        if getattr(s,'bout',False) and x<-.2:              # barquettes du bout tournées vers les portes
            q=-1 if y<0 else 1;cy=.197*q;u,v=x+.397,y-cy;x,y,rot=(-.397+v,cy-u,rot-mt.pi/2) if q<0 else (-.397-v,cy+u,rot+mt.pi/2)
        s.items.append((me,(x,y,z),rot))
def fini(nom,top,pas,z0=.141,_f=Stock.finir):
    C=_f(st,nom,top,pas,z0);o=next(o for o in C.objects if o.name.startswith('film'));me=o.data;u=me.uv_layers.new();r=random.Random(8)
    def per(c):
        dx,dy=c.x/.603,c.y/.403
        return c.x+.603 if dy<-.97 else 1.206+c.y+.403 if dx>.97 else 2.012+.603-c.x if dy>.97 else 3.218+.403-c.y
    for p in me.polygons:
        q=[per(me.vertices[me.loops[i].vertex_index].co) for i in p.loop_indices];mx=max(q)
        for i,v in zip(p.loop_indices,q):u.data[i].uv=(v if mx-v<1 else v+4.024,me.vertices[me.loops[i].vertex_index].co.z)
    for o in C.objects:
        if o.data.name.startswith(nom):o.rotation_euler.x+=r.gauss(0,.006);o.rotation_euler.y+=r.gauss(0,.009)
    return C
col=None
def monter(b_,col_):
    'Construit les palettes ; renvoie {nom: (normale, bout)}'
    global b,col,bo,R,RG,st
    b,col=b_,col_
    bo=bois();R=random.Random(11);st=S2(b,None);st.kr=carton();st.fl=film_reel();st.finir=fini;etiquette_lessive();decor_capsules();decor_chocolat();decors2()
    P=lambda *a,**k:plastique(*a,**k)
    les=bidon(col,P('blanc',(.78,.80,.81),'et_lessive.png',(0,0,1,1),.24,.12),P('bouchon',(.78,.84,.86),rough=.24))
    cap=boite_caps(col,imprime('caps','et_caps.png',(.012,.03,.22)));cho=tablette(col,imprime('choco','et_choco.png',(.085,.030,.012),.24))
    gel=flacon_gel(P('gel',(.80,.115,.085),'et_gel.png',(0,0,1,1),.24,.06),P('capot',(.86,.84,.82),rough=.3),P('clapet',(.62,.05,.05),rough=.3))
    hu=bouteille_huile(P('huile',(.86,.44,.008),'et_huile.png',(0,.0315/.287,1,.0925/.287),.16,.22),P('bh',(.80,.47,.01),rough=.38),P('bb',(.82,.82,.79),rough=.42))
    pap=imprime('papier','et_sucre.png',(.90,.89,.87),.62);su=[sachet_sucre(pap,g) for g in range(3)]
    F=dict(lessive=lambda:st.lessive(les),choco=lambda:st.chocolat(cho),huile=lambda:grille(st,'huile',[hu],5,.303,5,5,.0780,.0772,.075,.024,.5),gel=lambda:grille(st,'gel',[gel],7,.232,4,7,.0965,.0545,.070,.022),sucre=lambda:grille(st,'sucre',su,7,.168,4,6,.0970,.0635,.060,.020,.012),caps=lambda:st.capsules(cap))
    O={}
    for n,f in F.items():
        st.bout=False;O[n]=f()
        if n in('lessive','choco','huile'):st.bout=True;O[n+'_b']=f()
    return O
