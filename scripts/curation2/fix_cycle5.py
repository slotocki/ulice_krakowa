"""Poprawki po audycie cyklu 5 (S08-AUDIT-C5-001..004). Idempotentne.
Ul. Racheli i sasiednie: strona o Bronowicach wprost laczy ich nazwy z „Weselem”; brzmienie sprawdzone na obu stronach 2026-12-25."""
from finish_web import evidence, get, put
KW = 'nazwy związane z “Weselem”. Są to ulice: Wesela, Rydla, Tetmajera, Czepca, Racheli, Wernyhory'
DP = 'mieszkańcy Bronowic nazwali ulice w swej dzielnicy: Złoty Róg, Wesele, Wernyhory albo Czepca'
A = {'accessed': '2026-12-25T18:00:00Z', 'added': 'audyt cyklu 5'}
S1 = {'id': 'S', 'type': 'web', 'url': 'https://www.kwiatek.krakow.pl/wyspianski/wesele1.htm', 'title': 'Na „weselnym szlaku” (Jan Andrzejewski, „Krakowskie rody”)', 'publisher': 'kwiatek.krakow.pl', 'text': KW + ' | Ustalenie ze strony: miasto nadało okolicznym ulicom w Bronowicach nazwy od dramatu Wyspiańskiego.', **A}
S2 = {'id': 'S', 'type': 'web', 'url': 'https://dziennikpolski24.pl/bronowicka-sorbona/ar/2886446', 'title': 'Bronowicka Sorbona', 'publisher': 'Dziennik Polski', 'text': DP + ' | Ustalenie ze strony: nazwy ulic pochodzą od „Wesela”; tekst przypisuje je mieszkańcom.', **A}
def both(ref, k=1, d=1): return ([{'id': evidence(ref, dict(S1)), 'quote': KW}] if k else []) + ([{'id': evidence(ref, dict(S2)), 'quote': DP}] if d else [])
def add(x, ev): x['etymology']['ev'] = [e for e in x['etymology']['ev'] if e['id'] not in {q['id'] for q in ev}] + ev; x['etymology']['basis'] = 'document'
WHY = 'Audyt cyklu 5: źródło z tego samego wydania łączy nazwę z „Weselem” Wyspiańskiego.'
r = 'streets:racheli'; x = get(r); ev = both(r, d=0); add(x, ev); t = x['etymology']['text']; x['category'] = 'fiction_culture'; x['patronage'] = {'kind': 'fictional', 'basis': 'document', 'people': [], 'ev': ev}; x['flags'] = ['name_abolished']
t['pl'] = 'Nazwa odnosi się do Racheli, postaci z „Wesela” Stanisława Wyspiańskiego; z tym dramatem związane są też nazwy okolicznych ulic.' + t['pl'][t['pl'].index(' Wymienia ją'):]
t['en'] = 'The name refers to Rachela, a character in Stanisław Wyspiański’s play “Wesele” (“The Wedding”); the names of nearby streets are also connected with it.' + t['en'][t['en'].index(' It appears in'):] if 'It appears in' in t['en'] else t['en']
t['de'] = 'Der Name bezieht sich auf Rachela, eine Figur aus Stanisław Wyspiańskis Drama „Wesele“ („Die Hochzeit“); auch die Namen umliegender Straßen sind mit diesem Werk verbunden.' + t['de'][t['de'].index(' Er steht in'):]
put(r, x, WHY)
r = 'streets:wesele'; x = get(r); add(x, both(r)); x['category'] = 'fiction_culture'
x['etymology']['text'] = {'pl': 'Nazwa pochodzi od „Wesela”, dramatu Stanisława Wyspiańskiego; związane są z nim też nazwy okolicznych ulic.', 'en': 'The name comes from “Wesele” (“The Wedding”), a play by Stanisław Wyspiański; the names of nearby streets are also connected with it.', 'de': 'Der Name geht auf „Wesele“ („Die Hochzeit“), ein Drama von Stanisław Wyspiański, zurück; auch die Namen umliegender Straßen sind mit diesem Werk verbunden.'}; put(r, x, WHY)
r = 'streets:zloty_rog'; x = get(r); add(x, both(r, k=0)); x['category'] = 'fiction_culture'; x['flags'] = [f for f in x['flags'] if f != 'wiki_other_object']
x['etymology']['text'] = {'pl': 'Nazwa nawiązuje do złotego rogu z „Wesela”, dramatu Stanisława Wyspiańskiego; związane są z nim też nazwy okolicznych ulic.', 'en': 'The name alludes to the golden horn in “Wesele” (“The Wedding”), a play by Stanisław Wyspiański; the names of nearby streets are also connected with it.', 'de': 'Der Name spielt auf das goldene Horn aus „Wesele“ („Die Hochzeit“), einem Drama von Stanisław Wyspiański, an; auch die Namen umliegender Straßen sind mit diesem Werk verbunden.'}; put(r, x, WHY)
SELF0 = {'pl': ' Nazwa ulicy, podobnie jak nazwy okolicznych ulic, jest związana z „Weselem” Stanisława Wyspiańskiego.', 'en': ' Like the names of nearby streets, the name of this street is connected with Stanisław Wyspiański’s play “Wesele” (“The Wedding”).', 'de': ' Wie die Namen umliegender Straßen ist auch der Name dieser Straße mit Stanisław Wyspiańskis Drama „Wesele“ („Die Hochzeit“) verbunden.'}
MORE = {'pl': ' Z „Weselem” Stanisława Wyspiańskiego związane są też nazwy okolicznych ulic.', 'en': ' The names of nearby streets are also connected with Stanisław Wyspiański’s play “Wesele” (“The Wedding”).', 'de': ' Auch die Namen umliegender Straßen sind mit Stanisław Wyspiańskis Drama „Wesele“ („Die Hochzeit“) verbunden.'}
for r, d in (('streets:wernyhory', 1), ('streets:blazeja_czepca', 1), ('streets:wlodzimierza_tetmajera', 0)):
    x = get(r); ev = both(r, d=d); add(x, ev); x['patronage']['basis'] = 'document'; x['patronage']['ev'] = [e for e in x['patronage']['ev'] if e['id'] not in {q['id'] for q in ev}] + ev
    for l, v in MORE.items(): x['etymology']['text'][l] = x['etymology']['text'][l].replace(v, '').replace(SELF0[l], '') + v
    put(r, x, WHY)
