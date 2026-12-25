"""Shortlist naming acts from the catalogue by title; write cache/selected.json and cache/title_excluded.json."""
import re, json, sys
from collections import Counter
from fetch import ROOT
sys.stdout.reconfigure(encoding="utf8")
A=json.load(open(ROOT/"cache"/"catalogue.json",encoding="utf8"))
OBJ=r"(ulic|plac|rond|skwer|park|bulwar|most|\bale[ij]|zauł|osiedl|estakad|węz|kładk|zjazd|błoni|ogród|wiadukt|tunel)"
POS=re.compile(r"(nazw|nazewn)\w*.{0,90}"+OBJ+r"|"+OBJ+r".{0,60}nazw|park\w*.{0,25}imienia|imienia.{0,30}park|utworzenia parku miejskiego",re.I|re.S)
NEG=re.compile(r"petycj|szk[oó]ł|przedszkol|\blice|gimnazj|poradn|parku? kulturow|parking|instytucj|jednostki budż|zakładu budż|fundacj|stowarzysz|dom(u|owi) pomocy|muzeum|ośrod|użytku ekol|teatr|stadion|boisk|dotacj|środków finans|skarg|hal[ai]|obowiązku umieszczania|programu|kompleks|izby wytrz|herbu|konkurs|nagrod|zadania o nazw|inwestycji",re.I)
pos=[];neg=[]
for r in A:
    t=re.split(r"w\s+sprawie",r["title"],1)[-1]
    if POS.search(t) or re.search(r"nazw(a|y|ę|om)?\s*(ulic|plac)",t,re.I): (neg if NEG.search(t) else pos).append(r)
if __name__=="__main__":
    json.dump(pos,open(ROOT/"cache"/"selected.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
    json.dump(neg,open(ROOT/"cache"/"title_excluded.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
    print(len(pos),len(neg)); print(sorted(Counter(r["list_date"][:4] for r in pos).items()))
    print("--- excluded by NEG"); [print(r["bip_id"],r["list_date"],re.split(r"w\s+sprawie",r["title"],1)[-1][:120]) for r in neg]
    print("--- nazw in title, not selected"); ids={r["bip_id"] for r in pos+neg}
    [print(r["bip_id"],r["list_date"],re.split(r"w\s+sprawie",r["title"],1)[-1][:110]) for r in A if re.search("nazw|nazewn",r["title"],re.I) and r["bip_id"] not in ids and not re.search("szk|pod nazwą|w imieniu",r["title"],re.I)]
