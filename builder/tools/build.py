# Picks builds from smitebrain API downloads. Usage: build.py <api dir> <out.json>
import json,collections,itertools,re,math,sys
D,OUT=sys.argv[1],sys.argv[2]
L=lambda n:json.load(open(f'{D}/{n}'))
I={i['id']:i for i in L('items.json')['data']}
G={g['id']:g for g in L('gods.json')['data']}
ROLES='solo jungle mid carry support'.split(); MIN=100
desc=lambda k:I[k].get('description') or ''
HEAL=lambda k:bool(re.search(r'Healing Reduction for|Healing Reduction\n|Apply \d+% Healing Reduction',desc(k)))
SHAT=lambda k:'Shattering' in desc(k)
def prot(k):
    p=m=0
    for s in I[k]['stats']:
        if s['stat'].startswith('physicalProt'):p+=s['value']
        if s['stat'].startswith('magicalProt'):m+=s['value']
    return p,m
data={r:{x['god']:x for x in L(f'd_{r}.json')['data']} for r in ROLES}
rec={r:{x['god']:x['builds'] for x in L(f'rb_{r}.json')['data']} for r in ROLES}
def eq(b,s): return [e for e in b['equipment'] if e['slot']==s and e['item']]
# Inventory slots fill in the order items are bought: in 99% of cases a half-built item sits after every finished one. So for each
# pair of items we count which one comes first, for this god and role, then this role, then everyone (tested: right for 81% of pairs).
cg,cr,ca=collections.Counter(),collections.Counter(),collections.Counter()
for r_ in ROLES:
    for g_,bs_ in rec[r_].items():
        for b_ in bs_:
            c_=[k for _,k in sorted((e['position'],e['item']) for e in eq(b_,'core') if e['position'] and e.get('tier')==3)]
            for p_ in itertools.combinations(c_,2): cg[g_,r_,p_]+=1;cr[r_,p_]+=1;ca[p_]+=1
def first(g,r,a,b):
    p=(ca[a,b]+2)/(ca[a,b]+ca[b,a]+4);p=(cr[r,(a,b)]+8*p)/(cr[r,(a,b)]+cr[r,(b,a)]+8)
    return (cg[g,r,(a,b)]+6*p)/(cg[g,r,(a,b)]+cg[g,r,(b,a)]+6)
def buy_order(g,r,s):
    return list(max(itertools.permutations(s),key=lambda q:sum(math.log(first(g,r,a,b)) for a,b in itertools.combinations(q,2))))
