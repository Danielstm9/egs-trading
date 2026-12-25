import bpy,math,random
from mathutils import Vector,Matrix
from math import sin,cos,pi
T='/tmp/claude-0/s/530656030001/scratchpad/r/tex/'
def img(n,data=False):
    i=bpy.data.images.load(T+n,check_existing=True)
    if data:i.colorspace_settings.name='Non-Color'
    return i
class Mat:
    def __init__(s,name,col=(.8,.8,.8),rough=.5,metal=0,coat=0,emit=None,es=0,trans=0,ior=1.45):
        m=s.m=bpy.data.materials.new(name);m.use_nodes=True;s.n=m.node_tree.nodes;s.l=m.node_tree.links
        b=s.b=next(x for x in s.n if x.type=='BSDF_PRINCIPLED');I=b.inputs
        I['Base Color'].default_value=(*col,1);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.03
        I['Transmission Weight'].default_value=trans;I['IOR'].default_value=ior
        if emit:I['Emission Color'].default_value=(*emit,1);I['Emission Strength'].default_value=es
    def add(s,t,**k):
        n=s.n.new(t)
        for a,v in k.items():
            if a.startswith('_'):n.inputs[a[1:].replace('_',' ')].default_value=v
            else:setattr(n,a,v)
        return n
    def k(s,a,b): s.l.new(a,b)
    def bump(s,scale=60,strength=.1,dist=.002,detail=6,coord='Object'):
        c=s.add('ShaderNodeTexCoord');n=s.add('ShaderNodeTexNoise',_Scale=scale,_Detail=detail);b=s.add('ShaderNodeBump',_Strength=strength,_Distance=dist)
        s.k(c.outputs[coord],n.inputs['Vector']);s.k(n.outputs[0],b.inputs['Height']);s.k(b.outputs[0],s.b.inputs['Normal']);return s
    def dirt(s,scale=3,lo=.2,hi=.5):
        c=s.add('ShaderNodeTexCoord');n=s.add('ShaderNodeTexNoise',_Scale=scale,_Detail=8,_Roughness=.65);r=s.add('ShaderNodeMapRange');r.inputs['From Min'].default_value=.35;r.inputs['From Max'].default_value=.7;r.inputs['To Min'].default_value=lo;r.inputs['To Max'].default_value=hi
        s.k(c.outputs['Object'],n.inputs['Vector']);s.k(n.outputs[0],r.inputs['Value']);s.k(r.outputs[0],s.b.inputs['Roughness']);return s
def mats():
    M={}
    M['paint']=Mat('paint',(.115,.010,.022),.32,.35,1)
    M['black']=Mat('black',(.012,.012,.013),.45).dirt(6,.35,.6)
    M['gloss']=Mat('gloss',(.006,.006,.007),.08,0,1)
    M['chassis']=Mat('chassis',(.018,.018,.02),.5,.3).dirt(5,.4,.75)
    M['rubber']=Mat('rubber',(.014,.014,.015),.62).bump(180,.25,.001)
    M['alu']=Mat('alu',(.70,.70,.72),.30,1).dirt(1.6,.26,.36)
    M['chrome']=Mat('chrome',(.8,.8,.82),.07,1)
    M['steel']=Mat('steel',(.33,.33,.35),.4,1).dirt(7,.3,.6)
    M['white']=Mat('white',(.72,.71,.69),.35,0,.4)
    M['roofw']=Mat('roofw',(.55,.54,.53),.5)
    M['led']=Mat('led',(1,1,1),.3,emit=(1,.94,.86),es=60)
    M['drl']=Mat('drl',(1,1,1),.3,emit=(1,.96,.9),es=22)
    M['amber']=Mat('amber',(.8,.2,.02),.3,emit=(1,.30,.03),es=12)
    M['tail']=Mat('tail',(.5,.0,.01),.2,0,1,emit=(1,.015,.02),es=7)
    M['lens']=Mat('lens',(1,1,1),.0,trans=1)
    return M
