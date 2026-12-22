# Puts a site made by site.py into the update repository, stored by checksum so a half-finished push can't mix versions. Usage: publish.py <site dir> <repo dir>
import json,os,shutil,sys
S,R=sys.argv[1:3];m=json.load(open(f'{S}/version.json'));U=f'{R}/update';os.makedirs(f'{U}/files',exist_ok=True)
for f in m['files']:
    t=f"{U}/files/{f['sha256']}"
    if not os.path.exists(t):shutil.copy(f"{S}/{f['path']}",t)
keep={f['sha256'] for f in m['files']};old=[f for f in os.listdir(f'{U}/files') if f not in keep]
json.dump(m,open(f'{U}/latest.json','w'),indent=1);print('update',m['version'],'ready to push;',len(old),'files from earlier versions kept')
