"""Wikidata coordinates for bridges, parks, estates, forests around Krakow."""
import requests,json,time
H={'User-Agent':'street-names-research/1.0','Accept':'application/sparql-results+json'}
q='''SELECT ?i ?iLabel ?c (GROUP_CONCAT(DISTINCT ?tl;separator="; ") AS ?types) (SAMPLE(?w) AS ?wp) WHERE {
 SERVICE wikibase:around { ?i wdt:P625 ?c. bd:serviceParam wikibase:center "Point(19.99 50.05)"^^geo:wktLiteral; wikibase:radius "17". }
 ?i wdt:P31 ?t. ?t wdt:P279* ?r. VALUES ?r { wd:Q12280 wd:Q22698 wd:Q123705 wd:Q4421 wd:Q486972 wd:Q23397 wd:Q174782 wd:Q12819564 wd:Q1348006 wd:Q537127 wd:Q2354973}
 OPTIONAL{?t rdfs:label ?tl. FILTER(lang(?tl)="en")}
 OPTIONAL{?w schema:about ?i; schema:isPartOf <https://pl.wikipedia.org/>.}
 SERVICE wikibase:label { bd:serviceParam wikibase:language "pl,en". } } GROUP BY ?i ?iLabel ?c'''
r=requests.get('https://query.wikidata.org/sparql',params={'query':q,'format':'json'},headers=H,timeout=90);print(r.status_code)
d=r.json()['results']['bindings'];json.dump(d,open('cache/wikidata_around.json','w',encoding='utf8'),ensure_ascii=False)
print(len(d))
for x in d: print(x['i']['value'].split('/')[-1],x['iLabel']['value'],'|',x['c']['value'][6:-1],'|',x['types']['value'][:60])
