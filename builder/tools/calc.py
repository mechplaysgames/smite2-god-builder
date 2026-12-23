# Makes calc.json, the ability and item numbers for the damage calculator, from the API's gods and items. Usage: calc.py <api dir> <page dir>
# calc-hits.txt says how often each part of an ability hits, calc-items.txt what an item's effect adds.
import json,re,sys
D,P=sys.argv[1:3];T=f'{P}/tools';L=lambda f:json.load(open(f))
G=L(f'{D}/gods.json')['data'];I=L(f'{D}/items.json')['data'];lines=lambda f:[l.rstrip('\n').split('|') for l in open(f'{T}/{f}') if l.strip() and l[0]!='#']
flat=lambda s:re.sub(r'\s+',' ',s or '').strip();num=lambda x:int(x) if x==int(x) else round(x,4);say=[]
STAT=[('strength','S'),('intelligence','I'),('inhand power','A'),('attack damage','A'),('basic attack damage','A'),('physical protection item','p'),('magical protection item','m'),('physical protection','P'),('magical protection','M'),('max health','T'),('per level','L')]
N=r'[\d.]+(?:/[\d.]+)*%?';TERM=rf'\s*\+\s*{N}\s*(?:of (?:your|their) )?[A-Za-z][A-Za-z ]*?'
DMG=re.compile(rf'({N}(?:{TERM})*?)\s+((?:additional |bonus )?(?:Physical |Magical |Magic |True )?(?:additional |bonus )?damage)',re.I)
def ranks(s): return [float(x) for x in s.rstrip('%').split('/')]
def total(s):
    "'90/150 + 80% Strength' as [flat by rank, {stat: by rank}]"
    base,t=[0],{}
    for i,x in enumerate(re.split(r'\s*\+\s*',s)):
        m=re.match(rf'({N})\s*(.*)',x);v=ranks(m[1]);k=m[2].lower() if len(m[2])>1 else m[2]
        if not k and i==0: base=v;continue
        c=k if len(k)==1 else next((b for a,b in STAT if k.startswith(a)),None)
        if c is None: raise ValueError(x)
        v=v if c=='L' else [y/100 for y in v];o=t.get(c,[0]);n=max(len(o),len(v));t[c]=[(o*n)[j]+(v*n)[j] if len(v)>1 or len(o)>1 else o[0]+v[0] for j in range(n)]
    one=lambda v:[num(y) for y in v];return one(base),{k:(one(v)[0] if len(v)==1 else one(v)) for k,v in t.items()}
hits={(g,s):h for g,s,h in lines('calc-hits.txt')};seen=set()
def label(a,base):
    for v in a['values']:
        if len(base)>1 and [round(x,1) for x in v['byRank']]==[round(x,1) for x in base]:
            w=re.sub(r'(?i)damage','',re.sub(r'([a-z])([A-Z])',r'\1 \2',v['name'])).replace('_',' ').strip();return w.capitalize()
    return ''
def parts(g,a,stance):
    kind={'physical':'P','magical':'M'}[g['basicAttack']];d=flat(a['description']);key=None
    for k in(f"{a['slot']}*{stance}",f"{a['slot']}*") if stance else(str(a['slot']),):
        if (g['name'],k) in hits: key=(g['name'],k);break
    H=[];extra=[]
    if key:
        seen.add(key);h=hits[key]
        for e in re.findall(r'\+([PMT]) (\S+) ([\d.]+~?)',h): extra.append(e)
        H=re.sub(r'\+[PMT] \S+ [\d.]+~?','',h).split()
    ms=list(DMG.finditer(d));out=[]
    if key and len(H)!=len(ms): say.append(f"calc-hits.txt: {g['name']} {key[1]} has {len(H)} hits, but {len(ms)} damage numbers were found: {[m[1] for m in ms]}");H=[]
    for i,m in enumerate(ms):
        h=H[i] if H else None
        if h=='x' or (h is None and (re.fullmatch(r'[\d.]+%?',m[1]))): continue
        if h is None:
            e=re.match(r'[^.]{0,12}every ([\d.]+)s (?:for|over) ([\d.]+)s',d[m.end():]);h=str(round(float(e[2])/float(e[1]))) if e else '1'
        try: b,t=total(m[1])
        except ValueError as x: say.append(f"{g['name']} {a['name']}: could not read {x}");continue
        w=m[2].lower();y='T' if 'true' in w else 'P' if 'physical' in w else 'M' if 'magic' in w else kind
        out.append([y,b,t,num(float(h.rstrip('~'))),int('~' in h),label(a,b)])
    for y,s,h in extra: b,t=total(re.sub(r'%([A-Z])',r'% \1',s));out.append([y,b,t,num(float(h.rstrip('~'))),int('~' in h),'Extra'])
    if len(out)<2:
        for o in out:o[5]=''
    return out
