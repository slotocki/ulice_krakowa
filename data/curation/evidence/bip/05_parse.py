"""Act text -> individual naming provisions. Output cache/provisions_raw.json (before entity matching)."""
import re, json, sys
from collections import Counter
from fetch import ROOT
sys.stdout.reconfigure(encoding="utf8")
WS=lambda s:re.sub(r"\s+"," ",s).strip()
R={k:v for k,v in json.load(open(ROOT/"cache/acts_raw.json",encoding="utf8")).items() if isinstance(v,dict)}
MON={m:i+1 for i,m in enumerate("stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia".split())}
TYPES=[("ulica",r"ul\b\.?|ulic\w*"),("aleja",r"al\b\.?|alej\w*|alei"),("plac",r"pl\b\.?|plac\w*"),("osiedle",r"os\b\.|[o0]siedl\w*"),("rondo",r"rond\w*"),("skwer",r"skwer\w*"),
 ("park",r"park\w*"),("bulwar",r"bulwar\w*"),("most",r"most(?:u|owi|em|ami|om|ów|y)?\b"),("kładka",r"kładk\w*|kładc\w*"),("estakada",r"estakad\w*"),("węzeł",r"węz\w*"),("rynek",r"ryn(?:ek|ku|kowi)\b"),
 ("zaułek",r"zaułe?k\w*"),("droga",r"drog\w*"),("trakt",r"trakt\w*"),("planty",r"plant\w*"),("zjazd",r"zjazd\w*"),("ogród",r"ogr[óo]d\w*"),("błonia",r"błoni\w*"),("wiadukt",r"wiadukt\w*"),("tunel",r"tunel\w*"),("źródło",r"źródł\w*"),("las",r"las(?:ek|u)?\b"),("polana",r"polan\w*"),("bulwar",r"bulwar\w*")]
TP=[(t,re.compile(r"(?<!\w)(?:"+p+")",re.I)) for t,p in TYPES]
OBJW=r"(?:ul\.?|ulic\w+|al\.|alej\w+|alei|pl\.|plac\w*|os\.|[o0]siedl\w*|rond\w*|skwer\w*|park\w*|bulwar\w*|most\w*|kładk\w*|estakad\w*|węz\w+|rynek|rynku|zaułe?k\w*|drog\w+|trakt\w*|planty|zjazd\w*|ogród|błonia|mały rynek)"
def otype(name,ctx=""):
    n=name.strip(" „”\"'(")
    if re.match(r"mały rynek",n,re.I): return "rynek"
    for t,p in TP:
        if p.match(n): return t
    for c in (ctx if isinstance(ctx,(list,tuple)) else [ctx]):
        best=None
        for t,p in TP:
            m=p.search(c or "")
            if m and (best is None or m.start()<best[0]): best=(m.start(),t)
        if best: return best[1]
    return None
MK=re.compile(r"^\s*(?:(\d{1,3})\s*([/).])(?!\d)|([a-z])\s*([/)])|([-–•\uf02d])\s*)\s*(?=\S)")
def body(txt):
    t=txt.split("===== PLIK:")[1]; t=t.split("=====\n",1)[1]
    m=re.search(r"co\s+następuje\s*:?",t) or re.search(r"uchwala\s*:?",t); return t[m.end():] if m else t
def paragraphs(b):
    """split into § blocks"""
    out=[]; cur=None
    for l in b.split("\n"):
        m=re.match(r"^\s*§\.?\s*(\d+\w?)\s*\.?\s*(.*)$",l)
        if m and (cur is None or not cur["q"]): cur={"n":m.group(1),"lines":[m.group(2)] if m.group(2).strip() else [],"q":0}; out.append(cur); continue
        if cur is None: cur={"n":"0","lines":[],"q":0}; out.append(cur)
        cur["lines"].append(l)
    return out
