# Produits palettisés sans marque (unités : mètres). Chaque produit est un maillage léger avec UV, réutilisable en grand nombre.
from lib import *
import bmesh
from PIL import ImageFilter
F_=lambda w,s:ImageFont.truetype(f'tex/o{w}.ttf',s)
import math as mt,numpy as np
def degrade(W,H,c0,c1,ang=0):
    y,x=np.mgrid[0:H,0:W];t=((x/W-.5)*mt.cos(ang)+(y/H-.5)*mt.sin(ang)+.7)/1.4;t=np.clip(t,0,1)[...,None];return Image.fromarray(np.uint8(np.array(c0)*(1-t)+np.array(c1)*t))
def bulles(d,R,n,x0,y0,x1,y1,r0,r1,S):
    for _ in range(n):
        x,y,r=R.uniform(x0,x1)*S,R.uniform(y0,y1)*S,R.uniform(r0,r1)*S;d.ellipse((x-r,y-r,x+r,y+r),outline=(255,255,255),width=max(1,int(r*.11)));d.arc((x-r*.65,y-r*.65,x+r*.65,y+r*.65),190,260,fill=(255,255,255),width=max(1,int(r*.16)))
def centre(d,x,y,t,w,px,c,S,a='mm'):d.text((x*S,y*S),t,font=F_(w,int(px*S)),fill=c,anchor=a)
def etiquette_lessive():
    """Décor turquoise d'un bidon blanc : grande goutte en biais, sans marque."""
    W,H=860,1260;S=2;im=Image.new('RGBA',(W*S,H*S),(0,0,0,0));m=Image.new('L',im.size,0);d=ImageDraw.Draw(m)
    p=[]
    for k in range(400):
        a=2*mt.pi*k/400;c_,s_=mt.cos(a),mt.sin(a);f=(abs(c_)**2.7+abs(s_)**2.7)**(-1/2.7);x=430+392*f*c_;y=930+275*f*s_+(-70*c_ if s_<0 else 0)*-1*abs(s_);p.append((x*S,y*S))
    d.polygon(p,fill=255)
    g=degrade(W*S,H*S,(0,126,168),(20,196,186),.9);e=ImageDraw.Draw(g)
    for k,c in enumerate(((56,214,204),(0,104,158),(0,72,128))):
        q=[(x*S,(1010+k*55+30*mt.sin(x/860*2*mt.pi+k*1.2))*S) for x in range(0,861,6)];e.polygon(q+[(W*S,H*S),(0,H*S)],fill=c)
    bulles(e,random.Random(4),16,90,985,770,1070,8,24,S)
    centre(e,430,838,'Lessive',600,170,(255,255,255),S);centre(e,430,948,'liquide',300,100,(255,255,255),S);centre(e,430,1142,'51 lavages',600,62,(255,255,255),S)
    im.paste(g,(0,0),m);im.resize((W,H),Image.LANCZOS).save('tex/et_lessive.png')
