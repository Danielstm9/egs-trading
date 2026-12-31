# Rendu "caméra" : éblouissement des hautes lumières, vignettage, grain léger, WebP : entrpost.py SOURCE DESTINATION [qualité]
import os,sys,re,numpy as np
from PIL import Image,ImageFilter
def go(p,o,q):
    I=Image.open(p).convert('RGB');W,H=I.size;m=max(W,H);a=np.asarray(I,np.float32)/255
    hl=np.clip((a-.80)/.20,0,1)**2*a;g=Image.fromarray(np.uint8(hl*255)).resize((W//4,H//4),Image.BILINEAR)
    for r,k in((m/4*.006,.22),(m/4*.028,.26),(m/4*.09,.24)):a=1-(1-a)*(1-k*np.asarray(g.filter(ImageFilter.GaussianBlur(r)).resize((W,H),Image.BICUBIC),np.float32)/255)
    y,x=np.mgrid[0:H,0:W];d=((x/W-.5)**2+(y/H-.5)**2)*2;a*=(1-.26*np.clip(d,0,1)**1.3)[...,None]
    b=np.asarray(Image.fromarray(np.uint8(np.clip(a,0,1)*255)).filter(ImageFilter.GaussianBlur(1.0)),np.float32)/255;a=a+(a-b)*.35
    a=np.clip(a,0,1);s=a*a*(3-2*a);a=a*.72+s*.28;l=(a@np.array([.2126,.7152,.0722],np.float32))[...,None];a=l+(a-l)*.93;a*=np.array([1.012,1.0,.982],np.float32)
    n=np.random.default_rng(int(re.sub(r'\D','',os.path.basename(p)) or 0)).normal(0,1,(H,W,1)).astype(np.float32);a+=n*.011*(1-np.clip(l,0,1))**.6
    Image.fromarray(np.uint8(np.clip(a,0,1)*255)).save(o,quality=q,method=5)
if __name__=='__main__':
    s,d=sys.argv[1:3];q=int(sys.argv[3]) if len(sys.argv)>3 else 70;os.makedirs(d,exist_ok=True);n=0
    for f in sorted(os.listdir(s)):
        if not re.fullmatch(r'e\d{3}\.png',f):continue
        o=f'{d}/{f[1:4]}.webp'
        if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f'{s}/{f}'):continue
        go(f'{s}/{f}',o,q);n+=1
    L=[os.path.getsize(f'{d}/{x}') for x in os.listdir(d)];print(n,'faites',len(L),'images',sum(L)//1024,'Ko')
