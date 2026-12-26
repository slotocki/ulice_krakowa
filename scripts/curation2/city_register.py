"""Miejski wykaz „Patroni krakowskich ulic” (krakow.pl). Wejscie: evidence/web/out/PAT-5.json, spis kart i wynikow: evidence/web/city_register.json.
`verify`: szuka kazdego cytatu z PAT-5 na stronie i dopisuje wynik do verification.json (WEB_CACHE jak w web_evidence.py). `apply`: dopisuje dowody S do teczek i poprawki do reviews3. Idempotentne."""
import collections, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from validate_labels import S, merged
from web_evidence import O, J, norm, page
W = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
ITEMS = J(O / 'out/PAT-5.json')['items']; V = O / 'verification.json'; ADDED = 'miejski wykaz patronów 2026-12-26'
# biernik po „upamietnia”: kobiety oraz meskie rzeczowniki i nazwiska na -a/-o (poeta, Bojko); pozostale meskie maja biernik rowny dopelniaczowi (audyt cyklu 9)
MASC = {'poety': 'poetę', 'publicysty': 'publicystę', 'slawisty': 'slawistę', 'jezuity': 'jezuitę', 'geodety': 'geodetę', 'urbanisty': 'urbanistę', 'polonisty': 'polonistę', 'dowódcy artylerii': 'dowódcę artylerii', 'twórcy teorii': 'twórcę teorii', 'Jakuba Bojki': 'Jakuba Bojkę', 'Jana Brzechwy': 'Jana Brzechwę', 'Władysława Bełzy': 'Władysława Bełzę'}
FEM = {'grazyny_bacewiczowny': ('Grażyny Bacewicz (1909–1969), polskiej kompozytorki i skrzypaczki', 'Grażynę Bacewicz (1909–1969), polską kompozytorkę i skrzypaczkę'), 'heleny_chanieckiej': ('Heleny Chanieckiej (1910–1971), polskiej aktorki teatralnej i filmowej', 'Helenę Chaniecką (1910–1971), polską aktorkę teatralną i filmową'),
       'marii_bobrzeckiej': ('Marii Bobrzeckiej (1898–1957), farmaceutki i członkini', 'Marię Bobrzecką (1898–1957), farmaceutkę i członkinię'), 'mieczyslawy_cwiklinskiej': ('Mieczysławy Ćwiklińskiej (1879–1972), polskiej aktorki teatralnej i filmowej', 'Mieczysławę Ćwiklińską (1879–1972), polską aktorkę teatralną i filmową'),
       'olgi_boznanskiej': ('Olgi Boznańskiej (1865–1940), polskiej malarki, przedstawicielki', 'Olgę Boznańską (1865–1940), polską malarkę, przedstawicielkę')}
DOC = {'pl': ('Nazwa odnosi się do ', 'Nazwa upamiętnia '), 'en': ('The name refers to ', 'The name commemorates '), 'de': ('Der Name bezieht sich auf ', 'Der Name erinnert an ')}
DEBSKI = {'pl': 'Nazwa upamiętnia Macieja Dębskiego (ok. 1740 – ok. 1801), geodetę i kartografa, jednego z wykonawców planu Krakowa ukończonego w 1785 r. i zwanego Planem Kołłątajowskim. Ulica otrzymała ją w 1988 r.',
          'en': 'The name commemorates Maciej Dębski (c. 1740 – c. 1801), a surveyor and cartographer, one of the makers of the plan of Kraków completed in 1785 and known as the Kołłątaj Plan. The street received it in 1988.',
          'de': 'Der Name erinnert an Maciej Dębski (um 1740 – um 1801), einen Geodäten und Kartografen, einen der Bearbeiter des 1785 vollendeten Stadtplans von Krakau, der als Kołłątaj-Plan bekannt ist. Die Straße erhielt ihn 1988.'}
BOGD = {'pl': 'Nazwa odnosi się do osoby o imieniu i nazwisku Karol Bogdanowicz. Miejski wykaz patronów wskazuje ks. Karola Bogdanowicza (1865–1927), duchownego ormiańskokatolickiego, kanonika we Lwowie. Opracowanie z 2012 r. o duchownych patronach ulic Krakowa go jednak nie wymienia, więc nie jest pewne, o którą osobę chodzi.',
        'en': 'The name refers to a person named Karol Bogdanowicz. The city’s list of street patrons identifies him as Father Karol Bogdanowicz (1865–1927), an Armenian Catholic priest and canon in Lwów. However, a 2012 study of clergymen commemorated in Kraków street names does not mention him, so it is not certain which person is meant.',
        'de': 'Der Name bezieht sich auf eine Person namens Karol Bogdanowicz. Das städtische Verzeichnis der Straßenpatrone nennt den Priester Karol Bogdanowicz (1865–1927), einen armenisch-katholischen Geistlichen und Kanoniker in Lemberg. Eine Studie von 2012 über Geistliche als Namensgeber Krakauer Straßen führt ihn jedoch nicht auf; daher ist nicht sicher, welche Person gemeint ist.'}
