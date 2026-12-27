# Aperçu privé : images intégrées dans deux scripts, chargés selon le format de l'écran
import os,re,base64,shutil,sys
R='/home/user/egs-trading';D='/tmp/claude-0/s/530656030001/scratchpad/site3';shutil.rmtree(D,ignore_errors=True);os.makedirs(D+'/scene/fonts')
h=open(R+'/apercu.html').read();h=re.sub('<title>.*?</title>','<title>EGS Trading, aperçu</title>',h)
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
ph=R+'/scene/remorque.webp'
if os.path.exists(ph):h=h.replace('src="scene/remorque.webp"','src="data:image/webp;base64,'+b(ph)+'"')
open(D+'/index.html','w').write(h)
for f in('script.js','logo.svg','scene/deal.js','scene/deal.css','scene/voyage.css','scene/page.css'):shutil.copy(f'{R}/{f}',f'{D}/{f}')
for f in os.listdir(R+'/scene/fonts'):shutil.copy(f'{R}/scene/fonts/{f}',D+'/scene/fonts/')
for f in('mentions-legales.html','cgv.html'):shutil.copy(f'{R}/{f}',f'{D}/{f}')
for s in 'LP':
    d=f'{R}/scene/film/{s}';n=sorted(os.listdir(d));print(s,len(n))
    for c,(a,z) in enumerate([(0,80),(80,178),(178,258)]):open(f'{D}/scene/film-{s}{c}.js','w').write(f'window.EGS_{s}{c}=['+','.join('"data:image/webp;base64,'+b(f'{d}/{x}')+'"' for x in n[a:z])+'];')
j=open(R+'/scene/film.js').read()
def F(a,c):
    global j
    assert j.count(a)==1,a;j=j.replace(a,c)
F("x.src = 'scene/film/' + name + '/' + String(i).padStart(3, '0') + '.webp';","lot(name, i, x);")
F("  function fetchSet(name) {","""  const LOTS = {}, BORNE = [0, 80, 178];
  function lot(name, i, x) {
    const c = i < 80 ? 0 : i < 178 ? 1 : 2, id = name + c;
    LOTS[id] = LOTS[id] || new Promise((ok, ko) => { const s = document.createElement('script'); s.src = 'scene/film-' + id + '.js'; s.onload = ok; s.onerror = ko; document.head.appendChild(s); });
    LOTS[id].then(() => { x.src = window['EGS_' + id][i - BORNE[c]]; }, () => x.onerror());
  }
  function fetchSet(name) {""")
open(D+'/scene/film.js','w').write(j);os.system('du -sh '+D+' '+D+'/scene/*.js')
