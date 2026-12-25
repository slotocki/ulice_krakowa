"""Match provisions to local entities, attach act metadata, write naming_acts.json and assert the evidence invariants."""
import re, json, sys, datetime
from collections import Counter, defaultdict
from fetch import ROOT
sys.stdout.reconfigure(encoding="utf8")
REPO=ROOT.parents[3]; WS=lambda s:re.sub(r"\s+"," ",s).strip()
g=lambda v:v.get("pl") if isinstance(v,dict) else v
scoped=json.load(open(REPO/"data/curation/patches/S03-MIGRATION/staged/legacy_map.json",encoding="utf8"))["scoped"]
AB={"insp":"inspektora","gen":"generała","ks":"księdza","prof":"profesora","płk":"pułkownika","ppłk":"podpułkownika","dr":"doktora","bp":"biskupa","bpa":"biskupa","abp":"arcybiskupa","abpa":"arcybiskupa","inż":"inżyniera","mjr":"majora","por":"porucznika","ppor":"podporucznika","rtm":"rotmistrza","kpt":"kapitana","kard":"kardynała","hm":"harcmistrza","o":"ojca","pil":"pilota","bł":"błogosławionego","wlk":"wielkiego","adm":"admirała","kmdr":"komandora","s":"siostry","marsz":"marszałka","sierż":"sierżanta","św":"ŚW","świętego":"ŚW","świętej":"ŚW","świętych":"ŚW"}
TITLES={"generała","księdza","profesora","profesor","pułkownika","podpułkownika","doktora","doktor","biskupa","arcybiskupa","inżyniera","majora","porucznika","podporucznika","rotmistrza","kapitana","kardynała","harcmistrza","harcmistrzyni","ojca","pilota","marszałka","admirała","komandora","siostry","brata","prałata","prezydenta","sierżanta","błogosławionego","błogosławionej","podharcmistrza","inspektora","docenta","architekta","dyrektora"}
TW=[("ulica",r"(?:ulica\s|ulicy\s|ulicę\s|ul\.\s*|ul\s)"),("aleja",r"(?:al\.?|aleja|aleję|alei|alejki)\s"),("plac",r"(?:pl\.?|plac|placu)\s"),("osiedle",r"(?:os\.?|osiedle|osiedla|0siedle)\s"),("rondo",r"rondo\s"),("skwer",r"skwer\s"),("park",r"park\s"),("bulwar",r"bulwar\s"),("most",r"most\s"),("kładka",r"kładka\s"),("estakada",r"estakada\s"),("węzeł",r"węzeł\s"),("rynek",r"rynek\s"),("zaułek",r"zaułek\s"),("droga",r"drog[aę]\s")]
def split(name,dt=None):
    n=WS(name).replace("ul. ul.","ul."); 
    for t,p in TW:
        m=re.match(p,n,re.I)
        if m: return t,n[m.end():].strip()
    return dt,n
def toks(s,ab=True):
    s=re.sub(r"\((?:zarzecze|karmelicka)\)","",s.lower()); s=re.sub(r"\b0(?=[a-z])","o",s); s=s.replace("`","'")
    s=re.sub(r"[„”“\"’'.,()/–\-]+"," ",s); out=[]
    for w in s.split():
        if w in("im","imienia","ps","imię","imieniem"): continue
        out.append(AB.get(w,w) if ab else w)
    return tuple(out)
strip=lambda t:tuple(w for w in t if w not in TITLES) or t
nom=lambda t:tuple(re.sub(r"ą$","a",w) for w in t)
gen=lambda t:tuple(re.sub(r"(i?)ej$",r"\1a",w) if not re.search("kiej$|giej$",w) else re.sub(r"iej$","a",w) for w in t)
ENT=[]
for src,scope in(("krakow_streets","streets"),("krakow_landmarks","landmarks")):
    for f in json.load(open(REPO/f"data/{src}.geojson",encoding="utf8"))["features"]:
        p=f["properties"]; full=g(p.get("full_name")) or g(p["name"]); t,n=split(full)
        if scope=="streets":
            pre=(g(p.get("prefix")) or "").split()[0]; t=pre if pre!="ulica" else (t or "ulica"); n=g(p["name"]) if t in("ulica","aleja","plac","rondo") else n
        elif t is None: t=toks(full)[0]
        ENT.append({"ref":f"{scope}:{p['id']}","type":t,"full":full,"k1":toks(n),"k2":strip(toks(n))})
