# Aperçu privé : images intégrées dans deux scripts, chargés selon le format de l'écran
import os,re,base64,shutil,sys
V3='3' in sys.argv[1:];V2='2' in sys.argv[1:]                               # python3 apercu.py 2 : deuxième version (marques d'abord)
R='/home/user/egs-trading';D='/tmp/claude-0/s/530656030001/scratchpad/site3'+('b' if V2 else 'c' if V3 else '');shutil.rmtree(D,ignore_errors=True);os.makedirs(D+'/scene/fonts')
h=open(R+('/apercu2.html' if V2 else '/apercu3.html' if V3 else '/apercu.html')).read();h=re.sub('<title>.*?</title>','<title>EGS Trading, aperçu'+(' 2' if V2 else ' 3' if V3 else '')+'</title>',h)
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
ph=R+'/scene/remorque.webp'
if os.path.exists(ph):h=h.replace('src="scene/remorque.webp"','src="data:image/webp;base64,'+b(ph)+'"')
open(D+'/index.html','w').write(h)
for f in('script.js','logo.svg','scene/services.js','scene/deal.js','scene/deal.css','scene/voyage.css','scene/page.css')+(('scene/une.css',) if V2 else ('scene/epure.css','scene/retour.js') if V3 else ()):shutil.copy(f'{R}/{f}',f'{D}/{f}')
for f in os.listdir(R+'/scene/fonts'):shutil.copy(f'{R}/scene/fonts/{f}',D+'/scene/fonts/')
for f in('mentions-legales.html','cgv.html'):shutil.copy(f'{R}/{f}',f'{D}/{f}')
for s in 'LP':
    d=f'{R}/scene/film3/{s}' if V3 else f'{R}/scene/film/{s}';n=['%03d.webp'%i for i in range(88 if V2 else 0,118)];open(f'{D}/scene/film-{s}.js','w').write('window.EGS_%s=['%s+','.join('"data:image/webp;base64,'+b(f'{d}/{x}')+'"' if os.path.exists(f'{d}/{x}') else '0' for x in n)+'];');print(s,len(n))
j=open(R+'/scene/film.js').read()
def F(a,c):
    global j
    assert j.count(a)==1,a;j=j.replace(a,c)
F("x.src = 'scene/' + (sec.dataset.film || 'film') + '/' + name + '/' + String(i + DEC).padStart(3, '0') + '.webp';","x.src = window['EGS_' + name][i];")
F("      for (let c = 0; c < 8; c++) next();","      const go = () => { for (let c = 0; c < 8; c++) next(); };\n      if (window['EGS_' + name]) return go();\n      const s = document.createElement('script'); s.src = 'scene/film-' + name + '.js'; s.onload = go; s.onerror = fail; document.head.appendChild(s);")
open(D+'/scene/film.js','w').write(j);os.system('du -sh '+D+' '+D+'/scene/*.js')

# Dans l'aperçu privé, les services externes sont inaccessibles : on le dit clairement
p=D+'/scene/services.js';v=open(p).read();q="document.documentElement.lang === 'en' ? 'An error occurred.' : 'Une erreur est survenue.'";assert v.count(q)==1
open(p,'w').write(v.replace(q,"'Aperçu privé : l\\'assistant répondra une fois le site en ligne.'"))
h=open(D+'/index.html').read();open(D+'/index.html','w').write(h.replace('</head>','  <meta name="claude:search" content="Aperçu du site EGS Trading, négoce de produits de grande consommation (FMCG) : ouverture animée, documents et contrat, activité, marchés, clients et contact." />\n</head>',1))

if V3:                                               # pages légales : même police que le site
    for f in('mentions-legales.html','cgv.html'):
        t=open(f'{D}/{f}').read();t=re.sub(r'\s*<link[^>]*(googleapis|gstatic)[^>]*>','',t)
        ff=''.join("@font-face{font-family:Franklin;src:url(scene/fonts/franklin-%d.woff2) format('woff2');font-weight:%s}"%x for x in((400,'100 400'),(500,'500'),(600,'600 900')))
        t=t.replace('</head>','  <style>'+ff+'*{font-family:Franklin,Arial,sans-serif!important;font-weight:400!important;letter-spacing:0!important}h1{font-weight:500!important;letter-spacing:-.03em!important}h2{font-weight:600!important;font-size:1.2rem!important;text-transform:none!important}p,li,a,span,strong{font-size:1.0625rem!important;text-transform:none!important}</style>\n</head>',1);open(f'{D}/{f}','w').write(t)
    shutil.copy(R+'/style.css',D+'/style.css')
    for x in os.listdir(D+'/scene/fonts'):
        if not x.startswith('franklin'):os.remove(D+'/scene/fonts/'+x)
