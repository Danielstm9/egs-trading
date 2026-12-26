# Étalonnage : halo doux, courbe filmique, micro-contraste, vignettage, aberration et grain légers
import sys,numpy as np
from PIL import Image,ImageFilter
I=Image.open(sys.argv[1]).convert('RGB');w,h=I.size;g=lambda a,r:np.asarray(Image.fromarray(np.uint8(np.clip(a,0,1)*255)).filter(ImageFilter.GaussianBlur(r)),np.float32)/255
a=np.asarray(I,np.float32)/255
hi=np.clip((a-.80)*4,0,1);bl=.42*g(hi,w*.004)+.26*g(hi,w*.016)+.16*g(hi,w*.05);a=1-(1-a)*(1-np.clip(bl,0,1)*.75)
lum=(a@np.array([.2126,.7152,.0722],np.float32))[...,None]
a=a+(a-g(a,w*.012))*.07+(a-g(a,1.0))*.16                      # micro-contraste puis netteté
c=np.clip(a,0,1);c=c*c*(3-2*c)*.14+c*.86                      # contraste filmique
sh=np.clip(1-lum*2.2,0,1);li=np.clip(lum*1.6-.6,0,1)
c=c+sh*np.array([-.010,-.002,.012],np.float32)+li*np.array([.012,.004,-.012],np.float32)
l2=(c@np.array([.2126,.7152,.0722],np.float32))[...,None];c=l2+(c-l2)*1.10
y,x=np.mgrid[0:h,0:w].astype(np.float32);r2=((x/w-.5)**2+(y/h-.5)**2)[...,None];c*=1-.22*r2
c+=np.random.default_rng(1).normal(0,.004,(h,w,1)).astype(np.float32)
Image.fromarray(np.uint8(np.clip(c,0,1)*255)).save(sys.argv[2],quality=95,subsampling=0)
