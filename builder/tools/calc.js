// damage calculator. Data: calc.json (tools/calc.py). It uses the page's cur, foes, own, list, it, face, pic, e, gold, slug, I, B, X, LV and A.
const DC=(()=>{
// Where the rules come from: 100/(100+protections) and echo's 15% are in the patch notes; the 35 cap on plating and dampening is on the wiki's Stats page.
// A critical hit's extra 65% is on the wiki's Deathbringer page (its Stats page says 50%). The order of reductions is from a player's guide on tacter.com. The 40% penetration limit is a guess.
const RED={pen:40,crit:.65,echo:.15,cap:35};
const FULL=15,PEN=['pen','shatter','shred','attackpen','aura'],clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),at=(v,r)=>Array.isArray(v)?v[Math.min(r,v.length)-1]:v;
let D,open=false,foe='',flip=false,seq=null,last='';const hit={},side={me:{lv:12,n:null},them:{lv:12,n:null}};
const data=()=>D??=JSON.parse($('calc').textContent),usual=l=>clamp(Math.round((l-2)/3),0,6),count=s=>s.n??usual(s.lv);
// ability ranks at a level: ultimate at 5, 9, 13, 17 and 20, one point in each other ability first, then the page's own leveling order
function ranks(god,lv){const o=[...LV[god][1]].map(Number),r=[0,0,0,0,0];for(let l=1;l<=lv;l++){if([5,9,13,17,20].includes(l)){r[4]++;continue}
const k=o.find(k=>!r[k]&&l<=3)||o.find(k=>r[k]<5&&l>=2*r[k]+1);if(k)r[k]++;else{const q=o.find(k=>r[k]<5);if(q)r[q]++}}return r}
// everything a god has at a level with these items. plain: an item to count without its penetration
function stats(god,lv,items,plain){const[kind,far,lean,b]=data().gods[god],up=lv>=20,g=(i)=>b[2*i]+(b[2*i+1]-b[2*i])*(lv-1)/19,s={S:0,I:0,A:0,H:0,N:0,P:0,M:0,C:0,L:0,D:0,E:0,'%':0,F:0},fx=[],skip=[],ad=[];let all=0;
for(const n0 of items){const n=up&&I[n0]?.up&&data().items[I[n0].up]?I[n0].up:n0,x=data().items[n];if(!x)continue;for(const k in x[0])if(n0!==plain||k!=='%'&&k!=='F')s[k]+=x[0][k];
for(const f of x[1]){const k=f[0];if(f.at(-1)==='full'&&lv<FULL||n0===plain&&PEN.includes(k))continue;if(k==='adapt')ad.push(f);else if(k==='all')all+=f[1];else if(k==='skip')skip.push(n);
else if(k==='str')s.S+=f[1];else if(k==='pen')s.F+=f[1];else if(k==='hp')s.H+=f[1];else if(k==='pp')s.P+=f[1];else if(k==='mp')s.M+=f[1];else if(k==='mana')s.N+=f[1];else fx.push([...f,n])}}
const way=s.S===s.I?lean:s.S>s.I?'S':'I';for(const f of ad)s[way]+=f[way==='S'?1:2];
if(all)for(const k in s)s[k]*=1+all/100;
const sum=k=>fx.filter(f=>f[0]===k).reduce((t,f)=>t+f[1],0),mana=s.N;s.S+=mana*sum('manastr')/100;s.I+=mana*sum('manaint')/100;s.I*=1+sum('pctint')/100;s.A+=s.I*sum('intad')/100;
return{god,lv,kind:kind==='p'?'P':'M',far,s,fx,skip,Q:s.P+s.M,hp0:g(0),hp:g(0)+s.H,P:g(1)+s.P,M:g(2)+s.M,A:g(3)+s.A,S:s.S,I:s.I,r:ranks(god,lv)}}
// share of damage left after protections: (protections - reduced %) - penetration %, then flat penetration
const through=(prot,cut,pct,flat)=>100/(100+Math.max(0,prot*(1-cut/100)*(1-pct/100)-flat));
const amount=(t,b,a,v,left,r)=>{let d=at(b,r);for(const k in t){const c=at(t[k],r);d+=c*({S:a.S,I:a.I,A:a.A,P:a.P,M:a.M,p:a.s.P,m:a.s.M,L:a.lv,Q:a.Q,T:v.hp,C:Math.max(0,left),B:v.hp0,E:v.s.H,X:a.S/100*v.hp,R:a.s.I*v.s.H,W:(a.s.A+a.s.S)*v.s.H}[k]||0)}return d};
const key=(a,i)=>`${a.god}|${i}`,times=(a,i,j)=>hit[key(a,i)+'|'+j]??data().gods[a.god][4][i][3][j][3];
// run the combo in order. steps: 'a' for an attack, or the index of an ability
function run(a,v,steps){const has=k=>a.fx.filter(f=>f[0]===k),vh=k=>v.fx.filter(f=>f[0]===k).reduce((t,f)=>t+f[1],0),out=[],once=new Set(),cap=Math.min(RED.pen,a.s['%']);let left=v.hp,atk=0,cast=0,ready=0,shred=[],mark=0,wound=0,raw=0,dealt=0;
const crit=Math.min(1,a.s.C/100),mult=(RED.crit+has('crit').reduce((t,f)=>t+f[1]/100,0))*(1-vh('critcut')/100);
const put=(y,d,o={})=>{if(!(d>0))return 0;const cut=has('shred').reduce((t,f)=>t+f[1]*Math.min(f[2],atk),0)+(y==='M'?has('aura').reduce((t,f)=>t+f[1],0):0),p=cap+(o.pen||0);
const w=y==='T'?1:through(v[y],cut,p,a.s.F),soak=o.basic?v.s.L:o.item?0:v.s.D,x=d*w*(y==='T'?1:(1-Math.min(RED.cap,soak)/100)*(1+(mark-vh('mit'))/100));raw+=d;left-=x;dealt+=x;return x};
for(const q of steps){let sum=0;const o0=left;
if(q==='a'){const o={basic:1,pen:has('attackpen').reduce((t,f)=>t+f[1],0)},ad=has('rampad').reduce((t,f)=>t+f[1]*Math.min(atk,f[2]),0);let d=(a.A+ad+a.S+a.I*.2)*(1+crit*mult)*(1+has('attackpct').reduce((t,f)=>t+f[1],0)/100);
if(ready){d*=1+has('nextpct').reduce((t,f)=>t+f[a.far?2:1],0)/100}const main=put(a.kind,d,o);sum+=main;
if(ready)for(const f of has('next'))sum+=put(f[1],amount(f[3],f[2],a,v,left,1),{item:1});ready=0;
for(const f of has('attack'))sum+=put(f[1],amount(f[3],f[2],a,v,left,1),{item:1});for(const f of has('rampdmg'))sum+=put('P',f[1]+f[2]*Math.min(atk,f[3],1+Math.floor(a.lv/4)),{item:1});
atk++;for(const n of[3,4])if(atk%n===0)for(const f of has('every'+n))sum+=put(f[1],amount(f[3],f[2],a,v,left,1),{item:1});
if(wound)sum+=put('P',main*wound/100,{item:1})}
else{const ab=data().gods[a.god][4][q],r=a.r[Math.min(4,ab[0])];if(!r){out.push({q,d:0,left,no:1});continue}
const o={pen:cast?0:Math.max(0,...has('shatter').map(f=>f[1]))};let main=0;
ab[3].forEach((p,j)=>{const n=times(a,q,j);if(n)main+=put(p[0],amount(p[2],p[1],a,v,left,r)*n,o)});
if(main){const e2=main*Math.min(1,a.s.E/100)*RED.echo;left-=e2;dealt+=e2;main+=e2;sum+=main;
for(const f of has('ability'))sum+=put(f[1],amount(f[3],f[2],a,v,left,1),{item:1});
for(const f of has('mark'))mark=f[1];if(wound)sum+=put('P',main*wound/100,{item:1});for(const f of has('wounds'))wound=Math.min(f[1]*f[2],wound+f[1])}
cast++;ready=1}
if(sum)for(const f of has('once'))if(!once.has(f[4])&&(q!=='a'||f[1]==='T'&&f[4]!=='Conduit Gem')){once.add(f[4]);sum+=put(f[1],amount(f[3],f[2],a,v,left,1),{item:1})}
out.push({q,d:sum,left})}
return{out,left,dealt,raw,pct:cap}}
const abil=g=>data().gods[g][4],hits=(g,i)=>abil(g)[i][3].some((p,j)=>times({god:g},i,j)>0);
const usualSeq=(g,lv)=>{const r=ranks(g,lv),far=data().gods[g][1],mage=data().gods[g][0]==='m'&&far,l=[];abil(g).forEach((x,i)=>{if(!x[2]&&hits(g,i)&&r[Math.min(4,x[0])]){l.push(i);if(!mage)l.push('a')}});if(mage||!l.length)l.push('a');return l};
const build=(g,role)=>{const l=B.filter(b=>b.god===g);return l.find(b=>b.role===role)||l.sort((x,y)=>y.n-x.n)[0]};
const mine=n=>{const l=list().map(q=>q.n);return[l[0],...l.slice(1,7).slice(0,n)]},theirs=n=>{const b=build(foe);return[b.starter[0],...b.core.map(c=>c[0]).slice(0,n)]};
const kindName={P:'physical',M:'magical'},r0=n=>gold(Math.round(n));
// items that could stand in for one of the build's: bought by gods who fight the same way, or defensive ones when the other god is hitting you
function swaps(a,v,steps,base,def){const names=mine(count(side.me)),have=new Set(names),lock=new Set([names[0],...own]),pool=new Set(),me=def?v:a,b0=build(cur.god,cur.role),tank=b0.tank;
for(const b of B){if(b.role!==cur.role&&!def)continue;if(!def&&data().gods[b.god][2]!==data().gods[cur.god][2])continue;for(const c of b.core)if(!have.has(c[0]))pool.add(c[0])}
const res=[],idx=names.map((n,i)=>i).filter(i=>i&&!lock.has(names[i]));
for(const n of pool){const x=data().items[n];if(!x)continue;const pen=x[0]['%']||x[0].F||x[1].some(f=>PEN.includes(f[0]));if(def?!(x[0].H||x[0].P||x[0].M):!(pen||x[0].S||x[0].I||x[0].A||x[1].some(f=>f[0]==='adapt')))continue;
let best=null;for(const i of idx){const l=[...names];l[i]=n;const m=stats(cur.god,side.me.lv,l),q=def?run(a,m,steps):run(m,v,steps),g=def?base.dealt/v.hp-q.dealt/m.hp:q.dealt-base.dealt;if(!best||g>best.g)best={n,out:names[i],g,q,m,l}}
// it counts as a penetration item only if penetration brings at least half of what the item adds over an empty slot
if(best){if(pen&&!def){const none=run(stats(cur.god,side.me.lv,best.l.filter(q=>q!==n)),v,steps).dealt,p=run(stats(cur.god,side.me.lv,best.l,n),v,steps).dealt;best.pen=best.q.dealt-p>=p-none}res.push(best)}}
return res.sort((x,y)=>y.g-x.g)}
const step=(id,label,v)=>`<span class="dc-n"><button data-dc="${id}-" aria-label="Lower ${label}">&minus;</button><b>${label} ${v}</b><button data-dc="${id}+" aria-label="Raise ${label}">+</button></span>`;
const icon=(g,k)=>`<i class="s ab" style="background-image:url(ab/${slug(g)}.webp);background-position:${(Math.min(4,k)-1)/3*100}% 0"></i>`;
const row=(k,g,s,l)=>`<div class="dc-side">${face(g)}${step(k+'l','Level',s.lv)}${step(k+'n','Items',count(s))}<div class="dc-its">${l.map(pic).join('')}</div></div>`;
function draw(){if(!open||!cur)return;data();if(!foe||foe===cur.god||last!==cur.god+foes.join()){foe=foes[0]||cur.bad[0]?.[0]||B.find(b=>b.god!==cur.god).god;if(last.split(cur.god)[0]!=='')seq=null;last=cur.god+foes.join()}
const A1=stats(cur.god,side.me.lv,mine(count(side.me))),V1=stats(foe,side.them.lv,theirs(count(side.them))),[a,v]=flip?[V1,A1]:[A1,V1];
if(!seq||seq.god!==a.god)seq={god:a.god,l:usualSeq(a.god,a.lv),own:false};else if(!seq.own)seq.l=usualSeq(a.god,a.lv);
const steps=seq.l,x=run(a,v,steps),kill=x.out.findIndex(o=>o.left<=0),you=!flip,name=v.god,others=A.gods.names.filter(g=>g!==cur.god).sort();
const kinds=['P','M'].filter(y=>abil(a.god).some((p,i)=>steps.includes(i)&&p[3].some(z=>z[0]===y))||(steps.includes('a')&&a.kind===y)),y=kinds.includes(a.kind)?a.kind:kinds[0]||a.kind,eff=Math.max(0,v[y]*(1-x.pct/100)-a.s.F),share=through(v[y],0,x.pct,a.s.F);
const sw=swaps(a,v,steps,x,flip),pen=sw.find(s=>s.pen&&s.g>0),pow=sw.find(s=>!s.pen&&s.g>0),li=(s,t)=>`<li>${pic(s.n)}<p><b>${e(s.n)}</b> ${t}</p></li>`;
let tips='';
if(!count(side.me))tips='<p class="m">Raise your items to compare swaps.</p>';
else if(flip){const l=sw.filter(s=>s.g>.004).slice(0,3);tips=l.length?`<p><b>To live longer against ${e(foe)}</b></p><ul class="dc-sw">${l.map(s=>li(s,`instead of ${e(s.out)}: this combo takes ${Math.round(s.q.dealt/s.m.hp*100)}% of your health, not ${Math.round(x.dealt/v.hp*100)}%.`)).join('')}</ul>`:'<p class="m">No single swap makes you noticeably harder to kill here.</p>'}
else{const say=!pen&&!pow?'No single swap adds damage to this combo.':!pow||pen&&pen.g>pow.g*1.05?`Penetration beats more power against ${e(foe)} here.`:!pen||pow.g>pen.g*1.05?`More power beats penetration against ${e(foe)} here.`:`Penetration and more power add about the same against ${e(foe)}.`;
tips=`<p><b>${say}</b></p><ul class="dc-sw">${pen?li(pen,`adds ${r0(pen.g)} damage instead of ${e(pen.out)}. The best penetration swap.`):''}${pow?li(pow,`adds ${r0(pow.g)} damage instead of ${e(pow.out)}. The best power swap.`):''}</ul>`}
const nc=[...new Set([...a.skip,...v.skip])],guess=abil(a.god).some((p,i)=>steps.includes(i)&&p[3].some(z=>z[4]));
const focus=document.activeElement?.dataset?.dc,parts=!!$('dc-hits')?.open;
$('dc-in').innerHTML=`<div class="dc-top"><button data-dc="you" aria-pressed="${you}">You hit them</button><button data-dc="they" aria-pressed="${flip}">They hit you</button><select id="dc-foe" aria-label="Enemy god">${foes.length?`<optgroup label="Your match">${foes.map(g=>`<option${g===foe?' selected':''}>${e(g)}</option>`).join('')}</optgroup>`:''}<optgroup label="All gods">${others.filter(g=>!foes.includes(g)).map(g=>`<option${g===foe?' selected':''}>${e(g)}</option>`).join('')}</optgroup></select></div>
${row('m',cur.god,side.me,mine(count(side.me)))}${row('t',foe,side.them,theirs(count(side.them)))}
<div id="dc-out" aria-live="polite"><b>${kill>=0?(you?`This kills ${e(name)}`:`${e(a.god)} kills you`)+(kill<steps.length-1?`, with ${steps.length-1-kill} step${steps.length-2-kill?'s':''} to spare`:''):`${you?`${e(name)} lives`:'You live'} with ${r0(x.left)} health`}</b>
<div class="dc-bar"><i style="width:${clamp(x.dealt/v.hp*100,0,100)}%"></i></div><p>${r0(x.dealt)} damage against ${r0(v.hp)} health. ${you?`${e(name)} has`:'You have'} ${r0(v[y])} ${kindName[y]} protection${eff<v[y]-.5?`, which counts as ${r0(eff)} after penetration`:''}, so ${Math.round(share*100)}% of ${kindName[y]} damage gets through.</p></div>
<div class="dc-seq">${x.out.map((o,i)=>`<button data-dc="x${i}" class="${i===kill?'dc-kill':''}" aria-label="Remove ${o.q==='a'?'attack':e(abil(a.god)[o.q][1])}">${o.q==='a'?'<i class="s dc-a">A</i>':icon(a.god,abil(a.god)[o.q][0])}${o.no?'Not yet':r0(o.d)}</button>`).join('')||'<p class="m">Add an ability or attack to start a combo.</p>'}</div>
<p class="m">Add to the combo, or tap a step above to remove it.</p><div class="dc-seq">${abil(a.god).map((p,i)=>`<button data-dc="+${i}">${icon(a.god,p[0])}<small>${e(p[1])}${p[2]?` (${e(p[2])})`:''}</small></button>`).join('')}<button data-dc="+a"><i class="s dc-a">A</i><small>Attack</small></button>${seq.own?'<button data-dc="reset">Usual combo</button>':''}</div>
${tips}
<details id="dc-hits"${parts?' open':''}><summary>Set how many hits land</summary>${abil(a.god).map((p,i)=>p[3].map((z,j)=>`<div class="dc-n"><span>${e(p[1])}${z[5]?`, ${e(z[5].toLowerCase())}`:p[3].length>1?`, part ${j+1}`:''}${z[4]&&hit[key(a,i)+'|'+j]===undefined?' <span class="m">(our guess)</span>':''}</span><span><button data-dc="h-${i}-${j}" aria-label="Fewer hits">&minus;</button><b>${+times(a,i,j).toFixed(1)}</b><button data-dc="h+${i}-${j}" aria-label="More hits">+</button></span></div>`).join('')).join('')}</details>
<p class="m">An estimate, assuming everything lands and nobody heals.${guess?' Some hit counts are our guess.':''} Critical hits and echoes count at their average. God passives, buffs and shields aren't counted${nc.length?`, and neither are the effects of ${e(and(nc))}`:''}.${a.s['%']>RED.pen?' Percent penetration stops at 40% here. The game has a limit too, but we found no published number, so that is our guess.':''} Stacking items count as full from level 15. Hit counts come from ability descriptions and the <a href="https://wiki.smite2.com" style="color:inherit">Smite 2 wiki</a>.</p>`;
if(focus)$('dc-in').querySelector(`[data-dc="${CSS.escape(focus)}"]`)?.focus({preventScroll:true})}
$('dc').addEventListener('toggle',()=>{open=$('dc').open;draw()});
$('dc-in').addEventListener('change',v=>{if(v.target.id==='dc-foe'){foe=v.target.value;if(flip)seq=null;draw();$('dc-foe').focus({preventScroll:true})}});
$('dc-in').addEventListener('click',v=>{const k=v.target.closest('[data-dc]')?.dataset.dc;if(!k)return;const s=k[0]==='m'?side.me:side.them,d=k.at(-1)==='+'?1:-1;let m;
if(k==='you'||k==='they'){if(flip!==(k==='they')){flip=!flip;seq=null}}else if(/^[mt]l[+-]$/.test(k))s.lv=clamp(s.lv+d,1,20);else if(/^[mt]n[+-]$/.test(k))s.n=clamp(count(s)+d,0,6);
else if(k==='reset')seq=null;else if(k==='+a'||/^\+\d+$/.test(k)){if(seq.l.length<16)seq={...seq,l:[...seq.l,k==='+a'?'a':+k.slice(1)],own:true}}else if(m=/^x(\d+)$/.exec(k))seq={...seq,l:seq.l.filter((_,i)=>i!==+m[1]),own:true};
else if(m=/^h([+-])(\d+)-(\d+)$/.exec(k)){const a={god:seq.god};hit[`${key(a,m[2])}|${m[3]}`]=clamp(times(a,+m[2],+m[3])+(m[1]==='+'?1:-1),0,40)}draw()});
return{draw,stats,run,ranks,through,usualSeq,data,theirs:(g,n)=>{foe=g;return theirs(n)},mine}})();