def verify():
    ver = J(V); P = {u: norm(page(u)) for u in sorted({s['url'] for i in ITEMS for s in i['sources']})}
    for i in ITEMS: ver[i['ref']] = [x for x in ver.get(i['ref'], []) if x['url'] not in {s['url'] for s in i['sources']}] + [{'url': s['url'], 'quote_check': 'ok' if norm(s['quote']) in P[s['url']] else 'brak strony' if len(P[s['url']]) < 200 else 'cytatu nie znaleziono'} for s in i['sources']]
    W(V, ver); bad = [(i['ref'], x) for i in ITEMS for x in ver[i['ref']] if x['quote_check'] != 'ok']; print('cytaty', sum(len(i['sources']) for i in ITEMS), 'niezgodne', len(bad), bad)
def apply():
    ver = J(V); B = {b: J(S / f'batches/{b}.json') for b in J(S / 'batches/index.json')}; D = {d['ref']: (b, d) for b, x in B.items() for d in x}; H = J(S / 'headers.json'); fix = collections.defaultdict(dict); n = 0
    for i in ITEMS:
        ref = i['ref']; key = ref.split(':')[1]; b, d = D[ref]; assert all(x['quote_check'] == 'ok' for x in ver[ref]), ref; ids = []
        for s in i['sources']:
            if s['kind'] == 'encyclopedia': continue  # trop pomocniczy, zostaje w PAT-5.json
            t = f"{s['quote']} | Ustalenie ze strony: {s['supports']}"; e = next((e for e in d['evidence'] if e.get('url') == s['url'] and e['text'] == t), None)
            if not e:
                e = {'id': f"S{max([int(e['id'][1:]) for e in d['evidence'] if e['id'][0] == 'S'] or [0]) + 1}", 'type': 'web', 'url': s['url'], 'title': s['title'], 'publisher': s['publisher'], 'accessed': s['accessed'] + 'T23:00:00Z', 'text': t, 'added': ADDED}; d['evidence'].append(e); n += 1
            ids.append({'id': e['id'], 'quote': s['quote']})
        x = next(x for x in merged(b)[0] if x['ref'] == ref); P, E = x['patronage'], x['etymology']; keep = lambda ev: [e for e in ev if e['id'] not in {q['id'] for q in ids}]
        if key == 'karola_bogdanowicza':
            ids[1]['quote'] = i['sources'][1]['supports']; E['text'] = BOGD; E['ev'] = ids; P['ev'] = ids[:1]; x['flags'] = []; x['note'] = 'Konflikt źródeł: miejski wykaz wskazuje księdza ze Lwowa, a opracowanie z 2012 r. go nie wymienia. Patron nierozstrzygnięty.'; why = 'Miejski wykaz i opracowanie naukowe nie zgadzają się; tekst podaje oba fakty, patron zostaje niepewny.'
        else:
            P['basis'] = E['basis'] = 'document'; x['flags'] = [f for f in x['flags'] if f not in ('no_document', 'no_biography', 'name_only_identification')]; why = 'Miejski wykaz patronów wprost wskazuje tę osobę jako patrona tej ulicy.'
            if key == 'macieja_debskiego':
                E['text'] = DEBSKI; E['ev'] = ids; P['ev'] = ids[:2]; P['people'] = [{'name': 'Maciej Dębski', 'birth': 1740, 'death': 1801, 'wiki': None, 'role': i['person']['role'], 'ev': ids[:1]}]; x['flags'] = ['circa_life_dates']
                x['events'] = [{'type': 'name_assigned', 'label': 'Macieja Dębskiego', 'precision': 'year', 'start': 1988, 'end': None, 'original_label': 'w 1988 r.', 'ev': ids[1]}]; H[ref] = {'kind': 'named', 'year': 1988, 'reason': 'Miejski wykaz patronów: ulica otrzymała nazwę w 1988 r.'}; x['note'] = 'Osobę i rok nadania nazwy podaje miejski wykaz patronów.'
            else:
                P['ev'] = keep(P['ev']) + ids; E['ev'] = keep(E['ev']) + ids; T = E['text']
                for l, (a, c) in DOC.items(): assert T[l].startswith((a, c)), (ref, l); T[l] = T[l].replace(a, c, 1)
                for a, c in MASC.items(): T['pl'] = re.sub(rf'\b{a}\b', c, T['pl'])
                if key in FEM: a, c = FEM[key]; assert a in T['pl'] or c in T['pl'], ref; T['pl'] = T['pl'].replace(a, c)
                if key == 'wladyslawa_broniewskiego': P['people'][0]['role']['de'] = 'polnischer Lyriker und literarischer Übersetzer'  # audyt cyklu 10
                if key == 'piotra_bardowskiego' and 'Brak' in x['note']: x['note'] = 'Hasło M i odsyłacz X dotyczą innego obiektu (ulica Twardowskiego, Zakrzówek) i nie są użyte.'
                note = x.get('note') or ''
                if 'miejski wykaz' not in note: x['note'] = ('' if any(w in note for w in ('Brak dokumentu', 'brak dokumentu', 'nieudokumentowane')) else note + ' ' if note else '') + 'Patrona wskazuje miejski wykaz patronów.'
        fix[b][ref] = {'ref': ref, 'reason': why, 'fixed': x}
    for b, r in fix.items():
        W(S / f'batches/{b}.json', B[b]); f = S / f'reviews3/{b}.json'; old = J(f)['items'] if f.exists() else []; W(f, {'batch': b, 'items': [x for x in old if x['ref'] not in r] + list(r.values())})
    W(S / 'headers.json', H); print('nowe dowody', n, 'poprawki', sum(map(len, fix.values())), 'partie', len(fix))
if __name__ == '__main__': {'verify': verify, 'apply': apply}[sys.argv[1]]()
