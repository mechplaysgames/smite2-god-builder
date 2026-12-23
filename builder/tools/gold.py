# Writes gold.json (what each item is built from) and parts.webp (icons of the components, loaded only when the gold planner needs them).
# Usage: gold.py <api dir> <page dir> <icon cache dir>. Run it after compile.py. Icons are only downloaded when the list of components changes.
import json,math,os,sys,time,urllib.request
D,P,C=sys.argv[1:4];J=lambda f:json.load(open(f))
A=[i for i in J(f'{D}/items.json')['data'] if i['status']=='active'];ID={i['id']:i for i in A};N={i['name']:i for i in A if i['type'] in('item','starter','relic','curio','god-item')}
items=J(f'{P}/items.json');R={};comp={}
def parts(i): return [ID[b] for b in i['buildsFrom'] if b in ID and ID[b]['type']=='item'] # a relic is free, so it isn't part of the price
def add(i):
    for b in parts(i):
        if b['name'] in comp: continue
        comp[b['name']]=[b['cost'],[x['name'] for x in parts(b)]];add(b)
for x in items:
    i=N[x['name']]
    if x['cat']=='relic' or not x['cost']: continue
    p=parts(i);assert x['cost']>=sum(b['cost'] for b in p),x['name'] # x['cost'] also has the wiki prices of upgraded relics
    R[x['name']]=[x['cost'],[b['name'] for b in p]];add(i)
    if x['up']: R[x['up']]=[N[x['up']]['cost'],[x['name']]]
names=sorted(comp);f=f'{P}/gold.json';old=J(f)['icons'] if os.path.exists(f) else None;potion=N.get('Health Potion') or next(i for i in A if i['name']=='Health Potion')
if old!=names or not os.path.exists(f'{P}/parts.webp'):
    from PIL import Image
    os.makedirs(C,exist_ok=True);z=72;s=Image.new('RGB',(10*z,math.ceil(len(names)/10)*z),'#1a1c21')
    for k,n in enumerate(names):
        q=f"{C}/part-{''.join(c if c.isalnum() else '_' for c in n)}.png"
        if not os.path.exists(q):
            open(q,'wb').write(urllib.request.urlopen(urllib.request.Request(N[n]['icon'],headers={'User-Agent':'build-page/1.0'}),timeout=30).read());time.sleep(.6)
        a=Image.open(q).convert('RGBA').resize((z,z),Image.LANCZOS);s.paste(a,(k%10*z,k//10*z),a)
    s.save(f'{P}/parts.webp',quality=60,method=6)
json.dump({'icons':names,'parts':comp,'items':R,'potion':potion['cost']},open(f,'w'),ensure_ascii=False,separators=(',',':'))
print('gold.json',len(R),'items',len(comp),'components')