def decor_capsules():
    """Face d'une boîte de capsules : bleu nuit et orange, capsule dessinée, sans marque."""
    W,H=1410,780;S=2;g=degrade(W*S,H*S,(22,62,170),(8,24,92),.5);d=ImageDraw.Draw(g);cx,cy=1060*S,400*S
    ray=Image.new('L',g.size,0);dr=ImageDraw.Draw(ray)
    for k in range(18):
        a=k*mt.pi/9;dr.polygon([(cx,cy),(cx+2600*mt.cos(a),cy+2600*mt.sin(a)),(cx+2600*mt.cos(a+.13),cy+2600*mt.sin(a+.13))],fill=46)
    g.paste((90,170,255),(0,0),ray.filter(ImageFilter.GaussianBlur(5*S)));d=ImageDraw.Draw(g)
    # capsule : coussin transparent, deux gels en spirale
    def coussin(r):
        q=[]
        for k in range(300):
            a=2*mt.pi*k/300;c_,s_=mt.cos(a),mt.sin(a);f=(abs(c_)**3.2+abs(s_)**3.2)**(-1/3.2);q.append((cx+r*f*c_*1.08*S,cy+r*f*s_*S))
        return q
    d.polygon(coussin(250),fill=(196,226,255));d.polygon(coussin(222),fill=(255,255,255))
    m=Image.new('L',g.size,0);dm=ImageDraw.Draw(m);dm.polygon(coussin(205),fill=255);o=degrade(*g.size,(255,170,40),(238,92,20),.8);h_=Image.new('L',g.size,0);dh=ImageDraw.Draw(h_);r=205
    q=[(cx+(r*1.3*mt.cos(a))*S,cy+(r*1.3*mt.sin(a))*S) for a in np.linspace(-.35,mt.pi-.35,80)];c0=(mt.cos(-.35),mt.sin(-.35))
    q+=[(cx+(t*c0[0]*1.3*r-70*mt.sin(t*mt.pi)*c0[1])*S,cy+(t*c0[1]*1.3*r+70*mt.sin(t*mt.pi)*c0[0])*S) for t in np.linspace(-1,1,60)];dh.polygon(q,fill=255)
    from PIL import ImageChops;g.paste(o,(0,0),ImageChops.multiply(m,h_));h2=ImageChops.multiply(m,ImageChops.invert(h_));g.paste(degrade(*g.size,(80,190,255),(20,110,225),.8),(0,0),h2);d=ImageDraw.Draw(g)
    d.arc((cx-170*S,cy-165*S,cx+170*S,cy+165*S),200,255,fill=(255,255,255),width=16*S)
    centre(d,80,250,'Lessive',600,190,(255,255,255),S,'lm');centre(d,80,412,'capsules',300,150,(255,255,255),S,'lm')
    d.rounded_rectangle((80*S,560*S,470*S,665*S),52*S,fill=(255,150,34));centre(d,275,611,'33 lavages',600,62,(8,24,92),S)
    g.resize((W,H),Image.LANCZOS).save('tex/et_caps.png')
