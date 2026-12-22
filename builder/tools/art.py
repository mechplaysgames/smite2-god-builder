# Downloads icons and packs two sprite sheets. Usage: art.py <api dir> <page dir> <cache dir>
import json,sys,os,time,urllib.request,math
from PIL import Image
D,P,C=sys.argv[1:4]
F=[i for i in json.load(open(f'{D}/items.json'))['data'] if i['type'] in('item','starter','relic','curio','god-item') and i['status']=='active']
I={i['name']:i['icon'] for i in F}; G={g['name']:g['icon'] for g in json.load(open(f'{D}/gods.json'))['data']}
it=json.load(open(f'{P}/items.json'))
names=sorted({i['name'] for i in it}|{i['up'] for i in it if i.get('up')})
def get(k,n,u):
    f=f"{C}/{k}-{''.join(c if c.isalnum() else '_' for c in n)}.png"
    if not os.path.exists(f):
        if not u: print('no art',n); return None
        r=urllib.request.Request(u,headers={'User-Agent':'build-page/1.0'})
        open(f,'wb').write(urllib.request.urlopen(r,timeout=30).read()); time.sleep(.6)
    return f
def sheet(k,m,size,cols,bg):
    L=sorted(m); s=Image.new('RGB',(cols*size,math.ceil(len(L)/cols)*size),bg)
    for i,n in enumerate(L):
        f=get(k,n,m[n])
        if f:
            a=Image.open(f).convert('RGBA').resize((size,size),Image.LANCZOS); s.paste(a,(i%cols*size,i//cols*size),a)
    s.save(f'{P}/{k}.webp',quality=60,method=6); return {'cols':cols,'names':L}
json.dump({'gods':sheet('gods',G,112,10,'#23262d'),'items':sheet('items',{n:I.get(n) for n in names},112,12,'#1a1c21')},open(f'{P}/art.json','w'),ensure_ascii=False)
