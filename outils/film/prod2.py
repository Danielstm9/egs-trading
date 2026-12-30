# Suite des produits sans marque : gel douche, huile de tournesol, sucre en poudre
from prod import *
from mathutils import noise as nz_
def interp(P,z):
    for a,b in zip(P,P[1:]):
        if a[0]<=z<=b[0]:
            t=(z-a[0])/((b[0]-a[0]) or 1);t=t*t*(3-2*t)*.5+t*.5;return [u+(v-u)*t for u,v in zip(a[1:],b[1:])]
    return list(P[-1][1:])
def loft(nom,P,h,n=56,m=70,dep=None,zs=None):
    """Volume par sections (z, demi-largeur, demi-profondeur, exposant)."""
    bm=bmesh.new();prev=None;zs=zs or [h*j/m for j in range(m+1)]
    for z in zs:
        a_,b_,e=interp(P,z);R_=[]
        for k in range(n):
            t=2*mt.pi*k/n;c,s=mt.cos(t),mt.sin(t);x=mt.copysign(abs(c)**(2/e),c)*a_;y=mt.copysign(abs(s)**(2/e),s)*b_;q=1+(dep(t,z) if dep else 0);R_.append(bm.verts.new((x*q,y*q,z)))
        if prev:
            for k in range(n):bm.faces.new((prev[k],prev[(k+1)%n],R_[(k+1)%n],R_[k]))
        else:bm.faces.new(R_[::-1])
        prev=R_
    bm.faces.new(prev);me=bpy.data.meshes.new(nom);bm.to_mesh(me)
    for p in me.polygons:p.use_smooth=len(p.vertices)==4
    return me
def tournesol(d,x,y,r,S,R):
    for c,k0,L in(((232,150,10),0,1.0),((255,200,30),.5,.92)):
        for k in range(20):
            a=2*mt.pi*(k+k0)/20+R.uniform(-.05,.05);l=r*L*R.uniform(.93,1.05);w=.13
            d.polygon([(x+S_*mt.cos(q)*S*1.0 if 0 else (x+S_*mt.cos(q))*S,(y+S_*mt.sin(q))*S) for S_,q in((r*.4,a-w),(l*.75,a-w*1.0),(l,a),(l*.75,a+w*1.0),(r*.4,a+w))],fill=c)
    for q,c in((.47,(74,38,14)),(.36,(110,62,20)),(.2,(86,70,20))):d.ellipse(((x-r*q)*S,(y-r*q)*S,(x+r*q)*S,(y+r*q)*S),fill=c)
    for k in range(150):
        a=k*2.39996;q=r*.45*mt.sqrt(k/150);d.ellipse(((x+q*mt.cos(a)-2)*S,(y+q*mt.sin(a)-2)*S,(x+q*mt.cos(a)+2)*S,(y+q*mt.sin(a)+2)*S),fill=(160,100,36))
