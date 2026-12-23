# Opens the built page and tries every build, every swap, three random enemy teams per build, every matchup, a full game of purchases per build and every lane opponent.
# Usage: check.py <page dir> <screenshot dir>   (CHROME can name the browser to use)
import functools,http.server,json,os,sys,threading
from playwright.sync_api import sync_playwright
P,O=map(os.path.abspath,sys.argv[1:3]);os.makedirs(O,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class V(http.server.ThreadingHTTPServer):
    def handle_error(self,*a): pass # the browser drops picture requests when the page moves on
srv=V(('127.0.0.1',0),functools.partial(H,directory=P))
threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_port}/index.html';B=json.load(open(f'{P}/builds.json'))
LIB=r'''
const S=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-'),D=JSON.parse(document.getElementById('data').textContent);
const one=q=>document.querySelector(q),all=q=>[...document.querySelectorAll(q)],bad=[];
const go=async h=>{if(location.hash!=='#'+h){const p=new Promise(r=>addEventListener('hashchange',()=>setTimeout(r,0),{once:true}));location.hash=h;await p}};
const names=()=>all('#strip button').map(q=>q.lastChild.textContent);
const ok=()=>{const n=names();return n.length===8&&new Set(n).size===8&&!/undefined|NaN|null|\{\{/.test(one('main').innerText)&&document.documentElement.scrollWidth<=390&&all('main i.s').every(i=>i.style.backgroundImage!=='none')};
'''
BUILDS=r'''
for(const x of B){const h=S(x.god+' '+x.role);await go(h);
  if(one('#name').textContent!==x.god||!ok())bad.push([h,'base']);
  if(all('#lv li').length!==4||!/^Put a point.*[a-z]\. The order/.test(one('#lv>p').textContent))bad.push([h,'ability order']);
  if(all('#mu li').length!==x.good.length+x.bad.length)bad.push([h,'matchups']); // none are listed when too few games were played
  const n=names().slice(1,7);if(n.join()!==x.core.map(c=>c[0]).join())bad.push([h,'buy order',n]);
  for(let i=0;i<x.swaps.length;i++){one(`[data-s="${i}"]`).click();if(!one('#strip .new')||!ok())bad.push([h,x.swaps[i][0]])}}
return bad'''
TEAMS=r'''
let seed=7;const rnd=k=>(seed=(seed*16807)%2147483647)%k,by={},HE=["Brawler's Beat Stick",'Divine Ruin','Toxic Blade','Stygian Anchor'];
D.builds.forEach(b=>(by[b[2]]??=[]).push(b));
for(const b of D.builds)for(let k=0;k<3;k++){const h=S(D.gods[b[0]]+' '+b[2]);await go(h);one('#clear').click();const t=[];
  for(const r in by){let g;do g=D.gods[by[r][rnd(by[r].length)][0]];while(t.includes(g)||g===D.gods[b[0]]);t.push(g)}
  one('[data-add]').click();for(const g of t)one(`#gods [data-g="${CSS.escape(g)}"]`).click();
  if(rnd(2))one('#foes [data-fed]').click();if(rnd(2)){one('[data-i="1"]').click();one('#have').click()}
  const n=names();if(!ok()||all('#foes [data-fed]').length!==5||n.filter(x=>HE.includes(x)).length>1)bad.push([h,t,n])}
return bad'''
GOLD=r'''
let seed=11;const rnd=k=>(seed=(seed*16807)%2147483647)%k,GP=D.gp,cost=n=>GP.items[n]?.[0]||0,set=v=>{const i=one('#gp-in');i.value=v;i.dispatchEvent(new Event('input'))};
for(const b of D.builds){const h=S(D.gods[b[0]]+' '+b[2]);await go(h);if(!one('#clear').hidden)one('#clear').click();
  const all7=names().slice(0,7),want=all7.reduce((s,n)=>s+cost(n),0);let spent=0,bank=0,k=0;
  for(;k<60&&!/complete\.|^No gold/.test(one('#gp-out').textContent);k++){bank+=rnd(1600)+50;set(bank);const t=one('#gp-out').innerText;if(/undefined|NaN|null|-\d/.test(t)){bad.push([h,'text',t]);break}
    const g=one('#gp-got');if(!g)continue;const was=bank;g.click();bank=+one('#gp-in').value;if(bank<0||bank>=was){bad.push([h,'gold',was,bank]);break}spent+=was-bank;if(all('#gp i.s').some(i=>i.style.backgroundImage==='none')){bad.push([h,'icon']);break}}
  if(k>=60||spent!==want)bad.push([h,'spent',spent,want,k]);one('#clear').click();set('')}
return bad'''
LANES=r'''
for(const b of D.builds){const g=D.gods[b[0]],h=S(g+' '+b[2]);await go(h);const m=one('#ln-more');
  for(const o of D.ln.opp[b[2].toLowerCase()].map(i=>D.gods[i])){if(o===g)continue;m.value=o;m.dispatchEvent(new Event('change'));const x=one('#ln-out'),t=x.innerText;
    if(!t.startsWith(g+' against '+o)||/undefined|NaN|null|\bfalse\b/.test(t)||x.querySelectorAll('li').length<4||document.documentElement.scrollWidth>390||[...x.querySelectorAll('i.s')].some(i=>i.style.backgroundImage==='none'))bad.push([h,o,t.slice(0,200)])}}
return bad'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME'));err=[]
    def page(w,h,at='',dark=False):
        g=b.new_page(viewport={'width':w,'height':h},color_scheme='dark' if dark else 'light')
        g.on('pageerror',lambda x:err.append(str(x)));g.on('response',lambda r:r.status>=400 and err.append(r.url))
        g.goto(U+at);g.wait_for_timeout(900);return g
    page(1280,900,'#zeus-mid').screenshot(path=f'{O}/desktop.jpg',type='jpeg',full_page=True)
    m=page(390,844,'#hercules-solo',True);m.screenshot(path=f'{O}/phone.jpg',type='jpeg',full_page=True)
    bad=m.evaluate('async B=>{'+LIB+BUILDS+'}',B);team=m.evaluate('async()=>{'+LIB+TEAMS+'}');buy=m.evaluate('async()=>{'+LIB+GOLD+'}');lane=m.evaluate('async()=>{'+LIB+LANES+'}');b.close()
srv.shutdown()
print('page errors',err[:5],'| builds',len(B),'bad',len(bad),bad[:5],'| teams',3*len(B),'bad',len(team),team[:3],'| gold bad',len(buy),buy[:3],'| lanes bad',len(lane),lane[:3])
sys.exit(bool(err or bad or team or buy or lane))