class B:
    """Petit atelier : crée des objets lissés avec chanfrein."""
    def __init__(s,M,col): s.M=M;s.col=col;s.objs=[]
    def link(s,o,mat,parent=None):
        s.col.objects.link(o);o.data.materials.append(s.M[mat].m if isinstance(mat,str) else mat.m);o.parent=parent;s.objs.append(o);return o
    def mesh(s,name,v,f,mat,smooth=True,parent=None):
        me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.validate()
        if smooth:me.shade_smooth()
        return s.link(bpy.data.objects.new(name,me),mat,parent)
    def box(s,mat,cx,cy,cz,sx,sy,sz,bev=.008,rot=None,parent=None):
        v=[(x*sx/2,y*sy/2,z*sz/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        o=s.mesh('box',v,f,mat,True,parent);o.location=(cx,cy,cz)
        if rot:o.rotation_euler=rot
        if bev:
            m=o.modifiers.new('b','BEVEL');m.width=min(bev,min(sx,sy,sz)*.45);m.segments=3
            w=o.modifiers.new('w','WEIGHTED_NORMAL')
        else: o.data.shade_flat()
        return o
    def lathe(s,mat,prof,seg=96,axis='y',parent=None,loc=(0,0,0),sharp=35):
        n=len(prof);v=[];f=[]
        for i in range(seg):
            a=2*pi*i/seg
            for r,h in prof:
                p=(r*cos(a),h,r*sin(a)) if axis=='y' else ((h,r*cos(a),r*sin(a)) if axis=='x' else (r*cos(a),r*sin(a),h));v.append(p)
        for i in range(seg):
            j=(i+1)%seg
            for k in range(n-1): f.append((i*n+k,j*n+k,j*n+k+1,i*n+k+1))
        o=s.mesh('lathe',v,f,mat,True,parent);o.data.set_sharp_from_angle(angle=math.radians(sharp));o.location=loc;return o
    def cyl(s,mat,r,L,loc,axis='y',seg=48,parent=None,bev=.006):
        b=min(bev,r*.3);return s.lathe(mat,[(0.0001,-L/2),(r-b,-L/2),(r,-L/2+b),(r,L/2-b),(r-b,L/2),(0.0001,L/2)],seg,axis,parent,loc)
    def tube(s,mat,pts,r,parent=None):
        c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
        for p,q in zip(sp.points,pts):p.co=(*q,1)
        o=bpy.data.objects.new('tube',c);return s.link(o,mat,parent)
    def plane(s,mat,verts,parent=None):
        o=s.mesh('pl',verts,[(0,1,2,3)],mat,False,parent);u=o.data.uv_layers.new()
        for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]):u.data[i].uv=c
        return o
