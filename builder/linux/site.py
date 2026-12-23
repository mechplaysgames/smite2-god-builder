# Makes the app's copy of the page (fonts included, no outside links) with its version.json. Usage: site.py <page dir> <fonts dir> <out dir> <version> <notes>
import hashlib,json,os,re,shutil,sys
P,F,O,V,N=sys.argv[1:6];assert re.fullmatch(r'\d+\.\d+\.\d+',V)
shutil.rmtree(O,ignore_errors=True);os.makedirs(f'{O}/fonts');shutil.copytree(f'{P}/cards',f'{O}/cards');shutil.copytree(f'{P}/ab',f'{O}/ab')
for f in('gods.webp','items.webp','parts.webp'):shutil.copy(f'{P}/{f}',O)
css=''
for w in(400,600,700):shutil.copy(f'{F}/figtree/package/files/figtree-latin-{w}-normal.woff2',f'{O}/fonts');css+=f'@font-face{{font-family:Figtree;font-weight:{w};src:url(fonts/figtree-latin-{w}-normal.woff2)}}\n'
shutil.copy(f'{F}/marcellus/package/files/marcellus-latin-400-normal.woff2',f'{O}/fonts');css+='@font-face{font-family:Marcellus;src:url(fonts/marcellus-latin-400-normal.woff2)}\n'
for f in('figtree','marcellus'):shutil.copy(f'{F}/{f}/package/LICENSE',f'{O}/fonts/LICENSE-{f}')
open(f'{O}/fonts.css','w').write(css)
h=open(f'{P}/index.html').read()
csp="default-src 'self' data:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:"
h,n=re.subn(r'<link rel="preconnect"[^>]*>\n<script>\{const l=document\.createElement.*?</script>',lambda m:f'<meta http-equiv="Content-Security-Policy" content="{csp}"><link rel="stylesheet" href="fonts.css">',h,flags=re.S);assert n==1,'font loader not found'
open(f'{O}/index.html','w').write(h);L=[]
for d,_,fs in os.walk(O):
    for f in fs:b=open(f'{d}/{f}','rb').read();L.append(dict(path=os.path.relpath(f'{d}/{f}',O),sha256=hashlib.sha256(b).hexdigest(),size=len(b)))
json.dump(dict(version=V,notes=N,minApp='1.1.0',files=sorted(L,key=lambda x:x['path'])),open(f'{O}/version.json','w'),indent=1);print('site',V,len(L),'files')