out=[]
for r in ROLES:
    eff=collections.defaultdict(lambda:[0,0.]); pos=collections.defaultdict(list)
    for g,x in data[r].items():
        if not x['games']: continue
        for kind in('core','starters','relics','curios'):
            for q in x[kind]:
                a=eff[q['item']];a[0]+=q['games'];a[1]+=q['wins']-q['games']*x['winRate']
    for bs in rec[r].values():
        for b in bs:
            for e in eq(b,'core'):
                if e['position']: pos[e['item']].append(e['position'])
    mp={k:sum(v)/len(v) for k,v in pos.items() if len(v)>=10}
    # late items look better because winners afford them: remove the linear trend over position
    pts=[(mp[k],eff[k][1]/eff[k][0],eff[k][0]) for k in mp if eff[k][0]>=200 and I[k].get('tier')==3]
    W=sum(p[2] for p in pts);mx=sum(p[0]*p[2] for p in pts)/W;my=sum(p[1]*p[2] for p in pts)/W
    sl=sum(p[2]*(p[0]-mx)*(p[1]-my) for p in pts)/sum(p[2]*(p[0]-mx)**2 for p in pts)
    trend=lambda k:my+sl*(mp.get(k,mx)-mx)
    main={}
    for g in G:
        n={q:data[q].get(g,{}).get('games',0) for q in ROLES}; main[g]=max(n,key=n.get)
    for g,x in data[r].items():
        n=x['games']
        if n<MIN and not(main[g]==r and n>=20): continue
        w=x['winRate']
        def sc(q,k=150,t=True):
            pw=6 if t else 2.5 # starters and relics are single picks, so results count for more
            e=eff[q['item']];pr=e[1]/e[0] if e[0] else 0
            d=(q['wins']-q['games']*w+k*pr)/(q['games']+k)-(trend(q['item']) if t else 0)
            return 100*d+pw*math.log(max(q['useRate'],.001))
        T=lambda q:[I[q['item']]['name'],round(q['winRate']*100,1),q['games']]
        st=sorted(x['starters'],key=lambda q:-sc(q,t=False)); st=[q for q in st if q['useRate']>=.08] or st
        rl=[q for q in sorted(x['relics'],key=lambda q:-sc(q,t=False)) if q['useRate']>=.08]
        cu=[q for q in sorted(x['curios'],key=lambda q:-sc(q,t=False)) if q['useRate']>=.05][:1]
        cand=[q for q in x['core'] if I[q['item']].get('tier')==3 and I[q['item']]['status']=='active' and I[q['item']]['type'] in('item','relic') and q['games']>=max(10,.1*n)]
        up=lambda k:I[k].get('upgradeOf')
        cand=[q for q in cand if not up(q['item']) or up(q['item'])==rl[0]['item']]
        S={q['item']:sc(q) for q in cand};Q={q['item']:q for q in cand}
        bs=[{e['item'] for e in eq(b,'core')} for b in rec[r].get(g,[])];N=len(bs) or 1
        c1=collections.Counter(k for b in bs for k in b)
        def lift(a,b): 
            o=sum(a in s and b in s for s in bs);e=c1[a]*c1[b]/N
            return math.log((o+1)/(e+1))
        sel=[]
        def ok(k,cur): return not(HEAL(k) and any(map(HEAL,cur))) and not(SHAT(k) and any(map(SHAT,cur))) and not(up(k) and any(map(up,cur)))
        def val(k,cur): return S[k]+2*sum(lift(k,j) for j in cur)/max(1,len(cur))*min(2,len(cur))
        while len(sel)<6:
            p=[k for k in S if k not in sel and ok(k,sel)]
            if not p: break
            sel.append(max(p,key=lambda k:val(k,sel)))
        # tanks need both protections
        if sum(1 for k in sel if sum(prot(k))>=30)>=3:
            P=[sum(prot(k)[i] for k in sel) for i in(0,1)]
            for i in(0,1):
                if P[i]<.45*P[1-i]:
                    c=[k for k in S if k not in sel and prot(k)[i]>=30 and ok(k,sel)]
                    v=[k for k in sel if prot(k)[1-i]>=30 and prot(k)[i]==0]
                    if c and v: sel[sel.index(min(v,key=S.get))]=max(c,key=S.get)
        gp=collections.defaultdict(list)
        for b in rec[r].get(g,[]):
            for e in eq(b,'core'):
                if e['position']: gp[e['item']].append(e['position'])
        P=lambda k:(sum(gp[k])+8*mp.get(k,3.5))/(len(gp[k])+8)
        sel=buy_order(g,r,sel)
        rest=sorted((k for k in S if k not in sel),key=S.get,reverse=True)
        weak=lambda f=lambda k:True:min((k for k in sel[1:] if f(k)),key=S.get,default=None)
        sw=[]; nm=lambda k:I[k]['name']
        def stat(q): return f"{q['winRate']*100:.1f}% of {q['games']:,} games"
        ah=next((k for k in sel if HEAL(k)),None)
        if ah:
            if sel.index(ah)>1: sw.append(['heal',nm(ah),None,sel.index(ah)+1])
        else:
            c=[q for q in x['core'] if I[q['item']].get('tier')==3 and HEAL(q['item']) and up(q['item']) in(None,rl[0]['item']) and q['games']>=max(5,.01*n)]
            if c:
                q=max(c,key=lambda q:q['games']);tank=sum(prot(q['item']))>=30
                o=weak(lambda k:(sum(prot(k))>=30)==tank) or weak(); sw.append(['heal',nm(q['item']),nm(o),stat(q)])
        dmg=sum(1 for k in sel if sum(prot(k))<30)>=4
        if dmg:
            sh=next((k for k in sel if SHAT(k)),None)
            if sh:
                if sel.index(sh)>2: sw.append(['pen',nm(sh),None,sel.index(sh)+1])
            else:
                c=[q for q in x['core'] if SHAT(q['item']) and q['games']>=max(5,.02*n)]
                if c: q=max(c,key=lambda q:q['games']);sw.append(['pen',nm(q['item']),nm(sel[-1] if sel[-1]!=ah else sel[-2]),stat(q)])
            c=[q for q in x['core'] if I[q['item']].get('tier')==3 and I[q['item']]['status']=='active' and I[q['item']]['type']=='item' and not up(q['item']) and sum(prot(q['item']))>=30 and q['item'] not in sel and q['games']>=max(8,.02*n)]
            if c: q=max(c,key=lambda q:q['games']);p,m=prot(q['item']);sw.append(['dive',nm(q['item']),nm(sel[-1] if sel[-1]!=ah else sel[-2]),stat(q),'both' if p and m else 'phys' if p else 'mag'])
        else:
            ph=[k for k in sel if prot(k)[0]>=30 and prot(k)[1]<prot(k)[0]/2]; mg=[k for k in sel if prot(k)[1]>=30 and prot(k)[0]<prot(k)[1]/2]
            if ph and mg:
                a,b=(ph[0],mg[0]) if sel.index(ph[0])<sel.index(mg[0]) else (mg[0],ph[0])
                sw.append(['lane',nm(b),nm(a),'mag' if b==mg[0] else 'phys'])
        if len(rl)>1: sw.append(['relic',nm(rl[1]['item']),nm(rl[0]['item']),stat(rl[1])])
        used=set(sel)
        names={s_[1] for s_ in sw}
        c=[q for q in x['core'] if I[q['item']].get('tier')==3 and I[q['item']]['status']=='active' and I[q['item']]['type']=='item' and not up(q['item']) and q['item'] not in used and nm(q['item']) not in names and q['games']>=max(40,.04*n) and q['winRateLowerBound']>w]
        if c:
            q=max(c,key=lambda q:(q['wins']-q['games']*w)/(q['games']+100)-trend(q['item'])); sw.append(['try',nm(q['item']),nm(weak()),stat(q)])
        ma=[(((m['wins']-m['games']*w)/(m['games']+100)),m) for m in x['matchups'] if m['games']>=40]
        ma.sort(key=lambda t:t[0])
        M=lambda l:[[G[m['opponent']]['name'],round(m['winRate']*100,1),m['games']] for _,m in l]
        asp=[a for a in x['aspects'] if a['aspect'] and a['useRate']>=.2]
        out.append(dict(god=G[g]['name'],pantheon=G[g]['pantheon'],role=r.capitalize(),wr=round(w*100,1),n=n,lb=round(x['winRateLowerBound']*100,1),
          starter=[I[st[0]['item']]['name'],I[st[0]['upgradesTo']]['name'] if st[0].get('upgradesTo') else None]+T(st[0])[1:],
          alt=T(st[1]) if len(st)>1 else None,relic=T(rl[0]),curio=T(cu[0]) if cu else None,
          core=[T(Q[k])+[round(Q[k]['useRate']*100)] for k in sel],before=[round(first(g,r,a,b)*100) for a,b in zip(sel,sel[1:])],swaps=sw,
          bad=M([t for t in ma if t[0]<0][:3]),good=M([t for t in reversed(ma) if t[0]>0][:3]),
          aspect=[I[asp[0]['aspect']]['name'],round(asp[0]['useRate']*100),round(asp[0]['winRate']*100,1),asp[0]['games']] if asp else None))
out.sort(key=lambda b:(b['god'],-b['n']))
json.dump(out,open(OUT,'w'))
