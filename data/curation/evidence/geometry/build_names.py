"""Task B -> display_names.json. Only records whose displayed type is wrong in PL, EN or DE.
Convention kept from the registry: name = without type word, prefix = type, full_name = shown text.
EN/DE: people in the nominative; descriptive genitives translated; adjectives and place names stay Polish."""
from common import *
from fetch_b2 import link
OSM = 'https://www.openstreetmap.org/'
BIP = 'https://www.bip.krakow.pl/?dok_id=167&sub_dok_id=167&sub=uchwala&query=id%3D{}%26typ%3Du'
T = {'most': ('most', 'bridge', 'Brücke'), 'est': ('estakada', 'flyover', 'Hochstraße'), 'rondo': ('rondo', 'roundabout', 'Kreisverkehr'), 'plac': ('plac', 'square', 'Platz'),
     'rynek': ('rynek', 'market square', 'Marktplatz'), 'zau': ('zaułek', 'lane', 'Gasse'), 'ul': ('ulica', 'street', 'Straße'), 'al': ('aleja', 'avenue', 'Allee'), 'droga': ('droga', 'road', 'Weg'),
     'park': ('park', 'park', 'Park'), 'dz': ('dziedziniec', 'courtyard', 'Hof'), 'alejka': ('alejka', 'lane', 'Weg'), 'pasaz': ('pasaż', 'passage', 'Passage'), 'trakt': ('trakt', 'route', 'Weg'),
     'trasa': ('trasa', 'route', 'Trasse'), 'wezel': ('węzeł drogowy', 'interchange', 'Autobahnknoten'), 'zjazd': ('zjazd', 'exit', 'Ausfahrt'), 'ciag': ('ciąg pieszy', 'walkway', 'Promenade'), 'obiekt': ('obiekt', 'site', 'Anlage')}