def decor_chocolat():
    """Face d'une tablette : rouge brique et crème, carrés de chocolat, sans marque."""
    W,H=540,1200;S=2;g=degrade(W*S,H*S,(98,52,28),(52,24,12),1.3);d=ImageDraw.Draw(g)
    d.ellipse((-260*S,610*S,800*S,1500*S),fill=(250,232,200));d.ellipse((-260*S,640*S,800*S,1530*S),fill=(240,176,64))
    def carre(x,y,w,h):
        b=16;P=lambda *a:[(int(u*S),int(v*S)) for u,v in a];d.polygon(P((x,y),(x+w,y),(x+w-b,y+b),(x+b,y+b)),fill=(150,88,50));d.polygon(P((x,y),(x+b,y+b),(x+b,y+h-b),(x,y+h)),fill=(124,68,36));d.polygon(P((x+w,y),(x+w,y+h),(x+w-b,y+h-b),(x+w-b,y+b)),fill=(78,38,18));d.polygon(P((x,y+h),(x+b,y+h-b),(x+w-b,y+h-b),(x+w,y+h)),fill=(62,28,12));d.rectangle(P((x+b,y+b),(x+w-b,y+h-b)),fill=(104,54,28));d.rounded_rectangle((*P((x+b+14,y+b+12))[0],*P((x+w-b-14,y+h-b-12))[0]),14*S,fill=(112,60,32))
    for r in range(3):
        for c in range(3):carre(75+c*132,720+r*104,130,102)
    centre(d,270,250,'Chocolat',600,112,(252,238,212),S);centre(d,270,362,'au lait',300,104,(252,238,212),S);d.line((200*S,450*S,340*S,450*S),fill=(236,190,120),width=5*S)
    centre(d,270,1110,'200 g',600,64,(70,32,14),S);g.resize((W,H),Image.LANCZOS).save('tex/et_choco.png')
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
    ext=courbe([(-7.6,0),(0,-.05),(7.6,0),(8.5,.9),(8.6,6),(8.5,11),(7.7,15),(5.8,19),(3.7,22.2),(2.7,23.8),(2.5,25.2),(-2.7,25.2),(-2.9,23.8),(-3.8,21.6),(-5.9,17.6),(-7.9,13),(-8.6,8.5),(-8.6,5),(-8.5,.9)])
    trou=courbe([(2.7,18.2),(4.3,17.3),(6.0,14.0),(6.2,11.2),(4.8,10.2),(2.9,11.8),(1.6,15.0),(1.5,17.3)])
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
        x,z=v.co.x*100,v.co.z*100;k=1-.50*ss(.5,5,x)*ss(9,14,z)*(1-ss(17,20,z))-.50*ss(14,24,z)
        k*=1-.10*ss(5.5,8.6,abs(x));v.co.y*=max(.42,k)
    m_=bpy.data.objects.new('t',me);col.objects.link(m_);q=m_.modifiers.new('s','SMOOTH');q.iterations=6;q2=m_.modifiers.new('d','DECIMATE');q2.ratio=.42
    bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(m_.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(m_)
    me.materials.clear();me.materials.append(corps.m);uvxz(me,.172,.252);[setattr(p,'use_smooth',True) for p in me.polygons]
    O=[bpy.data.objects.new('c',me)];col.objects.link(O[0])
    # bouchon doseur
    n=96;bm=bmesh.new();cx=-.001;prev=None
    for r,z,st in((.0225,.243,0),(.0262,.245,0),(.0266,.247,0),(.0262,.258,0),(.0232,.2595,0),(.0236,.261,1),(.0226,.286,1),(.0212,.2895,0),(.0190,.2905,0),(.0180,.289,0)):
        ring=[bm.verts.new((cx+(r+(.0006 if st and k%4<2 else 0))*math.cos(2*math.pi*k/n),(r+(.0006 if st and k%4<2 else 0))*math.sin(2*math.pi*k/n)*.98,z)) for k in range(n)]
        if prev:[bm.faces.new((prev[k],prev[(k+1)%n],ring[(k+1)%n],ring[k])) for k in range(n)]
        prev=ring
    bm.faces.new(prev);c=bpy.data.meshes.new('b');bm.to_mesh(c);c.materials.append(bouch.m);[setattr(p,'use_smooth',True) for p in c.polygons];o2=bpy.data.objects.new('b',c);col.objects.link(o2);O.append(o2)
    me=join(O,'bidon3L',col);E_=1.11
    for v in me.vertices:v.co*=E_
    return me
def film_etirable():
    m=Mat('etirable',(1,1,1),.07);m.b.inputs['Specular IOR Level'].default_value=.75;c=m.add('ShaderNodeTexCoord')
    def n(sc,scale,det,rot=(0,0,0)):p=m.add('ShaderNodeMapping');p.inputs['Scale'].default_value=sc;p.inputs['Rotation'].default_value=rot;m.k(c.outputs['Object'],p.inputs[0]);t=m.add('ShaderNodeTexNoise',_Scale=scale,_Detail=det,_Roughness=.6);m.k(p.outputs[0],t.inputs['Vector']);return t.outputs[0]
    a=n((1,1,14),5.5,6,(.05,.09,0));b=n((3,3,.8),2.2,4,(.3,.2,0))
    r=m.add('ShaderNodeMapRange');r.inputs['From Min'].default_value=.52;r.inputs['From Max'].default_value=.80;r.inputs['To Min'].default_value=.025;r.inputs['To Max'].default_value=.15;m.k(a,r.inputs[0]);m.k(r.outputs[0],m.b.inputs['Alpha'])
    ad=m.add('ShaderNodeMath',operation='ADD');m.k(a,ad.inputs[0]);m.k(b,ad.inputs[1]);bp=m.add('ShaderNodeBump',_Strength=.55,_Distance=.012);m.k(ad.outputs[0],bp.inputs['Height']);m.k(bp.outputs[0],m.b.inputs['Normal']);return m

def imprime(nom,tex,fond,rough=.35,coat=.2):
    """Emballage imprimé : décor sur les faces avant et arrière (UV 0-1), aplat ailleurs (UV négatifs)."""
    return plastique(nom,fond,tex,(0,0,1,1),rough)
def boite_caps(col,mat,w=.232,d=.112,h=.128):
    """Boîte carton à couvercle emboîté."""
    O=[]
    for (z0,z1,g) in((0,h*.50,0),(h*.47,h,.0011)):
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts:v.co=(v.co.x*(w+2*g),v.co.y*(d+2*g),z0+(v.co.z+.5)*(z1-z0))
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.0012,segments=2,affect='EDGES');me=bpy.data.meshes.new('bc');bm.to_mesh(me);uvxz(me,w+.004,h);me.materials.append(mat.m);o=bpy.data.objects.new('bc',me);col.objects.link(o);O.append(o)
    return join(O,'boiteCaps',col)
