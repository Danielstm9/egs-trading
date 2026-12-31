# Aperçu privé 4 (entrepôt) : images intégrées dans deux scripts, chargés selon le format de l'écran
import os,re,base64,shutil
R='/home/user/egs-trading';D='/tmp/claude-0/s/530656030001/scratchpad/site4';shutil.rmtree(D,ignore_errors=True);os.makedirs(D+'/scene/fonts')
h=open(R+'/apercu4.html').read();h=re.sub('<title>.*?</title>','<title>EGS Trading, aperçu 4</title>',h)
h=h.replace('</head>','  <meta name="claude:search" content="Aperçu 4 du site EGS Trading, négoce de produits de grande consommation (FMCG) : travelling dans un entrepôt, introduction, marchés, activité, documents, clients et contact." />\n</head>',1);open(D+'/index.html','w').write(h)
for f in 'script.js logo.svg style.css scene/services.js scene/deal.js scene/retour.js scene/deal.css scene/page.css scene/epure.css scene/entrepot.css'.split():shutil.copy(f'{R}/{f}',f'{D}/{f}')
for f in os.listdir(R+'/scene/fonts'):
    if f.startswith('franklin'):shutil.copy(f'{R}/scene/fonts/{f}',D+'/scene/fonts/')
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
for s in 'LP':
    d=f'{R}/scene/entrepot/{s}';
    if not os.path.isdir(d) or len(os.listdir(d))<49:d=f'{R}/scene/entrepot/P'          # format pas encore calculé : images verticales en attendant
    open(f'{D}/scene/entrepot-{s}.js','w').write(f'window.EGS_E{s}=['+','.join('"data:image/webp;base64,'+b(p)+'"' if os.path.exists(p:=f'{d}/{i:03d}.webp') else '0' for i in range(97))+'];')
j=open(R+'/scene/entrepot.js').read()
def F(a,c):
    global j
    assert j.count(a)==1,a;j=j.replace(a,c)
F("x.src = 'scene/entrepot/' + nom + '/' + String(i).padStart(3, '0') + '.webp';","x.src = window['EGS_E' + nom][i];")
F("    for (let c = 0; c < 8; c++) suite();","    const go = () => { const v = window['EGS_E' + nom]; for (let i = file.length - 1; i >= 0; i--) if (!v[file[i]]) file.splice(i, 1); for (let c = 0; c < 8; c++) suite(); };\n    if (window['EGS_E' + nom]) return go();\n    const e = document.createElement('script'); e.src = 'scene/entrepot-' + nom + '.js'; e.onload = go; document.head.appendChild(e);")
open(D+'/scene/entrepot.js','w').write(j)
p=D+'/scene/services.js';v=open(p).read();q="document.documentElement.lang === 'en' ? 'An error occurred.' : 'Une erreur est survenue.'";assert v.count(q)==1
open(p,'w').write(v.replace(q,"'Aperçu privé : l\\'assistant répondra une fois le site en ligne.'"))
# pages légales : même police que le site
for f in('mentions-legales.html','cgv.html'):
    t=re.sub(r'\s*<link[^>]*(googleapis|gstatic)[^>]*>','',open(f'{R}/{f}').read())
    ff=''.join("@font-face{font-family:Franklin;src:url(scene/fonts/franklin-%d.woff2) format('woff2');font-weight:%s}"%x for x in((400,'100 400'),(500,'500'),(600,'600 900')))
    open(f'{D}/{f}','w').write(t.replace('</head>','  <style>'+ff+'*{font-family:Franklin,Arial,sans-serif!important;font-weight:400!important;letter-spacing:0!important}h1{font-weight:500!important;letter-spacing:-.03em!important}h2{font-weight:600!important;font-size:1.2rem!important;text-transform:none!important}p,li,a,span,strong{font-size:1.0625rem!important;text-transform:none!important}</style>\n</head>',1))
os.system('du -sh '+D+' '+D+'/scene/*.js')