# id: (type, name_en, name_de, evidence, optional full pl, full en, full de, name pl)
def S(t, en, ev, de=None, **k): return dict(t=t, en=en, de=de or en, ev=ev, **k)
X = {
 'most_debnicki': S('most', 'Dębnicki', 'Most Dębnicki', npl='Dębnicki'),
 'most_grunwaldzki': S('most', 'Grunwaldzki', 'Most Grunwaldzki', npl='Grunwaldzki'),
 'most_kotlarski': S('most', 'Kotlarski', 'Most Kotlarski', npl='Kotlarski'),
 'most_zwierzyniecki': S('most', 'Zwierzyniecki', 'Most Zwierzyniecki', npl='Zwierzyniecki'),
 'most_marszalka_jozefa_pilsudskiego': S('most', 'Marshal Józef Piłsudski', 'Most Marszałka Józefa Piłsudskiego', 'Marschall Józef Piłsudski', npl='Marszałka Józefa Piłsudskiego'),
 'most_powstancow_slaskich': S('most', 'Silesian Insurgents', 'Most Powstańców Śląskich', 'Schlesische Aufständische', npl='Powstańców Śląskich', fde='Brücke der Schlesischen Aufständischen'),
 'estakada_generala_tadeusza_rozwadowskiego': S('est', 'General Tadeusz Rozwadowski', 'Estakada gen. Tadeusza Rozwadowskiego', npl='Generała Tadeusza Rozwadowskiego'),
 'estakada_im_generala_pilota_mateusza_izyckiego': S('est', 'General Mateusz Iżycki', 'Estakada gen. pil. Mateusza Iżyckiego', npl='im. Generała pilota Mateusza Iżyckiego'),
 'estakada_im_jacka_kaczmarskiego': S('est', 'Jacek Kaczmarski', BIP.format(17121), npl='im. Jacka Kaczmarskiego'),
 'estakada_obroncow_lwowa': S('est', 'Defenders of Lwów', 'Estakada Obrońców Lwowa', 'Verteidiger von Lwów', npl='Obrońców Lwowa', fde='Hochstraße der Verteidiger von Lwów'),
 'wezel_lagiewnicki_imienia_ksiedza_kardynala_adama_stefana_sapiehy': S('wezel', 'Cardinal Adam Stefan Sapieha Łagiewniki', BIP.format(15972), 'Łagiewniki Kardinal Adam Stefan Sapieha', npl='Łagiewnicki im. ks. Kardynała Adama Stefana Sapiehy', fpl='Węzeł Łagiewnicki im. ks. Kardynała Adama Stefana Sapiehy', fde='Autobahnknoten Łagiewniki „Kardinal Adam Stefan Sapieha“'),
 'zjazd_rogoziany': S('zjazd', 'Rogoziany', BIP.format(12445), npl='Rogoziany', fde='Ausfahrt Rogoziany'),
 'trakt_papieski': S('trakt', 'Papal', BIP.format(21549), 'Papst', npl='Papieski', fde='Papstweg'),
 'trasa_lagiewnicka': S('trasa', 'Łagiewnicka', OSM + 'way/565170362', npl='Łagiewnicka'),
 'autostrada_ms_agh': S('ciag', 'Autostrada (AGH Student Campus)', OSM + 'way/23825062', 'Autostrada (AGH-Studentenstadt)', fpl='Autostrada MS AGH', fen='Autostrada Walkway (AGH Student Campus)', fde='Autostrada-Promenade (AGH-Studentenstadt)'),
 'pasaz_fi': S('pasaz', 'Fi', OSM + 'way/382239024', npl='Fi'),
 'dziedziniec_arkadowy': S('dz', 'Arcaded', OSM + 'way/117749419', 'Arkaden', npl='Arkadowy', fde='Arkadenhof'),
 'dziedziniec_batorego': S('dz', 'Batory', OSM + 'way/201562953', npl='Batorego'),
 'alejka_m_lewinskiego': S('alejka', 'M. Lewiński', OSM + 'way/39273062', npl='M. Lewińskiego'),
 'alejka_ochrony_przyrody': S('alejka', 'Nature Conservation', OSM + 'way/39273061', 'Naturschutz', npl='Ochrony Przyrody', fde='Naturschutzweg'),
 'amfiteatr': S('obiekt', 'Amphitheatre', OSM + 'way/242309283', 'Amphitheater', fpl='Amfiteatr', fen='Amphitheatre', fde='Amphitheater'),
 'teren_do_jazdy_konnej': S('obiekt', 'Horse-riding Ground', OSM + 'way/385302158', 'Reitplatz', fpl='Teren do jazdy konnej', fen='Horse-riding Ground', fde='Reitplatz'),
 'wielkie_kolo': S('obiekt', 'Big Circle', OSM + 'way/963802207', 'Großer Kreis', fpl='Wielkie koło', fen='Big Circle', fde='Großer Kreis'),
 'kieszonkowy_przy_ul_jahody': S('park', 'Pocket Park at Jahody Street', OSM + 'way/1081380353', 'Pocketpark an der Jahody-Straße', fen='Pocket Park at Jahody Street', fde='Pocketpark an der Jahody-Straße'),
 'szymborskiej': S('park', 'Wisława Szymborska', BIP.format(27176), fpl='Park im. Wisławy Szymborskiej'),
 'szeroka': S('ul', 'Szeroka', 'Szeroka'), 'grodzka': S('ul', 'Grodzka', 'Grodzka'), 'mogilska': S('ul', 'Mogilska', 'Mogilska'), 'florianska': S('ul', 'Floriańska', 'Floriańska'),
 'dietla': S('ul', 'Józef Dietl', 'Józefa Dietla'), 'lema': S('ul', 'Stanisław Lem', 'Stanisława Lema'), 'slowackiego': S('al', 'Juliusz Słowacki', 'Aleja Juliusza Słowackiego'),
 'wawelska': S('ul', 'Wawelska', 'Wawelska'), 'jana_pawla_ii': S('al', 'John Paul II', 'Aleja Jana Pawła II', 'Johannes Paul II.', fde='Johannes-Paul-II.-Allee'),
 'do_zamku': S('droga', 'to the Castle', 'Droga Do Zamku', 'zum Schloss', fen='Road to the Castle', fde='Weg zum Schloss'), 'rokadowa': S('droga', 'Rokadowa', 'Droga Rokadowa'),
 'ksiazat_czartoryskich': S('zau', 'Princes Czartoryski', 'Zaułek Książąt Czartoryskich', 'Fürsten Czartoryski'), 'wilenski': S('zau', 'Wileński', 'Zaułek Wileński'),
 'niewiernego_tomasza': S('zau', 'Doubting Thomas', OSM + 'way/603068732', 'Ungläubiger Thomas', fde='Gasse des ungläubigen Thomas'),
 'glowny': S('rynek', 'Main', 'Rynek Główny', 'Haupt', fde='Hauptmarkt'), 'debnicki': S('rynek', 'Dębnicki', 'Rynek Dębnicki'), 'falecki': S('rynek', 'Fałęcki', 'Rynek Fałęcki'), 'kleparski': S('rynek', 'Kleparski', 'Rynek Kleparski'), 'podgorski': S('rynek', 'Podgórski', 'Rynek Podgórski'),
 # squares
 '650_lecia_prokocimia': S('plac', '650th Anniversary of Prokocim', 'Plac 650 lecia Prokocimia', '650 Jahre Prokocim', fde='Platz „650 Jahre Prokocim“'),
 'bawol': S('plac', 'Bawół', 'Plac Bawół'), 'bohaterow_getta': S('plac', 'Ghetto Heroes', 'Plac Bohaterów Getta', 'Ghettohelden', fde='Platz der Ghettohelden'),
 'braci_dudzinskich': S('plac', 'Dudziński Brothers', 'Plac Braci Dudzińskich', 'Brüder Dudziński'), 'blonie_beszcz': S('plac', 'Błonie-Beszcz', 'Plac Błonie-Beszcz'),
 'centralny_imienia_ronalda_reagana': S('plac', 'Ronald Reagan Central', 'Plac Centralny im. Ronalda Reagana', 'Ronald Reagan (Zentralplatz)', fde='Zentralplatz (Ronald-Reagan-Platz)'),
 'czeslawa_marchewczyka': S('plac', 'Czesław Marchewczyk', 'Plac Czesława Marchewczyka'), 'dominikanski': S('plac', 'Dominikański', 'Plac Dominikański'), 'emila_serkowskiego': S('plac', 'Emil Serkowski', 'Plac Emila Serkowskiego'),
 'generala_wladyslawa_sikorskiego': S('plac', 'General Władysław Sikorski', 'Plac gen. Władysława Sikorskiego'), 'inwalidow': S('plac', 'Invalids', 'Plac Inwalidów', 'Invaliden', fde='Invalidenplatz'),
 'jana_matejki': S('plac', 'Jan Matejko', 'Plac Jana Matejki'), 'juliusza_kossaka': S('plac', 'Juliusz Kossak', 'Plac Juliusza Kossaka'), 'lasoty': S('plac', 'Lasota', 'Plac Lasoty'), 'mariacki': S('plac', 'Mariacki', 'Plac Mariacki'),
 'na_groblach': S('plac', 'Na Groblach', 'Plac Na Groblach'), 'na_stawach': S('plac', 'Na Stawach', 'Plac Na Stawach'), 'nowy': S('plac', 'Nowy', 'Plac Nowy'), 'przy_poczcie': S('plac', 'Przy Poczcie', 'Plac Przy Poczcie'), 'przystanek': S('plac', 'Przystanek', 'Plac Przystanek'),
 'szczepanski': S('plac', 'Szczepański', 'Plac Szczepański'), 'teodora_axentowicza': S('plac', 'Teodor Axentowicz', 'Plac Teodora Axentowicza'), 'wielkiej_armii_napoleona': S('plac', "Napoleon's Grande Armée", 'Plac Wielkiej Armii Napoleona', 'Grande Armée Napoleons', fde='Platz der Grande Armée Napoleons'),
 'wolnica': S('plac', 'Wolnica', 'Plac Wolnica'), 'wszystkich_swietych': S('plac', 'All Saints', 'Plac Wszystkich Świętych', 'Allerheiligen', fde='Allerheiligenplatz'),
 'imienia_ojca_adama_studzinskiego': S('plac', 'Father Adam Studziński', 'Plac im. Ojca Adama Studzińskiego', 'Pater Adam Studziński'), 'lagiewnicki': S('plac', 'Łagiewnicki', 'Plac Łagiewnicki'),
 'swietego_ducha': S('plac', 'Holy Spirit', 'Plac Świętego Ducha', 'Heiliger Geist', fde='Heilig-Geist-Platz'), 'swietej_marii_magdaleny': S('plac', 'St. Mary Magdalene', 'Plac św. Marii Magdaleny', 'St. Maria Magdalena'),
 # roundabouts
 '308_dywizjonu': S('rondo', '308 Squadron', 'Rondo 308 Dywizjonu', '308. Staffel', fde='Kreisverkehr der 308. Staffel'), 'andrzeja_pamuly': S('rondo', 'Andrzej Pamuła', 'Rondo Andrzeja Pamuły'), 'antoniego_matecznego': S('rondo', 'Antoni Mateczny', 'Rondo Antoniego Matecznego'),
 'chleba_pradnickiego': S('rondo', 'Prądnik Bread', 'Rondo Chleba Prądnickiego', 'Prądniker Brot'), 'czyzynskie': S('rondo', 'Czyżyńskie', 'Rondo Czyżyńskie'), 'generala_stanislawa_maczka': S('rondo', 'General Stanisław Maczek', 'Rondo gen. Stanisława Maczka'),
 'grunwaldzkie': S('rondo', 'Grunwaldzkie', 'Rondo Grunwaldzkie'), 'grzegorzeckie': S('rondo', 'Grzegórzeckie', 'Rondo Grzegórzeckie'), 'harcmistrzyni_krystyny_kaplanskiej': S('rondo', 'Scoutmaster Krystyna Kapłańska', 'Rondo Harcmistrzyni Krystyny Kapłańskiej ', 'Pfadfinderführerin Krystyna Kapłańska'),
 'herberta_hoovera': S('rondo', 'Herbert Hoover', 'Rondo Herberta Hoovera'), 'hetmana_piotra_konaszewicza_sahajdacznego': S('rondo', 'Hetman Petro Konashevych-Sahaidachny', 'Rondo Hetmana Piotra Konaszewicza-Sahajdacznego', 'Hetman Petro Konaschewytsch-Sahajdatschnyj'), 'hipokratesa': S('rondo', 'Hippocrates', 'Rondo Hipokratesa', 'Hippokrates'),
 'janusza_kurtyki': S('rondo', 'Janusz Kurtyka', 'Rondo Rondo Janusza Kurtyki'), 'jerzego_skapskiego': S('rondo', 'Jerzy Skąpski', 'Rondo Jerzego Skąpskiego'), 'klinowskie': S('rondo', 'Klinowskie', 'Rondo Klinowskie'),
 'kocmyrzowskie_ksiedza_jozefa_gorzelanego': S('rondo', 'Kocmyrzowskie (Father Józef Gorzelany)', 'Rondo Kocmyrzowskie Księdza Józefa Gorzelanego', 'Kocmyrzowskie (Pfarrer Józef Gorzelany)', fen='Kocmyrzowskie Roundabout (Father Józef Gorzelany)', fde='Kocmyrzowskie-Kreisverkehr (Pfarrer Józef Gorzelany)'),
 'krzysztofa_kozlowskiego': S('rondo', 'Krzysztof Kozłowski', 'Rondo Krzysztofa Kozłowskiego'), 'ksiedza_grzegorza_gerwazego_gorczyckiego': S('rondo', 'Father Grzegorz Gerwazy Gorczycki', 'Rondo Księdza Grzegorza Gerwazego Gorczyckiego', 'Pfarrer Grzegorz Gerwazy Gorczycki'),
 'mieczyslawa_turskiego': S('rondo', 'Mieczysław Turski', 'Rondo Mieczysława Turskiego'), 'mogilskie': S('rondo', 'Mogilskie', 'Rondo Mogilskie'), 'mlynskie': S('rondo', 'Młyńskie', OSM + 'way/149948165'), 'ofiar_katynia': S('rondo', 'Katyn Victims', 'Rondo Ofiar Katynia', 'Opfer von Katyn', fde='Kreisverkehr der Opfer von Katyn'),
 'piastowskie': S('rondo', 'Piastowskie', 'Rondo Piastowskie'), 'piekarza_ochwata': S('rondo', 'Baker Ochwat', 'Rondo Piekarza Ochwata', 'Bäcker Ochwat'), 'podporucznik_pilot_janiny_lewandowskiej': S('rondo', 'Second Lieutenant Janina Lewandowska', 'Rondo ppor. pil. Janiny Lewandowskiej', 'Leutnant Janina Lewandowska'),
 'polsad': S('rondo', 'Polsad', 'Rondo Polsad'), 'pulkownika_stanislawa_nazarkiewicza': S('rondo', 'Colonel Stanisław Nazarkiewicz', 'Rondo Pułkownika Stanisława Nazarkiewicza', 'Oberst Stanisław Nazarkiewicz'), 'republiki_slowackiej': S('rondo', 'Slovak Republic', 'Rondo Republiki Słowackiej', 'Slowakische Republik', fde='Kreisverkehr der Slowakischen Republik'),
 'rymka_z_woli': S('rondo', 'Rymek of Wola', 'Rondo Rymka z Woli', 'Rymek von Wola'), 'stanislawa_barei': S('rondo', 'Stanisław Bareja', 'Rondo Stanisława Barei'), 'stanislawa_pagaczewskiego': S('rondo', 'Stanisław Pagaczewski', 'Rondo Stanisława Pagaczewskiego'),
 'stanislawy_demetraki_paleolog': S('rondo', 'Stanisława Demetraki-Paleolog', 'Rondo Stanisławy Demetraki-Paleolog'), 'tadeusza_tempki': S('rondo', 'Tadeusz Tempka', 'Rondo Tadeusza Tempki'), 'unii_europejskiej': S('rondo', 'European Union', 'Rondo Unii Europejskiej', 'Europäische Union', fde='Kreisverkehr der Europäischen Union'),
 'im_zolnierzy_wykletych': S('rondo', '“Cursed Soldiers”', 'Rondo im. "Żołnierzy Wyklętych"', '„Verfemte Soldaten“', fde='Kreisverkehr der „Verfemten Soldaten“'),
}
if __name__ == '__main__':
    ms = {f['properties']['ulica'] for f in load(CACHE / 'msip_streets.json')['features']}; D = {f['properties']['id']: f['properties'] for f in streets()}; items = []
    from_url = {'bip': 'uchwały RMK', 'osm': 'OSM'}
    for i, x in X.items():
        p = D[i]; t = T[x['t']]; ev = x['ev']; url = ev if ev.startswith('http') else link(ev)
        assert ev.startswith('http') or ev in ms, (i, ev)
        old = {z: {l: tr(p, z, l) for l in ('pl', 'en', 'de')} for z in ('name', 'prefix', 'full_name')}
        npl = x.get('npl', old['name']['pl']); fpl = x.get('fpl')
        if not fpl: fpl = 'ulica ' + npl if x['t'] == 'ul' else t[0][0].upper() + t[0][1:] + ' ' + npl
        en = x.get('fen') or x['en'] + ' ' + t[1].title(); de = x.get('fde') or (x['de'].replace(' ', '-') if x['de'] != npl else x['de']) + '-' + t[2]
        new = {'name': {'pl': npl, 'en': x['en'], 'de': x['de']}, 'prefix': dict(zip(('pl', 'en', 'de'), t)), 'full_name': {'pl': fpl, 'en': en, 'de': de}}
        if new == old: raise SystemExit(i)
        bad = [l.upper() for l in ('pl', 'en', 'de') if old['full_name'][l].lower() != new['full_name'][l].lower()]
        src = 'uchwała Rady Miasta Krakowa' if 'bip' in url else 'nazwa w OSM; MSIP nie ma tego obiektu' if 'openstreetmap' in url else f'wykaz ulic MSIP: „{ev.strip()}”'
        why = (f'Zły typ w nazwie ({", ".join(bad)}): było „' + '” / „'.join(old['full_name'][l] for l in ('pl', 'en', 'de')) + '”' if bad else f'Nazwa pełna bez zmian treści, błędny zapis typu: „{old["prefix"]["pl"]}” we wszystkich językach') + f'. Podstawa: {src}.'
        if i == 'jana_pawla_ii': why += ' Opis rekordu mówi o placu przed Dworcem Głównym i nie pasuje do tej alei.'
        if i == 'wawelska': why += ' Dotyczy ulicy w Nowej Hucie po usunięciu ciągu „Aleja Wawelska” na kampusie UJ (fragments.json).'
        items.append({'legacy_ref': 'streets:' + i, **new, 'reason': why, 'evidence_url': url})
    dump(HERE / 'display_names.json', {'items': items}); print(len(items))
    for x in items: print(x['legacy_ref'][8:], '|', x['prefix']['pl'], '|', ' / '.join(x['full_name'].values()))
    rest = [i for i, p in D.items() if tr(p, 'prefix') not in ('ulica', 'aleja') and i not in X]; print('left', rest)
    import collections; print(collections.Counter(tr(D[i], 'prefix') for i in X), sum(tr(D[x['legacy_ref'][8:]], 'full_name') != x['full_name']['pl'] for x in items))
