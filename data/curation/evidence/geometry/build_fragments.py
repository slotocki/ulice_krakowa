"""Task A -> fragments.json. Decisions follow the rules in README.md; hand rulings are listed in RULES."""
from osm_evidence import *
from fetch_b2 import link
OSM = 'https://www.openstreetmap.org/way/'
MSN = {'jana_pawla_ii': 'Aleja Jana Pawła II', 'generala_michala_karaszewicza_tokarzewskiego': 'gen. Michała Karaszewicza-Tokarzewskiego'}
# (legacy_id, rounded length) -> decision, reason, url (None = nearest OSM way)
RULES = {
 ('jana_pawla_ii', 305): ('remove', 'Inny obiekt: OSM way 243339590 to „Plac Jana Pawła II” (deptak przy kościele św. Jana Pawła II w Łagiewnikach). MSIP zna tylko „Aleja Jana Pawła II”, której oś jest 7 km dalej, a w promieniu 100 m od fragmentu ma wyłącznie ul. Totus Tuus.', None),
 ('wawelska', 877): ('remove', 'Inny obiekt: OSM nazywa ten ciąg pieszy „Aleja Wawelska” (Kampus 600-lecia Odnowienia UJ). MSIP ma tylko ulicę „Wawelska” w Nowej Hucie, 9,7 km dalej; przy fragmencie nie ma ani osi, ani adresów Wawelskiej. Uwaga: opis rekordu dotyczy właśnie tego ciągu, nie ulicy.', None),
 ('glowna', 125): ('remove', 'Inny obiekt: „Aleja Główna” na Cmentarzu Rakowickim (OSM way 131032482, wewnątrz way 25439265). Rekord opisuje aleję Nowego Cmentarza Podgórskiego, 4 km dalej.', None),
 ('glowna', 111): ('remove', 'Inny obiekt: „Aleja główna” na Cmentarzu Białoprądnickim (OSM way 187771909, wewnątrz way 102365220). Rekord opisuje aleję Nowego Cmentarza Podgórskiego, 7 km dalej.', None),
 ('glowna', 448): ('keep', 'Aleja główna Nowego Cmentarza Podgórskiego (OSM way 183795447 i 187385110) – obiekt opisany w rekordzie. MSIP nie prowadzi alejek cmentarnych.', None),
 ('junacka', 87): ('unresolved', 'Tylko OSM (way 254854872) nazywa ten sięgacz „Junacka”. Oś MSIP Junackiej jest 493 m dalej, a najbliższe adresy urzędowe to Zakamycze 26 i Chełmska 41B; ten sam numer 41b OSM przypisuje do Junackiej. Brak urzędowej nazwy samego sięgacza, więc bez zmian.', None),
 ('karasiowka', 515): ('unresolved', 'Oś MSIP Karasiówki jest 977 m dalej i fragment nie ma osi ani adresów Karasiówki, ale OSM (way 29424686) nosi tę nazwę. Uchwała LII/502/04: ulica łączy Rzepakową z Karaszewicza-Tokarzewskiego; fragment styka się z Rzepakową i Szymańskiego. Ani przynależność, ani inna nazwa nie są udowodnione.', None),
 ('ojca_eugeniusza_krajewskiego', 81): ('unresolved', 'Oś MSIP jest 463 m dalej, a przy fragmencie są tylko adresy Ojcowskiej. Uchwała LXXIV/957/09 opisuje przecznicę ul. Na Polach, czyli część główną. OSM (way 123727863) nadal nazywa odcinek tak samo i brak urzędowej innej nazwy, więc bez zmian.', None),
 ('lipska', 98): ('keep', 'Adresy MSIP Lipska 63, 61 i 65 leżą 32–90 m od fragmentu, OSM (way 156791127) nosi tę samą nazwę; oś MSIP jest 478 m dalej.', None),
 ('rusiecka', 359): ('keep', 'Część główna: adresy MSIP Rusiecka 1–9 leżą 7–41 m od niej (oś MSIP zaczyna się 77 m dalej).', None),
 ('rusiecka', 197): ('keep', 'Ta sama ulica w OSM: odcinki „Rusiecka” (way 1056268009) łączą się z częścią główną łańcuchem o przerwach do 30 m, w całości w Krakowie. MSIP nie ma tu osi, więc dowód jest pomocniczy.', None),
}
def places(i):
    a = {n: v for (l, n, x), v in i['admin'].items() if l == '8' and n != 'Kraków' and v > 1}
    return max(a, key=a.get) if a else None
