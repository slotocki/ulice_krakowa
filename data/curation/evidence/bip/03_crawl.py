"""Fetch act pages, act PDFs and project (druk) PDFs. Reuses bytes already cached by S04-D. Resumable."""
import re, json, html, sys, time, glob
from pathlib import Path
from urllib.parse import urljoin, unquote
from fetch import fetch, cpath, ROOT, Blocked
import pymupdf
sys.stdout.reconfigure(encoding="utf8")
REPO=ROOT.parents[3]
def norm(u):
    u=unquote(html.unescape(u)).replace("https://www.bip.krakow.pl?","https://www.bip.krakow.pl/?")
    return re.sub(r"&metka=1$","",u)
old={}
for r in ("r03","r02","r01"):
    d=REPO/"data/curation/patches/S04-D"/r/"cache"
    for m in d.glob("*.json"):
        try: j=json.loads(m.read_text(encoding="utf8"))
        except Exception: continue
        if j.get("access_status")!="available" or j.get("http_status")!=200: continue
        f=m.with_suffix(".pdf" if j.get("format")=="pdf" else ".html")
        if f.exists():
            for u in (j.get("final_url"),j.get("url"),j.get("requested_url")):
                if u: old.setdefault(norm(u),f)
print("reusable S04-D files:",len(old))
stats={"reused":0,"fetched":0}
def get(u):
    p=cpath(u)
    if p.exists(): return p.read_bytes()
    if norm(u) in old:
        b=old[norm(u)].read_bytes(); p.write_bytes(b); stats["reused"]+=1
        with open(ROOT/"cache"/"index.jsonl","a",encoding="utf8") as f: f.write(json.dumps({"url":u,"file":p.name,"bytes":len(b),"reused_from":str(old[norm(u)].relative_to(REPO)).replace("\\","/")})+"\n")
        return b
    stats["fetched"]+=1; return fetch(u)
clean=lambda s:re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",re.sub(r"&#(\d+)(?![\d;])",r"&#\1;",s)))).strip()
PAGE="https://www.bip.krakow.pl/?dok_id=167&sub_dok_id=167&sub=uchwala&query=id%3D{}%26typ%3Du"
cat={r["bip_id"]:r for r in json.load(open(ROOT/"cache/catalogue.json",encoding="utf8"))}
sel=json.load(open(ROOT/"cache/selected.json",encoding="utf8"))
queue=[(r["bip_id"],"title") for r in sel]; seen={i for i,_ in queue}; out={}
T0=time.time(); LIMIT=70*60
def druk_text(b):
    try: d=pymupdf.open(stream=b,filetype="pdf")
    except Exception: return ""
    return "\n".join(p.get_text() for p in d)
def process(i,why):
    h=get(PAGE.format(i)).decode("utf8","replace")
    m=re.search(r"<h1>Uchwały Rady Miasta Krakowa</h1>(.*?)&laquo; Powrót",h,re.S); body=m.group(1) if m else ""
    parts=re.split(r"(Uchwały zmieniające:|Uchwały zmieniane:|Uchwały \w+:)",body)
    main=parts[0]; rel=[]
    cells=re.search(r"<td[^>]*>(.*?)</td>\s*<td>(.*?)</td>\s*<td[^>]*>\s*([\d-]+)",main,re.S)
    for lab,seg in zip(parts[1::2],parts[2::2]):
        for a in re.finditer(r'<a href="[^"]*query=id%3D(\d+)%26typ[^"]*">(.*?)</a>',seg,re.S):
            rel.append({"kind":lab.strip(":"),"bip_id":int(a.group(1)),"title":clean(a.group(2))})
    pdfs=[urljoin("https://www.bip.krakow.pl/",html.unescape(u)) for u in re.findall(r'href="([^"]*show_pdf\.php\?id=\d+)"',main)]
    names=re.findall(r'show_pdf\.php\?id=\d+">.*?</i>\s*([^<]*)</a>',main,re.S)
    dr=re.search(r'href="([^"]*sub=drukiuchw\d*[^"]*prid=\d+)"',body)
    rec={"bip_id":i,"selected_by":why,"number":clean(cells.group(1)) if cells else None,"title":clean(cells.group(2)) if cells else None,
         "page_date":cells.group(3) if cells else None,"page_url":PAGE.format(i),"pdf_urls":pdfs,"pdf_names":names,"related":rel,
         "archival":(re.search(r"Archiwalna:.*?<p>(\w+)</p>",main,re.S) or [None,None])[1],"druk_url":None,"druk_pdfs":[],"errors":[]}
    for u in pdfs:
        try: get(u)
        except Blocked: raise
        except Exception as e: rec["errors"].append(f"{u}: {e}")
    if dr:
        du=urljoin("https://www.bip.krakow.pl/",html.unescape(dr.group(1))); rec["druk_url"]=du
        try:
            dh=get(du).decode("utf8","replace")
            us=list(dict.fromkeys(urljoin("https://www.bip.krakow.pl/",html.unescape(u)) for u in re.findall(r'(?i)href="([^"]*show_pdfdoc\.php\?id=\d+)',dh)))
            for u in us[:4]:
                b=get(u); t=druk_text(b); has=bool(re.search(r"uzasadnieni",re.sub(r"\s","",t),re.I)); rec["druk_pdfs"].append({"url":u,"has_justification":has,"chars":len(t)})
                if has: break
        except Blocked: raise
        except Exception as e: rec["errors"].append(f"druk: {e}")
    return rec
if "--druk-only" in sys.argv:   # refresh of the druk part for an already finished crawl
    out={k:v for k,v in json.load(open(ROOT/"cache/acts_raw.json",encoding="utf8")).items() if isinstance(v,dict)}
    queue=[(int(k),v["selected_by"]) for k,v in out.items() if v.get("druk_url") and not any(q["has_justification"] for q in v["druk_pdfs"])]; seen|={int(k) for k in out}; out={str(k):v for k,v in out.items()}; print("druk refresh",len(queue))
n=0
while queue:
    if time.time()-T0>LIMIT: print("TIME LIMIT; remaining",len(queue)); break
    i,why=queue.pop(0)
    try: rec=process(i,why)
    except Blocked as e: print("BLOCKED",e); out["blocked"]=str(e); break
    except Exception as e: rec={"bip_id":i,"selected_by":why,"errors":[str(e)],"related":[],"pdf_urls":[]}
    out[str(i)]=rec; n+=1
    if why=="title":
        for r in rec["related"]:
            if r["bip_id"] not in seen: seen.add(r["bip_id"]); queue.append((r["bip_id"],"related_to:%d"%i))
    if n%20==0: print(n,"queue",len(queue),stats,round(time.time()-T0),"s",flush=True); json.dump(out,open(ROOT/"cache/acts_raw.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
json.dump(out,open(ROOT/"cache/acts_raw.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
print("DONE",n,stats,round(time.time()-T0),"s; errors:",sum(bool(r.get("errors")) for r in out.values() if isinstance(r,dict)))
