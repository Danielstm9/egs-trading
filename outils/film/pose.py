# Assemble les images calculées : éclat des lumières, numérotation continue, WebP
import os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
N=[('a',76),('b',40),('c',64),('d',40),('e',58),('f',68)];s,dst=sys.argv[1:3];os.makedirs(dst,exist_ok=True);k=0;J=[]
for c,n in N:
    for f in range(n):
        p=f'{s}/{c}{f:03d}.png';o=f'{dst}/{k:03d}.webp';k+=1
        if os.path.exists(p) and not(os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(p)):J.append((p,o))
def go(j):
    t=j[1]+'.jpg';subprocess.run([sys.executable,'post.py',j[0],os.path.abspath(t)],check=True);Image.open(t).save(j[1],quality=66,method=5);os.remove(t)
with ThreadPoolExecutor(2) as e:list(e.map(go,J))
L=[os.path.getsize(f'{dst}/{x}') for x in os.listdir(dst)];print(len(J),'faites,',len(L),'images,',sum(L)//1024,'Ko')
