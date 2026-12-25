# Plan 1 : chargement dans l'usine, bâche qui se ferme, départ
from lib import *
W,H,spp,rng,out=args();N=76
s=setup(W,H,spp,.25,'AgX - High Contrast');s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3
world('city',.45,2.2)
root,wh,M,b=build(1.0);col=b.col;kit=Kit(M,b,col);M['led'].b.inputs['Emission Strength'].default_value=2
TX,TY=8.0,2.6;root.location=(TX,TY,0)
concrete_floor(b,-34,20.5,-20,9);yl=hall(kit,-34,20.5,-20,9,11,(TY,6.2,5.4))
b.plane(asphalt(.5,.62,.08,(.09,.088,.085)),[(20.5,-60,-.01),(140,-60,-.01),(140,60,-.01),(20.5,60,-.01)])
rack(kit,-33,17,7.7,4,3);rack(kit,-33,7,-17.5,4,8);rack(kit,-8,8,-17.5,4,9)
# marquage au sol
for y in(-1.6,5.4):b.plane(yl,[(-20,y-.06,.003),(19.5,y-.06,.003),(19.5,y+.06,.003),(-20,y+.06,.003)])
b.plane(yl,[(-34,-13.06,.003),(20,-13.06,.003),(20,-12.94,.003),(-34,-12.94,.003)])
# enseigne SOURCING suspendue
lm=Mat('enseigne',(.9,.89,.87),.3,0,.4,emit=(1,.95,.9),es=1.6);ws=[text(b,c,lm,1.55,.16,.012) for c in 'SOURCING'];tot=sum(w for _,w in ws)+.30*7;x=-.6-tot/2
for o,w in ws:
    bb=min(v[0] for v in o.bound_box);o.location=(x-bb,5.2,5.35);o.rotation_euler=(pi/2,0,0)
    for q in(.25,.75):b.tube('black',[(x+w*q,5.2,6.8),(x+w*q,5.2,9.6)],.012)
    x+=w+.30
b.box('black',-.6,5.28,5.28,tot+.3,.08,.08,.01)
# cargaison : 11 rangs x 2, côté caméra 4 places vides
def slot(i):return -2.78-.72-i*1.225
empty=[2,4,6,8];r=random.Random(3);move=[]
for i in range(11):
    for yy in(0,.82):inst(kit.pal[r.randrange(3)],col,(slot(i),yy,1.215),0,root)
    o=inst(kit.pal[(i*2+1)%3],col,(slot(i),-.82,1.215),0,root)
    if i in empty:move.append((i,o))
ag=[kit.agv() for _ in empty]
for z in range(5):inst(kit.pal[z%3],col,(-14+z*1.9,-9.5-(z%2)*.2,0),.02*z)
for x in(-3.5,-7.5,-11.5):area((x+TX-1.5,TY-1.0,3.85),(x+TX-1.5,TY-.6,1.2),2.4,55,(1,.92,.82),.15)
cam=camera((0,-10,3),(0,0,2),30,5,(0,0,2))
sunl=bpy.data.lights.new('s','SUN');sunl.energy=13;sunl.angle=.012;sunl.color=(1,.86,.68);so=bpy.data.objects.new('s',sunl);col.objects.link(so);so.rotation_euler=Vector((-.42,.40,-.80)).to_track_quat('-Z','Y').to_euler()
T0=[-7,2,11,20] # début de chaque livraison
order=[1,3,0,2]
def upd(f,por):
    d=0 if f<56 else 26*((f-56)/20)**1.9
    root.location=(TX+d,TY,0);spin(wh,d)
    for k,(i,o) in enumerate(move):
        t=T0[order[k]];a,c=ag[k];X=TX+slot(i);a.rotation_euler=(0,0,0)
        p=f-t;yin=TY-.82-.46-.02 # position fourches quand la palette est en place
        far=-10.5
        if p<9:y=far+(yin-1.25-far)*ease(p/9);z=.03+1.20*seg(p,3,9);on=True
        elif p<13:y=yin-1.25+1.25*ease((p-9)/4);z=1.23;on=True
        elif p<14:y=yin;z=1.19;on=False
        elif p<18:y=yin-1.5*ease((p-14)/4);z=1.19;on=False
        else:y=yin-1.5+(far-yin+1.5)*ease((p-18)/11);z=1.19-1.1*seg(p,18,25);on=False
        a.location=(X,y,0);c.location=(0,0,z-.045)
        if on:o.parent=None;o.location=(X,y+.46,z)
        else:o.parent=root;o.location=(slot(i),-.82,1.215)
    set_curtain(root,1-seg(f,41,55))
    M['led'].b.inputs['Emission Strength'].default_value=2+50*seg(f,52,56)
    K=[(0,(-13.5,-16.5,6.6,-1.5,2,3.4,24)),(18,(-8.5,-14.6,4.3,-.6,2,2.9,27)),(36,(1.0,-14.4,3.7,-.4,2,2.8,28)),(54,(12.5,-7.6,1.7,3.2,2.2,2.5,25)),(63,(14.0,-6.0,1.35,9.5,2.5,2.1,25)),(76,(8.5,-1.3,1.9,24,3.0,2.3,27))]
    if por:K=[(0,(-13.5,-16.5,5.6,-1.5,2,3.6,20)),(18,(-7.5,-14.8,4.3,-1.0,2,3.2,17)),(36,(.5,-14.8,3.7,-1.0,2,3.0,17)),(54,(14.5,-7.0,1.7,4.5,2.4,2.6,18)),(63,(14.6,-5.6,1.35,9.5,2.5,2.2,18)),(76,(8.5,-1.0,1.9,24,2.8,2.6,20))]
    k=keys(f,K);k=k[:6]+(k[6]*(keys(f,[(0,(1.35,)),(20,(1.6,)),(40,(1.6,)),(56,(1.6,)),(75,(1.5,))])[0] if por else 1),);look(cam,k[:3],k[3:6],k[6],(k[3],1.3,2),6.3)
film('a',N,W,H,spp,rng(N),upd,cam,out)
