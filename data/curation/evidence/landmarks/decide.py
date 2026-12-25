"""Decide representative points for 150 landmarks. Output positions.json. Re-runnable offline from cache/."""
from common import *
import collections
REL='data/curation/evidence/landmarks/cache/'
O={r:(t,g) for r,t,g in osm()}
for fn in ('osm_water_tram','osm_misc'):
    for e in load(E+f'cache/{fn}.json')['elements']:
        r=f"{e['type']}/{e['id']}"; g=osm_geom(e)
        if r not in O and g is not None and not g.is_empty: O[r]=(e.get('tags',{}),g)
SRC={} 
for fn in ('green','places','bridges','water_tram','misc'):
    for e in load(E+f'cache/osm_{fn}.json')['elements']: SRC.setdefault(f"{e['type']}/{e['id']}",REL+f'osm_{fn}.json')
zzm={f['properties']['FID']:f for f in load(E+'cache/msip_zzm_green.json')['features'] if f['geometry']}
axis=collections.defaultdict(list)
for f in load(E+'cache/msip_streets_named.json')['features']:
    if f['geometry']: axis[f['properties']['ulica']].append(f)
addr=collections.defaultdict(list)
for f in load(E+'cache/msip_addr_estates.json')['features']:
    if f['geometry']: addr[f['properties']['ulica']].append(f)
S1=ROOT+'data/curation/patches/S06-LANDMARK-SOURCES-01/r01/sources/'
sim={f['properties']['nazwa_sim']:f for f in load(S1+'features_ZTP_SIM_0.json')['features']}
wd={}
for x in load(E+'cache/wikidata_around.json'):
    q=x['i']['value'].split('/')[-1]; lo,la=map(float,x['c']['value'][6:-1].split()); wd.setdefault(q,(x['iLabel']['value'],lo,la,x['types']['value']))
wd['Q9377568']=('Wola Duchacka Wschód',19.969167,50.021111,'osiedle (pl.wikipedia coordinates)')
wd['Q9377569']=('Wola Duchacka Zachód',19.955278,50.017778,'osiedle (pl.wikipedia coordinates)')
wd['Q11751172']=('Kurdwanów Nowy',19.955556,50.009444,'osiedle (pl.wikipedia coordinates)')
wd['Q11799953']=('Osiedle Na Kozłówce',19.981389,50.018611,'osiedle (pl.wikipedia coordinates)')
KEYS={}
for x in load(ROOT+'data/curation/patches/S06/r02/output/landmark_review.json')['items']:
    KEYS[x.get('record_ref') or x.get('legacy_ref')]=x['entity_key']
