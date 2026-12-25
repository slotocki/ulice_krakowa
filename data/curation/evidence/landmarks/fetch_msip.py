"""Fetch official MSIP layers (address points per estate, full ZZM green concept layer)."""
import requests, time, json, os
H={'User-Agent':'street-names-research/1.0'}
R='https://msip.um.krakow.pl/arcgis/rest/services/Obserwatorium/'
def get(url,p):
    for i in range(4):
        try:
            r=requests.get(url,params=p,headers=H,timeout=90); time.sleep(1.1)
            d=r.json()
            if 'error' in d: print(d['error']); 
            return d
        except Exception as e: print(e); time.sleep(5)
def page(url,fn,where,fields='*',step=1000,order=None):
    if os.path.exists(fn): return
    fs=[];o=0
    while True:
        p={'f':'geojson','where':where,'outFields':fields,'returnGeometry':'true','outSR':'4326','resultOffset':o,'resultRecordCount':step}
        if order: p['orderByFields']=order
        d=get(url,p); b=d.get('features',[]); fs+=b
        if len(b)<step and not (d.get('exceededTransferLimit') or d.get('properties',{}).get('exceededTransferLimit')): break
        if not b: break
        o+=len(b)
    json.dump({'type':'FeatureCollection','source_url':url,'where':where,'features':fs},open(fn,'w',encoding='utf8'),ensure_ascii=False); print(fn,len(fs))
if __name__=='__main__':
    m=get(R+'Adresy_Ulice/MapServer/0',{'f':'json'}); print([f['name'] for f in m.get('fields') or []],m.get('maxRecordCount'))
    m=get(R+'Adresy_Ulice/MapServer/2',{'f':'json'}); print([f['name'] for f in m.get('fields') or []],m.get('maxRecordCount'))
    page(R+'ZZM_MIASTO_W_ZIELENI_2017_2030/MapServer/6/query','cache/msip_zzm_green.json','1=1',order='FID')
    d=get(R+'Adresy_Ulice/MapServer/1/query',{'f':'json','where':'1=1','outFields':'ulica','returnDistinctValues':'true','returnGeometry':'false'})
    v=[f['attributes']['ulica'] for f in d.get('features',[])]; print(len(v),[x for x in v if x and x.lower().startswith(('os','bulw','most','park','plant','skw','est'))])
    for l in (52,53,54,55):
        page(f'https://msip.um.krakow.pl/arcgis/rest/services/ZZM/BDOT_ZZM/MapServer/{l}/query',f'cache/msip_bdot_{l}.json','1=1')
