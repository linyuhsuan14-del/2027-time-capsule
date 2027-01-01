import os, sqlite3, secrets, time
from datetime import datetime, timezone, timedelta
from flask import Flask, request, jsonify, render_template_string
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from hashlib import scrypt
app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=100000
OPEN=int(datetime(2027,12,31,tzinfo=timezone(timedelta(hours=8))).timestamp())
DB=os.environ.get('CAPSULE_DB','capsules.db')
def db():
 c=sqlite3.connect(DB); c.execute('CREATE TABLE IF NOT EXISTS capsules (id TEXT PRIMARY KEY, salt BLOB, nonce BLOB, data BLOB)'); return c
def key(p,s): return scrypt(p.encode(),salt=s,n=16384,r=8,p=1,dklen=32)
@app.get('/')
def home(): return render_template_string(open(os.path.join(os.path.dirname(__file__),'index.html')).read())
@app.get('/api/time')
def clock(): return jsonify(now=time.time(),opens=OPEN)
@app.post('/api/seal')
def seal():
 if time.time()>=OPEN:return jsonify(error='封存期間已結束'),403
 j=request.get_json(silent=True) or {}; n=j.get('name',''); p=j.get('password',''); l=j.get('letter','')
 if not all(isinstance(x,str) for x in (n,p,l)) or not 1<=len(n.strip())<=80 or not 8<=len(p)<=128 or not 1<=len(l.strip())<=15000:return jsonify(error='請確認暱稱、密碼及信件長度'),400
 import json
 i=secrets.token_urlsafe(24); s=secrets.token_bytes(16); v=secrets.token_bytes(12); data=AESGCM(key(p,s)).encrypt(v,json.dumps({'name':n,'letter':l},ensure_ascii=False).encode(),i.encode())
 with db() as c:c.execute('INSERT INTO capsules VALUES (?,?,?,?)',(i,s,v,data))
 return jsonify(id=i)
@app.post('/api/open')
def unseal():
 if time.time()<OPEN:return jsonify(error='還沒到開信時間'),403
 j=request.get_json(silent=True) or {}; i=j.get('id',''); p=j.get('password','')
 if not isinstance(i,str) or not isinstance(p,str) or len(p)>128:return jsonify(error='資料不正確'),400
 with db() as c:r=c.execute('SELECT salt,nonce,data FROM capsules WHERE id=?',(i,)).fetchone()
 try:
  if not r:raise ValueError()
  import json
  return jsonify(json.loads(AESGCM(key(p,r[0])).decrypt(r[1],r[2],i.encode())))
 except Exception:return jsonify(error='膠囊編號或密碼不正確'),403
@app.after_request
def headers(r):
 r.headers['Cache-Control']='no-store';r.headers['Referrer-Policy']='no-referrer';r.headers['X-Content-Type-Options']='nosniff';return r
if __name__=='__main__':app.run(port=8000)