gods={}
for g in G:
    s={b['stat']:b['points'] for b in g['baseStats']};B=[num(s[k][i][1]) for k in('health','physicalProtection','magicalProtection','attackDamage','mana') for i in(0,-1)]
    ab=[[a['slot'],a['name'],'',parts(g,a,'')] for a in g['abilities'] if a['slot']]+[[a['slot'],a['name'],a['stance'],parts(g,a,a['stance'])] for a in g['alternateAbilities']]
    ab=[a for a in ab if a[3]];tot={k:sum((max(v) if isinstance(v,list) else v)*p[3] for a in ab for p in a[3] for c,v in p[2].items() if c==k) for k in'SI'}
    gods[g['name']]=[g['basicAttack'][0],int(g['range']=='ranged'),'I' if tot['I']>tot['S'] else 'S',B,ab]
for k in hits:
    if k not in seen: say.append(f'calc-hits.txt: {k[0]} {k[1]} matches no ability')
KEY=dict(strength='S',intelligence='I',attackDamage='A',health='H',mana='N',physicalProtection='P',magicalProtection='M',physicalProtectionItem='P',magicalProtectionItem='M',critChance='C',plating='L',dampening='D',echo='E')
fx={}
for n,w,f in lines('calc-items.txt'): fx.setdefault(n,[]).append((w,f))
want={i['name'] for i in L(f'{P}/items.json') if i['cat']!='relic'}|{i['up'] for i in L(f'{P}/items.json') if i['up'] and i['cat']!='relic'};items={}
for i in I:
    n=i['name']
    if n not in want or i['status']!='active': continue
    d=flat(i['description']);s={};e=[]
    for x in i['stats']:
        k='%' if 'Penetration' in x['stat'] and x['unit']=='percent' else 'F' if 'Penetration' in x['stat'] else KEY.get(x['stat'])
        if k: s[k]=s.get(k,0)+x['value']
    m=re.search(r'Adaptive Stat: \+([\d.]+) Strength or \+([\d.]+) Intelligence',d)
    if m: e.append(['adapt',float(m[1]),float(m[2])])
    m=re.search(r'\+([\d.]+)% of all Stats from Items',d)
    if m: e.append(['all',float(m[1])])
    m=re.search(r'Non-Aspect: \+([\d.]+) Strength',d)
    if m: s['S']=float(m[1])
    for w,f in fx.get(n,[]):
        if w=='-': e.append(['skip']);continue
        m=re.search(w.replace('#',r'([\d.]+)'),d,re.I)
        if not m: say.append(f'calc-items.txt: {n} no longer says "{w}". Its text: {d}');e.append(['skip']);continue
        v=lambda x:num(eval(re.sub(r'\$(\d)',lambda q:m[int(q[1])].rstrip('.'),x),{'__builtins__':{}}))
        for c in f.split(';'):
            c=c.split();c=c[1:]+['full'] if c[0]=='full' else c
            if len(c)>1 and c[1] in('P','M','T'):
                t={};b=0
                for x in c[2].split('+'):
                    q=re.fullmatch(r'(.+?)(?:%([A-Z])|(L))?',x);y=v(q[1])
                    if q[2] or q[3]: t[q[2] or 'L']=y if q[3] else y/100
                    else: b+=y
                e.append([c[0],c[1],num(b),{k:round(y,7) for k,y in t.items()}])
            else: e.append([c[0]]+[x if x=='full' else v(x) for x in c[1:]])
    items[n]=[{k:num(v) for k,v in s.items()},e]
for n in fx:
    if n not in items and not any(x['name']==n and x['status']=='active' for x in I): say.append(f'calc-items.txt: {n} is not an item any more')
json.dump(dict(gods=gods,items=items),open(f'{P}/calc.json','w'),separators=(',',':'),ensure_ascii=False)
print('calc.json',len(gods),'gods',sum(len(p[3]) for g in gods.values() for p in g[4]),'damage parts',len(items),'items');[print('needs a line in',x) for x in say]
