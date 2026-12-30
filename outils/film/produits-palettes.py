# Produits palettisés sans marque (unités : mètres). Chaque produit est un maillage léger avec UV, réutilisable en grand nombre.
from lib import *
import bmesh
from PIL import ImageFilter
F_=lambda w,s:ImageFont.truetype(f'tex/o{w}.ttf',s)
def etiquette_lessive():
    W,H=900,514;S=2;im=Image.new('RGBA',(W*S,H*S),(0,0,0,0));d=ImageDraw.Draw(im);z=lambda *a:tuple(int(v*S) for v in a)
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle(z(8,8,892,506),70*S,fill=255)
    g=Image.new('RGB',im.size,(250,252,253));dg=ImageDraw.Draw(g)
    # vague et bulles
    import math as mt
    for k,(c,y0,a) in enumerate((((120,196,232),318,30),((38,132,205),355,34),((9,72,150),396,26))):
        pts=[(x*S,(y0+a*mt.sin(x/900*2*mt.pi*1.05+k*1.3))*S) for x in range(0,901,6)];dg.polygon(pts+[(W*S,H*S),(0,H*S)],fill=c)
    R=random.Random(4)
    for _ in range(26):
        x,y,r=R.uniform(60,850),R.uniform(250,470),R.uniform(6,26);dg.ellipse(z(x-r,y-r,x+r,y+r),outline=(255,255,255),width=int(4*S));dg.arc(z(x-r*.65,y-r*.65,x+r*.65,y+r*.65),190,260,fill=(255,255,255),width=int(5*S))
    dg.text((450*S,112*S),'Lessive',font=F_(600,168*S),fill=(9,58,128),anchor='mm');dg.text((450*S,232*S),'liquide',font=F_(300,92*S),fill=(9,58,128),anchor='mm')
    dg.text((450*S,452*S),'3 L   60 lavages',font=F_(600,54*S),fill=(255,255,255),anchor='mm')
    im.paste(g,(0,0),m);im=im.resize((W,H),Image.LANCZOS);im.save('tex/et_lessive.png')
def plastique(nom,col,tex=None,box=None,rough=.28,sss=.0):
    """Plastique soufflé, étiquette collée dans la zone UV box=(u0,v0,u1,v1)."""
    m=Mat(nom,col,rough,coat=.25);m.b.inputs['Coat Roughness'].default_value=.18
    if sss:m.b.inputs['Subsurface Weight'].default_value=sss;m.b.inputs['Subsurface Radius'].default_value=(.01,.01,.012)
    if tex:
        u0,v0,u1,v1=box;t=m.add('ShaderNodeTexCoord');mp=m.add('ShaderNodeMapping');mp.inputs['Location'].default_value=(-u0/(u1-u0),-v0/(v1-v0),0);mp.inputs['Scale'].default_value=(1/(u1-u0),1/(v1-v0),1);m.k(t.outputs['UV'],mp.inputs[0])
        i=m.add('ShaderNodeTexImage',image=img(tex));i.extension='CLIP';m.k(mp.outputs[0],i.inputs[0]);x=m.add('ShaderNodeMix',data_type='RGBA');m.k(i.outputs[1],x.inputs['Factor']);x.inputs['A'].default_value=(*col,1);m.k(i.outputs[0],x.inputs['B']);m.k(x.outputs['Result'],m.b.inputs['Base Color'])
        r=m.add('ShaderNodeMapRange');r.inputs['To Min'].default_value=rough;r.inputs['To Max'].default_value=.42;m.k(i.outputs[1],r.inputs[0]);m.k(r.outputs[0],m.b.inputs['Roughness'])
        bp=m.add('ShaderNodeBump',_Strength=.5,_Distance=.0004);m.k(i.outputs[1],bp.inputs['Height']);m.k(bp.outputs[0],m.b.inputs['Normal'])
    return m
def uvxz(me,w,h):
    """UV projetés de face ; l'arrière est retourné pour rester lisible, les flancs restent hors étiquette."""
    u=me.uv_layers.active or me.uv_layers.new()
    for p in me.polygons:
        n=p.normal
        for l in p.loop_indices:
            c=me.vertices[me.loops[l].vertex_index].co;s=1 if n.y<0 else -1
            u.data[l].uv=(.5+s*c.x/w,c.z/h) if abs(n.y)>.35 else (-5,-5)
