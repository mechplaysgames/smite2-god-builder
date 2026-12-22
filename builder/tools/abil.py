# Downloads each god's four ability icons into one strip per god. Usage: abil.py <api dir> <page dir> <cache dir>
import json,os,re,sys,time,urllib.request
from PIL import Image
D,P,C=sys.argv[1:4];os.makedirs(f'{P}/ab',exist_ok=True);os.makedirs(C,exist_ok=True)
for g in json.load(open(f'{D}/gods.json'))['data']:
    s=re.sub(r'[^a-z0-9]+','-',g['name'].lower());strip=Image.new('RGB',(288,72),'#23262d')
    for k in(1,2,3,4):
        a=next(a for a in g['abilities'] if a['slot']==k);f=f'{C}/{s}-{k}.png'
        if not os.path.exists(f):
            b=urllib.request.urlopen(urllib.request.Request(a['icon'],headers={'User-Agent':'build-page/1.0'}),timeout=30).read();open(f+'.part','wb').write(b);os.rename(f+'.part',f);time.sleep(.45)
        i=Image.open(f).convert('RGBA').resize((72,72),Image.LANCZOS);strip.paste(i,((k-1)*72,0),i)
    strip.save(f'{P}/ab/{s}.webp',quality=70,method=6)
print('abilities done')
