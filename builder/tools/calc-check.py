# Checks the damage calculator: sums worked out by hand, then every build in both directions, for errors, odd numbers and sideways scrolling.
# Usage: calc-check.py <page dir> <screenshot dir>   (CHROME can name the browser to use)
import functools,http.server,json,os,sys,threading
from playwright.sync_api import sync_playwright
P,O=map(os.path.abspath,sys.argv[1:3]);os.makedirs(O,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_GET(self):
        if self.path.split('?')[0]!='/index.html': return super().do_GET()
        b=open(f'{P}/index.html').read().replace('\n// draw at once;','\nwindow.DC=DC;\n// draw at once;',1).encode();self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
class V(http.server.ThreadingHTTPServer):
    def handle_error(self,*a): pass
srv=V(('127.0.0.1',0),functools.partial(H,directory=P));threading.Thread(target=srv.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{srv.server_port}/index.html'
MATH=r'''()=>{const out=[],near=(n,a,b)=>{if(Math.abs(a-b)>.01*Math.max(1,Math.abs(b))||a!==a)out.push([n,a,b])};const D=DC.data(),z=(g,l,i)=>DC.stats(g,l,i);
const lin=(g,k,l)=>D.gods[g][3][2*k]+(D.gods[g][3][2*k+1]-D.gods[g][3][2*k])*(l-1)/19,sh=x=>100/(100+x);
const Z=z('Zeus',20,[]),T=z('Ymir',20,[]);near('level 20 health',T.hp,D.gods.Ymir[3][1]);
near('no items: Zeus 1',DC.run(Z,T,[0]).dealt,250*sh(T.M)); // rank 5 Chain Lightning, no Intelligence
near('attack',DC.run(Z,T,['a']).dealt,lin('Zeus',3,20)*sh(T.M));
const S=z('Zeus',20,['Spear of Desolation']),i=S.I;near('Intelligence',i,75);near('flat penetration',DC.run(S,T,[0]).dealt,(250+.6*75)*sh(T.M-10));
const O=z('Zeus',20,['Obsidian Shard']);near('Shattering on the first ability only',DC.run(O,T,[0,1]).dealt,(250+42)*sh(T.M*.6)+(270+.75*70)*sh(T.M*.8));
const R=z('Zeus',20,['Rod of Tahuti']);near('Tahuti',R.I,85*1.25);
const E=z('Hercules',20,['The Crusher']),h=z('Zeus',20,[]);near('Crusher',DC.run(E,h,[0]).dealt,(360+.85*55+.35*55)*sh(h.P-10));
const C=z('Hou Yi',20,['Deathbringer']);near('average critical hit',DC.run(C,h,['a']).dealt,(lin('Hou Yi',3,20)+45)*(1+.2*1)*sh(h.P));
const N=z('Hercules',20,['Damaru']);near('adaptive',N.S,40);near('echo',DC.run(N,h,[0]).dealt,(360+.85*40)*sh(h.P)*(1+.2*.15));
const L=z('Zeus',20,['Alchemist Coat']);near('dampening',DC.run(E,L,[0]).dealt,((360+.85*55)*.85+.35*55)*sh(L.P-10));
const X=z('Hou Yi',20,['The Executioner']);near('shred builds up',DC.run(X,h,['a','a']).dealt,(lin('Hou Yi',3,20)+30)*(sh(h.P)+sh(h.P*.93)));
const r=JSON.stringify;for(const[l,w]of[[1,1],[2,2],[3,3],[20,20]])near('points at '+l,DC.ranks('Zeus',l).reduce((a,b)=>a+b),w);if(DC.ranks('Zeus',4)[4])out.push('ultimate too early');
for(const g in D.gods)for(let l=1;l<=20;l++){const k=DC.ranks(g,l);if(k.some(x=>x>5)||k.reduce((a,b)=>a+b)!==l)out.push([g,l,r(k)])}return out}'''
ALL=r'''async([from,step,lv])=>{const D=JSON.parse(document.getElementById('data').textContent),q=s=>document.querySelector(s),bad=[],S=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-'),top=[];let t=0;q('#dc').open=true;await new Promise(r=>setTimeout(r,50));
for(const k of['ml','tl'])for(let i=0;i<Math.abs(lv-12);i++)q(`[data-dc="${k}${lv<12?'-':'+'}"]`).click();
for(const b of D.builds.filter((_,i)=>i%step===from)){const h=S(D.gods[b[0]]+' '+b[2]);if(location.hash!=='#'+h){const p=new Promise(r=>addEventListener('hashchange',()=>setTimeout(r,0),{once:true}));location.hash=h;await p}
for(const w of['they','you']){const t0=performance.now();q(`[data-dc="${w}"]`).click();t=Math.max(t,performance.now()-t0);const x=q('#dc-in').innerText,m=/([\d,]+) damage against ([\d,]+) health/.exec(x);
if(!m||/NaN|undefined|null|Infinity|\{\{/.test(x)||document.documentElement.scrollWidth>390)bad.push([h,w,x.slice(0,160)]);else top.push([+m[1].replace(',',''),h,w,q('#dc-foe').value])}}
top.sort((a,b)=>b[0]-a[0]);return{bad,t,n:top.length,high:top.slice(0,6),low:top.slice(-6)}}'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME'));err=[]
    def page(w,h,at,dark=False):
        g=b.new_page(viewport={'width':w,'height':h},color_scheme='dark' if dark else 'light');g.on('pageerror',lambda x:err.append(str(x)));g.goto(U+at);g.wait_for_timeout(500);return g
    m=page(390,844,'#zeus-mid',True);math=m.evaluate(MATH);rs=[page(390,844,'#zeus-mid').evaluate(ALL,[i,3,lv]) for i,lv in enumerate((1,12,20))];r=dict(bad=[x for q in rs for x in q['bad']],n=sum(q['n'] for q in rs))
    for lv,q in zip((1,12,20),rs): print('level',lv,'most',json.dumps(q['high'][:3]),'least',json.dumps(q['low'][-3:]),'slowest draw ms',round(q['t']))
    for n,w,at,dark in(('calc-desktop',1280,'#zeus-mid',False),('calc-phone',390,'#hercules-solo',True)):
        g=page(w,900,at,dark);g.evaluate("document.getElementById('dc').open=true");g.wait_for_timeout(500);g.locator('#dc').screenshot(path=f'{O}/{n}.jpg',type='jpeg')
    b.close()
srv.shutdown();print('math',math or 'ok','| page errors',err[:5],'| views',r['n'],'bad',len(r['bad']),r['bad'][:4]);sys.exit(bool(math or err or r['bad']))