def split_items(lines):
    """tree of items: list of dicts(level, marker, text, parents)"""
    items=[{"lv":0,"mk":None,"kind":"root","txt":[]}]; stack=[items[0]]; quote=False
    ll=[]; 
    for l in lines:
        if ll and re.match(r"^\s*(?:\d{1,3}\s*[/).]|[a-z]\s*[/)])\s*$",ll[-1]): ll[-1]+=" "+l
        else: ll.append(l)
    for l in ll:
        if not l.strip(): continue
        m=MK.match(l); new=False
        joined=WS(" ".join(stack[-1]["txt"]))
        inq=joined.count("„")+joined.count('"')%2>joined.count("”")+0 if joined else False
        if m and not inq:
            if m.group(1): kind="num"+m.group(2)
            elif m.group(3): kind="let"
            else: kind="dash"
            if kind=="dash":
                sib=[s for s in stack if s["kind"]=="dash"]
                new=joined.endswith(":") or bool(sib)
                if new and not sib and re.match(r"\s*[-–]\s*(położon|od |u zbieg|była|był |miała|nazwa)",l): new=False
                if sib and not joined.endswith((",",";",".",":")): new=False
            elif kind.startswith("num"):
                n=int(m.group(1)); sib=[s for s in stack if s["kind"]==kind]
                last=sib[-1]["num"] if sib else 0
                new=(n==1) or (0<n-last<=3) or (sib and n==last)
                if not sib and n!=1: new= n<=2 and joined.endswith((":",".",",",";"))
            else: new=True
        if new:
            sib=[k for k,s in enumerate(stack) if s["kind"]==kind]
            if sib and not (kind.startswith("num") and int(m.group(1))==1 and stack[-1]["kind"]!=kind and False): stack=stack[:sib[-1]]
            it={"lv":len(stack),"mk":m.group(0),"kind":kind,"txt":[l],"num":int(m.group(1)) if m.group(1) else None,"parent":stack[-1]}
            items.append(it); stack.append(it)
        else: stack[-1]["txt"].append(l)
    for it in items: it["text"]=WS(" ".join(it["txt"])); it["leaf"]=True
    for it in items:
        if it.get("parent"): it["parent"]["leaf"]=False
    return items
VERB=[("strike",r"skreśla się|skreślić|skreśleni[ae] w|uchyla się|traci moc"),("reword",r"otrzymuj[eą]\s+(?:nowe\s+)?brzmienie|zastępuje się|dodaje się|w miejsce zapisu|nadaje się brzmienie"),
 ("abolishes",r"zn(?:osi|iesi) się|znosz[ąe] się|zniesienia nazw|likwiduje się"),
 ("renames",r"zmienia się|zmiany nazwy |zmieniając zapis|dokonuje się (?:następując\w+ )?zmian|zmieniając (?:nazwę|ul|pl|al)|wprowadza się następując\w+ zmian|przemianowuje się|przywraca się"),
 ("names",r"nada[jw]\w+ się|nadania nazwy|nadać|nadaj[eę]\w*|otrzymuj[eą]|ustala się następujące nazwy|nazywa się|tworzy się miejski park|proponuje się nazw"),
 ("route",r"przedłuża się|ustala się aktualn|prostuje się|ustala się przebieg|wydłuża się|ustala się ciąg|ustalając ciąg|korekt[yę] przebiegu|ustala się|ustala się przebieg")]
VR=[(a,re.compile(p,re.I)) for a,p in VERB]
def mode(t,last=False):
    """governing verb: strike/reword win; otherwise first verb of an item, last verb of an introductory clause"""
    best=None
    for a,p in VR:
        ms=list(p.finditer(t))
        if ms and a in("strike","reword"): return a
        if ms:
            s=ms[-1].start() if last else ms[0].start()
            if best is None or (s>best[0] if last else s<best[0]): best=(s,a)
    return best[1] if best else None
def cname(s):
    s=WS(s); s=re.split(r"\s*[/(]\s*(?:wg|według)\.?\s*pesel",s,flags=re.I)[0]; s=re.split(r"\s+wg\.? pesel",s,flags=re.I)[0]
    s=re.sub(r"\s*[/(]\s*(?:zgodnie|załącznik|pesel).*$","",s,flags=re.I)
    s=s.strip(" ,;:/–-"); s=re.sub(r"^[„\"“](.*)[”\"“]$",r"\1",s) if not re.search(r"[„\"“].*[„\"“]",s[1:]) or s.count("„")==1 else s
    if s.endswith(".") and not re.search(r"(?:\b\w{1,4})\.$",s): s=s[:-1]
    return s.strip(" ,;:")