def bidon(col,corps,bouch,vox=.0022):
    """Bidon de lessive 3 L : silhouette avec poignée évidée, volume soufflé, bouchon doseur strié."""
    from mathutils import geometry
    def courbe(P,k=7):
        O=[];n=len(P)
        for i in range(n):
            p0,p1,p2,p3=[Vector(P[(i+a)%n]) for a in(-1,0,1,2)]
            for j in range(k):t=j/k;O.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
        return O
    ext=courbe([(-9.0,0),(0,-.05),(9.0,0),(9.8,1.0),(9.9,7),(9.7,14),(9.0,18.6),(6.6,21.4),(2.4,22.6),(-1.4,23.4),(-2.0,24.6),(-7.0,24.6),(-7.5,23.2),(-9.0,20.6),(-9.8,15),(-9.9,7),(-9.8,1.0)])
    trou=courbe([(3.0,12.4),(6.2,12.6),(7.1,14.6),(6.5,17.4),(4.4,19.3),(1.6,20.0),(.5,18.8),(1.3,15.4)])
    bm=bmesh.new()
    A=[bm.verts.new((p.x/100,0,p.y/100)) for p in ext];B=[bm.verts.new((p.x/100,0,p.y/100)) for p in trou]
    ed=[bm.edges.new((L[i],L[(i+1)%len(L)])) for L in(A,B) for i in range(len(L))]
    bmesh.ops.triangle_fill(bm,use_beauty=True,use_dissolve=False,edges=ed)
    r=bmesh.ops.extrude_face_region(bm,geom=bm.faces[:]);bmesh.ops.translate(bm,verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,.106,0));bmesh.ops.translate(bm,verts=bm.verts[:],vec=(0,-.053,0));bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new('bidon');bm.to_mesh(me);o=bpy.data.objects.new('bidon',me);col.objects.link(o)
    m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=vox;m=o.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=26
    bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(e);bpy.data.objects.remove(o)
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
    for v in me.vertices:
        x,z=v.co.x*100,v.co.z*100;k=1-.52*ss(-1,4.5,x)*ss(12.5,16.5,z)-.42*ss(17,23,z)*(1-ss(-1,4,x))  # poignée et épaules amincies
        k*=1-.10*ss(6,9.8,abs(x));v.co.y*=max(.36,k)
        if 3<z<12.6 and abs(x)<8.2:v.co.y*=.985                                                       # méplat de l'étiquette
    m_=bpy.data.objects.new('t',me);col.objects.link(m_);q=m_.modifiers.new('s','SMOOTH');q.iterations=6;q2=m_.modifiers.new('d','DECIMATE');q2.ratio=.42
    bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(m_.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(m_)
    me.materials.clear();me.materials.append(corps.m);uvxz(me,.2,.25);[setattr(p,'use_smooth',True) for p in me.polygons]
    O=[bpy.data.objects.new('c',me)];col.objects.link(O[0])
    # bouchon doseur
    n=96;bm=bmesh.new();cx=-.045;prev=None
    for r,z,st in((.0215,.236,0),(.0262,.240,0),(.0268,.243,1),(.0262,.284,1),(.0250,.288,0),(.0225,.2895,0),(.0215,.2875,0)):
        ring=[bm.verts.new((cx+(r+(.0006 if st and k%4<2 else 0))*math.cos(2*math.pi*k/n),(r+(.0006 if st and k%4<2 else 0))*math.sin(2*math.pi*k/n)*.98,z)) for k in range(n)]
        if prev:[bm.faces.new((prev[k],prev[(k+1)%n],ring[(k+1)%n],ring[k])) for k in range(n)]
        prev=ring
    bm.faces.new(prev);c=bpy.data.meshes.new('b');bm.to_mesh(c);c.materials.append(bouch.m);[setattr(p,'use_smooth',True) for p in c.polygons];o2=bpy.data.objects.new('b',c);col.objects.link(o2);O.append(o2)
    return join(O,'bidon3L',col)
def film_etirable():
    m=Mat('etirable',(1,1,1),.07);m.b.inputs['Specular IOR Level'].default_value=.75;c=m.add('ShaderNodeTexCoord')
    def n(sc,scale,det,rot=(0,0,0)):p=m.add('ShaderNodeMapping');p.inputs['Scale'].default_value=sc;p.inputs['Rotation'].default_value=rot;m.k(c.outputs['Object'],p.inputs[0]);t=m.add('ShaderNodeTexNoise',_Scale=scale,_Detail=det,_Roughness=.6);m.k(p.outputs[0],t.inputs['Vector']);return t.outputs[0]
    a=n((1,1,14),5.5,6,(.05,.09,0));b=n((3,3,.8),2.2,4,(.3,.2,0))
    r=m.add('ShaderNodeMapRange');r.inputs['From Min'].default_value=.52;r.inputs['From Max'].default_value=.80;r.inputs['To Min'].default_value=.025;r.inputs['To Max'].default_value=.15;m.k(a,r.inputs[0]);m.k(r.outputs[0],m.b.inputs['Alpha'])
    ad=m.add('ShaderNodeMath',operation='ADD');m.k(a,ad.inputs[0]);m.k(b,ad.inputs[1]);bp=m.add('ShaderNodeBump',_Strength=.55,_Distance=.012);m.k(ad.outputs[0],bp.inputs['Height']);m.k(bp.outputs[0],m.b.inputs['Normal']);return m
