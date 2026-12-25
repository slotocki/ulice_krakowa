"""Bill (druk) PDFs without a usable text layer: render pages to PNG so the justification can be read or OCR-ed later."""
import json,sys,pymupdf
from fetch import cpath,ROOT
sys.stdout.reconfigure(encoding="utf8")
R=json.load(open(ROOT/"cache/acts_raw.json",encoding="utf8")); O=ROOT/"text/png/druk"; O.mkdir(parents=True,exist_ok=True); out={}
def usable(t): return len(t)>=60 and ("uchwał" in t or "Krak" in t or "KRAK" in t)
for i,a in R.items():
    if not isinstance(a,dict) or any(x["has_justification"] for x in a["druk_pdfs"]): continue
    for x in a["druk_pdfs"]:
        rec={"url":x["url"],"png":[]}
        try: doc=pymupdf.open(stream=cpath(x["url"]).read_bytes(),filetype="pdf")
        except Exception as e: rec["status"]="unreadable response: "+cpath(x["url"]).read_bytes()[:40].decode("latin1"); out.setdefault(i,[]).append(rec); continue
        if usable("".join(p.get_text() for p in doc)): continue
        rec["status"]="needs_ocr"; rec["pages"]=len(doc)
        for n,p in enumerate(doc,1):
            if len(doc)>12: rec["status"]="needs_ocr, not rendered (over 12 pages)"; break
            f=O/f"{i}_{x['url'].split('=')[-1]}_{n}.png"
            if not f.exists(): p.get_pixmap(dpi=110,colorspace=pymupdf.csGRAY).save(f)
            rec["png"].append("data/curation/evidence/bip/"+f.relative_to(ROOT).as_posix())
        out.setdefault(i,[]).append(rec)
json.dump(out,open(ROOT/"cache/druk_scans.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
print(len(out),"acts;",sum(len(r["png"]) for v in out.values() for r in v),"pages rendered"); [print(i,[(r["status"],r.get("pages")) for r in v]) for i,v in out.items()]
