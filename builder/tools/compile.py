# Turns raw picks into the page's data. Usage: compile.py <api dir> <raw.json> <out dir>
import datetime,json,sys,os,re
D,R,O=sys.argv[1:4]
F=[i for i in json.load(open(f'{D}/items.json'))['data'] if i['type'] in('item','starter','relic','curio','god-item') and i['status']=='active']
I={i['name']:i for i in F}; o=json.load(open(R))
G={g['name']:g for g in json.load(open(f'{D}/gods.json'))['data']}
W=dict(l.rstrip('\n').split('|') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'why.txt')))
SH={'physicalProtection':'Physical Protection','physicalProtectionItem':'Physical Protection','magicalProtection':'Magical Protection','magicalProtectionItem':'Magical Protection'}
def V(n,s): return next((x['value'] for x in I[n]['stats'] if x['stat'].startswith(s)),0)
def adaptive(n): return 'Adaptive Stat' in (I[n]['description'] or '')
def label(s):
    l=SH.get(s['stat'],s['label'].replace('Max ',''))
    if 'enetration' in s['stat']: l='Penetration'
    return f"{s['value']:g}{'%' if s['unit']=='percent' and l!='Cooldown Rate' else ''} {l}"
def cat(n):
    i=I[n];p,m=V(n,'physicalProt'),V(n,'magicalProt')
    if i['type']=='relic': return 'relic'
    if p>=20 and m>=20: return 'both'
    if p>=30: return 'phys'
    if m>=30: return 'mag'
    if n=='Rod of Tahuti': return 'rod'
    if any('enetration' in s['stat'] and s['value']>=10 for s in i['stats']): return 'pen'
    if V(n,'lifesteal') : return 'hp'
    if V(n,'attack') or V(n,'crit') : return 'str'
    if V(n,'strength'): return 'str'
    if V(n,'intelligence')>=80: return 'rod'
    if V(n,'intelligence'): return 'int'
    if V(n,'echo') : return 'burn'
    if V(n,'mana') and not V(n,'health'): return 'int'
    return 'hp'
plans={('Zeus','Mid'):'Stack Charges with abilities and basic attacks, then detonate them. Every item makes that burst bigger or brings it back sooner.',
('Zeus','Solo'):'A tougher Zeus who wins long trades. You give up burst to stay in the fight and keep casting.',
('Hercules','Solo'):'Take hits, heal through them with Mitigate Wounds, and use Driving Strike and Earthbreaker to hold enemies in place.'}
def arch(b):
    c=[x[0] for x in b['core']]; tank=sum(1 for n in c if V(n,'physicalProt')+V(n,'magicalProt')>=30 or V(n,'health')>=300)
    atk=sum(1 for n in c if V(n,'attack') or V(n,'crit')); s=sum(1 for n in c if V(n,'strength')); it=sum(1 for n in c if V(n,'intelligence'))
    if tank>=5: return 'This build is about staying alive at the front and controlling the fight.'
    if tank>=3: return 'This build mixes damage with protections, so you can trade and stay in.'
    if atk>=3: return 'This build is about basic attacks, with '+('some protection to stay alive.' if tank else 'attack speed and damage on every hit.')
    if it>s: return 'This build is about ability damage'+(', with one or two tougher items.' if tank else ' from Intelligence.')
    return 'This build is about ability damage'+(', with one or two tougher items.' if tank else ' from Strength.')
REL={'Shell of Rebuke':2500,'Sundering Echo':2500,'Time-lock Aegis':2500,'Blinking Abyss':2600} # wiki prices, the API has none
KEEP=['Nene Kappa','Paolao','Mjolnir','Omi mana']

used=set()
out=[]
for b in o:
    t=G[b['god']]['summary'].strip().rstrip('.'); t=t.replace('Abilties','abilities').replace('Flings Backs','flings back'); t=t[0].upper()+t[1:].lower()
    t=re.sub(r'(?<=\. )[a-z]',lambda m:m[0].upper(),t)
    for w in KEEP: t=t.replace(w.lower(),w)
    b['plan']=plans.get((b['god'],b['role'])) or arch(b); b['tag']=t
    used|={x[0] for x in b['core']}|{b['starter'][0],b['relic'][0]}|{x[1] for x in b['swaps']}
    out.append(b)
def why(n): # a new item has no line yet: use the start of its own description until someone writes one
    if n in W: return W[n]
    print('needs a line in why.txt:',n);t=' '.join((I[n]['description'] or '').split());return (t[:140].rsplit(' ',1)[0]+'...' if len(t)>140 else t) or 'New item.'
used|={n for n in W if n in I} # the match panel can suggest any item described in why.txt
items=[dict(name=n,cat=cat(n),cost=I[n]['cost'] or REL.get(n),stats=', '.join(label(s) for s in I[n]['stats']),adapt=adaptive(n),why=why(n),up=next((I_['name'] for I_ in F if I_['upgradeOf']==I[n]['id'] and I[n]['type']=='starter'),None)) for n in sorted(used)]
for n,l in(('items.json',items),('builds.json',out)):
    open(f'{O}/{n}','w').write('[\n'+',\n'.join(json.dumps(x,separators=(',',':'),ensure_ascii=False) for x in l)+'\n]\n')
m=json.load(open(f'{D}/d_mid.json'))['meta']['scope'];day=lambda s:(lambda d:f"{d.day} {d.strftime('%B %Y')}")(datetime.date.fromisoformat(s[:10]))
pt={p['id']:p for p in json.load(open(f'{D}/patches.json'))['data']};ids=m['window']['patches'];num=lambda i:i.replace('ob','')
json.dump({'from':day(m['window']['startsAt']),'to':day(m['window']['endsAt']),'patches':', '.join(map(num,ids[:-1]))+' and '+num(ids[-1]) if len(ids)>1 else num(ids[0]),'latest':num(ids[-1]),'latestDay':day(pt[ids[-1]]['startsAt'])},open(f'{O}/scope.json','w'))
print(len(items),len(out))