IDX=[defaultdict(list),defaultdict(list),defaultdict(list),defaultdict(list)]
for e in ENT:
    IDX[0][(e["type"],e["k1"])].append(e); IDX[1][(e["type"],e["k2"])].append(e); IDX[2][(e["type"],tuple(sorted(e["k2"])))].append(e); IDX[3][(e["type"],e["k1"][-1] if e["k1"] else "")].append(e)
ALIAS=json.load(open(ROOT/"aliases.json",encoding="utf8")) if (ROOT/"aliases.json").exists() else {}
def match(name,dt,genitive=False):
    if not name: return None,"no name in provision"
    if dt in ("ulica",None) and name in ALIAS or name in ALIAS:
        a=ALIAS[name]; return a["ref"],a["reason"]
    t,n=split(name,dt); k=toks(n)
    if not t: return None,"object type undetermined"
    vs=[(k,"")]; 
    if nom(k)!=k: vs.append((nom(k),", accusative in act"))
    if genitive: vs.append((gen(k),", genitive in act"))
    for kk,note in vs:
        for lv,(key,why) in enumerate(((kk,"exact normalized full name + type"),(strip(kk),"full name + type equal after removing titles/ranks"),(tuple(sorted(strip(kk))),"same name tokens in different order + type"))):
            c=IDX[lv].get((t,key),[])
            if len(c)==1:
                if lv==2 and len(key)<2: continue
                return c[0]["ref"],why+note
            if len(c)>1: return None,"ambiguous: "+", ".join(x["ref"] for x in c)
    # diagnostics only
    last=nom(k)[-1] if k else ""
    c=IDX[3].get((t,last),[]); o=[e for e in ENT if e["k2"]==strip(k) and e["type"]!=t]
    if o: return None,f"same name exists only as another object type: "+", ".join(f"{e['ref']} ({e['type']})" for e in o[:4])
    if c: return None,"no entity with this full name; same final word (not matched): "+", ".join(e["ref"] for e in c[:5])
    return None,"no current entity with this name and type"
MONTHS="stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia".split()
def adate(t):
    m=re.search(r"z\s+dnia\s+(\d{1,2})\s+("+"|".join(MONTHS)+r")\s+(\d{4})",t); return datetime.date(int(m[3]),MONTHS.index(m[2])+1,int(m[1])).isoformat() if m else None
