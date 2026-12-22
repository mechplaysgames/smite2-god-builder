# Downloads each god's default card art. Usage: cards.py <api dir> <page dir> <cache dir>
import json,sys,os,time,re,urllib.request
from PIL import Image
D,P,C=sys.argv[1:4]
for g in json.load(open(f'{D}/gods.json'))['data']:
    s=re.sub(r'[^a-z0-9]+','-',g['name'].lower());f=f'{C}/{s}.png'
    if not os.path.exists(f):
        u=next(k['image'] for k in g['skins'] if k['id']==g['defaultSkin'])
        open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'build-page/1.0'}),timeout=30).read());time.sleep(.6)
    Image.open(f).convert('RGB').resize((360,540),Image.LANCZOS).save(f'{P}/cards/{s}.webp',quality=62,method=6)
