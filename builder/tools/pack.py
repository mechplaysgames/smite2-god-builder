# Builds index.html from tools/page.html with the build data and tiny preview images inlined, so the page needs
# no extra requests before it can draw. Usage: pack.py <page dir>
import base64,io,json,os,re,sys
from PIL import Image
P=sys.argv[1];J=lambda f:json.load(open(f'{P}/{f}'))
b,items,art,M,gp,ln=J('builds.json'),J('items.json'),J('art.json'),J('match.json'),J('gold.json'),J('lanes.json')
names=[i['name'] for i in items];g=art['gods']['names'];N=names.index;G=g.index
def swap(s):
    s=list(s);s[1]=N(s[1]);s[2]=None if s[2] is None else N(s[2]);return s
def mu(l): return [[G(x[0]),*x[1:]] for x in l]
def opt(o): return [[[N(i[0]),*i[1:]] for i in o[k]] for k in 'pmhsr']+[o['t']]
def row(k,x):
    st,r=x['starter'],x['relic']
    return [G(x['god']),x['pantheon'],x['role'],x['wr'],x['n'],x['lb'],[N(st[0]),st[2],st[3]],[N(r[0]),*r[1:]],
            [[N(c[0]),*c[1:]] for c in x['core']],[swap(s) for s in x['swaps']],mu(x['bad']),mu(x['good']),x['aspect'],opt(M['opts'][k]),x['before']]
# lane plan: gods and starters by number, abilities in the order of the god list
LN={'opp':{r:[G(n) for n in l] for r,l in ln['opp'].items()},'start':[[[N(s[0]),*s[1:]] for s in l] for l in ln['start']],'abil':[[[a[0],'' if a[0] and a[1]==M['level'][n][0][a[0]-1] else a[1],*a[2:]] for a in ln['abil'][n]] for n in g]} # a name the page already has is left out
I=[[i['name'],i['cost'],i['stats'],int(i['adapt']),i['why'],i['up'],i['cat']] for i in items]
data=json.dumps({'gods':g,'art':art,'items':I,'builds':[row(k,x) for k,x in enumerate(b)],'traits':[M['gods'][n] for n in g],'level':[M['level'][n] for n in g],'gp':gp,'ln':LN},separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')
def uri(im,q):
    o=io.BytesIO();im.save(o,'WEBP',quality=q,method=6);return 'data:image/webp;base64,'+base64.b64encode(o.getvalue()).decode()
def tiny(f,cols,px):
    im=Image.open(f'{P}/{f}').convert('RGB');return uri(im.resize((cols*px,round(im.height*cols*px/im.width)),Image.LANCZOS),40)
cards=Image.new('RGB',(10*20,10*30))
for i,n in enumerate(g):
    s=re.sub(r'[^a-z0-9]+','-',n.lower());cards.paste(Image.open(f'{P}/cards/{s}.webp').convert('RGB').resize((20,30),Image.LANCZOS),(i%10*20,i//10*30))
h=open(f'{P}/tools/page.html').read()
for k in('draft.css','draft.html','draft.js'): assert h.count('{{'+k+'}}')==1,k;h=h.replace('{{'+k+'}}',open(f'{P}/tools/{k}').read()) # the Draft, My gods and Patch tabs
for k,v in J('scope.json').items(): assert '{{'+k+'}}' in h,k;h=h.replace('{{'+k+'}}',v)
for k,v in(('{{DATA}}',data),('{{VERSUS}}',open(f'{P}/versus.json').read()),('{{TINY_GODS}}',tiny('gods.webp',10,28)),('{{TINY_ITEMS}}',tiny('items.webp',12,28)),('{{TINY_CARDS}}',uri(cards,45))):
    assert h.count(k)==1,k;h=h.replace(k,v)
for k,v in(('{{CALC_CSS}}',open(f'{P}/tools/calc.css').read()),('{{CALC_JS}}',open(f'{P}/tools/calc.js').read()),('{{CALC}}',open(f'{P}/calc.json').read().replace('<','\\u003c'))):
    assert h.count(k)==1,k;h=h.replace(k,v)
open(f'{P}/index.html','w').write(h);print('index.html',len(h)//1000,'KB, data',len(data)//1000,'KB')