def tablette(col,mat,w=.090,h=.200,d=.0125):
    """Tablette en sachet scellé : bourrelet central, soudures plates et striées en haut et en bas."""
    nx,nz=26,72;bm=bmesh.new();L=[]
    for s_ in(-1,1):
        G=[]
        for j in range(nz+1):
            z=h*j/nz;t=min(z,h-z);e=min(1,max(0,(t-.010)/.010));e=e*e*(3-2*e);row=[]
            for i in range(nx+1):
                u=2*i/nx-1;b=(1-abs(u)**7)**.6*e;rid=.00045*mt.sin(t*4200) if t<.009 else 0;pli=.0005*mt.sin(u*21+j)*e*(1-e)*4
                ww=w*(1+.035*(1-e));row.append(bm.verts.new((u*ww/2,s_*(d/2*b+.0003)+rid+pli,z)))
            G.append(row)
        for j in range(nz):
            for i in range(nx):q=(G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]);bm.faces.new(q if s_<0 else q[::-1])
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0002);me=bpy.data.meshes.new('tablette');bm.to_mesh(me);u=me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth=True;sg=1 if p.center.y<0 else -1
        for l in p.loop_indices:c=me.vertices[me.loops[l].vertex_index].co;u.data[l].uv=(.5+sg*c.x/(w*1.04),c.z/h)
    me.materials.append(mat.m);return me
