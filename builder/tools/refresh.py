# The whole weekly refresh: new stats in, rebuilt page and a new app update out. Nothing is pushed or published; that is the last step, by hand.
# Usage: refresh.py <page dir> <repo dir> <work dir>
import json,os,re,shutil,subprocess,sys,time,urllib.error,urllib.request
P,R,W=map(os.path.abspath,sys.argv[1:4]);A=f'{W}/api';T=f'{P}/tools';os.makedirs(A,exist_ok=True)
B='https://api.smitebrain.com/v1/';ROLES=('solo','jungle','mid','carry','support')
def get(path,name):
    for k in range(4):
        try:
            b=urllib.request.urlopen(urllib.request.Request(B+path,headers={'User-Agent':'build-page/1.0'}),timeout=90).read();json.loads(b)['data'];break
        except Exception as e:
            if k==3: raise SystemExit(f'could not get {name}: {e}')
            time.sleep(5*2**k)
    open(f'{A}/{name}.json','wb').write(b);time.sleep(2.1) # bulk routes allow 30 a minute
for n in('gods','items','patches'): get(n,n)
for r in ROLES: get(f'stats/god-details?rank=obsidian&window=30d&role={r}','d_'+r);get(f'recent-builds?rank=obsidian&window=30d&role={r}','rb_'+r)
# patch by patch win rates for the Patch and Draft tabs. Right after a patch the site answers 503 until they are counted: then none are used, and the tab says so
for r in('all',)+ROLES:
    if os.path.exists(f'{A}/p_{r}.json'): os.remove(f'{A}/p_{r}.json')
try:
    urllib.request.urlopen(urllib.request.Request(B+'stats/patches?rank=obsidian&limit=1',headers={'User-Agent':'build-page/1.0'}),timeout=90).read()
except urllib.error.HTTPError as e:
    if e.code!=503: raise
    print('patch stats are not ready yet, so the Patch tab will say so')
else:
    for r in('all',)+ROLES: get('stats/patches?rank=obsidian&limit=500'+('' if r=='all' else f'&role={r}'),'p_'+r)
L=lambda f:json.load(open(f));old=L(f'{P}/builds.json')
run=lambda *a:subprocess.run([sys.executable,'-I',*a],check=True)
run(f'{T}/build.py',A,f'{T}/raw.json.new');new=L(f'{T}/raw.json.new')
if len(new)<.85*len(old): raise SystemExit(f'stopped: only {len(new)} builds, was {len(old)}. The site is unchanged.')
os.replace(f'{T}/raw.json.new',f'{T}/raw.json')
os.makedirs(f'{W}/ic',exist_ok=True);run(f'{T}/compile.py',A,f'{T}/raw.json',P);run(f'{T}/match.py',A,P);run(f'{T}/gold.py',A,P,f'{W}/ic');run(f'{T}/lanes.py',A,P)
gods=[g['name'] for g in L(f'{A}/gods.json')['data']];slug=lambda n:re.sub(r'[^a-z0-9]+','-',n.lower());art=L(f'{P}/art.json')
need={i['name'] for i in L(f'{P}/items.json')}|{i['up'] for i in L(f'{P}/items.json') if i.get('up')}
if set(art['gods']['names'])!=set(gods) or set(art['items']['names'])!=need:
    for d in('ic','cards','abil'): os.makedirs(f'{W}/{d}',exist_ok=True)
    run(f'{T}/art.py',A,P,f'{W}/ic')
if any(not os.path.exists(f'{P}/cards/{slug(g)}.webp') for g in gods): run(f'{T}/cards.py',A,P,f'{W}/cards')
if any(not os.path.exists(f'{P}/ab/{slug(g)}.webp') for g in gods): run(f'{T}/abil.py',A,P,f'{W}/abil')
run(f'{T}/calc.py',A,P);run(f'{T}/versus.py',A,P)
subprocess.run([sys.executable,f'{T}/pack.py',P],check=True)
# what changed, for the message to people
K=lambda b:(b['god'],b['role']);O={K(b):b for b in old};N={K(b):b for b in L(f'{P}/builds.json')};c=[k for k in N if k in O and {x[0] for x in N[k]['core']}!={x[0] for x in O[k]['core']}] # order alone is not counted: near ties flip between runs
mv=sorted((round(N[k]['wr']-O[k]['wr'],1),k,N[k]['n']) for k in N if k in O and min(N[k]['n'],O[k]['n'])>=300)
print(f'CHANGED ITEMS {len(c)} of {len(N)} builds');print('FELL',mv[:3]);print('ROSE',mv[:-4:-1]);print('NEW',[k for k in N if k not in O],'GONE',[k for k in O if k not in N])
# app update: the version goes up by one, and the files land in the repository ready to commit
F=f'{W}/fonts'
for f in('figtree','marcellus'):
    if not os.path.isdir(f'{F}/{f}'):
        os.makedirs(f'{F}/{f}');u=f'https://registry.npmjs.org/@fontsource/{f}/-/{f}-5.3.1.tgz';open(f'{F}/{f}.tgz','wb').write(urllib.request.urlopen(u,timeout=60).read());subprocess.run(['tar','xzf',f'{F}/{f}.tgz','-C',f'{F}/{f}'],check=True)
v=L(f'{R}/update/latest.json')['version'].split('.');v[2]=str(int(v[2])+1);v=(os.environ.get('VERSION') or '.'.join(v)).split('.');s=L(f'{P}/scope.json')
run(f'{P}/linux/site.py',P,F,f'{W}/site','.'.join(v),os.environ.get('NOTES') or f"Fresh stats up to {s['to']}");run(f'{P}/linux/publish.py',f'{W}/site',R)
same=os.path.realpath(P)==os.path.realpath(f'{R}/builder')
for d in() if same else('tools','linux','cards','ab'): shutil.copytree(f'{P}/{d}',f'{R}/builder/{d}',dirs_exist_ok=True,ignore=shutil.ignore_patterns('index-v*','__pycache__'))
for f in[] if same else os.listdir(P):
    if f.endswith(('.json','.webp','.html')): shutil.copy(f'{P}/{f}',f'{R}/builder')
print('READY',".".join(v))