def decide(fid, name, a, main_ix, main_len):
    r = RULES.get((fid, round(a['length'])))
    i = info(a['u'], name); url = OSM + str(max((w for w in W if w[0] in i['near']), key=lambda w: w[2].buffer(3).intersection(a['u']).length)[0]) if i and i['near'] else None
    if r: return r[0], r[1], r[2] or url
    m = [s for s in a['same'] if s[1] <= 15 and s[2] >= .35]; mu = MSN.get(fid, name)
    if m:
        t = f'Oś MSIP „{m[0][0]}” pokrywa {round(m[0][2] * 100)}% długości (bufor 30 m)'
        if i and i['msip_addr']: t += f'; adresów MSIP tej ulicy w promieniu 80 m: {i["msip_addr"]}'
        return 'keep', ('Część główna. ' if a['ix'] == main_ix else 'Naturalna przerwa. ') + t + '.', link(mu)
    pl = places(i) if i else None
    if pl:
        gm = max(((n, v) for (l, n, x), v in i['admin'].items() if l == '7' and n != 'Kraków'), key=lambda z: z[1])[0]
        t = f'Skrawek ulicy „{i["names"][0]}” z miejscowości {pl} ({gm}): z {i["len"]} m tej ulicy w OSM {i["len"] - i["admin"].get(("7", "Kraków", 2768921), 0)} m leży poza Krakowem'
        if i['addr']: t += ', a adresy OSM przy niej mają addr:city=' + ', '.join(f'{c} ({n})' for c, n in i['addr'].items() if c)
        d = min(s[1] for s in a['same'])
        km = f'{d / 1000:.1f}'.replace('.', ',')
        if a['length'] > main_len: t += '. Fragment jest dłuższy od pozostałej części, ale częścią główną jest ta zgodna z osią i adresami MSIP (Zabłocie), którą opisuje też rekord'
        return 'remove', t + f'. Krakowska ulica o tej nazwie według osi MSIP jest {km} km dalej, w tym miejscu MSIP nie ma jej osi ani adresów.', url
    return 'unresolved', 'Brak osi MSIP i dowodu przynależności.', url
def measure(coords):
    g = k.metric(shape({'type': 'MultiLineString', 'coordinates': coords}))
    j = k.district_join(g, D, CITY, CTX)
    return sum(p.length for p in k.parts(g)), [{'district_id': x['district_id'], 'share': x['share']} for x in sorted(j['districts'], key=lambda x: -x['measure']) if x['relation'] == 'positive_measure'], j
if __name__ == '__main__':
    R = results(); items = []; chk = 0
    for f in streets():
        if f['geometry']['type'] != 'MultiLineString' or len(groups(f['geometry'])[1]) < 2: continue
        fid = f['properties']['id']; name = tr(f['properties'], 'name'); rr = R['streets:' + fid]; C = f['geometry']['coordinates']
        L0, D0, _ = measure(C); old = {x['district_id']: x['share'] for x in rr['join']['districts'] if x['relation'] == 'positive_measure'}
        assert abs(L0 - rr['length_meters']) < 1e-6 and all(abs(x['share'] - old[x['district_id']]) < 1e-9 for x in D0) and len(old) == len(D0), fid
        chk += 1
        if fid in MSN:
            idx = [z for z, (u, _, _) in enumerate(MS) if u == MSN[fid]]
        A = analyse(f)
        if fid.startswith('generala_michala'):
            for a in A: a['same'] = [(MS[z][0], round(MS[z][2].distance(a['u'])), round(cover(a['u'], MS[z][2]), 2)) for z in idx]
        main = max((a for a in A if any(s[1] <= 15 for s in a['same'])), key=lambda a: a['length'], default=A[0])
        gs, keep = [], []
        for a in sorted(A, key=lambda a: (a is not main, -a['length'])):
            d, why, url = decide(fid, name, a, main['ix'], main['length'])
            assert not (a is main and d == 'remove')
            lp = max(a['ix'], key=lambda z: k.parts(k.metric(shape(f['geometry'])))[z].length); q = shape({'type': 'LineString', 'coordinates': C[lp]}).interpolate(.5, normalized=True)
            gs.append({'length_m': round(a['length'], 1), 'distance_m': round(a['u'].distance(main['u']), 1), 'point': [round(q.x, 6), round(q.y, 6)], 'decision': d, 'reason': why, 'evidence_url': url})
            if d != 'remove': keep += a['ix']
        it = {'legacy_ref': 'streets:' + fid, 'entity_key': rr['entity_key'], 'groups': gs, 'new_geometry': None, 'new_length_m': None, 'new_districts': None}
        if len(keep) < len(C):
            nc = [C[z] for z in sorted(keep)]; Ln, Dn, j = measure(nc)
            assert abs(L0 - Ln - sum(a['length'] for a in A if not set(a['ix']) & set(keep))) < 1e-6
            it.update(new_geometry={'type': 'MultiLineString', 'coordinates': nc}, new_length_m=round(Ln, 3), new_districts=Dn)
        items.append(it)
    dump(HERE / 'fragments.json', {'items': items}); print('S06 reproduced for', chk)
    c = collections.Counter(g['decision'] for x in items for g in x['groups']); print(len(items), dict(c), 'changed', sum(x['new_geometry'] is not None for x in items))
    for x in items:
        for g in x['groups']: print(x['legacy_ref'][8:], g['length_m'], g['distance_m'], g['decision'].upper(), g['reason'], g['evidence_url'] if g['decision'] != 'keep' else '')
        if x['new_geometry']: print('   ->', x['new_length_m'], [(z['district_id'], round(z['share'], 4)) for z in x['new_districts']])
