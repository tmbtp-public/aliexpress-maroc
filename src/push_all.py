import base64, json, os, urllib.request, urllib.error
TOKEN = open('/tmp/token_raw.txt').read().strip()
OWNER, REPO = 'tmbtp-public', 'aliexpress-maroc'
root = '/tmp/site/dist'
def api(path, method='GET', body=None):
    req = urllib.request.Request('https://api.github.com/repos/%s/%s/%s' % (OWNER, REPO, path),
        data=body, method=method,
        headers={'Authorization':'Bearer '+TOKEN,'Accept':'application/vnd.github+json',
                 'Content-Type':'application/json','User-Agent':'instinct'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)
files=[]
for dirpath,_,fs in os.walk(root):
    for f in fs:
        files.append(os.path.relpath(os.path.join(dirpath,f),root).replace(os.sep,'/'))
ok=err=0
for rel in sorted(files):
    data = base64.b64encode(open(os.path.join(root,rel),'rb').read()).decode()
    payload={"message":"Update %s"%rel,"content":data}
    try:
        payload["sha"]=api('contents/'+rel)['sha']
    except urllib.error.HTTPError as e:
        if e.code!=404: print("GETfail",rel,e.code); err+=1; continue
    try:
        api('contents/'+rel,'PUT',json.dumps(payload).encode()); ok+=1
    except urllib.error.HTTPError as e:
        print("PUTFAIL",rel,e.code,e.read()[:200].decode('utf-8','replace')); err+=1
print("ok",ok,"err",err,"total",len(files))
