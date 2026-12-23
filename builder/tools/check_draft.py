# Opens the built page at phone width and tries the Draft, My gods and Patch tabs: every role, every god, 40 random enemy teams.
# Usage: check_draft.py <page dir>   (CHROME can name the browser to use)
import os,sys
from playwright.sync_api import sync_playwright
JS=r'''()=>{const o=[],q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],R=['Solo','Jungle','Mid','Carry','Support'];let n=0,seed=7;const rnd=k=>(seed=(seed*16807)%2147483647)%k;
const chk=t=>{n++;const x=q('#dr-view').innerText;if(/undefined|NaN|null|Infinity|\{\{/.test(x)||document.documentElement.scrollWidth>390||all('#dr-view i.s').some(i=>i.style.backgroundImage==='none'))o.push(t)};
const G=all('#gods button').map(b=>b.dataset.g),tap=g=>q(`#gods [data-g="${CSS.escape(g)}"]`).click(),role=r=>q(`#dr-view .dr-chips [data-role=${r}]`).click(),tab=t=>q(`[data-tab=${t}]`).click();
tab('patch');chk('patch');if(q('#dr-view .dr-chips'))for(const r of['All',...R]){role(r);chk('patch '+r)}
tab('pool');for(const g of G){tap(g);for(const r of R){role(r);chk('pool '+r+' '+g)}tap(g)}tap('Agni');tap('Zeus');
tab('draft');for(let i=0;i<40;i++){const t=[];while(t.length<5){const g=G[rnd(G.length)];if(!t.includes(g))t.push(g)}t.forEach(tap);if(i%2)q('[data-past]').click();
for(const r of R){role(r);chk('draft '+r+' '+t);if(all('#dr-view .dr-l>li').length<4)o.push('few picks '+r+' '+t)}
if(i%8===0){const g=q('#dr-view [data-open]').dataset.open;q('#dr-view [data-open]').click();if(q('#name').textContent!==g||all('#foes [data-fed]').length!==5)o.push('open '+g);tab('draft')}q('[data-new]').click()}
return[n,o]}'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME'));g=b.new_page(viewport={'width':390,'height':844});err=[];g.on('pageerror',lambda x:err.append(str(x)))
    g.goto('file://'+os.path.abspath(sys.argv[1])+'/index.html');g.wait_for_timeout(500);n,bad=g.evaluate(JS);b.close()
print('page errors',err[:5],'| views',n,'bad',len(bad),bad[:5]);sys.exit(bool(err or bad))
