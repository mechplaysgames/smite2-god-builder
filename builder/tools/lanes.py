# Writes lanes.json, what the lane plan needs. Usage: lanes.py <api dir> <page dir>. Run it after match.py. It needs no extra API calls.
# opp: per role, the gods you can meet there, most played first. The duo lane (carry and support) has both roles, own role first.
# The record against each enemy isn't here: the page reads it with duel(god, role, enemy), from versus.json.
# start: per build (same order as builds.json), the usual starter and the ones that keep you alive, each [name, win %, games]
# abil: per god, up to 3 abilities to respect, each [slot, name, kinds, what it does to you, cooldown at rank 1, cooldown at max rank]
#   kinds: C hard crowd control, M movement, U ultimate, D the ability to max first (from order.txt), S swaps to other abilities
import json,re,sys
D,P=sys.argv[1:3];J=lambda f:json.load(open(f));HERE=re.sub(r'[^/]*$','',__file__)
A=J(f'{D}/gods.json')['data'];ID={g['id']:g['name'] for g in A};I={i['id']:i for i in J(f'{D}/items.json')['data']};B=J(f'{P}/builds.json');LEVEL=J(f'{P}/match.json')['level']
ROLES=('solo','jungle','mid','carry','support');R={r:{ID[x['god']]:x for x in J(f'{D}/d_{r}.json')['data']} for r in ROLES}
KIT={l.split('|')[0]:dict(x.split('=',1) for x in l.rstrip('\n').split('|')[1:]) for l in open(HERE+'kits.txt') if l[0]!='#'}
def seen(r):
    t=sum(x['games'] for x in R[r].values());return [n for n,x in sorted(R[r].items(),key=lambda q:-q[1]['games']) if x['games']>=.005*t]
own={r:seen(r) for r in ROLES};DUO={'carry':'support','support':'carry'};opp={r:own[r]+[n for n in own.get(DUO.get(r),[]) if n not in own[r]] for r in ROLES}
SAFE={"Death's Toll",'Vampiric Shroud',"Warrior's Axe",'War Flag','Selflessness'} # the page has the reason for each, under the same name
start=[]
for b in B:
    x=R[b['role'].lower()][b['god']]
    start.append([[I[s['item']]['name'],round(s['winRate']*100,1),s['games']] for s in x['starters'] if s['item'] in I and I[s['item']]['name'] in SAFE|{b['starter'][0]} and s['games']>=max(30,.08*x['games'])])
CC=[('stun you','Stun'),('knock you up','Knock\\w* ?Up'),('root you','Root'),('taunt you','Taunt'),('mesmerize you','Me[sz]meri'),('fear you','Fear'),('silence you','Silenc'),('pull you in','Pull'),('make you tremble','Trembl'),('polymorph you','Polymorph'),('grab you','Grab')]
def does(a):
    for t in((a['effect'] or '')+'.',a['description'] or ''):
        for v,w in CC:
            if re.search(r'\b'+w,t,re.I): return v
    return 'hold you in place'
def respect(g):
    F={}
    for a in g['abilities']+g['alternateAbilities']: F.setdefault(a['name'],a)
    k=KIT.get(g['name'],{});ult=next(a for a in g['abilities'] if a['slot']==4);out=[]
    def add(a,kind,verb=''):
        for o in out:
            if o[1]==a['name']:
                o[2]+=kind;o[3]=o[3] or verb;return
        if len(out)<3:
            c=a['cooldown'] or [0];c=c if c[0]>=5 else [0];out.append([a['slot'],a['name'],kind,verb,c[0],c[-1]])
    if k.get('C') in F: add(F[k['C']],'C',does(F[k['C']]))
    if k.get('M') in F: add(F[k['M']],'M')
    add(ult,'S' if (ult['cooldown'] or [0])[0]<5 else 'U')
    lv=LEVEL[g['name']];add(next((a for a in g['abilities'] if a['slot']==int(lv[1][0])),ult),'D')
    return out
json.dump({'opp':opp,'start':start,'abil':{g['name']:respect(g) for g in A}},open(f'{P}/lanes.json','w'),ensure_ascii=False,separators=(',',':'))
print('lanes.json',len(start),'builds',{r:len(l) for r,l in opp.items()})