PES=r"(?:\s*[/(]?\s*(?:wg|według)\.?\s*pesel[^/)–-]{0,90}?[^/)]{0,60}[/)])?"
def parse_leaf(it,intro,act):
    t=re.sub(MK,"",it["text"],1) if it["mk"] else it["text"]
    own=mode(t); inh=mode(intro,True) if intro else None; m=own or inh
    rows=[]; add=lambda **k:rows.append(k)
    base=WS(t)
    if m is None: return [],m
    if m in("strike","reword","route"):
        nm=old=None
        if m=="route":
            y=re.search(r"(?<!\w)("+OBJW+r"[\s„\"]+[^/(,]+?)(?:\s*[/(,]|\s[-–]\s|\sna\s|$)",base,re.I); nm=y and cname(y[1])
            return [dict(action="amends",new=None,old=None,subject=nm,loc=base,sub="route")],m
        z=re.split(r"brzmienie:?|o treści:?|zapis(?:em)?:?\s*„",base)
        tail=re.sub(r"^[\s„\"”]*(?:\d+\s*[/).]|[a-z]\)|[-–])?\s*","",z[-1].lstrip(" ,„\"”")) if len(z)>1 else ""
        tail=re.sub(r"^Nadaje się (?:następując\w+ )?nazw\w*:?\s*","",tail)
        y=re.search(r"w miejsce zapisu\s*[„\"]?(.+?)[”\"]?\s*[-–]\s*zapis\w*(?: w brzmieniu)?\s*[„\"]?(.+?)[”\",.]*$",base)
        if y and "położonej" not in y[1]: old,nm=[cname(re.sub(r"^\d+\.\s*|^na |\s*\.\.\.$","",k.strip(" .,”"))) for k in (y[1],y[2])]
        elif tail and (re.match(OBJW+r"[\s„\"]",tail,re.I) or re.match(r"[A-ZŁŚŻŹĆ][^,]{2,60}? [-–] (?:ulic|położon|przeczn|stanow)",tail)):
            if re.search(r"\sna (?:ul|al|pl|os)\.",tail,re.I) and not re.search("położon",tail):
                r0,_=parse_leaf({"mk":None,"text":"Zmienia się nazwę "+tail.strip("”\". ")},"",act); old,nm=r0[0].get("old"),r0[0].get("new")
            else:
                r0,_=parse_leaf({"mk":None,"text":tail},"Nadaje się nazwę",act); nm=r0[0].get("new") if r0 else None
        return [dict(action="amends",new=nm if m=="reword" else None,old=old,struck=nm if m=="strike" else None,loc=None,sub=m)],m
    if m=="abolishes":
        x=re.sub(r"^.*?(?:zn(?:osi|iesi) się|likwiduje się|zniesienia)\s*(?:(?:niżej wymienione|następując\w+)\s*)?(?:nazw\w*)?\s*:?\s*","",base,flags=re.I|re.S) if own=="abolishes" else base
        if own=="abolishes" and re.match(r",|w Dz|nie ist|i Dz|Krowodrza",x):
            y=re.search(r"(?<!\w)"+OBJW+r"[\s„\"]+[^/(]+.*$",x,re.I); x=y[0] if y else x
        y=re.match(r"[„\"]([^”\"]+)[”\"]\s*(.*)$",x)
        if y: return [dict(action="abolishes",new=None,old=cname(y[1]),loc=y[2] or None)],m
        x=re.sub(r"^(?:w )?Dzielnic\w+ [XVI]+(?: i Dzielnic\w+ [XVI]+)?:?\s*","",x)
        p=re.split(r"\s*[/(]\s*wg\.?\s*pesel|\s*/|\s*[-–]\s+|(?<=\w)[-–](?=\s)|,|\s\(|\s(?:położon|obecnie|nadan)",x,1,flags=re.I)[0]
        return [dict(action="abolishes",new=None,old=cname(p),loc=x[len(p):].strip(" ,;-–") or None)],m
    if m=="renames":
        x=base
        y=re.search(r"nazwę (?:placu|ulicy)?:?\s*(.+?)\s+i nadaje się nową nazwę[^:]*:\s*(.+?)\s*(?:/wg|$)",x)
        if y: return [dict(action="renames",old=cname(y[1]),new=cname(y[2]),loc=x[y.end():])],m
        y=re.search(r"[„\"](.+?)[”\"].*?zmienia się na [„\"](.+?)[”\"]",x)
        if y: return [dict(action="renames",old=cname(y[1]),new=cname(y[2]),loc=None)],m
        y=re.search(r"nazwę:?\s*(.+?)\s+przywraca się.*?nazwę:?\s*(.+?)\.?$",x) or re.search(r"Przywraca się (ulicy .+?) pełną nazwę\s*-\s*(.+?)\.?$",x)
        if y: return [dict(action="renames",old=cname(y[1]),new=cname(y[2]),loc=None)],m
        x=re.sub(r"^.*?(?:zmienia się|dokonuje się|zmiany|zmieniając(?: zapis)?)(?:,?\s*w Dzielnic[^„\"]{3,60}?,?\s*(?=nazw))?\s*(?:następując\w+\s*)?(?:dotychczasow\w+\s*)?(?:nazw\w*)?\s*:?\s*","",x,1,flags=re.I) if own else x
        # last ' na <OBJ> Name'
        c=[z for z in re.finditer(r"(?:^|[\s,–-])na(?:\s+|(?=[-–]))(?:nazwę\s*:?\s*)?(?:[-–]\s*)?(?=[„\"]?"+OBJW+r"[\s„\"]+[\w0-9„\"])",x,re.I)]
        if c:
            z=c[-1]; old=x[:z.start()]; new=x[z.end():]
            for z2 in c:   # prefer first ' na ul.' preceded by dash
                if re.search(r"[-–]\s*$",x[:z2.start()+1]): z=z2; old=x[:z.start()]; new=x[z.end():]; break
            new=re.split(r"\s*[/(]\s*wg\.?\s*pesel|,\s|;|\s[-–]\s|\s/|\s(?:położon|w Dzielnic|zgodnie|na odcinku|dla )",new,1,flags=re.I)[0]
            o=re.split(r"\s*[/(]\s*wg\.?\s*pesel|\s[-–]\s|\s/|,\s|\s(?:położon|na odcinku|na odc|w Dzielnic|od skrzyż|nadaną)",old.strip(" -–"),1,flags=re.I)[0]
            if not re.match(OBJW,o.strip(" „"),re.I):
                y=re.search(r"(?<!\w)"+OBJW+r"[\s„\"]+[^/(]+",old)
                if y and len(o)>25: o=re.split(r"\s[-–]\s|,\s|\s(?:położon|na odcinku|w Dzielnic|od )",y[0],1)[0]
            return [dict(action="renames",old=cname(o),new=cname(new),loc=WS(old.strip(' -–')[len(o):]).strip(" ,;-–") or None)],m
        return [dict(action="renames",old=None,new=None,loc=None,sub="unparsed")],m
    # names
    y=re.search(r"(?:nazwę:|o nazwie)\s*[„\"]([^”\"]+)[”\"]",base)
    if y and own=="names" and y.start()>25: return [dict(action="names",new=cname(y[1]),old=None,loc=(base[:y.start()]+base[y.end():]).strip())],m
    if own=="names" and re.search(r"niżej wymien",base) and re.search(r"/\s*wg\.?\s*pesel",base,re.I):
        h=re.split(r"\s*/\s*wg\.?\s*pesel",base,1,flags=re.I); z=list(re.finditer(r"(?<!\w)"+OBJW+r"[\s„]+",h[0],re.I))
        if z: return [dict(action="names",new=cname(h[0][z[-1].start():]),old=None,loc=re.sub(r"^[^/]*/\s*[-–]?\s*","",h[1]) or None)],m
    if own=="names":
        y=re.search(r"nada[jw]\w+ się\s*(?:następując\w+\s*)?(?:nazw\w+\s*)?niżej wymien\w+[^:]*:\s*(.+)$",base,re.I) or re.search(r"nada[jw]\w+ się\s+(?!nazw|następ|imię)[^:]{5,300}?\bnazwę\b\s*[:\-–]?\s*(.+)$",base,re.I) or re.search(r"(?:nada[jw]\w+ się|otrzymuj[eą]|nadaję się|nadania)\s*(?:następując\w+\s*)?(?:nazwę|nazwa|imię|nazwy)?\s*[:\-–]?\s*(.*)$",base,re.I|re.S)
        pre=base[:y.start()] if y else ""; x=y[1] if y else base
        x=re.sub(r"^nazwę\s*:?\s*","",x)
    else: pre="";x=base
    imie=bool(re.search(r"imię",base[:60])) and own=="names"
    q=re.match(r"[„\"“]([^”\"]{3,120})[”\"]",x)
    # style: 'description - ulica NAME.'
    named=re.match(r"[A-ZŁŚŻŹĆ0-9][^,/:]{2,60}?\s*[-–]\s*(?:/|ulic|położon|rond|skwer|przeczn|projekt|biegn)",x)
    if not q and not named and not re.match(r"[„\"“]?"+OBJW+r"[\s.„\"]",x,re.I) or re.match(r"(?:ulic[yi]|ulica (?:łącz|stan|prow|będ|równ|bieg)|rondu|placowi|przecznic|nowa ulica|most na|plac przed|rondo u|skwerowi|osiedlu)",x,re.I) and not pre:
        z=list(re.finditer(r"(?:[-–:]\s*|\bnazwę:?\s*)("+OBJW+r"\s*[^-–:]*?(?:[-–]\s?\w[^-–:]*)?|Planty [^.]*|Port \w+|Młynówka \w+)\s*[.,;]?$",x,re.I))
        if z:
            nm=z[-1][1]; return [dict(action="names",new=cname(nm),old=None,loc=x[:z[-1].start()].strip(" ,-–:"))],m
    if q: nm=q[1]; rest=x[q.end():]
    else:
        p=re.split(r"\s*[/(]\s*(?:wg|według)\.?\s*pesel|\swg pesel|\s[-–]|(?<=\w)[-–](?=\s|położ)|\s/|/zał|,\s|;|\s\(|\s(?:dla |skwerowi|bezimienn|położon|biegn|obszarowi|ulicy|placowi|rondu|terenowi|zieleńcowi|przecznic|działce|§|na odcinku|stanowiąc|w Dzielnic)|(?<=[a-ząęółśżźćń]{4})(?<!prof)(?<!insp)\.\s(?-i:(?=[A-Z§]))",x,1,flags=re.I)[0]; nm=p; rest=x[len(p):]
    rest=re.sub(r"^\s*[/(]?\s*(?:wg|według)\.?\s*pesel[^/)]*[/)]","",rest,flags=re.I).strip(" ,;-–\uf02d")
    if len(nm)<3: return [dict(action="names",new=None,old=None,loc=None,sub="unparsed")],m
    return [dict(action="names",new=("imię " if imie else "")+cname(nm),old=None,loc=(WS(pre)+" " if pre.strip() else "")+rest or None,imie=imie)],m
