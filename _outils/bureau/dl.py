import json,urllib.request,sys
H={'User-Agent':'Mozilla/5.0'}
def g(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read()
for a in ('oak_veneer_01','oak_veneer_04','white_oak_veneer'):
    f=json.loads(g('https://api.polyhaven.com/files/'+a))
    for k,n in (('Diffuse','diff'),('Rough','rough'),('nor_gl','nor')):
        if k in f: open(f'tex/{a}_{n}.jpg','wb').write(g(f[k]['4k' if n=='diff' else '2k']['jpg']['url']))
f=json.loads(g('https://api.polyhaven.com/files/brown_photostudio_02')); open('tex/studio.hdr','wb').write(g(f['hdri']['2k']['hdr']['url']))
i=json.loads(g('https://api.polyhaven.com/info/oak_veneer_01')); print(i.get('dimensions'))
