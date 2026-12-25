"""Enumerate every act in the BIP register (all nine terms) and shortlist naming acts by title."""
import re, json, html, sys
from collections import Counter
from fetch import text, ROOT
sys.stdout.reconfigure(encoding="utf8")
U="https://www.bip.krakow.pl/?dok_id=166&sub_dok_id=166&sub=wyszukiwarkazq&query=&typ=u&kadencja_od={k}&kadencja_do={e}&aktualne=&queryu=%25&from_no={a}&to_no={b}"
ROW=re.compile(r"<tr><td[^>]*>(.*?)</td>\s*<td[^>]*><a href=\"([^\"]*id%3D(\d+)[^\"]*)\">(.*?)</a>.*?<td[^>]*>\s*([\d-]*)\s*</td>",re.S)
clean=lambda s:re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",re.sub(r"&#(\d+)(?![\d;])",r"&#\1;",s)))).strip()
acts={}
# (2,3) and (1,9) style ranges also return acts dated between the nominal term limits (June-Oct 1998)
for k,e in [(k,k) for k in range(1,10)]+[(2,3)]:
    a=1; total=None; n0=len(acts)
    while total is None or a<=total:
        h=text(U.format(k=k,e=e,a=a,b=a+499)); total=int(re.search(r"Znaleziono (\d+)",h).group(1))
        for num,href,i,t,d in ROW.findall(h):
            if i in acts: continue
            acts[i]={"act_id":"bip:uchwala:"+i,"bip_id":int(i),"term":k,"number":clean(num),"title":clean(t),"list_date":d,
              "page_url":f"https://www.bip.krakow.pl/?dok_id=167&sub_dok_id=167&sub=uchwala&query=id%3D{i}%26typ%3Du"}
        a+=500
    print(k,e,total,len(acts)-n0)
json.dump(list(acts.values()),open(ROOT/"cache"/"catalogue.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