OUT=[]; LOG=[]
def run():
    for i,r in R.items():
        f=ROOT/"text"/f"{i}.txt"
        if not f.exists(): continue
        txt=f.read_text(encoding="utf8"); n=WS(txt)
        for p in paragraphs(body(txt)):
            full=WS(" ".join(p["lines"]))
            if re.search(r"wchodzi w (?:życie|terminie)|Wykonanie uchwały powierza|traci moc|Regulamin|napojów alkohol|granice Parku obejm|granic Parku|winien być",full) and not re.search(r"nada[jw]\w+ się|zmienia się naz|znosi się|otrzymuje brzmienie|skreśla",full,re.I): continue
            items=split_items(p["lines"])
            for it in items:
                if not it["leaf"]:
                    continue
                ch=[]; q=it.get("parent")
                while q: ch.append(q); q=q.get("parent")
                intro=""; iv=None
                for a in ch:
                    if mode(a["text"]): intro=a["text"]; break
                ctx=" ".join(WS(a["text"]) for a in reversed(ch) if a["text"])
                if not it["text"] or len(it["text"])<4: continue
                rows,m=parse_leaf(it,intro,r)
                amend_ctx=mode(ctx) in("strike","reword")
                for w in rows:
                    w.pop('imie',None); w.update(bip_id=int(i),par=p["n"],quote=it["text"],context=intro if intro!=it["text"] else "",mode=m,amend_ctx=amend_ctx)
                    assert WS(it["text"]) in n,(i,it["text"][:80])
                    y=re.search(r"(?:wg|według)\.?\s*pesel:?\s*([^/)]{2,90})",it["text"],re.I); w["pesel_name"]=WS(y[1]) if y else None
                    w["object_type"]=otype(w.get("new") or w.get("old") or w.get("struck") or w.get("subject") or "",(intro,w.get("loc")) if w["action"]=="abolishes" else (w.get("loc"),intro)) 
                    OUT.append(w)
                if not rows: LOG.append((i,p["n"],it["text"][:160]))
if __name__=="__main__":
    run()
    json.dump(OUT,open(ROOT/"cache/provisions_raw.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
    print(len(OUT),Counter(o["action"] for o in OUT),"unparsed",sum(o.get("sub")=="unparsed" for o in OUT),"nomode",len(LOG))
    if len(sys.argv)>1:
        a,b=map(int,sys.argv[1:3])
        for o in OUT[a:b]: print(o["bip_id"],"§"+o["par"],o["action"][:3]+("*" if o["amend_ctx"] else ""),o["object_type"],"|",o.get("old"),"=>",o.get("new"),"|",(o.get("loc") or "")[:60],"" if o["action"]!="amends" and not o.get("sub") else "Q:"+o["quote"][:150])
        for l in LOG[:80]: print("LOG",l)
