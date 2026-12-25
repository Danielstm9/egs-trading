from PIL import Image,ImageDraw,ImageFont,ImageFilter
logo=Image.open('tex/logo.png').convert('RGBA');logo=logo.crop(logo.getbbox())
def rr(d,b,r,f): d.rounded_rectangle(b,r,fill=f)
# --- cabine : espace (s = abscisse curviligne depuis l'axe avant, z) ; s 0..3.6 m, z 0.3..3.9 ; 1000 px/m
W,H=3600,3600;P=lambda s,z:(s*1000,(3.9-z)*1000)
mask=Image.new('L',(W,H),0);h=Image.new('L',(W,H),200);blk=Image.new('L',(W,H),0)
dm,dh,db=ImageDraw.Draw(mask),ImageDraw.Draw(h),ImageDraw.Draw(blk)
def poly(d,pts,f): d.polygon([P(*p) for p in pts],fill=f)
def line(d,pts,w,f): d.line([P(*p) for p in pts],fill=f,width=w,joint='curve')
# pare-brise
poly(db,[(-.1,1.93),(1.30,1.93),(1.27,2.2),(1.17,3.0),(-.1,3.06)],255); poly(dm,[(-.1,2.0),(1.24,2.0),(1.21,2.2),(1.12,2.94),(-.1,3.0)],255)
# vitre latérale
poly(db,[(1.60,2.02),(1.68,1.90),(2.62,1.98),(2.62,2.93),(1.72,2.93)],255); poly(dm,[(1.655,2.05),(1.70,1.95),(2.57,2.03),(2.57,2.88),(1.76,2.88)],255)
# noirs : calandre, bas de caisse
poly(db,[(-.1,.98),(.93,.98),(1.0,1.2),(.97,1.80),(-.1,1.84)],255)
poly(db,[(-.1,.3),(3.6,.3),(3.6,.42),(1.5,.42),(1.2,.36),(-.1,.36)],255)
poly(db,[(-.1,.46),(.62,.46),(.72,.66),(-.1,.66)],255)
# joints de portes et panneaux
for pts in ([(1.47,.98),(1.47,2.0),(1.62,3.02),(2.70,3.02),(2.70,1.0),(1.47,.98)],[(0,.94),(1.47,.98)],[(1.47,1.25),(1.02,1.25),(1.02,.94)],[(1.47,1.86),(-.1,1.88)],[(2.70,3.02),(3.6,3.02)],[(-.1,3.16),(1.2,3.16),(1.62,3.1)]):
    line(dh,pts,9,40)
line(dh,[(1.47,1.42),(2.70,1.46)],14,225); line(dh,[(1.47,1.50),(2.70,1.54)],14,170)
db.rounded_rectangle([*P(2.42,1.80),*P(2.64,1.72)],30,fill=255)
h=h.filter(ImageFilter.GaussianBlur(2.2))
for n,i in (('glass',mask),('height',h),('black',blk)): i.filter(ImageFilter.GaussianBlur(.8)).save(f'tex/cab_{n}.png')
# --- bâche 13.6 x 2.65 m, 600px/m
W,H=8160,1590;c=Image.new('RGB',(W,H),(233,230,226));d=ImageDraw.Draw(c)
def bez(a,b,e,f,n=60): return [tuple((1-t)**3*a[k]+3*(1-t)**2*t*b[k]+3*(1-t)*t*t*e[k]+t**3*f[k] for k in (0,1)) for t in [i/n for i in range(n+1)]]
e=lambda o:bez((1750+o,0),(1150+o,500),(1950+o,1050),(1000+o,H))
d.polygon([(0,0)]+e(130)+[(0,H)],fill=(190,184,181)); d.polygon([(0,0)]+e(0)+[(0,H)],fill=(74,18,32))
l=logo.resize((4300,int(4300*logo.height/logo.width)),Image.LANCZOS);c.paste(l,(2750,(H-l.height)//2-40),l)
f=ImageFont.truetype('tex/o500.ttf',74);d.text((7780,1450),'egs-trading.fr',(90,31,45),font=f,anchor='rs')
c.save('tex/curtain.png')
m=Image.new('RGBA',logo.size,(255,255,255,0));m.paste((255,255,255,255),mask=logo.split()[3]);m.save('tex/logo_w.png')
# --- flanc de pneu (relief)
import math
t=Image.new('L',(2048,2048),110);dt=ImageDraw.Draw(t)
for r in (640,700,930,960): dt.ellipse([1024-r,1024-r,1024+r,1024+r],outline=165,width=6)
def ring(txt,a0,px,r,st):
    f=ImageFont.truetype('tex/o600.ttf',px)
    for i,ch in enumerate(txt):
        g=Image.new('L',(px*2,px*2),0);ImageDraw.Draw(g).text((px,px),ch,255,font=f,anchor='mm')
        a=a0+(i-(len(txt)-1)/2)*st;g=g.rotate(-math.degrees(a),resample=Image.BICUBIC)
        x,y=1024+math.sin(a)*r,1024-math.cos(a)*r;t.paste(230,(int(x-px),int(y-px)),g)
for a in (0,math.pi): ring('EGS TRADING',a,128,815,.125)
for a in (math.pi/2,-math.pi/2): ring('385/65 R 22.5',a,66,815,.062)
t.filter(ImageFilter.GaussianBlur(1.5)).save('tex/tyre.png')
