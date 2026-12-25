import sys;from PIL import Image,ImageFilter,ImageChops,ImageEnhance
i=Image.open(sys.argv[1]).convert('RGB');w=i.width
h=i.point(lambda v:max(0,(v-205)*5));g=None
for r,k in((.006,.5),(.022,.35),(.06,.28)):
    b=h.filter(ImageFilter.GaussianBlur(w*r)).point(lambda v:int(v*k));g=b if g is None else ImageChops.add(g,b)
i=ImageChops.screen(i,g);i=ImageEnhance.Contrast(i).enhance(1.10);i=ImageEnhance.Color(i).enhance(1.14)
i.save(sys.argv[2],quality=92)