def main():
    R={k:v for k,v in json.load(open(ROOT/"cache/acts_raw.json",encoding="utf8")).items() if isinstance(v,dict)}
    T=json.load(open(ROOT/"cache/text_meta.json",encoding="utf8")); P=json.load(open(ROOT/"cache/provisions_raw.json",encoding="utf8"))
    MAN=json.load(open(ROOT/"manual_rows.json",encoding="utf8")) if (ROOT/"manual_rows.json").exists() else {"replace_quotes":[],"rows":[]}
    drop={(d["bip_id"],d["quote_starts"]) for d in MAN["replace_quotes"]}
    DIRECTIONAL={20364,20398,20462,20722,21921,23560,24417,24745,11840,16110,16509}
    for p in P:
        o=p.get("old")
        if o and not re.match(r"\s*(?:ul|al|pl|os)\.",o,re.I):
            m=re.search(r"\b(?:ul|al|pl|os)\.\s*\S.*$",o); p["old"]=m[0] if m and len(m[0])<len(o) and " i ul" not in o else o
        if p["action"]=="abolishes" and p["old"]: p["old"]=re.sub(r"^ul\.\s+ul\.","ul.",re.split(r" dla drogi",p["old"])[0])
        if p["bip_id"]==11596 and p.get("old")=="ulicy": p["old"]="ul. Zatyka"
        if p["bip_id"]==12343 and "ywa." in (p.get("old") or ""): p["old"]=None; p["note"]="name illegible: damaged glyphs in the PDF ('ul. <207>ywa.')"
        if p.get("new"):   # double surnames / 'Deptak' written with a spaced hyphen
            q=WS(p["quote"]); k=q.find(p["new"]); k=max([x.start() for x in re.finditer(re.escape(p["new"])+r"\s*[-–]\s*[A-ZŁŚŻŹĆ]",q)],default=k); m=re.match(r"(\s*[-–]\s*[A-ZŁŚŻŹĆ][^/]{0,40}?)\s*/\s*wg",q[k+len(p["new"]):]) if k>=0 else None
            if m: p["new"]+=m[1]; p["loc"]=re.sub(r"^\s*[A-ZŁŚŻŹĆ]\w+\s*/wg[^/]*/\s*[-–]?\s*","",p.get("loc") or "") or None
        if p["object_type"] is None and p["action"]=="amends" and p.get("new"): p["object_type"]="ulica"
        if p["bip_id"] in DIRECTIONAL: p["action"],p["sub"],p["subject"]="other",None,None
    P=[p for p in P if not any(p["bip_id"]==b and p["quote"].startswith(q) for b,q in drop)]+[dict(m,manual=True) for m in MAN["rows"]]
    acts={}; prov=[]; reviewed=[]; warn=[]
    SC=json.load(open(ROOT/"cache/druk_scans.json",encoding="utf8")) if (ROOT/"cache/druk_scans.json").exists() else {}
    WHY={"26680":"fixes boundaries and regulation of an already named park (named by bip:uchwala:11330 par. 2 item 87)","22034":"amends only the regulation of a park","28010":"amends only the regulation of a park"}
    byact=defaultdict(list)
    for p in P: byact[p["bip_id"]].append(p)
    for i,r in R.items():
        f=ROOT/"text"/f"{i}.txt"; txt=f.read_text(encoding="utf8") if f.exists() else ""
        naming=[p for p in byact.get(int(i),[])]
        if not naming or (r["selected_by"]!="title" and not any(p["action"] in("names","renames","abolishes") for p in naming)):
            reviewed.append({"act_id":"bip:uchwala:"+i,"number":r.get("number"),"title":r.get("title"),"page_url":r.get("page_url"),"why_no_provisions":"no text layer / no file" if not txt else WHY[i] if i in WHY else "no naming provision in text"}); continue
        d=adate(txt); 
        if d!=r.get("page_date"): warn.append((i,"text date",d,"page date",r.get("page_date")))
        jf=ROOT/"text"/"druk"/f"{i}.txt"; jt=None; ju=T[i].get("justification_url")
        if jf.exists():
            j=jf.read_text(encoding="utf8"); m=re.search(r"(?m)^\s*(?:U\s*Z\s*A\s*S\s*A\s*D\s*N\s*I\s*E\s*N\s*I\s*E|Uzasadnienie)\b",j); jt=WS(j[m.start():]) if m else None
            if not jt: ju=None
        if jf.exists() and not jt:
            m=re.search(r"treść Uzasadnienia otrzymuje brzmienie:",j)
            if m: jt=WS(j[m.start():]); ju=T[i].get("justification_url")
        if not jt and txt:
            m=re.search(r"(?m)^\s*(?:U\s*Z\s*A\s*S\s*A\s*D\s*N\s*I\s*E\s*N\s*I\s*E|Uzasadnienie)\s*$",txt)
            if m: jt=WS(txt[m.start():]); ju=r["pdf_urls"][0]
        nt=re.search(r"UCHWAŁA\s+N[Rr]\s+([CLXVI]+\s*/\s*\d+\s*/\s*\d{2,4})",txt,re.I); nt=re.sub(r"\s","",nt[1]) if nt else None
        acts[i]={"act_id":"bip:uchwala:"+i,"number":r["number"],"number_in_act_text":nt if nt and nt!=re.sub(r"\s","",r["number"]) else None,"date_adopted":d or r.get("page_date"),"date_source":"act text" if d else "BIP page","title":r["title"],"page_url":r["page_url"],"pdf_url":(r["pdf_urls"] or [None])[0],"other_pdf_urls":r["pdf_urls"][1:],
          "local_text_path":f"data/curation/evidence/bip/text/{i}.txt","text_status":T[i]["files"][0]["status"] if T[i]["files"] else None,"archival_flag_on_bip":r.get("archival"),"druk_url":r.get("druk_url"),"justification_text":jt,"justification_url":ju,"justification_status":"text" if jt else "scan_needs_ocr" if i in SC else "druk_without_justification_text" if r.get("druk_url") else "no_druk_link_on_bip","justification_scans":SC.get(i) if not jt else None,
          "related_acts":[{"kind":x["kind"],"act_id":f"bip:uchwala:{x['bip_id']}"} for x in r["related"]]}
        for p in naming:
            a=p["action"]; act_name=p.get("new"); ref=None
            if a in("names","renames") or (a=="amends" and act_name): 
                ref,why=match(act_name,p.get("object_type"))
                if a=="amends": why="amended wording only; "+why
            elif a=="abolishes":
                x,w=match(p.get("old"),p.get("object_type"),True); why="name abolished" + (f"; a current entity has the same name but this act abolished the name of (possibly another) object: {x}" if x else "")
            elif p.get("struck"): x,w=match(p["struck"],p.get("object_type")); why="earlier provision struck out, not a naming"+(f"; name also carried by {x}" if x else "")
            elif p.get("subject"): ref,why=match(p["subject"],p.get("object_type"),True); why="course of an existing street described, not a naming; "+why
            elif a=="other": why="directional or policy provision, no name given by it"
            else: why="amending provision without a parsed name"
            prov.append({"act_id":"bip:uchwala:"+i,"paragraph":"§ "+str(p["par"]),"quote":p["quote"],"context_quote":p.get("context") or None,"action":a,"amend_kind":p.get("sub") if a=="amends" else None,"object_type":p.get("object_type"),"new_name":act_name,"old_name":p.get("old") or (p.get("struck") if a=="amends" else None),"subject_name":p.get("subject"),"pesel_name":p.get("pesel_name"),"location":p.get("loc"),"legacy_ref":ref,"entity_key":scoped.get(ref) if ref else None,"match_reason":why,"note":p.get("note"),"parsed":"by_hand" if p.get("manual") else "script"})
    # cross notes: several acts giving the same entity, strikes and abolitions
    ent=defaultdict(list)
    for p in prov:
        if p["legacy_ref"] and p["action"] in("names","renames"): ent[p["legacy_ref"]].append(p)
    for k,v in ent.items():
        ids=sorted({p["act_id"] for p in v},key=lambda a:acts[a.split(":")[-1]]["date_adopted"])
        if len(ids)>1:
            for p in v: p["other_acts_same_entity"]=[a for a in ids if a!=p["act_id"]]
    for s in json.load(open(ROOT/"strikes.json",encoding="utf8")) if (ROOT/"strikes.json").exists() else []:
        hit=[p for p in prov if p["act_id"]==s["target_act"] and (p["new_name"]==s["new"] if "new" in s else p["quote"].startswith(s["target_quote_starts"]))]; assert len(hit)==1,(s,len(hit))
        hit[0]["later_modified_by"]={"act_id":s["by_act"],"effect":s["effect"]}
        if s.get("legacy_ref"): hit[0]["legacy_ref"]=s["legacy_ref"]; hit[0]["entity_key"]=scoped[s["legacy_ref"]]; hit[0]["match_reason"]="linked through the later rewording by "+s["by_act"]
        if s["effect"] in("struck","abolished"): hit[0]["legacy_ref_before_strike"]=hit[0]["legacy_ref"]; hit[0]["legacy_ref"]=hit[0]["entity_key"]=None; hit[0]["match_reason"]=("provision later struck out by " if s["effect"]=="struck" else "name later abolished by ")+s["by_act"]+"; "+hit[0]["match_reason"]
    key=lambda a:(a["date_adopted"],a["act_id"]); A=sorted(acts.values(),key=key); order={a["act_id"]:n for n,a in enumerate(A)}; prov.sort(key=lambda p:order[p["act_id"]])
    # assertions
    cache={}
    for a in A:
        datetime.date.fromisoformat(a["date_adopted"]); cache[a["act_id"]]=WS((REPO/a["local_text_path"]).read_text(encoding="utf8"))
    for p in prov:
        assert WS(p["quote"]) and WS(p["quote"]) in cache[p["act_id"]],p["quote"][:90]
        if p["context_quote"]: assert WS(p["context_quote"]) in cache[p["act_id"]]
        if p["new_name"] and p["parsed"]=="script": 
            if p["new_name"].replace("imię ","") not in p["quote"]: warn.append(("name not literal",p["act_id"],p["new_name"]))
        assert not p["legacy_ref"] or p["entity_key"],p["legacy_ref"]
    json.dump({"generated_at":datetime.datetime.now().astimezone().isoformat(timespec="seconds"),"acts":A,"provisions":prov,"reviewed_without_provisions":reviewed},open(ROOT/"naming_acts.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
    print("acts",len(A),"provisions",len(prov),Counter(p["action"] for p in prov),"reviewed w/o",len(reviewed))
    E={p["legacy_ref"] for p in prov if p["legacy_ref"] and p["action"] in("names","renames")}; print("entities named/renamed: streets",sum(e.startswith("streets") for e in E),"landmarks",sum(e.startswith("land") for e in E),"| any link",len({p["legacy_ref"] for p in prov if p["legacy_ref"]}))
    print("justifications",sum(bool(a["justification_text"]) for a in A)); print("warn",len(warn)); [print("  W",w) for w in warn[:60]]
    return A,prov
if __name__=="__main__": main()
