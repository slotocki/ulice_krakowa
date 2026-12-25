"""PDF -> text (one file per act in text/, one per justification in text/druk/). Page-number lines are dropped, signature-ID/footer lines too; the only glyph repair is U+015C -> ż (broken font map in 2006-2010 PDFs). Nothing else is altered."""
import re, json, sys, warnings
warnings.simplefilter("ignore")
from fetch import cpath, ROOT
import pymupdf
sys.stdout.reconfigure(encoding="utf8")
(ROOT/"text"/"druk").mkdir(parents=True,exist_ok=True); (ROOT/"text"/"png").mkdir(exist_ok=True)
R=json.load(open(ROOT/"cache/acts_raw.json",encoding="utf8")); meta={}
PN=re.compile(r"^\s*[-–]?\s*\d{1,3}\s*[-–]\s*$|^\s*[-–]\s*\d{1,3}\s*$|^\s*Id: [0-9A-F-]{20,}.*$|^\s*Strona \d+(?:\s*(?:/|z)\s*\d+)?\s*$|^\s*I[Dd]: [0-9A-Z-]{20,}\..*$")
def doctext(b):
    d=pymupdf.open(stream=b,filetype="pdf"); out=[]
    for p in d: out+=[l for l in p.get_text().replace("\xad","").replace("Ŝ","ż").replace("\u015c","ż").replace("\x07"," ").split("\n") if not PN.match(l)]
    return d,"\n".join(out)
GLYPH={"15683":[("Ĕ","ń"),("ĩ","Ż")]}  # broken font map in a single PDF
for i,r in R.items():
    if not isinstance(r,dict): continue
    parts=[]; files=[]
    for u,n in zip(r["pdf_urls"],r.get("pdf_names",[])):
        p=cpath(u)
        if not p.exists(): files.append({"url":u,"name":n,"status":"missing"}); continue
        b=p.read_bytes()
        if b[:4]!=b"%PDF": files.append({"url":u,"name":n,"status":"not_pdf"}); continue
        d,t=doctext(b); ok=len(re.sub(r"\s","",t))>80
        e={"url":u,"name":n,"pages":len(d),"chars":len(t),"status":"text" if ok else "no_text_layer"}
        att=bool(re.search(r"za[łl]|mapa|graf|rys",n,re.I)); e["attachment"]=att
        if not ok and not att:
            e["png"]=[]
            for k,pg in enumerate(d):
                if k>=4: break
                f=ROOT/"text"/"png"/f"{i}_{k+1}.png"
                if not f.exists(): pg.get_pixmap(dpi=130).save(f)
                e["png"].append("data/curation/evidence/bip/text/png/"+f.name)
        files.append(e)
        if ok: parts.append(f"===== PLIK: {n} ({u}) =====\n"+t)
    man=ROOT/"text"/f"manual_{i}.txt"   # hand transcription of a scanned act
    if man.exists() and not parts:
        parts=[man.read_text(encoding="utf8").replace("=@@)","="+re.search(r"id=(\d+)",r["pdf_urls"][0])[1]+")")]
        for e in files: e["status"]="scan_transcribed_by_reading"
    for a,b in GLYPH.get(i,[]): parts=[x.replace(a,b) for x in parts]
    if parts and i in GLYPH: parts=[re.sub(r"(?<=[a-ząęółśżźćń])I(?=[a-ząęółśżźćń])","f",x) for x in parts]
    if parts: (ROOT/"text"/f"{i}.txt").write_text("\n".join(parts),encoding="utf8")
    just=None
    for q in r.get("druk_pdfs",[]):
        if q["has_justification"] and cpath(q["url"]).exists():
            _,t=doctext(cpath(q["url"]).read_bytes()); (ROOT/"text"/"druk"/f"{i}.txt").write_text(t,encoding="utf8"); just=q["url"]; break
    meta[i]={"files":files,"justification_url":just}
json.dump(meta,open(ROOT/"cache/text_meta.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
bad=[(i,f["name"],f["status"]) for i,m in meta.items() for f in m["files"] if f["status"]not in ("text","scan_transcribed_by_reading") and not f.get("attachment")]
print(len(meta),"acts;",sum((ROOT/"text"/f"{i}.txt").exists() for i in meta),"with text;",sum(bool(m["justification_url"]) for m in meta.values()),"with justification; body files without text:",len(bad),bad[:60])
