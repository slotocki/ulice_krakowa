"""Few targeted pl.wikipedia lookups (>=3 s apart)."""
import requests,json,time,os
H={'User-Agent':'street-names-research/1.0'}
F='cache/wp.json'; C=json.load(open(F,encoding='utf8')) if os.path.exists(F) else {}
def get(**p):
    k=json.dumps(p,sort_keys=True)
    if k in C: return C[k]
    for i in range(6):
        r=requests.get('https://pl.wikipedia.org/w/api.php',params={'format':'json','formatversion':2,**p},headers=H,timeout=60)
        time.sleep(3)
        if r.status_code==200: C[k]=r.json(); json.dump(C,open(F,'w',encoding='utf8'),ensure_ascii=False); return C[k]
        w=int(r.headers.get('retry-after') or 0)+15; print(r.status_code,'wait',w); time.sleep(w)