class Stock:
    """Palettes montées comme en entrepôt. Chaque palette devient une collection réutilisable."""
    def __init__(s,b,wood,seed=3):
        s.b,s.wood,s.r=b,wood,random.Random(seed);s.kr=Mat('kraft',(.40,.265,.155),.82).bump(220,.12,.0006);s.fl=film_etirable()
        s.cur=None
    def euro(s):
        b,w=s.b,s.wood
        for y in(-.35,0,.35):
            b.box(w,0,y,.011,1.2,.1,.022,.003)
            for x in(-.53,0,.53):b.box(w,x,y,.066,.14,.1,.088,.004)
        for x in(-.53,0,.53):b.box(w,x,0,.110,.14,.8,.018,.002)
        for i in range(7):b.box(w,-.54+i*.18,0,.130,.125,.8,.020,.003)
    def barq(s,cx,cy,z,w,d,cote,devant):
        b=s.b;b.box(s.kr,cx,cy,z+.0015,w,d,.003,0)
        for q in(-1,1):b.box(s.kr,cx+q*w/2,cy,z+cote/2,.003,d,cote,.0008);b.box(s.kr,cx,cy+q*d/2,z+devant/2,w,.003,devant,.0008)
    def pose(s,me,x,y,z,rot):s.items.append((me,(x,y,z),rot))
    def finir(s,nom,top,pas,z0=.141):
        """Film étirable légèrement tendu entre les couches, puis tout est rangé dans une collection."""
        b=s.b;b.box(s.kr,0,0,top+.002,1.19,.79,.004,0);bm=bmesh.new();nx,nz=300,130;per=2*(1.206+.806);G=[];tp=top+.006
        def pt(t):
            for (x,y,dx,dy,L) in((-.603,-.403,1,0,1.206),(.603,-.403,0,1,.806),(.603,.403,-1,0,1.206),(-.603,.403,0,-1,.806)):
                if t<=L:return x+dx*t,y+dy*t,t/L
                t-=L
            return -.603,-.403,1
        for j in range(nz+1):
            z=.045+(tp-.045)*j/nz;row=[]
            for i in range(nx):
                x,y,q=pt(per*i/nx);c=.010*mt.sin(mt.pi*min(1,max(0,((z-z0)%pas)/pas)))*max(0,mt.sin(mt.pi*q))**.4 if z>z0 else 0
                row.append(bm.verts.new((x*(1-c/.6 if abs(abs(x)-.603)<1e-6 else 1),y*(1-c/.4 if abs(abs(y)-.403)<1e-6 else 1),z)))
            G.append(row)
        for j in range(nz):
            for i in range(nx):bm.faces.new((G[j][i],G[j][(i+1)%nx],G[j+1][(i+1)%nx],G[j+1][i]))
        fm=bpy.data.meshes.new('film');bm.to_mesh(fm);fm.materials.append(s.fl.m);[setattr(p,'use_smooth',True) for p in fm.polygons]
        ob=b.objs[s.n0:];del b.objs[s.n0:];fixe=join(ob,'fixe_'+nom,b.col);C=bpy.data.collections.new('pal_'+nom)
        for me,loc,rot in s.items+[(fixe,(0,0,0),0),(fm,(0,0,0),0)]:o=bpy.data.objects.new(me.name,me);o.location=loc;o.rotation_euler=(0,0,rot);C.objects.link(o)
        print('PALETTE',nom,len(s.items),'produits, hauteur',round(tp,2));return C
    def debut(s):s.n0=len(s.b.objs);s.items=[];s.euro()
    def lessive(s,me,N=5,pas=.327):
        s.debut();r=s.r
        for k in range(N):
            z=.141+k*pas;s.b.box(s.kr,0,0,z+.001,1.19,.79,.002,0)
            for tx in(-1,0,1):
                for ty in(-.5,.5):
                    cx,cy=tx*.397,ty*.394;s.barq(cx,cy,z,.392,.388,.080,.022)
                    for ix in(-.5,.5):
                        for iy in(-1,0,1):s.pose(me,cx+ix*.1945,cy+iy*.127,z+.004,(0 if ty<0 else mt.pi)+r.uniform(-.02,.02))
        return s.finir('lessive',.141+N*pas,pas)
    def capsules(s,me,N=12,h=.130):
        s.debut();r=s.r;z=.141
        for k in range(N):
            if k%2==0:
                s.b.box(s.kr,0,0,z+.001,1.19,.79,.002,0);[s.barq((tx)*.238,ty*.394,z,.2355,.388,.060,.016) for tx in(-2,-1,0,1,2) for ty in(-.5,.5)];z+=.004
            for ix in range(-2,3):
                for iy in range(6):s.pose(me,ix*.238+r.uniform(-.0008,.0008),(iy-2.5)*.1285+(.012 if iy>2 else -.012)+r.uniform(-.0008,.0008),z,0 if iy<3 else mt.pi)
            z+=h
        return s.finir('capsules',z,2*h+.004)
    def chocolat(s,me,N=8,pas=.208):
        s.debut();r=s.r
        for k in range(N):
            z=.141+k*pas;s.b.box(s.kr,0,0,z+.001,1.19,.79,.002,0)
            for tx in(-1,0,1):
                for ty in(-.5,.5):
                    cx,cy=tx*.397,ty*.394;s.barq(cx,cy,z,.392,.388,.110,.034)
                    for ix in range(4):
                        for iy in range(26):
                            prof=iy if ty<0 else 25-iy;bord=(tx==-1 and ix==0) or (tx==1 and ix==3)
                            if prof>3 and not bord and not (getattr(s,'bout',False) and tx==-1):continue
                            s.pose(me,cx+(ix-1.5)*.0965+r.uniform(-.001,.001),cy+(iy-12.5)*.0145,z+.004,(0 if ty<0 else mt.pi)+r.uniform(-.015,.015))
        return s.finir('chocolat',.141+N*pas,pas)
