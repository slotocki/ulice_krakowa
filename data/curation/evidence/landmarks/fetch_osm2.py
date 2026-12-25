"""al. 29 Listopada with crossings, Vistula mouth of Bialucha, Krasickiego/Rydlowka, S7 etc."""
import requests,json
H={'User-Agent':'street-names-research/1.0'}
q='''[out:json][timeout:120];(way["name"="Aleja 29 Listopada"](50.06,19.93,50.12,19.98);way["highway"]["name"~"Krasickiego|Rydlówka|Ofiar Dąbia|Dąbska|Rzepakowa|Konopnickiej|Sosabowskiego|Beskidzka|Walerego Sławka|Klonowica|Kordiana|Czarnogórska|Bochenka|Łużycka|Podedworze|Spółdzielców|Na Kozłówce|Teligi|Ćwiklińskiej|Barbary|Myśliwska|Saska|Cegielniana|Do Wilgi|Pilotów|Dobrego Pasterza|Miechowity|Radzikowskiego|Gromadzka|Koszykarska"](49.99,19.90,50.10,20.03);nwr["name"~"kościół.*(Grzegorza|Kościeln)|Bonera|Wodzickich",i](50.06,20.09,50.12,20.22);nwr["name"~"Wola Duchacka|Park Bem|Piaski Nowe|Kozłów|Prokocim|Bieżanów|Olsza|Mazowieckiego|Kingi|Niepodległości|Ludwinowsk|Dąbsk",i](49.98,19.88,50.13,20.06););out geom;'''
r=requests.post('https://overpass-api.de/api/interpreter',data={'data':q},headers=H,timeout=150);d=r.json()
json.dump(d,open('cache/osm_misc.json','w',encoding='utf8'),ensure_ascii=False);print(len(d['elements']))