# --- explicit primary objects (OSM refs) where the name alone is not an unambiguous key
P={
'most_debnicki':['relation/9106255'],'most_grunwaldzki':['way/216599594'],'most_pilsudskiego':['way/242682568'],'most_powstancow_slaskich':['way/216566465'],
'most_kotlarski':['way/216598275'],'kladka_ojca_bernatka':['way/242682567'],'most_zwierzyniecki':['way/216600396'],'most_wandy':['way/229431725'],
'most_nowohucki':['way/216649745'],'most_kardynala_macharskiego':['way/1188141464','way/1188141465'],'most_srednicowy_kolejowy':['way/664282904'],
'most_kolejowy_dabie':['way/25102046','way/258928467'],'most_retmanski':['way/237946975'],'estakada_obroncow_lwowa':['way/475383561'],
'estakada_kaczmarskiego':['way/538473010'],'estakada_rozwadowskiego':['way/358549845'],
'estakada_lipska_wielicka':['way/292238523','way/368489145','way/368796398'],'kladka_ludwinow_kazimierz':['way/1552917855'],
'kladka_kamieniolom_zakrzowek':[f'way/10794155{i}' for i in range(35,42)],
'os_na_stoku':['way/1084312586'],'os_ogrodowe':['way/172468252'],'os_strusia':['way/54965767'],'os_pradnik_czerwony':['way/133218430'],'os_ugorek':['way/240047292'],
'os_wieczysta':['way/240047293'],'os_krowodrza_gorka':['relation/19699594'],'os_azory':['relation/2083658'],'os_zabiniec':['way/25870430'],
'park_jordana':['way/25113939'],'park_zeromskiego':['way/107575325'],'park_zaczarowana_dorozka':['way/276312612'],'park_linearny_grzegorzki':['way/1432779904'],
'park_szymborskiej_karmelicka':['way/39393926'],'skalki_twardowskiego':['way/237880616'],'planty_krakowskie':['way/1221128266'],
'blonia_krakowskie':['way/25113592'],'las_wolski':['relation/3456225'],'las_borkowski':['relation/18196919'],'park_krakowski':['way/25506183'],
'park_jerzmanowskich':['relation/174174'],
}
# estates known in OSM/Wikidata only as a point: node + enclosing official SIM unit
NODE={'os_wysokie':('node/9389481906','Nowe Bieńczyce'),'os_zlotej_jesieni':('node/11075012240','Nowe Bieńczyce'),'os_olsza_2':('node/2078042005','Olsza'),
'os_widok':('node/3009733017','Bronowice Małe'),'os_cichy_kacik':('node/3009696036',None),'os_podwawelskie':('node/1617943504','Ludwinów'),
'os_ruczaj_zaborze':('node/3118090440','Ruczaj'),'os_kliny_zacisze':('node/2075961613','Kliny Zachód'),'os_kurdwanow_nowy':('node/1417676816','Kurdwanów'),
'os_piaski_nowe':('node/31903052','Piaski Wielkie')}
SIMP={'os_krzeslawice':'Krzesławice','os_wadow':'Wadów','os_luczanowice':'Łuczanowice','os_koscielniki':'Kościelniki','os_ruszcza':'Ruszcza','os_cegielniana':'Cegielniana',
'os_na_kozlowce':'Kozłówka','os_prokocim_nowy':'Nowy Prokocim','os_nowy_biezanow':'Nowy Bieżanów','os_zlocien':'Złocień','os_plaszow':'Płaszów','os_oficerskie':'Osiedle Oficerskie'}
SIMNODE={'os_koscielniki':'node/2078114594','os_ruszcza':'node/2078114597'}   # settlement node chosen inside the large unit
ZP={'park_dabie':[1263],'park_bednarskiego':[719]}
ZX={'blonia_krakowskie':[1619],'las_wolski':[1634,1846],'las_borkowski':[150,516,517],'park_kurdwanow':[441],'park_aleksandry':[583,747,753],'park_zaczarowana_dorozka':[1214],
'park_jordana':[1472],'park_decjusza':[1409],'skalki_twardowskiego':[793],'planty_bienczyckie':[1915,1916,2285,2473,2474,2475],'park_stacja_wisla':[738]}
QID={'most_srednicowy_kolejowy':'Q11785900','most_kolejowy_dabie':'Q11785901','most_zwierzyniecki':'Q223635','most_kotlarski':'Q240138','most_nowohucki':'Q11785813','most_wandy':'Q388497',
'most_debnicki':'Q11785769','most_pilsudskiego':'Q11785777','most_powstancow_slaskich':'Q11785832','most_retmanski':'Q11785840','most_grunwaldzki':'Q921996','most_kardynala_macharskiego':'Q24941753',
'estakada_kaczmarskiego':'Q48848612','estakada_obroncow_lwowa':'Q11697144','estakada_rozwadowskiego':'Q24941752','estakada_lipska_wielicka':'Q124168302','kladka_ojca_bernatka':'Q11752074',
'os_wola_duchacka_wschod':'Q9377568','os_wola_duchacka_zachod':'Q9377569','os_kurdwanow_nowy':'Q11751172','os_na_kozlowce':'Q11799953','os_widok':'Q11800264',
'blonia_krakowskie':'Q2358590','park_dabie':'Q134446573','park_zaczarowana_dorozka':'Q11811550','park_szymborskiej_karmelicka':'Q120717301','park_zeromskiego':'Q11811603','park_jordana':'Q11811579',
'park_bednarskiego':'Q11811613','skalki_twardowskiego':'Q9337783','park_kosciuszki':'Q11811610','planty_nowackiego':'Q11819429','park_zakrzowek':'Q127041629'}
AX={'most_pilsudskiego':'Most Marszałka Józefa Piłsudskiego','most_kardynala_macharskiego':'Most im. Księdza Kardynała Franciszka Macharskiego','os_strusia':'Osiedle Józefa Strusia',
'planty_nowackiego':'Park Planty Floriana Nowackiego','park_krakowski':'Park Krakowski','park_jerzmanowskich':'Park Anny i Erazma Jerzmanowskich','park_jordana':'Park im. dr. Henryka Jordana',
'skalki_twardowskiego':'Park Skały Twardowskiego','park_zaczarowana_dorozka':'Park Zaczarowanej Dorożki'}
BLV={'bulwar_czerwienski','bulwar_poleski','bulwar_rodla','bulwar_inflancki','bulwar_kurlandzki','bulwar_podolski','bulwar_wolynski'}
UN={}
PREF={'park_dabie':(19.97936,50.05661)}  # park marker OSM node/14108407783, agrees with Wikidata Q134446573
NOQ={'os_oficerskie','os_plaszow','os_pradnik_czerwony'}   # same-name Wikidata items: wrong coordinates / camp / whole district
def cand(pt): return [round(pt[0],6),round(pt[1],6)]
UN['most_sw_kingi']=('Nie znaleziono mostu o tej nazwie w OSM, w miejskim rejestrze nazw (MSIP Ulice, zapytanie Most%), Wikidata ani w pl.wikipedia. Opis rekordu wskazuje most nad Wilgą w ciągu ul. M. Konopnickiej - taka konstrukcja istnieje (OSM way/25071847 i way/25071850, ok. 19.93593,50.04127), ale żadne źródło nie nadaje jej nazwy św. Kingi, a obecny punkt leży przy Wiśle na Zabłociu, z dala od Wilgi. Punkt zachowany do rozstrzygnięcia tożsamości; kandydat, jeśli nazwa zostanie potwierdzona: [19.935930, 50.041270].',['way/25071847','way/25071850'])
UN['most_ludwinowski']=('Brak mostu o tej nazwie w OSM, MSIP Ulice, Wikidata i na liście mostów pl.wikipedia. Opis (Wilga, ciąg Krasickiego-Rydlówka) nie odpowiada żadnej przeprawie w OSM; most w ciągu ul. Ludwinowskiej to osobny rekord Most Retmański (way/237946975), a Kładka Kazimierz-Ludwinów to także osobny rekord. Punkt zachowany.',['way/237946975'])
UN['most_niepodleglosci']=('Obecny punkt leży przy Moście Piłsudskiego nad Wisłą, a rekord opisuje most drogowo-tramwajowy nad Prądnikiem (Białuchą) na linii Krowodrza Górka - Górka Narodowa. Konstrukcja pasująca do opisu istnieje w ciągu ul. Pachońskiego (OSM way/965408973 droga, way/965408971 i way/965408969 tramwaj, ok. 19.93962,50.09540), lecz żadne sprawdzone źródło nie potwierdza jej nazwy. Punkt zachowany; kandydat po potwierdzeniu nazwy: [19.939620, 50.095400].',['way/965408973','way/965408971'])
UN['most_dabski']=('Brak mostu o tej nazwie w OSM, MSIP Ulice, Wikidata i pl.wikipedia. Opis mówi o moście drogowym u ujścia Białuchy; najbliższa ujścia przeprawa drogowa to al. Pokoju (ok. 19.98235,50.06226), bez takiej nazwy. Punkt zachowany.',['way/22727585'])
UN['most_tadeusza_mazowieckiego']=('Brak mostu o tej nazwie w Krakowie w OSM, MSIP Ulice, Wikidata; wyszukiwanie w pl.wikipedia zwraca most w Rzeszowie. Al. Sosabowskiego (Trasa Wolbromska) ma obiekty mostowe way/1093193714-15 (ok. 19.93080,50.09197), ale nie przecinają one Prądnika i nie noszą tej nazwy. Obecny punkt leży w Nowej Hucie, więc jest sprzeczny z opisem (IV Prądnik Biały). Punkt zachowany.',['way/1093193714','way/1093193715'])
UN['wiadukt_29_listopada']=('Wiadukty kolejowe NAD al. 29 Listopada są dwa: linia nr 8 (way/22690958, way/139571490, ok. 19.96099,50.09363) i linia nr 95 (way/25021223, way/139115503, ok. 19.96177,50.09633), ok. 300 m od siebie; potwierdza to przebieg ulicy w pl.wikipedia (km 2470 i 2780). Rekord nie rozstrzyga, który opisuje, a jego dzielnica (I / III) wskazuje rejon, gdzie to aleja biegnie nad torami. Punkt zachowany; bardziej prawdopodobny kandydat (linia 8): [19.960990, 50.093630].',['way/22690958','way/139571490','way/25021223','way/139115503'])
UN['bulwar_dabie']=('Brak bulwaru o tej nazwie w OSM, w rejestrze MSIP (8 bulwarów), w warstwie zieleni ZZM i w pl.wikipedia. Obecny punkt to punkt nazwy miejscowej Dąbie (OSM node/2078088568), nie bulwar. Opis (bulwar przy Stopniu Wodnym Dąbie) pasuje do lewego brzegu, który dokument UMK nazywa odcinkiem Bulwaru Kurlandzkiego od Mostu Kotlarskiego do stopnia Dąbie - osobnego rekordu. Punkt zachowany.',['node/2078088568','way/229419604'])
UN['bulwar_lotnikow_wislanych']=('Obecny punkt to oznaczenie ścieżek biegowych w Parku Lotników Polskich (OSM node/8286464942), nie bulwar. Rejestr MSIP i warstwa ZZM znają tylko Bulwar Lotników Alianckich (oś ok. 19.95822,50.05078, prawy brzeg, dzielnica XIII), a rekord podaje dzielnicę II i odcinek od Mostu Kotlarskiego ku stopniowi Dąbie. Patron rekordu (lotnicy alianccy) sugeruje ten sam obiekt, lecz nazwa i dzielnica się nie zgadzają. Punkt zachowany; kandydat po potwierdzeniu tożsamości: [19.958220, 50.050780].',['node/8286464942'])
MP={'os_wola_duchacka_wschod':'WOLA DUCHACKA - WSCHÓD','os_wola_duchacka_zachod':'WOLA DUCHACKA - ZACHÓD','os_piaski_nowe':'PIASKI NOWE','os_podwawelskie':'OSIEDLE PODWAWELSKIE'}
mp={f['properties']['nazwa']:f for f in load(E+'cache/msip_mpzp.json')['features'] if f['_layer'] in(4,6) and f['geometry']}
by=collections.defaultdict(list)
for r,(t,g) in O.items():
    for k in ('name','official_name','alt_name'):
        if t.get(k): by[norm(t[k])].append(r)
