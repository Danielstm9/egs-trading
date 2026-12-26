# Télécharge des éléments Poly Haven (licence CC0) ; ne lit que du JSON et des fichiers image/gltf
import json,os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
def get(u,p):
    if os.path.exists(p) and os.path.getsize(p)>0:return p
    os.makedirs(os.path.dirname(p),exist_ok=True);subprocess.run(['curl','-sSf','-m','170','--retry','2','-o',p+'.part',u],check=True);os.rename(p+'.part',p);return p
def files(a):return json.load(open(get('https://api.polyhaven.com/files/'+a,'meta/'+a+'.json')))
J=[]
TX='asphalt_02 clean_asphalt hangar_concrete_floor concrete_floor_worn_001 box_profile_metal_sheet leafy_grass sparse_grass brushed_concrete white_plaster_02 weathered_planks concrete_pavement'.split()
HD={'kloofendal_48d_partly_cloudy_puresky':'8k','belfast_sunset_puresky':'8k','industrial_sunset_02_puresky':'4k','qwantani_dusk_2_puresky':'4k'}
MD='tree_small_02 island_tree_01 island_tree_02 jacaranda_tree grass_medium_01 shrub_01 shrub_03 modular_chainlink_fence'.split()
for t in TX:
    try:f=files(t)
    except Exception as e:print('absent',t);continue
    for k,s in(('Diffuse','diff'),('Rough','rough'),('nor_gl','nor')):
        if k in f:J.append((f[k]['2k']['jpg']['url'],f'tex/{t}_{s}.jpg'))
for h,r in HD.items():
    f=files(h)['hdri'];J.append((f[r]['hdr']['url'],f'hdr/{h}.hdr'))
for m in MD:
    g=files(m)['gltf']['1k']['gltf'];J.append((g['url'],f'mod/{m}/{m}.gltf'));J+=[(v['url'],f'mod/{m}/{p}') for p,v in g['include'].items() if '..' not in p and not p.startswith('/')]
with ThreadPoolExecutor(8) as e:
    for j,r in zip(J,e.map(lambda j:(lambda:get(*j))() ,J)):pass
print(len(J),'fichiers')
