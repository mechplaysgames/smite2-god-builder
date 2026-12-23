// ---- Draft (dr), My gods (pool) and Patch (mv) tabs. The data is versus.json, written by tools/versus.py and only read when needed.
let V=null,tab='build',hook=null; // hook: what a tap in the god list does while one of these tabs is open
const dr={foes:[],gone:new Set(),role:store('smite2-role'),past:false,mv:'All'},Z=n=>A.gods.names.indexOf(n);
const vs=()=>{if(!V){const t=$('vs');if(!t)return null;V=JSON.parse(t.textContent);const C=[];for(let c=33;c<126&&C.length<88;c++)if(!'"\\<&>'.includes(String.fromCharCode(c)))C.push(String.fromCharCode(c));V.at=Object.fromEntries(C.map((c,i)=>[c,i]));V.rows={}}return V};
// the record of a god in a role against one enemy: [win %, games], or null when there are too few games. Not a forecast: see TRUST
const duel=(god,role,foe)=>{const v=vs(),i=B.findIndex(b=>b.god===god&&b.role===role),k=Z(foe);if(!v||i<0||k<0)return null;
const row=v.rows[i]??=(s=>{const o=[];for(let p=0;p<s.length;)if(s[p]==='~'){o.push(null);p++}else{const n=v.at[s[p]]*7744+v.at[s[p+1]]*88+v.at[s[p+2]],g=Math.floor((Math.sqrt(8*n+1)-1)/2);o.push([(n-g*(g+1)/2)/g*100,g]);p+=3}return o})(v.pairs[i]);return row[k]};
// points an average opponent gains or loses against this enemy
const foeEdge=foe=>(vs()?.foe[Z(foe)]??0)/10;
// Tested on patch 50 games with patch 49 stats: a god's own strength and the strength of the enemy gods carry over, about 60% of it.
// A record against one particular enemy did not carry over at all, so it is shown on request and never used to rank picks.
const TRUST=.6,lg=p=>Math.log(p/(100-p)),un=x=>100/(1+Math.exp(-x)),avgOf=r=>vs()?.avg[r]??52;
// a god's win rate now: the last patch, moved by this patch's games as far as their number allows; the 30 days when either has under 100 games
const nowRate=b=>{const m=moves(b.role).find(m=>m.g===b.god);if(!m)return b.wr;const v=2500/m.n0+2,w=2500/m.n1;return(m.a*w+m.b*v)/(v+w)};
const expect=(b,l)=>{const t=avgOf(b.role);return un(lg(t)+TRUST*(lg((nowRate(b)*b.n+t*200)/(b.n+200))-lg(t)+l.reduce((s,f)=>s+foeEdge(f)*.04,0)))};
const roleB=r=>B.filter(b=>b.role===r),mine=r=>roleB(r).filter(b=>pins.includes(b.god)),homeRole=()=>{if(!ROLES.slice(1).includes(dr.role))dr.role=pins.length?X[pins[0]].role:cur.role;return dr.role};
const pct=n=>n.toFixed(1)+'%',pts=n=>`${Math.abs(n).toFixed(1)} point${Math.abs(n).toFixed(1)==='1.0'?'':'s'}`,some=l=>and(l.slice(0,3));
const since=b=>{const m=moves(b.role).find(m=>m.g===b.god);return m?.real?`, ${m.d>0?'up':'down'} ${pts(m.d)} since patch ${V.patch.from}`:''};
const chips=(l,on)=>`<div class="dr-chips" role="group" aria-label="Role">${l.map(r=>`<button data-role="${r}" aria-pressed="${r===on}">${r}</button>`).join('')}</div>`;
const goto=(b,label)=>`<button class="dr-go" data-open="${e(b.god)}" data-as="${e(b.role)}" title="Open the build">${e(label||b.god)}</button>`;
const CREDIT='<a href="https://smitebrain.com">Stats by smitebrain</a>, ranked Conquest at Obsidian and above.';
// what a god's abilities do about this enemy team, as facts from the kits and not as win chances
function answers(g,l){const k=X[g].kit,t=f=>l.filter(x=>f(X[x])),out=[],h=t(x=>x.heal),tk=t(x=>x.tank),c=t(x=>x.cc>1),d=t(x=>x.dive);
if(k.A&&h.reduce((s,x)=>s+X[x].heal,0)>1)out.push(`Cuts healing from ${some(h)} with ${k.A}.`);
if(k.T&&tk.length>1)out.push(`Wears down ${some(tk)} with ${k.T}.`);
if(k.I&&c.length)out.push(`Shrugs off crowd control from ${some(c)} with ${k.I}.`);
if(k.K&&X[g].far&&d.length)out.push(`Pushes ${some(d)} away with ${k.K}.`);
if(k.M&&X[g].far&&d.length&&out.length<2)out.push(`Gets away from ${some(d)} with ${k.M}.`);
return out.slice(0,2).join(' ')}
const pickRow=b=>{const l=dr.foes,x=expect(b,l),a=answers(b.god,l),h=dr.past?l.map(f=>[f,duel(b.god,b.role,f)]):[];
return`<li>${face(b.god)}<div><p>${goto(b)} <span class="m">won ${pct(b.wr)} of ${gold(b.n)} games${since(b)}</span></p>${a?`<p>${e(a)}</p>`:''}${h.length?`<p class="m">${h.map(([f,q])=>`${e(f)} ${q?`${q[0].toFixed(0)}% of ${q[1]}`:'under 20 games'}`).join(', ')}</p>`:''}</div><div class="dr-r"><b>${x.toFixed(0)}%</b><button data-gone="${e(b.god)}" aria-label="${e(b.god)} is taken or banned">Taken</button></div></li>`};
function draft(){const r=homeRole(),l=dr.foes,free=roleB(r).filter(b=>!l.includes(b.god)&&!dr.gone.has(b.god)).map(b=>[expect(b,l),b]).sort((x,y)=>y[0]-x[0]),own=free.filter(x=>pins.includes(x[1].god)),rest=free.filter(x=>x[1].n>=300&&!pins.includes(x[1].god)).slice(0,6);
const t=avgOf(r),team=un(lg(t)+TRUST*l.reduce((s,f)=>s+foeEdge(f)*.04,0)),gap=team-t,o=own[0],best=rest[0];
const say=[l.length?`${l.length<5?'So far this':'This'} enemy team is ${Math.abs(gap)<1?'about average':gap<0?'stronger than average':'weaker than average'}: a typical ${r} would win about ${team.toFixed(0)}%.`:''];
if(o&&best){const d=best[0]-o[0];say.push(d<1.5?`Play ${o[1].god}. Nothing else is clearly better, and you know it.`:`${o[1].god} is the best of your gods. ${best[1].god} does about ${pts(d)} better if you can play it.`)}
const ban=A.gods.names.map((g,i)=>[g,-V.foe[i]*V.seen[i]/1e4,V.seen[i]/10]).filter(x=>x[1]>0&&!l.includes(x[0])&&!dr.gone.has(x[0])&&!pins.includes(x[0])).sort((x,y)=>y[1]-x[1]).slice(0,6);
return`<h2>Draft</h2><p class="m">Pick your role, then add the enemy gods as they lock in.</p>${chips(ROLES.slice(1),r)}<div class="dr-five">${l.map(f=>`<button data-foe="${e(f)}" aria-label="Remove ${e(f)}">${face(f)}${e(f)}<small>Tap to remove</small></button>`).join('')}${l.length<ROOM?`<button data-more="1" class="plus"><i class="s">+</i>${l.length?'Add':'Add enemies'}</button>`:''}</div>
<p class="dr-say" aria-live="polite">${e(say.filter(Boolean).join(' '))}</p>
${own.length?`<h3>From your gods</h3><ul class="dr-l">${own.map(x=>pickRow(x[1])).join('')}</ul>`:''}<h3>${own.length?'Other strong picks':`Strongest ${r.toLowerCase()} picks`}</h3><ul class="dr-l">${rest.map(x=>pickRow(x[1])).join('')}</ul>
<div class="dr-chips">${l.length?`<button data-past="1" aria-pressed="${dr.past}">Past records against this team</button>`:''}${dr.gone.size?`<button data-back="1">Put back ${dr.gone.size} taken</button>`:''}${l.length||dr.gone.size?'<button data-new="1">New draft</button>':''}</div>
<h3>Worth banning</h3><div class="dr-five">${ban.map(x=>`<button data-gone="${e(x[0])}" title="Mark ${e(x[0])} as banned">${face(x[0])}${e(x[0])}<small>In ${x[2].toFixed(0)}% of games</small></button>`).join('')}</div>
<p class="m dr-foot">Bans are the enemies who cost your team the most wins, counting how often they get picked. They are the same whichever god you play. Tap one once it's banned.</p>
<p class="m dr-foot">The large number is our own estimate of your win chance. It uses how strong each god is and how strong the enemy gods are. The order of the picks doesn't use past records against one enemy: we tested them, and the worst matchups of one patch were back to normal in the other weeks. ${CREDIT}</p>`}
function pool(){const r=homeRole(),l=mine(r).sort((x,y)=>expect(y,[])-expect(x,[])),off=pins.filter(g=>!l.some(b=>b.god===g));
const row=b=>{const w=A.gods.names.map(f=>[f,duel(b.god,r,f)]).filter(x=>x[1]).map(([f,q])=>[f,q,(q[0]-b.wr)*q[1]/(q[1]+100)]).sort((x,y)=>x[2]-y[2]).slice(0,3);
return`<li>${face(b.god)}<div><p>${goto(b)}</p><p class="m">Won ${pct(b.wr)} of ${gold(b.n)} games${since(b)}</p></div><div class="dr-r"><button data-pin="${e(b.god)}">Remove</button></div>${w.length?`<div class="pool-w"><span class="m">Worst records</span>${w.map(([f,q])=>`<span>${face(f)}<span style="display:block"><b>${e(f)}</b><br>${q[0].toFixed(0)}% of ${q[1]}, expect ${expect(b,[f]).toFixed(0)}%</span></span>`).join('')}</div>`:''}</li>`};
let next='';if(l.length){const K={A:'Cuts healing',T:'Wears down tanks',I:'Shrugs off crowd control',M:'Can escape'},have=new Set(l.flatMap(b=>Object.keys(X[b.god].kit))),dmg=new Set(l.map(b=>X[b.god].dmg)),word=d=>d==='p'?'physical':'magical';
const c=roleB(r).filter(b=>b.n>=300&&!pins.includes(b.god)).map(b=>{const x=X[b.god],new_=!dmg.has(x.dmg),f=Object.keys(K).filter(k=>x.kit[k]&&!have.has(k));return{b,s:expect(b,[])+(new_?1:0)+.5*Math.min(f.length,2),why:[new_?`Deals ${word(x.dmg)} damage, which your other gods don't.`:'',...f.slice(0,2).map(k=>`${K[k]} with ${x.kit[k]}.`)].filter(Boolean).join(' ')||'A strong pick for when your gods are taken.'}}).sort((x,y)=>y.s-x.s).slice(0,3);
next=`<h3>Good backup picks</h3><ul class="dr-l">${c.map(({b,why})=>`<li>${face(b.god)}<div><p>${goto(b)} <span class="m">won ${pct(b.wr)} of ${gold(b.n)} games</span></p><p>${e(why)}</p></div><div class="dr-r"><button data-pin="${e(b.god)}">Add</button></div></li>`).join('')}</ul>`}
return`<h2>My gods</h2><p class="m">Tap gods in the list to add or remove them. The draft tab puts them first.</p>${chips(ROLES.slice(1),r)}<div class="dr-chips" id="pool-add"><button data-more="1">Add gods</button></div>
${l.length?`<ul class="dr-l">${l.map(row).join('')}</ul>`:`<p class="dr-say">${pins.length?`None of your gods has enough ${r.toLowerCase()} games for a build.`:'No gods added yet. Start with the two or three you play most.'}</p>`}
${off.length?`<p class="m dr-foot">Also yours: ${off.map(g=>`<button class="dr-go" data-role="${X[g].role}">${e(g)} (${X[g].role})</button>`).join(', ')}</p>`:''}${next}
${l.length?`<p class="m dr-foot">Worst records are real past games, but most of the gap is luck. "Expect" is our own estimate for the next game and counts how strong that enemy is. Backup picks are ranked by strength, with a small bonus of our own for something your gods lack. ${CREDIT}</p>`:''}`}
// how far each god moved since the last patch; real means the move is bigger than chance explains
const MV={};function moves(r){const p=vs()?.patch;return MV[r]??=(p?.rows[r]||[]).map(([i,n0,w0,n1,w1,p0,p1])=>{const a=w0/n0*100,b=w1/n1*100,d=b-a,v=2500/n0+2500/n1;return{g:A.gods.names[i],a,b,d,n0,n1,p0,p1,s:d*2/(2+v),real:Math.abs(d)>2.6*Math.sqrt(v)}})} // 2 = 1.4 points squared, the usual true move between patches 49 and 50
function patch(){const p=V.patch;if(!p)return'<h2>Patch</h2><p class="dr-say">The newest patch has no stats yet. They usually arrive within a day or two.</p>';
const r=dr.mv,l=moves(r),bOf=g=>B.find(b=>b.god===g&&b.role===r)||B.find(b=>b.god===g&&b.role===X[g].role)||B.find(b=>b.god===g);
const row=m=>{const b=bOf(m.g);return`<li>${face(m.g)}<div><p>${b?goto(b):`<b>${e(m.g)}</b>`} ${m.real?'<span class="mv-t">Likely real</span>':''}</p><p class="m">${pct(m.a)} to ${pct(m.b)} wins, ${gold(m.n1)} games</p></div><div class="dr-r"><b>${m.d>0?'+':'−'}${Math.abs(m.d).toFixed(1)}</b></div></li>`};
const use=m=>{const b=bOf(m.g);return`<li>${face(m.g)}<div><p>${b?goto(b):`<b>${e(m.g)}</b>`}</p><p class="m">${pct(m.p0)} to ${pct(m.p1)} of games</p></div><div class="dr-r"><b>${m.p1>m.p0?'+':'−'}${Math.abs(m.p1-m.p0).toFixed(1)}</b></div></li>`};
const two=(h1,a,h2,b,f)=>`<div class="dr-two"><div><h3>${h1}</h3><ul class="dr-l">${a.map(f).join('')||'<li><p style="grid-column:1/-1">None</p></li>'}</ul></div><div><h3>${h2}</h3><ul class="dr-l">${b.map(f).join('')||'<li><p style="grid-column:1/-1">None</p></li>'}</ul></div></div>`;
const w=[...l].sort((x,y)=>y.s-x.s),u=[...l].sort((x,y)=>(y.p1-y.p0)-(x.p1-x.p0)),my=l.filter(m=>pins.includes(m.g));
return`<h2>Patch ${e(p.from)} to ${e(p.to)}</h2><p class="m">What moved from ${e(p.start)} to ${e(p.end)}, compared with the patch before.</p>${chips(ROLES,r)}${my.length?`<h3>Your gods</h3><ul class="dr-l">${my.map(row).join('')}</ul>`:''}
${two('Winning more',w.filter(m=>m.s>0).slice(0,5).sort((x,y)=>y.d-x.d),'Winning less',w.filter(m=>m.s<0).reverse().slice(0,5).sort((x,y)=>x.d-y.d),row)}${two('Picked more',u.filter(m=>m.p1>m.p0).slice(0,4),'Picked less',u.filter(m=>m.p1<m.p0).reverse().slice(0,4),use)}
<p class="m dr-foot">Moves without the "Likely real" mark could be luck. Gods with fewer than 100 games in either patch are left out. The stats show what moved, not what the patch changed. ${CREDIT}</p>`}
function draw(){if(tab==='build')return;const f=document.activeElement?.closest?.('#dr-view button'),key=f&&Object.entries(f.dataset)[0];$('dr-view').innerHTML={draft,pool,patch}[tab]();mark();
if(key)$('dr-view').querySelector(`[data-${key[0]}="${CSS.escape(key[1])}"]`)?.focus({preventScroll:true})}
const small=()=>matchMedia('(max-width:860px)').matches,shut=()=>{$('app').classList.remove('pick');$('done').hidden=true;scrollTo(0,0)};
const typed=()=>{if($('q').value){$('q').value='';gods()}};
const HOOK={draft:{title:'Who are you against?',has:g=>dr.foes.includes(g),tap:g=>{if(dr.foes.includes(g))dr.foes=dr.foes.filter(x=>x!==g);else if(dr.foes.length<ROOM){dr.foes=[...dr.foes,g];dr.gone.delete(g)}typed();draw();if(dr.foes.length===ROOM)shut()}},
pool:{title:'Tap the gods you play',has:g=>pins.includes(g),tap:g=>{pinIt(g);typed()}},patch:{title:'Smite 2 god builder',has:()=>false,tap:g=>open_(g,dr.mv)}};
function pinIt(g){pins=pins.includes(g)?pins.filter(x=>x!==g):[...pins,g];store('smite2-pins',JSON.stringify(pins));const p=pins.includes(cur.god);$('fav').textContent=p?'Pinned':'Pin';$('fav').setAttribute('aria-pressed',p);const y=$('gods').scrollTop;gods();$('gods').scrollTop=y;draw()}
function go(t){if(t!=='build'&&!vs())return;if(adding)add(false);if(t==='draft'&&!dr.foes.length&&foes.length)dr.foes=[...foes];tab=t;hook=HOOK[t]||null;document.querySelectorAll('#dr-nav button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.tab===t));
for(const q of['.hero','.body'])document.querySelector('main>'+q).hidden=t!=='build';$('dr-view').hidden=t==='build';$('ttl').textContent=hook?.title||'Smite 2 god builder';shut();mark();draw()}
// opening a build from the draft carries the enemy team over to Your match
function open_(g,r){const d=tab==='draft';go('build');if(d){foes=[...dr.foes];fed.clear();own.clear();sit=-1}pick(g,r);scrollTo(0,0)}
$('dr-nav').onclick=v=>{const t=v.target.closest('button')?.dataset.tab;if(t)go(t)};
$('dr-view').onclick=v=>{const b=v.target.closest('button');if(!b)return;const d=b.dataset;
if(d.open)return open_(d.open,d.as);if(d.more){if(small()){$('app').classList.add('pick');$('done').hidden=false;scrollTo(0,0)}$('q').focus({preventScroll:true});return}if(d.pin)return pinIt(d.pin);
if(d.role){if(tab==='patch')dr.mv=d.role;else store('smite2-role',dr.role=d.role)}else if(d.foe)dr.foes=dr.foes.filter(x=>x!==d.foe);else if(d.gone)dr.gone.add(d.gone);else if(d.past)dr.past=!dr.past;else if(d.back)dr.gone.clear();else if(d.new){dr.foes=[];dr.gone.clear()}draw()};