T = {
 'czajna': {'pl': [('Nazwa ma formę przymiotnika w rodzaju żeńskim; jej znaczenia i pochodzenia nie ustalono.', 'Znaczenia i pochodzenia nazwy nie ustalono.')],
            'en': [('The name has the form of a feminine adjective; its meaning and origin have not been established.', 'The meaning and origin of the name have not been established.'), ('By a resolution of 14 March 2007 the City Council renamed the final section of the street, running north-west from ulica Mokra, ulica Jana Leopolda Tyranowskiego.', 'By a City Council resolution of 14 March 2007 the final section of the street, running north-west from ulica Mokra, was renamed ulica Jana Leopolda Tyranowskiego.')],
            'de': [('Der Name hat die Form eines Adjektivs im Femininum; seine Bedeutung und Herkunft sind nicht geklärt.', 'Bedeutung und Herkunft des Namens sind nicht geklärt.')]},
 'krolowej_jadwigi': {'pl': [('(1374–1399)', '(ok. 1374–1399)')], 'en': [('(1374–1399)', '(c. 1374–1399)')], 'de': [('(1374–1399)', '(um 1374–1399)')]}}
for r, L in T.items():
    x = get('streets:' + r); t = x['etymology']['text']
    if not t: continue
    for l, P in L.items():
        for a, b in P: assert a in t[l] or b in t[l], (r, l); t[l] = t[l].replace(a, b)
    put('streets:' + r, x, 'Audyt cyklu 5: poprawione brzmienie.')
r = 'streets:krawiecka'; x = get(r); x['etymology']['text'] = {'pl': 'Nazwa utworzona od rzeczownika „krawiec”, oznaczającego rzemieślnika szyjącego odzież i bieliznę.', 'en': 'The name is formed from the noun “krawiec” (tailor), a craftsman who sews clothing and linen.', 'de': 'Der Name ist vom Substantiv „krawiec“ (Schneider) abgeleitet, einem Handwerker, der Kleidung und Wäsche näht.'}; put(r, x, 'Audyt cyklu 5: odwrócona etymologia.')
for r in ('streets:do_fortu', 'streets:dworcowa'): x = get(r); x['etymology']['ev'] = []; put(r, x, 'Audyt cyklu 5: hasło o konkretnym obiekcie nie dotyczy nazwy.')
r = 'streets:fryderyka_zolla'; x = get(r); x['patronage']['people'][0]['name'] = 'Fryderyk Zoll'; put(r, x, 'Audyt cyklu 5: polskie „starszy” na karcie EN/DE; osobę wskazują daty i opis.')
r = 'streets:wladyslawa_mitkowskiego'; x = get(r); x['flags'] = [f for f in x['flags'] if f != 'homonym_risk']; put(r, x, 'Audyt cyklu 5: brak dowodu na imiennika.')
# audyt cyklu 6 (S08-AUDIT-C6-001)
r = 'streets:czajna'; x = get(r); x['etymology'] = {'basis': 'none', 'text': {}, 'ev': []}; x['note'] = 'Brak dowodu na pochodzenie nazwy; zmiana przebiegu z 2007 r. jest na osi czasu.'; put(r, x, 'Audyt cyklu 6: pochodzenie nieustalone, więc status „nieustalone”.')
SELF = SELF0
for r in ('streets:wernyhory', 'streets:wlodzimierza_tetmajera'):
    x = get(r); t = x['etymology']['text']
    for l in SELF: assert MORE[l] in t[l], (r, l); t[l] = t[l].replace(MORE[l], SELF[l])
    x['note'] = 'Źródła z internetu wprost łączą nazwę z „Weselem”.'; put(r, x, 'Audyt cyklu 6: źródło mówi to także o tej ulicy.')
r = 'streets:zloty_rog'; x = get(r); x['literal'] = {'en': 'Golden Horn', 'de': 'Goldenes Horn'}; put(r, x, 'Audyt cyklu 6: dodane znaczenie dosłowne.')
for r in ('streets:racheli', 'streets:wesele'): x = get(r); x['note'] = 'Źródło z internetu wprost łączy nazwę z „Weselem”.'; put(r, x, WHY)
print('gotowe')
