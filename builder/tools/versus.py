# Writes versus.json: every matchup record, how strong each god is as an enemy, and what moved since the last patch.
# Usage: versus.py <api dir> <page dir>   (reads d_<role>.json, gods.json, patches.json and p_all.json, p_<role>.json)
# pairs: one string per build (same order as builds.json), one record per god (same order as art.json). '~' is under MIN games,
#   otherwise 3 characters in base 88 hold games*(games+1)/2+wins, so both numbers are exact.
# foe: per god, how many win points in 1000 an average opponent gains (+) or loses (-) against it. seen: games in 1000 with it on the enemy team.
# avg: win % per role. patch: {from,to,start,end,rows:{All,Solo,...:[[god, games before, wins before, games now, wins now, pick % before, pick % now]]}}
import datetime,json,os,sys
D,P=sys.argv[1:3];J=lambda f:json.load(open(f));MIN=20
AB=''.join(c for c in map(chr,range(33,126)) if c not in '"\\<&>');AB=AB[:88];assert len(AB)==88
G=J(f'{P}/art.json')['gods']['names'];ID={g['id']:g['name'] for g in J(f'{D}/gods.json')['data']};AT={i:G.index(n) for i,n in ID.items()}
ROLES='solo jungle mid carry support'.split();S={r:J(f'{D}/d_{r}.json') for r in ROLES};R={r:{ID[x['god']]:x for x in S[r]['data']} for r in ROLES}
def enc(n,w):
    if n<MIN: return '~'
    if n>1160: w=round(w*1160/n);n=1160 # the most that fits; the win rate stays the same
    v=n*(n+1)//2+w;return AB[v//7744]+AB[v//88%88]+AB[v%88]
pairs=[];gain=[0]*len(G);met=[0]*len(G);total=0
for b in J(f'{P}/builds.json'):
    x=R[b['role'].lower()][b['god']];q=x['wins']/x['games'];row=['~']*len(G);total+=x['games']
    for m in x['matchups']:
        k=AT[m['opponent']];row[k]=enc(m['games'],m['wins']);gain[k]+=m['wins']-m['games']*q;met[k]+=m['games']
    pairs.append(''.join(row))
day=lambda s:(lambda d:f"{d.day} {d.strftime('%B')}")(datetime.date.fromisoformat(s[:10]))
name={p['id']:p['id'].replace('ob','') for p in J(f'{D}/patches.json')['data']};rows={};o=None
for r in('all',*ROLES) if os.path.exists(f'{D}/p_all.json') else(): # leave the p_ files out while a new patch has no stats (the API answers 503)
    p=J(f'{D}/p_{r}.json');rows[r.capitalize()]=[[AT[x['god']],x['previous']['games'],x['previous']['wins'],x['current']['games'],x['current']['wins'],round(x['previous']['pickRate']*100,1),round(x['current']['pickRate']*100,1)] for x in p['data']]
    if r=='all': s=p['meta']['scope'];w=s['window'];o=s.get('previousWindow')
patch={'from':name[o['patch']],'to':name[w['patch']],'start':day(w['startsAt']),'end':day(w['endsAt']),'rows':rows} if o else None # no stats for the last patch yet: the page says so
out=dict(pairs=pairs,foe=[round(1000*g/(n+300)) for g,n in zip(gain,met)],seen=[round(1000*n/total) for n in met],avg={r.capitalize():round(S[r]['meta']['sample']['winRate']*100,1) for r in ROLES},patch=patch)
t=json.dumps(out,separators=(',',':'));open(f'{P}/versus.json','w').write(t);print('versus.json',len(t)//1000,'KB,',sum(len(p.replace('~',''))//3 for p in pairs),'records')
