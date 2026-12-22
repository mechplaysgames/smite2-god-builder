# Writes match.json, what the "Your match" panel needs. Usage: match.py <api dir> <page dir>
# gods: {name: [damage p/m, healing 0-2, tank 0/1, hard crowd control 0-2, dives 0/1, main role, ranged 0/1, key abilities by kind]}
# opts: per build (same order as builds.json), the item options that answer an enemy team, each [name, win %, games]
import json,re,sys
D,P=sys.argv[1:3];J=lambda f:json.load(open(f))
A=J(f'{D}/gods.json')['data'];I={i['id']:i for i in J(f'{D}/items.json')['data']};B=J(f'{P}/builds.json')
R={r:{x['god']:x for x in J(f'{D}/d_{r}.json')['data']} for r in('solo','jungle','mid','carry','support')};ID={g['name']:g['id'] for g in A}
CC=r'\b(Stun(s|ned|ning)?|Root(s|ed|ing)?|Knock(s|ed|ing)? (Up|\w+ Up)|Pull(s|ed|ing)?|Taunt(s|ed|ing)?|Fear(s|ed|ing)?|Mesmeri[sz]\w+|Silenc\w+|Polymorph\w*|Banish\w*|Trembl\w+|Grab(s|bed)?)\b'
EFF='Stun|Root|Knockup|Pull|Taunt|Fear|Mezmerize|Silence|Sleep|Polymorph|Tremble|Banish|Grab'
KIT={l.split('|')[0]:dict(x.split('=',1) for x in l.rstrip('\n').split('|')[1:]) for l in open(re.sub(r'[^/]*$','',__file__)+'kits.txt') if l[0]!='#'} # key abilities, checked against the API text
def traits(g):
    ab=g['abilities']+g['alternateAbilities'];txt=lambda a:[s for s in re.split(r'(?<=[.•\n])',(a['description'] or ''))]
    d=' '.join((a['description'] or '')+(a['effect'] or '') for a in ab);dmg='m' if d.count('Magical Damage')>d.count('Physical Damage') else 'p'
    cc=sum(bool(re.search(EFF,a['effect'] or '') or any(re.search(CC,s) and not re.search(r'[Ii]mmun|[Cc]leans|resist|you are|yourself',s) for s in txt(a))) for a in ab[:6])
    heal=0
    for a in ab:
        if a['effect']=='Heal' : heal=max(heal,1)
        for s in txt(a):
            if re.search(r'\bHeal(s|ing|ed)?\b|Lifesteal|restores? [\d/]+[^.]*Health',s) and not re.search(r'[Rr]educ|Prevention|cannot|Anti',s): heal=max(heal,2 if re.search(r'\ball(y|ied|ies)\b|Soul Mate',s) else 1)
    n={r:R[r].get(g['id'],{}).get('games',0) for r in R};r=max(n,key=n.get);v=R[r][g['id']]['averages'];c=set(g['classes'] or [])
    return [dmg,heal,int(v['damageMitigated']>=.98*v['damageTaken']),min(cc,3),int(r=='jungle' or bool(c&{'assassin'}) ),r.capitalize(),int(g['range']=='ranged'),KIT.get(g['name'],{})]
def stat(i,s): return next((x['value'] for x in I[i]['stats'] if x['stat'].startswith(s)),0)
prot=lambda i:(stat(i,'physicalProt'),stat(i,'magicalProt'))
SW={(b['god'],s[0]):s for b in B for s in b['swaps']}
heal={s[1] for b in B for s in b['swaps'] if s[0]=='heal'}-{'Sundering Echo'};pen={s[1] for b in B for s in b['swaps'] if s[0]=='pen'}
out=[]
for b in B:
    x=R[b['role'].lower()][ID[b['god']]];n=x['games'];core=[q for q in x['core'] if I[q['item']].get('tier')==3 and I[q['item']]['status']=='active' and I[q['item']]['type']=='item' and not I[q['item']].get('upgradeOf')]
    core.sort(key=lambda q:-q['games']);T=lambda q:[I[q['item']]['name'],round(q['winRate']*100,1),q['games']]
    ok=[q for q in core if q['games']>=max(5,.01*n)];nm=lambda q:I[q['item']]['name']
    ph=[T(q) for q in ok if prot(q['item'])[0]>=30 or min(prot(q['item']))>=20];mg=[T(q) for q in ok if prot(q['item'])[1]>=30 or min(prot(q['item']))>=20]
    tank=sum(1 for c in b['core'] for q in x['core'] if nm(q)==c[0] and sum(prot(q['item']))>=30)
    hl=[T(q) for q in ok if nm(q) in heal];hl.sort(key=lambda h:next((sum(prot(q['item']))>=30)!=(tank>=3) for q in ok if nm(q)==h[0]))
    out.append(dict(p=ph[:3],m=mg[:3],h=hl[:2],s=[T(q) for q in ok if nm(q) in pen][:1],r=[[I[q['item']]['name'],round(q['winRate']*100,1),q['games']] for q in x['relics'] if I[q['item']]['name'] in('Purification Beads','Aegis of Acceleration') and q['games']>=5],t=int(tank>=3)))
# which ability to level first: tools/order.txt, or for a new god the biggest gain in damage per second
ORD=dict(l.split('|') for l in open(re.sub(r'[^/]*$','',__file__)+'order.txt').read().split('\n') if l and l[0]!='#')
def level(g):
    ab={a['slot']:a for a in g['abilities'] if a['slot'] in(1,2,3)};ab[4]=next(a for a in g['abilities'] if a['slot']==4);n=lambda x:f'{x:g}'
    def gain(a,w): return max(((x['byRank'][-1]-x['byRank'][0],x['name']) for x in a['values'] if len(x['byRank'])>1 and re.search(w,x['name'],re.I)),default=(0,''))
    def dps(k):
        c=ab[k]['cooldown'] or [10];return max((x['byRank'][-1]/c[-1]-x['byRank'][0]/c[0] for x in ab[k]['values'] if len(x['byRank'])>1 and re.search('damage',x['name'],re.I)),default=0)
    if g['name'] not in ORD: print('needs a line in order.txt:',g['name'])
    if g['name'] not in KIT: print('needs a line in kits.txt:',g['name'])
    o=ORD.get(g['name']) or ''.join(map(str,sorted((1,2,3),key=dps,reverse=True)));a=ab[int(o[0])];c=a['cooldown'] or [0];d=gain(a,'damage')[0];h=gain(a,'heal|shield')[0]
    L=[f'adds {n(d)} damage'+(' per hit' if d<65 else '')] if d else []
    if h: L.append(f'adds {n(h)} to its healing or shield' if not d else f'{n(h)} to its healing or shield')
    if c[-1]<c[0]: L.append(f'cuts the cooldown from {n(c[0])} to {n(c[-1])} seconds')
    t=' and '.join(L) if len(L)<3 else ', '.join(L[:-1])+' and '+L[-1]
    return [[ab[k]['name'] for k in(1,2,3,4)],o,f"Maxing {a['name']} {t}." if t else f"{a['name']} gets stronger bonuses with each rank."]
known={i['name'] for i in J(f'{P}/items.json')};miss={o[0] for x in out for k in'pmhsr' for o in x[k]}-known;print('needs a line in why.txt:',miss)
json.dump({'gods':{g['name']:traits(g) for g in A},'level':{g['name']:level(g) for g in A},'opts':out},open(f'{P}/match.json','w'),ensure_ascii=False,separators=(',',':'))
