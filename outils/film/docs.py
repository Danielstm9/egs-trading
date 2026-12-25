from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math,random
F=lambda w,p:ImageFont.truetype(f'tex/o{w}.ttf',p)
logo=Image.open('tex/logo.png').convert('RGBA');logo=logo.crop(logo.getbbox())
INK=(38,30,34);B=(90,31,45);G=(150,143,141)
def page(title,ref,rows,W=2480,H=3508):
    im=Image.new('RGB',(W,H),(250,248,244));d=ImageDraw.Draw(im)
    l=logo.resize((760,int(760*logo.height/logo.width)));im.paste(l,(200,190),l)
    d.text((W-200,205),title,B,font=F(600,175),anchor='ra');d.text((W-200,430),ref,G,font=F(300,60),anchor='ra')
    d.line((200,540,W-200,540),fill=B,width=5);return im,d
def para(d,x,y,w,n,seed=1,h=58):
    r=random.Random(seed)
    for i in range(n):
        X=x;end=x+w*(1 if i<n-1 else .6)
        while X<end-60:
            q=r.randint(40,190);q=min(q,end-X);d.rounded_rectangle((X,y+i*h,X+q-20,y+i*h+17),6,fill=(176,170,168));X+=q
def table(d,x,y,cols,n,W=2080,rh=118):
    xs=[x+W*c[1] for c in cols];d.rectangle((x,y,x+W,y+rh),fill=B)
    for c,X in zip(cols,xs):d.text((X+28,y+rh/2),c[0],(255,255,255),font=F(500,46),anchor='lm')
    r=random.Random(n)
    for i in range(1,n+1):
        d.line((x,y+rh*(i+1),x+W,y+rh*(i+1)),fill=(214,208,205),width=3)
        for k,X in enumerate(xs):d.rounded_rectangle((X+28,y+rh*i+50,X+28+(r.randint(260,520) if k==0 else r.randint(90,190)),y+rh*i+70),6,fill=(150,144,142))
im,d=page('Devis','Prix, volumes, délais',0);table(d,200,1000,[('Désignation',0),('Quantité',.42),('Prix unitaire',.62),('Total',.84)],10);para(d,200,650,1000,4,3);para(d,200,2600,2080,6,5);im.save('tex/devis.png')
im,d=page('Purchase order','Quantités et livraison',0);para(d,200,650,900,4,8);para(d,1400,650,880,4,9);table(d,200,1000,[('Référence',0),('Palettes',.40),('Incoterm',.60),('Livraison',.80)],12);im.save('tex/bdc.png')
im,d=page('Facture proforma','Conditions de paiement',0);para(d,200,650,900,4,18);table(d,200,1000,[('Désignation',0),('Quantité',.42),('Montant',.80)],8);im.save('tex/fac.png')
# Contrat en paysage, 3 000 px/m : 1.10 x .62
W,H=5200,2900;im=Image.new('RGB',(W,H),(250,248,243));d=ImageDraw.Draw(im)
l=logo.resize((820,int(820*logo.height/logo.width)));im.paste(l,(260,210),l);d.text((W-260,250),'Contrat de vente',B,font=F(600,120),anchor='ra');d.line((260,560,W-260,560),fill=B,width=6)
for i,(t,sd) in enumerate((('Prix',1),('Volumes',2),('Incoterms',3),('Paiement',4))):
    x=260+i*1190;d.text((x,650),t,INK,font=F(500,72));para(d,x,790,1040,5,sd,56)
f=F(600,570);word='STRUCTURATION';tr=10;adv=[f.getlength(c)+tr for c in word];s=(W-520)/(sum(adv)-tr);f=F(600,int(570*s));adv=[f.getlength(c)+tr for c in word];x=(W-sum(adv)+tr)/2;y=1880
bb=f.getbbox('H',anchor='ls');cap=-bb[1]
for c,a in zip(word,adv):
    if c!='O':d.text((x,y),c,B,font=f,anchor='ls')
    else:ox=x+a/2-tr/2;oy=y-cap/2
    x+=a
print('O uv',ox/W,1-oy/H,'cap',cap,cap/W)
for i,t in enumerate(('Le vendeur','L’acheteur')):
    X=260+i*1500;d.text((X,2150),t,INK,font=F(500,64));d.line((X,2640,X+1250,2640),fill=(120,112,112),width=4)
para(d,3400,2170,1540,8,12,58)
im.save('tex/contrat.png')
# Tampon encré, posé à la place du O
Z=1400;t=Image.new('L',(Z,Z),0);dt=ImageDraw.Draw(t);c=Z/2
def circ(r,w):dt.ellipse((c-r,c-r,c+r,c+r),outline=255,width=w)
circ(640,125);circ(440,16)
dt.text((c,c-50),'VALIDÉ',255,font=F(600,205),anchor='mm');dt.text((c,c+130),'EGS trading',255,font=F(500,96),anchor='mm')
dt.line((c-270,c-255,c+270,c-255),fill=255,width=12);dt.line((c-270,c+215,c+270,c+215),fill=255,width=12)
n=Image.effect_noise((Z//5,Z//5),95).resize((Z,Z),Image.BICUBIC).point(lambda v:max(0,min(255,int((v-20)*9))));n2=Image.effect_noise((Z//40,Z//40),70).resize((Z,Z),Image.BICUBIC).point(lambda v:min(255,int(v*.9+150)))
from PIL import ImageChops
t=ImageChops.multiply(ImageChops.multiply(t,n),n2).rotate(-9,resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2));o=Image.new('RGBA',(Z,Z),(96,16,36,0));o.putalpha(t);o.save('tex/stamp.png')
