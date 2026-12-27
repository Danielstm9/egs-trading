# Étalonnage clair + numérotation continue + WebP : maqpost.py SOURCE DESTINATION
import os,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageFilter
def grade(I):
    a=np.asarray(I.convert('RGB'),np.float32)/255;b=np.asarray(I.convert('RGB').filter(ImageFilter.GaussianBlur(1.1)),np.float32)/255
    a=np.clip((a+(a-b)*.35)*1.17,0,1);a=a*a*(3-2*a)*.15+a*.85;l=(a@np.array([.2126,.7152,.0722],np.float32))[...,None]
    return Image.fromarray(np.uint8(np.clip(l+(a-l)*1.08,0,1)*255))
def go(j):grade(Image.open(j[0])).save(j[1],quality=66,method=5)
if __name__=='__main__':
    s,dst=sys.argv[1:3];os.makedirs(dst,exist_ok=True);k=0;J=[]
    for c,n in [('o',80),('t',28),('f',40),('g',30),('b',80)]:
        for f in range(n):
            p=f'{s}/{c}{f:03d}.png';o=f'{dst}/{k:03d}.webp';k+=1
            if os.path.exists(p) and not(os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(p)):J.append((p,o))
    with ProcessPoolExecutor(2) as e:list(e.map(go,J))
    L=[os.path.getsize(f'{dst}/{x}') for x in os.listdir(dst)];print(len(J),'faites,',len(L),'images,',sum(L)//1024,'Ko')