def okind(r):
    t=O[r][0]; return ', '.join(f'{k}={t[k]}' for k in ('man_made','place','leisure','landuse','bridge','railway','highway','natural','boundary') if k in t)
def inner(g):
    """representative point of a (multi)polygon in metres: centroid if well inside, else point of the largest part"""
    if g.geom_type in('MultiPolygon','GeometryCollection'): g=max(g.geoms,key=lambda p:p.area)
    c=g.centroid
    if g.contains(c) and g.boundary.distance(c)>min(10,0.2*math.sqrt(g.area)): return c
    return Point(shapely.maximum_inscribed_circle(g,tolerance=2).coords[0])
items=[];dbg=[]
for l in landmarks():
    p=l['properties'];i=p['id'];nm=p['name']['pl'];old=l['geometry']['coordinates'][:2];om=M(Point(old));grp=p['landmark_group']
    ev=[];poly=None;line=None;fixed=None;why=''
    def add_osm(r,detail):
        t=O[r][0]; ev.append({'source':'OpenStreetMap','url_or_path':SRC[r],'object_ref':r,'object_type':okind(r),'detail':(t.get('name') or '(bez nazwy)')+'; '+detail})
    if i in UN:
        why,refs=UN[i]
        for r in refs: add_osm(r,'obiekt sprawdzony, nie przyjęty jako dowód położenia')
    else:
        if i in P: refs=P[i]
        elif i in ZP or i in NODE or i in SIMP or i in BLV or QID.get(i) in('Q9377568','Q9377569'): refs=[]
        else:
            n=norm(nm); ks={n,n.replace(' im ',' ')}
            refs=sorted({r for k in ks for r in by.get(k,[]) if O[r][1].geom_type in('Polygon','MultiPolygon') and city_dist(O[r][1].representative_point().coords[0])==0
              and ((grp=='estates' and ('place' in O[r][0] or O[r][0].get('landuse')=='residential') and O[r][0].get('boundary')!='administrative') or (grp=='parks' and O[r][0].get('leisure')=='park'))})
        if refs:
            U=unary_union([M(O[r][1]) for r in refs])
            for r in refs: add_osm(r,f'odległość dotychczasowego punktu {M(O[r][1]).distance(om):.0f} m')
            if U.area>1 : poly=U
            else: line=U
        if i in ZP:
            poly=unary_union([M(shape(zzm[k]['geometry']).buffer(0)) for k in ZP[i]])
        for k in ZP.get(i,[])+ZX.get(i,[]):
            f=zzm[k]['properties']; ev.append({'source':'MSIP Kraków / ZZM, Koncepcja terenów zieleni (warstwa 6)','url_or_path':REL+'msip_zzm_green.json','object_ref':f'FID={k}','object_type':f['TYP'],'detail':f"{f['NAZWA'].strip()}; {f['STATUS_TER']}; odległość dotychczasowego punktu {M(shape(zzm[k]['geometry'])).distance(om):.0f} m"})
        if i in SIMP:
            poly=M(from2178(shape(sim[SIMP[i]]['geometry']))); 
            if i in SIMNODE: fixed=O[SIMNODE[i]][1]; add_osm(SIMNODE[i],'punkt zabudowy miejscowości wewnątrz jednostki SIM')
            f=sim[SIMP[i]]['properties']; ev.append({'source':'ZTP / MSIP, Jednostki SIM','url_or_path':'data/curation/patches/S06-LANDMARK-SOURCES-01/r01/sources/features_ZTP_SIM_0.json','object_ref':f"objectid={f['objectid']}",'object_type':'jednostka SIM (poligon)','detail':f"{f['nazwa_sim']}, {f['dziel']}; odległość dotychczasowego punktu {poly.distance(om):.0f} m"})
        if i in NODE:
            r,s=NODE[i]; fixed=O[r][1]; add_osm(r,f'odległość dotychczasowego punktu {M(fixed).distance(om):.0f} m')
            if s:
                f=sim[s]['properties'];g=M(from2178(shape(sim[s]['geometry']))); ev.append({'source':'ZTP / MSIP, Jednostki SIM','url_or_path':'data/curation/patches/S06-LANDMARK-SOURCES-01/r01/sources/features_ZTP_SIM_0.json','object_ref':f"objectid={f['objectid']}",'object_type':'jednostka SIM (większa jednostka, kontekst)','detail':f"{f['nazwa_sim']}; odległość dotychczasowego punktu {g.distance(om):.0f} m"})
        if i in BLV:
            line=unary_union([M(shape(f['geometry'])) for f in axis[nm]]+[M(O[r][1]) for r in by[norm(nm)] if O[r][1].geom_type=='LineString'])
            for r in by[norm(nm)]:
                if O[r][1].geom_type=='LineString': add_osm(r,f'odległość dotychczasowego punktu {M(O[r][1]).distance(om):.0f} m')
        a=AX.get(i,nm)
        if a in axis:
            g=unary_union([M(shape(f['geometry'])) for f in axis[a]]); ev.append({'source':'MSIP Kraków, warstwa Ulice (urzędowe osie nazw)','url_or_path':REL+'msip_streets_named.json','object_ref':'ul_id='+','.join(str(f['properties'].get('ul_id')) for f in axis[a]),'object_type':'oś nazwanego obiektu','detail':f'{a}; odległość dotychczasowego punktu {g.distance(om):.0f} m'})
        if a in addr:
            g=shapely.MultiPoint([shape(f['geometry']) for f in addr[a]]); g=M(g); h=g.convex_hull; ev.append({'source':'MSIP Kraków, Numery adresowe','url_or_path':REL+'msip_addr_estates.json','object_ref':f"ulica='{a}'",'object_type':'punkty adresowe osiedla','detail':f'{len(addr[a])} adresów; odległość dotychczasowego punktu od najbliższego adresu {g.distance(om):.0f} m'}); AH=g
        else: AH=None
        q=QID.get(i) or (None if i in NOQ else next((k for k,v in wd.items() if norm(re.sub(r' w Krakowie| \(Kraków\)','',v[0])) in (norm(nm),norm(nm).replace('osiedle ',''))),None))
        if q:
            v=wd[q];w=M(Point(v[1],v[2])); ev.append({'source':'Wikidata/pl.wikipedia','url_or_path':f'https://www.wikidata.org/wiki/{q}','object_ref':q,'object_type':v[3],'detail':f'{v[0]}; {v[1]:.6f},{v[2]:.6f}; odległość dotychczasowego punktu {w.distance(om):.0f} m'})
        if q in('Q9377568','Q9377569'):
            fixed=Point(wd[q][1],wd[q][2])
            f=sim['Wola Duchacka']['properties'];g=M(from2178(shape(sim['Wola Duchacka']['geometry'])))
            assert g.contains(M(fixed))
            ev.append({'source':'ZTP / MSIP, Jednostki SIM','url_or_path':'data/curation/patches/S06-LANDMARK-SOURCES-01/r01/sources/features_ZTP_SIM_0.json','object_ref':f"objectid={f['objectid']}",'object_type':'jednostka SIM (opis wymienia Wolę Duchacką-Wschód i Zachód)','detail':f'nowy punkt leży wewnątrz jednostki Wola Duchacka; dotychczasowy {g.distance(om):.0f} m od niej'})
        if i in MP:
            f=mp[MP[i]]; g=M(shape(f['geometry']).buffer(0)); ev.append({'source':'MSIP Kraków, plany miejscowe (MPZP)','url_or_path':REL+'msip_mpzp.json','object_ref':f"warstwa {f['_layer']}, nazwa='{MP[i]}'",'object_type':'obszar planu miejscowego (nie granica osiedla)','detail':f"{f['properties']['www']}; odległość dotychczasowego punktu {g.distance(om):.0f} m"})
            assert g.covers(M(fixed)) or g.distance(M(fixed))<100,i
    # --- decision
    new=None;dist=None;d=None
    if i in UN: dec='unresolved'
    else:
        ext=poly if poly is not None else line if line is not None else M(fixed); d=ext.distance(om)
        if d<=100:
            dec='keep'; why=(f'Punkt leży w/na obiekcie właściwego typu.' if d<=0.5 else f'Punkt leży {d:.0f} m od zasięgu/osi obiektu właściwego typu (próg 100 m).')
            if i in NODE: why='Punkt zgodny z punktem nazwanego osiedla w OSM i leży w odpowiednim rejonie; poligonu osiedla brak w OSM (dowód pozycji: punkt i urzędowa jednostka/plan, patrz evidence).'
        else:
            dec='move'
            if fixed is not None: n=M(fixed)
            elif i in PREF and poly.distance(M(Point(PREF[i])))<100:
                q0=M(Point(PREF[i])); n=q0 if poly.contains(q0) else inner(poly.intersection(q0.buffer(poly.distance(q0)+40)))
            elif poly is not None and grp=='bridges':
                c0=poly.centroid; n=c0 if poly.contains(c0) else inner(poly.intersection(c0.buffer(poly.distance(c0)+10)))
            elif poly is not None: n=inner(poly)
            else:
                n=line.interpolate(0.5,normalized=True) if line.geom_type=='LineString' else None
                L_=max(line.geoms,key=lambda x:x.length) if n is None else line
                n=L_.interpolate(0.5,normalized=True)
            nl=L(n); new=[round(nl.x,6),round(nl.y,6)]; dist=round(M(Point(new)).distance(om),1)
            why=f'Dotychczasowy punkt leży {d:.0f} m od właściwego obiektu. Nowy punkt: '+('punkt zabudowy miejscowości wewnątrz jednostki SIM.' if i in SIMNODE else 'współrzędne osiedla z pl.wikipedia/Wikidata, wewnątrz urzędowej jednostki SIM Wola Duchacka i obszaru właściwego planu miejscowego.' if fixed is not None else 'punkt reprezentatywny wewnątrz poligonu obiektu.' if poly is not None else 'środek osi obiektu.')
            assert poly is None or poly.covers(M(Point(new))),i
            dbg.append((dist,i,old,new,round(d)))
    do=district(old);dn=district(new) if new else do
    items.append({'legacy_ref':'landmarks:'+i,'entity_key':KEYS['landmarks:'+i],'name':nm,'decision':dec,'old':old,'new':new,'distance_m':dist,'district_old':do[0] if do else None,'district_new':dn[0] if dn else None,'record_district_label':p['district']['pl'],'evidence':ev,'reason':why})
    if dec!='unresolved' and d is not None and 20<d<=100: print('NEAR',i,round(d))
    if not ev: print('NOEV',i)