def decors2():
    S=2
    # gel douche : décor crème, goutte et vague
    W,H=640,1530;im=Image.new('RGBA',(W*S,H*S),(0,0,0,0));d=ImageDraw.Draw(im)
    centre(d,320,640,'Gel',600,150,(255,255,255,255),S);centre(d,320,775,'douche',600,128,(255,255,255,255),S);centre(d,320,880,'fleur de pêcher',300,56,(255,244,236,255),S)
    for k in range(5):
        a=-mt.pi/2+k*2*mt.pi/5;x,y=320+66*mt.cos(a),1085+66*mt.sin(a);d.ellipse(((x-56)*S,(y-56)*S,(x+56)*S,(y+56)*S),fill=(255,214,200,255))
    d.ellipse((288*S,1053*S,352*S,1117*S),fill=(250,176,70,255));centre(d,320,1290,'500 ml',600,58,(255,255,255,255),S);im.resize((W,H),Image.LANCZOS).save('tex/et_gel.png')
    # huile : bandeau autour de la bouteille
    W,H=1900,520;im=Image.new('RGB',(W*S,H*S),(253,248,232));d=ImageDraw.Draw(im);R=random.Random(2)
    d.polygon([(x*S,(350+26*mt.sin(x/W*6*mt.pi))*S) for x in range(0,W+1,5)]+[(W*S,H*S),(0,H*S)],fill=(20,120,72))
    cx=950;centre(d,cx,78,'Huile de',300,82,(16,92,56),S);centre(d,cx,172,'tournesol',600,122,(16,92,56),S)
    for x,y,r in((820,380,128),(1055,395,104)):tournesol(d,x,y,r,S,R)
    centre(d,1215,452,'1 L',600,66,(255,255,255),S)
    for x0 in(150,1500):
        for k in range(7):d.rounded_rectangle((x0*S,(60+k*32)*S,(x0+R.randint(150,250))*S,(70+k*32)*S),4*S,fill=(150,180,160))
    im.resize((W,H),Image.LANCZOS).save('tex/et_huile.png')
    # sucre : aquarelle rose, tas de sucre
    W,H=780,1280;yy,xx=np.mgrid[0:H,0:W].astype(float);rs=np.random.RandomState(5);f=np.zeros((H,W))
    for q in(9,18,40,90):f+=np.asarray(Image.fromarray(rs.rand(H//(1280//q)+2,W//(1280//q)+2).astype('f')).resize((W,H),Image.BICUBIC))*(12/q)**.6
    f=(f-f.mean())/f.std();im=np.ones((H,W,3))*np.array([250,249,247])
    for cx,cy,rx,ry in((560,170,330,190),(330,960,430,270)):
        d_=1-np.sqrt(((xx-cx)/rx)**2+((yy-cy)/ry)**2)+f*.10;a=np.clip(d_*14,0,1)*(.80+.10*f)+np.exp(-(d_/.03)**2)*.12;a=np.clip(a,0,1)[...,None];im=im*(1-a)+np.array([222,112,146])*a
    im=Image.fromarray(np.uint8(np.clip(im,0,255))).resize((W*S,H*S));d=ImageDraw.Draw(im)
    centre(d,390,430,'Sucre',600,220,(156,34,78),S);centre(d,390,590,'en poudre',300,124,(156,34,78),S)
    t=Image.new('L',im.size,0);ImageDraw.Draw(t).polygon([(x*S,(1120-250*mt.exp(-((x-390)/125)**2)+3*mt.sin(x*.4))*S) for x in range(90,691,3)]+[(690*S,1130*S),(90*S,1130*S)],fill=255)
    g=np.clip(248-46*np.clip((np.linspace(0,1,W*S)[None]-.45)*2,0,1)+rs.normal(0,7,(H*S,W*S)),0,255);g=Image.fromarray(np.uint8(np.repeat(g[...,None],3,2)));im.paste(g,(0,0),t);d=ImageDraw.Draw(im)
    centre(d,640,1205,'1 kg',600,84,(156,34,78),S);im.resize((W,H),Image.LANCZOS).save('tex/et_sucre.png')
def flacon_gel(corps,capot,clapet):
    h=.215;P=[(0,.0290,.0165,2.6),(.004,.0325,.0190,2.7),(.03,.0375,.0222,2.8),(.085,.0450,.0245,2.7),(.12,.0428,.0240,2.6),(.15,.0350,.0222,2.5),(.178,.0246,.0195,2.4),(.179,.0240,.0190,2.4),(.180,.0246,.0194,2.4),(.200,.0168,.0168,2.4),(.211,.0118,.0140,2.4),(.215,.0085,.0105,2.4)]
    me=loft('gel',P,h,60,74,zs=sorted({h*j/74 for j in range(75)}|{.178,.179,.180}));uvxz(me,.090,h);[me.materials.append(m.m) for m in(corps,capot,clapet)]
    for p in me.polygons:
        c=p.center;p.material_index=0 if c.z<.1785 else 2 if abs(c.x)<.0082 and c.z>.196 else 1
    return me
def bouteille_huile(corps,bouch,blanc):
    h=.287;r=.0385;ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
    P=[(0,.026,.026,2),(.004,.034,.034,2),(.014,r,r,2),(.030,r,r,2),(.0315,.0374,.0374,2),(.0925,.0374,.0374,2),(.094,r,r,2),(.115,r,r,2),(.150,.0335,.0335,2),(.185,.0365,.0365,2),(.207,r,r,2),(.212,.0376,.0376,2),(.262,.0135,.0135,2),(.269,.0130,.0130,2),(.2695,.0150,.0150,2),(.286,.0148,.0148,2),(.287,.0138,.0138,2)]
    def dep(t,z):
        a=ss(.102,.122,z)*(1-ss(.185,.202,z));q=.026*a*mt.cos(z*2*mt.pi/.0082+t*2)
        q-=.05*(1-ss(.010,.026,z))*max(0,mt.cos(t*7))**6*ss(.0,.004,z)
        if .2705<z<.281:q+=.022*(1 if int(t/(2*mt.pi)*84+.5)%2 else 0)
        return q
    me=loft('huile',P,h,84,150,dep,zs=sorted({h*j/150 for j in range(151)}|{.0315,.0925,.2695,.2694}));u=me.uv_layers.new()
    for p in me.polygons:
        for l in p.loop_indices:
            c=me.vertices[me.loops[l].vertex_index].co;a=mt.atan2(c.x,-c.y)
            if abs(p.center.x)<.004 and p.center.y>0:a=abs(a)*(1 if p.center.x>0 else -1)
            u.data[l].uv=(.5+a/(2*mt.pi),c.z/h) if len(p.vertices)==4 else(-5,-5)
    [me.materials.append(m.m) for m in(corps,bouch,blanc)]
    for p in me.polygons:p.material_index=0 if p.center.z<.2692 else 2 if p.center.z<.2755 else 1
    return me
def sachet_sucre(mat,g=0):
    """Paquet papier plein, arêtes marquées, froissé, rabat collé sur le dessus."""
    w,d,h=.094,.061,.157;P=[(0,w/2*.97,d/2*.95,9),(.003,w/2,d/2,9),(.07,w/2*1.012,d/2*1.03,7),(.135,w/2,d/2,9),(.146,w/2*.985,d/2*.93,8),(h-.002,w/2*.955,d/2*.52,7),(h,w/2*.945,d/2*.46,7)]
    me=loft('sucre',P,h,96,60)
    for v in me.vertices:
        c=v.co;k=.4+1.3*max(0,(c.z-.11)/.046)+.7*max(0,(.02-c.z)/.02);q=nz_.noise(Vector((c.x*38+g*7,c.y*38,c.z*26)))*.0011+abs(nz_.noise(Vector((c.x*85+g*3,c.y*85+4,c.z*60))))*.0009;n=Vector((c.x/(w/2),c.y/(d/2)*1.2,0));v.co+=n.normalized()*(q*k) if n.length>.1 else Vector()
    for p in me.polygons:p.use_smooth=True
    me.update();uvxz(me,w,h);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=(v.co.x*w*.90,v.co.y*.026,h+.0010+v.co.z*.0022+.0012*mt.sin(v.co.x*3))
    f=bpy.data.meshes.new('rabat');bm.to_mesh(f);u=f.uv_layers.new();[setattr(l,'uv',(-5,-5)) for l in u.data];col=bpy.context.scene.collection;O=[]
    for m in(me,f):m.materials.append(mat.m);o=bpy.data.objects.new('x',m);col.objects.link(o);O.append(o)
    return join(O,'sucre%d'%g,col)
def grille(s,nom,mes,N,pas,nx,ny,dx,dy,cote,devant,jit=.02):
    """Palette de barquettes 392 x 388 mm, nx produits de face, ny en profondeur."""
    s.debut();r=s.r
    for k in range(N):
        z=.141+k*pas;s.b.box(s.kr,0,0,z+.001,1.19,.79,.002,0)
        for tx in(-1,0,1):
            for ty in(-.5,.5):
                cx,cy=tx*.397,ty*.394;s.barq(cx,cy,z,.392,.388,cote,devant)
                for ix in range(nx):
                    for iy in range(ny):s.pose(r.choice(mes),cx+(ix-(nx-1)/2)*dx+r.uniform(-.0008,.0008),cy+(iy-(ny-1)/2)*dy+r.uniform(-.0008,.0008),z+.004,(0 if ty<0 else mt.pi)+r.uniform(-jit,jit))
    return s.finir(nom,.141+N*pas,pas)