def wheel(b,M):
    """Roue, face visible vers -y (flanc droit du camion)."""
    e=bpy.data.objects.new('wheel',None);b.col.objects.link(e);R=.53;h=.18
    tm=Mat('tyre',(.013,.013,.014),.6);c=tm.add('ShaderNodeTexCoord');mp=tm.add('ShaderNodeMapping');mp.vector_type='POINT';mp.inputs['Rotation'].default_value=(-pi/2,0,0);mp.inputs['Scale'].default_value=(1/(2*.53),1,1/(2*.53))
    # projection plane x,z -> u,v
    sx=tm.add('ShaderNodeSeparateXYZ');cb=tm.add('ShaderNodeCombineXYZ');tm.k(c.outputs['Object'],sx.inputs[0])
    for a,i in(('X',0),('Z',1)):
        q=tm.add('ShaderNodeMath',operation='MULTIPLY_ADD');q.inputs[1].default_value=1/1.06;q.inputs[2].default_value=.5;tm.k(sx.outputs[a],q.inputs[0]);tm.k(q.outputs[0],cb.inputs[i])
    it=tm.add('ShaderNodeTexImage',image=img('tyre.png',True));tm.k(cb.outputs[0],it.inputs[0]);bp=tm.add('ShaderNodeBump',_Strength=.9,_Distance=.006);tm.k(it.outputs[0],bp.inputs['Height'])
    ns=tm.add('ShaderNodeTexNoise',_Scale=260,_Detail=4);b2=tm.add('ShaderNodeBump',_Strength=.25,_Distance=.0008);tm.k(c.outputs['Object'],ns.inputs['Vector']);tm.k(ns.outputs[0],b2.inputs['Height']);tm.k(bp.outputs[0],b2.inputs['Normal']);tm.k(b2.outputs[0],tm.b.inputs['Normal'])
    pr=[(.292,-h+.035),(.305,-h+.012),(.33,-h+.002),(.37,-h-.006),(.42,-h-.009),(.465,-h-.004),(.492,-h+.01),(.508,-h+.028),(.517,-h+.05)]
    tr=[]
    for z in(-.085,-.03,.03,.085):tr+=[(.518,z-.0075),(.503,z-.006),(.503,z+.006),(.518,z+.0075)]
    b.lathe(tm,pr+tr+[(r,-y) for r,y in reversed(pr)],160,'y',e,sharp=50)
    v=[];f=[]
    for i in range(72):
        for sd in(-1,1):
            a=2*pi*(i+(.5 if sd>0 else 0))/72
            for x,y,z in[(p*.0145,sd*q,w) for p in(-1,1) for q in(.105,.163) for w in(.505,.526)]:
                x+=(y*sd-.13)*.25*sd;k=len(v);v.append((x*cos(a)-z*sin(a),y,x*sin(a)+z*cos(a)))
            k=len(v)-8;f+=[tuple(k+j for j in q) for q in[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]]
    b.mesh('tread',v,f,'rubber',False,e)
    # jante alu forgée
    b.lathe('alu',[(.300,-h+.030),(.303,-h+.018),(.298,-h+.012),(.291,-h+.014),(.286,-h+.03),(.279,-h+.055),(.272,-h+.09),(.262,-h+.108),(.245,-h+.113)],128,'y',e)
    N=10;seg=240;rows=16;v=[];f=[]
    import bmesh
    # voile percé : grille polaire, trous par booléen
    d=b.lathe('alu',[(.262,-h+.108),(.240,-h+.104),(.205,-h+.096),(.172,-h+.088),(.150,-h+.084),(.105,-h+.082),(.105,-h+.100),(.150,-h+.102),(.172,-h+.106),(.205,-h+.114),(.240,-h+.122),(.262,-h+.126)],160,'y',e);bm=bmesh.new();bm.from_mesh(d.data);n=12
    for i in range(160):
        j=(i+1)%160;bm.verts.ensure_lookup_table();bm.faces.new([bm.verts[q] for q in(i*n+n-1,j*n+n-1,j*n,i*n)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(d.data);bm.free();d.data.shade_smooth();d.data.set_sharp_from_angle(angle=math.radians(35))
    cut=bpy.data.collections.new('cut')
    for i in range(N):
        a=2*pi*i/N;me=b.cyl('alu',.029,.2,(cos(a)*.2155,-h+.1,sin(a)*.2155),'y',40,None,.0005);b.col.objects.unlink(me);cut.objects.link(me);b.objs.remove(me)
    m=d.modifiers.new('bo','BOOLEAN');m.operand_type='COLLECTION';m.collection=cut;m.solver='EXACT';bv=d.modifiers.new('bv','BEVEL');bv.width=.0035;bv.segments=3;bv.limit_method='ANGLE';bv.angle_limit=math.radians(40);d.modifiers.new('wn','WEIGHTED_NORMAL')
    b.lathe('steel',[(.104,-h+.095),(.104,-h+.03),(.099,-h+.022),(.088,-h+.018),(.080,-h+.004),(.072,-h-.004),(.0001,-h-.006)],96,'y',e)
    for i in range(8):
        a=2*pi*i/8;b.cyl('chrome',.0065,.012,(cos(a)*.089,-h+.016,sin(a)*.089),'y',6,e,.001)
    for i in range(N):
        a=2*pi*(i+.5)/N;x,z=cos(a)*.1675,sin(a)*.1675
        b.lathe('steel',[(.0245,-h+.09),(.0245,-h+.082),(.021,-h+.078)],32,'y',e,(x,0,z))
        o=b.lathe('chrome',[(.0185,-h+.08),(.0185,-h+.052),(.0165,-h+.049),(.0001,-h+.049)],6,'y',e,(x,0,z),20);o.rotation_euler=(0,a,0)
        b.cyl('steel',.0105,.02,(x,-h+.044,z),'y',20,e,.002)
    b.cyl('black',.262,.03,(0,-h+.2,0),'y',64,e);b.lathe('black',[(.296,-h+.05),(.29,h-.03)],64,'y',e)
    return e
def cab_shape():
    R=.40
    def half(z):  # demi-largeur
        w=1.245
        if z>3.0:t=(z-3.0)/.78;w-=.16*t**2.2
        if z<.6:w-=.03*((.6-z)/.3)**2
        return w
    def front(z): # recul de la face avant
        x=0
        if z<.75:x-=.05*((.75-z)/.45)**2
        if z>1.0:x-=.03*((z-1.0)/.9)**1.3 if z<1.9 else .03+.0
        if z>1.9:
            t=(z-1.9);x-=.16*t+.05*t*t
        if z>3.0:t=min((z-3.0)/.80,1);x-=1.05*(1-math.sqrt(max(0,1-t**2.0)))*.95
        return x
    def pt(s,z):
        w=half(z);f=front(z);r=min(R,w-.2);bow=.055
        flat=w-r
        if s<flat: y=s;x=f-bow*(y/w)**2;return x,y
        x0=f-bow*(flat/w)**2;q=r*pi/2
        if s<flat+q:
            a=(s-flat)/r;return x0-r*(1-cos(a)),flat+r*sin(a)
        return x0-r-(s-flat-q),w
    return pt,half,front
def cab(b,M,root):
    p=Mat('cabpaint');nt=p
    uv=nt.add('ShaderNodeTexCoord');im={k:nt.add('ShaderNodeTexImage',image=img(f'cab_{k}.png',True),extension='EXTEND') for k in('glass','black','height')}
    for i in im.values():nt.k(uv.outputs['UV'],i.inputs[0])
    base=p.b.inputs
    m1=nt.add('ShaderNodeMix',data_type='RGBA');m1.inputs['A'].default_value=(.13,.010,.024,1);m1.inputs['B'].default_value=(.008,.008,.009,1);nt.k(im['black'].outputs[0],m1.inputs['Factor'])
    m2=nt.add('ShaderNodeMix',data_type='RGBA');m2.inputs['B'].default_value=(.004,.005,.006,1);nt.k(m1.outputs['Result'],m2.inputs['A']);nt.k(im['glass'].outputs[0],m2.inputs['Factor']);nt.k(m2.outputs['Result'],base['Base Color'])
    r=nt.add('ShaderNodeMix');r.inputs['A'].default_value=.34;r.inputs['B'].default_value=.42;nt.k(im['black'].outputs[0],r.inputs['Factor']);r2=nt.add('ShaderNodeMix');r2.inputs['B'].default_value=.02;nt.k(r.outputs['Result'],r2.inputs['A']);nt.k(im['glass'].outputs[0],r2.inputs['Factor']);nt.k(r2.outputs['Result'],base['Roughness'])
    mt=nt.add('ShaderNodeMath',operation='SUBTRACT');mt.inputs[0].default_value=.4;mt.use_clamp=True;nt.k(im['black'].outputs[0],mt.inputs[1]);nt.k(mt.outputs[0],base['Metallic'])
    ct=nt.add('ShaderNodeMath',operation='SUBTRACT');ct.inputs[0].default_value=1;ct.use_clamp=True;nt.k(im['black'].outputs[0],ct.inputs[1]);c2=nt.add('ShaderNodeMath',operation='ADD');c2.use_clamp=True;nt.k(ct.outputs[0],c2.inputs[0]);nt.k(im['glass'].outputs[0],c2.inputs[1]);nt.k(c2.outputs[0],base['Coat Weight'])
    bp=nt.add('ShaderNodeBump',_Strength=1,_Distance=.012);nt.k(im['height'].outputs[0],bp.inputs['Height']);bg=nt.add('ShaderNodeBump',_Strength=.7,_Distance=.004);nt.k(im['black'].outputs[0],bg.inputs['Height']);nt.k(bp.outputs[0],bg.inputs['Normal']);nt.k(bg.outputs[0],base['Normal']);nt.k(bg.outputs[0],base['Coat Normal'])
    pt,half,front=cab_shape();NS,NZ=190,230;zs=[.32+(3.74-.32)*(1-(1-i/NZ)**1.25) for i in range(NZ+1)]
    AX=-1.40
    for sd in(-1,1):
        v=[];f=[];uvs=[]
        smax=[None]*(NZ+1)
        for i,z in enumerate(zs):
            # s max : jusqu'à x=-2.28
            w=half(z);fl=w-.40;s_end=fl+.40*pi/2+(front(z)-.055*(fl/w)**2-.40+2.28)
            for j in range(NS+1):
                s=s_end*j/NS;x,y=pt(s,z);v.append((x,y*sd,z));uvs.append((s/3.6,(z-.3)/3.6))
        for i in range(NZ):
            for j in range(NS):
                q=[i*(NS+1)+j,i*(NS+1)+j+1,(i+1)*(NS+1)+j+1,(i+1)*(NS+1)+j]
                c=[sum(v[k][a] for k in q)/4 for a in range(3)]
                if abs(c[1])>.7 and math.hypot(c[0]-AX,c[2]-.53)<.635:continue
                if abs(c[1])>.7 and c[0]<AX and c[2]<.92:continue
                f.append(q if sd>0 else q[::-1])
        o=b.mesh('cab',v,f,p,True,root);u=o.data.uv_layers.new()
        for l in o.data.loops:u.data[l.index].uv=uvs[l.vertex_index]
        # toit
        top=[];n=NS+1
        for j in range(n):top.append(v[NZ*n+j])
        vv=top+[(x,0,3.74+.035) for x,_,_ in top];o=b.mesh('roof',vv,[(j,j+1,n+j+1,n+j) if sd<0 else (j+1,j,n+j,n+j+1) for j in range(n-1)],'paint',True,root)
    b.box('black',-2.2,0,2.35,.14,2.36,2.75,.03,parent=root);b.box('chassis',-1.2,0,.95,2.0,1.4,.6,.03,parent=root)
    # calandre
    for i in range(7):
        z=1.07+i*.107;w=.90-(.03 if i in(0,6) else 0)
        n=28;vv=[];ff=[]
        for k in range(n+1):
            y=-w+2*w*k/n;x=front(z)-.055*(y/1.245)**2
            for dx,dz in((-.02,-.030),(.030,-.022),(.042,.0),(.028,.022),(-.02,.028)):vv.append((x+dx,y,z+dz))
        for k in range(n):
            for q in range(4):ff.append((k*5+q,(k+1)*5+q,(k+1)*5+q+1,k*5+q+1))
        b.mesh('slat',vv,ff,'gloss' if i%1==0 else 'chrome',True,root)
        b.tube('chrome',[(front(z)-.055*((-w+2*w*k/n)/1.245)**2+.0405,-w+2*w*k/n,z) for k in range(n+1)],.0035,root)
    lw=Mat('logow',(.9,.9,.9),.2,1);it=lw.add('ShaderNodeTexImage',image=img('logo_w.png'));lw.k(it.outputs['Alpha'],lw.b.inputs['Alpha']);
    b.plane(lw,[(.055,-.36,1.30),(.055,.36,1.30),(.050,.36,1.51),(.050,-.36,1.51)],root)
    b.box('gloss',.015,0,1.405,.06,.86,.27,.02,parent=root)
    # plaque
    b.box('white',front(.56)+.012,0,.56,.012,.52,.11,.004,parent=root)
    pt3=lambda s,z,o:(lambda a,bb:(a[0]+o*0+0,a[1]))(pt(s,z),0)
    for sd in(-1,1):
        def on(s,z,off=0):
            x,y=pt(s,z);x2,y2=pt(s+.01,z);tx,ty=x2-x,y2-y;L=math.hypot(tx,ty);nx,ny=ty/L,-tx/L
            return Vector((x+nx*off,(y+ny*off)*sd,z))
        def strip(mat,s0,s1,z0,z1,off,th=0,n=24,slant=0):
            vv=[];ff=[]
            for k in range(n+1):
                s=s0+(s1-s0)*k/n;zz=slant*k/n
                for z,o in((z0,off-.02),(z0,off),(z0+.01,off+.006),(z1-.01,off+.006),(z1,off),(z1,off-.02)):vv.append(tuple(on(s,z+zz,o)))
            for k in range(n):
                for q in range(5):
                    a=(k*6+q,(k+1)*6+q,(k+1)*6+q+1,k*6+q+1);ff.append(a[::-1] if sd<0 else a)
            return b.mesh('strip',vv,ff,mat,True,root)
        # projecteurs
        strip('gloss',.74,1.36,.66,.90,.004,slant=.05)
        strip('drl',.77,1.33,.888,.902,.012,slant=.05);strip('drl',.77,.785,.69,.885,.012)
        for s in(.86,.98,1.10):
            c=on(s,.785+.05*(s-.74)/.62,.012);b.lathe('chrome',[(.050,.0),(.046,.012),(.040,.004)],40,'x',root,c)
            o=b.lathe('led',[(.036,.006),(.030,.014),(.018,.020),(.0001,.022)],32,'x',root,c)
        strip('amber',1.22,1.30,.75,.80,.012)
        strip('gloss',.80,1.05,.47,.56,.004);strip('drl',.86,.99,.505,.525,.012)
        # rétroviseurs
        a=on(1.62,2.93,0);m=Vector((.10,1.47*sd,2.55))
        b.box('gloss',m.x-.05,m.y,2.60,.13,.21,.52,.05,parent=root);b.box('gloss',m.x-.05,m.y,2.20,.13,.21,.22,.05,parent=root)
        b.box('chrome',m.x-.118,m.y,2.60,.006,.17,.46,.002,parent=root)
        for z in(2.86,2.10):b.tube('black',[(m.x-.05,m.y,z),(-.30,1.22*sd,z)],.02,root)
        # marchepieds, garde-boue, déflecteurs
        for z in(.46,.76):b.box('alu',-.60,1.18*sd,z,.30,.10,.025,.008,parent=root)
        vv=[];ff=[];n=40
        for k in range(n+1):
            t=-.05+(pi+.12)*k/n
            for r,y in((.625,1.265),(.665,1.265),(.672,1.25),(.672,.80),(.625,.80)):vv.append((AX+r*cos(t),y*sd,.53+r*sin(t)))
        for k in range(n):
            for q in range(4):
                a=(k*5+q,(k+1)*5+q,(k+1)*5+q+1,k*5+q+1);ff.append(a[::-1] if sd<0 else a)
        b.mesh('arch',vv,ff,'black',True,root)
        b.box('paint',-2.44,1.19*sd,2.55,.34,.035,2.35,.012,parent=root)
        b.box('paint',-3.35,1.19*sd,.74,1.75,.05,.62,.03,parent=root);b.box('black',-3.35,1.17*sd,.40,1.75,.05,.08,.01,parent=root)
        b.cyl('alu',.30,1.35,(-3.4,.84*sd,.80),'x',64,root,.03)
        [b.box('amber',front(3.42)-.055*(y/1.245)**2+.005,y*sd,3.42,.05,.15,.035,.012,parent=root) for y in(.22,.68)]
        b.box('black',-3.9,.42*sd,.88,5.4,.08,.24,.01,parent=root)
        n=30;vv=[];ff=[]
        for k in range(n+1):
            t=.15+(pi-.3)*k/n
            for y in(.70,1.24):vv.append((-5.10+.66*cos(t),y*sd,.53+.66*sin(t)))
        for k in range(n):ff.append((2*k,2*k+1,2*k+3,2*k+2))
        o=b.mesh('mud',vv,ff,'black',True,root);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.02
        for k in range(2):b.box('tail',-6.05,(.75+.2*k)*sd,.80,.03,.16,.10,.01,parent=root)
        b.cyl('chassis',.085,1.0,(AX,.5*sd,.53),'y',24,root);b.cyl('chassis',.13,1.0,(-5.1,.5*sd,.53),'y',24,root)
    # visière
    n=36;vv=[];ff=[]
    for k in range(n+1):
        s=-1.12+2.24*k/n;x,y=pt(abs(s),3.06);sg=1 if s>0 else -1
        for dx,z in((-.01,3.13),(.10,3.08),(.17,2.99),(.165,2.975),(.09,3.05),(-.01,3.09)):vv.append((x+dx*(1-.35*abs(s)/1.12),y*sg,z))
    for k in range(n):
        for q in range(5):ff.append((k*6+q,(k+1)*6+q,(k+1)*6+q+1,k*6+q+1))
    b.mesh('visor',vv,ff,'gloss',True,root)
    # essuie-glaces
    for y in(-.75,.0,.72):b.tube('black',[(front(1.95)+.02,y,1.95),(front(2.12)-.0+.012,y+.32,2.10),(front(2.3)+.01,y+.62,2.2)],.008,root)
PH=[[1.4,2.6,3.9,.7,5.1,2.2],[4.4,.6,1.9,3.7,2.1,5.2]]
def curtain_verts(sd,op):
    x0,x1=-2.78,-16.38;L=x0-x1;z0,z1=1.20,4.0;nx,nz=900,24;v=[];ph=PH[0 if sd<0 else 1]
    for i in range(nx+1):
        X=L*i/nx;st=(X%.62)/.62;e0=math.exp(-((min(st,1-st))/.08)**2)*(1-min(1,op*8));s1=sin(X*10.1+ph[0]);s2=sin(X*4.1+ph[1]);s3=sin(X*23+ph[2]);s4=min(1,op*3)*.075*sin(X*2*pi*2.1)
        for j in range(nz+1):
            Z=j/nz;d=s4*(1-.3*Z)+.010*s1*(.4+.6*(1-Z))+.007*s2*sin(Z*pi)+.004*s3*(1-Z)-.012*e0*(1-Z)**1.6
            v.append((x0-(L-X)*(1-.945*op),(1.272-.05*min(1,op*4)+d)*sd,z0-.09+Z*(z1-z0)))
    return v
def trailer(b,M,root,opened=0,doors=True):
    x0,x1=-2.78,-16.38;L=x0-x1;cx=(x0+x1)/2;z0,z1=1.20,4.0
    cm=Mat('curtain',(.8,.8,.8),.42,0,.15);uv=cm.add('ShaderNodeTexCoord');it=cm.add('ShaderNodeTexImage',image=img('curtain.png'));cm.k(uv.outputs['UV'],it.inputs[0])
    hs=cm.add('ShaderNodeHueSaturation',_Value=.86);cm.k(it.outputs[0],hs.inputs['Color']);cm.k(hs.outputs[0],cm.b.inputs['Base Color'])
    wv=cm.add('ShaderNodeTexNoise',_Scale=2.2,_Detail=3);cm.k(uv.outputs['Object'],wv.inputs['Vector']);bp=cm.add('ShaderNodeBump',_Strength=.35,_Distance=.03);cm.k(wv.outputs[0],bp.inputs['Height']);cm.k(bp.outputs[0],cm.b.inputs['Normal'])
    rnd=random.Random(4)
    for sd in(-1,1):
        op=opened if sd<0 else 0;nx,nz=900,24;v=[];f=[];uvs=[];ph=[rnd.random()*6 for _ in range(6)]
        v=curtain_verts(sd,op);uvs=[((i/nx) if sd<0 else 1-i/nx,j/nz) for i in range(nx+1) for j in range(nz+1)]
        for i in range(nx):
            for j in range(nz):
                a=i*(nz+1)+j;q=(a,a+nz+1,a+nz+2,a+1);f.append(q if sd<0 else q[::-1])
        o=b.mesh('curtain',v,f,cm,True,root);o.name='curtain%d'%sd;u=o.data.uv_layers.new()
        for l in o.data.loops:u.data[l.index].uv=uvs[l.vertex_index]
        k=x1+.31
        while k<x0-.1:
            b.box('black',k,1.283*sd,1.33,.045,.004,.42,.001,parent=root).name='strap%d'%sd;b.box('steel',k,1.292*sd,1.21,.05,.014,.11,.005,parent=root).name='strap%d'%sd;b.box('black',k,1.28*sd,1.09,.04,.006,.10,.001,parent=root).name='strap%d'%sd;k+=.62
        b.box('alu',cx,1.27*sd,3.95,L,.05,.14,.012,parent=root);b.box('alu',cx,1.255*sd,1.12,L,.045,.13,.01,parent=root)
        for x in(x0-.04,x1+.05):b.box('alu',x,1.262*sd,2.6,.10,.07,2.76,.012,parent=root)
        k=x1+.9
        while k<x0:b.box('amber',k,1.283*sd,1.075,.10,.015,.035,.006,parent=root);k+=2.0
        for z in(.52,.82):b.box('alu',-8.55,1.215*sd,z,4.6,.03,.10,.01,parent=root)
        for x in(-10.6,-9.2,-7.8,-6.5):b.box('chassis',x,1.17*sd,.75,.06,.05,.72,.01,parent=root)
        b.box('chassis',-6.75,.80*sd,.68,.13,.13,.9,.015,parent=root);b.box('steel',-6.75,.80*sd,.22,.32,.3,.03,.01,parent=root)
        b.box('chassis',cx,.5*sd,.98,L-1.2,.10,.30,.012,parent=root)
        b.box('tail',x1-.02,.98*sd,.80,.04,.40,.13,.018,parent=root);b.box('amber',x1-.02,.70*sd,.80,.04,.12,.13,.018,parent=root)
        for x in(-12.0,-13.31,-14.62):
            n=26;vv=[];ff=[]
            for q in range(n+1):
                t=.35+(pi-.7)*q/n
                for y in(.86,1.255):vv.append((x+.615*cos(t),y*sd,.53+.615*sin(t)))
            for q in range(n):ff.append((2*q,2*q+1,2*q+3,2*q+2))
            o=b.mesh('mud',vv,ff,'black',True,root);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.018;b.cyl('chassis',.07,1,(x,.5*sd,.53),'y',24,root)
        # portes arrière
        if not doors:continue
        b.box('white',x1-.02,.62*sd,2.62,.05,1.19,2.66,.012,parent=root)
        for y in(.30,.92):
            b.cyl('chrome',.017,2.7,(x1-.075,y*sd,2.6),'z',20,root)
            for z in(1.4,2.2,3.0,3.8):b.box('steel',x1-.065,y*sd,z,.05,.09,.05,.006,parent=root)
            b.box('steel',x1-.095,(y-.09)*sd,1.75,.015,.24,.035,.005,parent=root)
        for z in(1.5,2.2,2.9,3.6):b.box('steel',x1-.045,1.215*sd,z,.03,.12,.07,.006,parent=root)
    b.box(Mat('plancher',(.16,.09,.05),.6).bump(30,.2),cx,0,1.185,L,2.44,.04,.004,parent=root)
    for sd in(-1,1):
        for x in(-7.3,-11.8):b.box('alu',x,1.2*sd,2.6,.09,.06,2.7,.01,parent=root)
    b.box('roofw',cx,0,4.0,L,2.5,.05,.015,parent=root);b.box('chassis',cx,0,1.12,L,2.46,.10,.01,parent=root);b.box('white',x0-.02,0,2.6,.05,2.5,2.8,.015,parent=root)
    b.box('chassis',x1+.02,0,.82,.08,2.45,.26,.012,parent=root);b.box('alu',x1+.06,0,.50,.10,2.3,.11,.015,parent=root)
    lg=Mat('logod',(.09,.012,.026),.35);i2=lg.add('ShaderNodeTexImage',image=img('logo_w.png'));lg.k(i2.outputs['Alpha'],lg.b.inputs['Alpha'])
    if doors:b.plane(lg,[(x1-.0475,.98,2.72),(x1-.0475,-.98,2.72),(x1-.0475,-.98,3.29),(x1-.0475,.98,3.29)],root)
def build(opened=0,doors=True):
    col=bpy.data.collections.new('truck');bpy.context.scene.collection.children.link(col)
    M=mats();b=B(M,col);root=bpy.data.objects.new('truck',None);col.objects.link(root)
    cab(b,M,root);trailer(b,M,root,opened,doors);w=wheel(b,M);kids=[o for o in w.children];wheels=[]
    def put(x,y,flip):
        e=bpy.data.objects.new('w',None);col.objects.link(e);e.parent=root;e.location=(x,y,.53);sp=bpy.data.objects.new('spin',None);col.objects.link(sp);sp.parent=e
        if flip:e.rotation_euler=(0,0,pi)
        for k in kids:
            c=k.copy();col.objects.link(c);c.parent=sp
        wheels.append((sp,-1 if flip else 1))
    for sd,fl in((-1,False),(1,True)):
        put(-1.40,1.06*sd,fl);put(-5.10,1.05*sd,fl);put(-5.10,.70*sd,fl)
        for x in(-12.0,-13.31,-14.62):put(x,1.06*sd,fl)
    for k in kids:k.hide_render=True
    return root,wheels,M,b

def set_curtain(root,op,sd=-1):
    for o in root.children:
        if o.name.startswith('curtain%d'%sd):
            co=[c for p in curtain_verts(sd,op) for c in p];o.data.vertices.foreach_set('co',co);o.data.update()
        if o.name.startswith('strap%d'%sd):o.hide_render=op>.01
def spin(wheels,d):
    for w,k in wheels:w.rotation_euler=(0,k*d/.53,0)