N={
'park_linearny_grzegorzki':'Nazwa w OSM i w wykazie parków brzmi krótko „Park Kolejowy”; położenie między ul. Kopernika a Grzegórzecką pod estakadami zgadza się z opisem rekordu.',
'blonia_krakowskie':'Poligon OSM i ZZM leży w granicach dzielnicy VII (rekord źródłowy podaje V / VII); etykieta dzielnicy do osobnej decyzji.',
'bulwar_czerwienski':'Bulwar jest długi; odległości pozostałych odcinków OSM nie mają wpływu na decyzję.',
'os_plaszow':'Przyjęto, że rekord oznacza miejscowość Płaszów; nie wiadomo, czy chodziło o konkretny zespół mieszkaniowy.',
'planty_krakowskie':'Dotychczasowy punkt był środkiem prostokąta obejmującego pierścień Plant, czyli leżał na Starym Mieście poza parkiem.',
'most_srednicowy_kolejowy':'Dotychczasowy punkt leżał w okolicy ul. Kopernika/Blich, ponad 1 km od Wisły. OSM: Most Podgórzanek = Wikidata Q11785900 (most kolejowy na linii średnicowej).',
'most_kolejowy_dabie':'pl.wikipedia (Mosty w Krakowie) nazywa most linii nr 100 „mostem kolejowym na Dąbiu”; dotychczasowy punkt był punktem nazwy miejscowej Dąbie.',
'os_hutnicze':'Wikidata Q11799751 podaje współrzędne ok. 960 m dalej, na terenie os. Górali; odrzucone, bo poligon OSM, oś MSIP i 17 miejskich punktów adresowych os. Hutnicze są zgodne.',
'park_dabie':'Park ciągnie się wzdłuż Wisły i Białuchy; wybrano część, w której zgadzają się znacznik parku w OSM i Wikidata.',
'os_zaulek_jugowicki':'Poligon osiedla leży w dzielnicy IX, nie X; etykieta dzielnicy do osobnej decyzji.',
'park_kleparski':'Punkt leży w parku, w granicach dzielnicy V; etykieta (I) do osobnej decyzji.',
'park_zalew_nowohucki':'Punkt leży w poligonie parku, w granicach dzielnicy XVI według warstwy urzędowej; etykieta (XVIII) do osobnej decyzji.',
}
XE={'park_dabie':['node/14108407783'],'park_linearny_grzegorzki':['node/14108407782'],'os_ruszcza':['way/227963540'],'os_koscielniki':['way/236090759']}
for x in items:
    for r in XE.get(x['legacy_ref'][10:],[]):
        t,g=O[r]; x['evidence'].append({'source':'OpenStreetMap','url_or_path':SRC[r],'object_ref':r,'object_type':okind(r) or t.get('building') or 'punkt z wykazu parków miejskich','detail':f"{t.get('name')}; {M(g).distance(M(Point(x['new']))):.0f} m od nowego punktu"})
for x in items:
    k=x['legacy_ref'][10:]
    if k in N: x['reason']+=' '+N[k]
json.dump({'items':items},open(E+'positions.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(collections.Counter(x['decision'] for x in items))
for x in sorted(dbg,reverse=True): print(*x)
