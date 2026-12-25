"""Builds tests/release/fixture/*: real geometries from data/, hand-written properties for every UI state.

The property values are test data, not research results. Usage: python tests/release/make_fixture.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / 'fixture'
XSS = '<img src=x onerror="window.__xss=1"><script>window.__xss=1</script>'
MONO = {'source_id': 'supranowicz:1995', 'name': 'E. Supranowicz, Nazwy ulic Krakowa, Kraków 1995',
        'url': 'https://rcin.org.pl/dlibra/publication/43027/edition/24551', 'locator': 's. 43 (hasło: Floriańska)'}


def tri(pl, en=None, de=None):
    return {'pl': pl, 'en': en or pl, 'de': de or pl}


def date(precision, start, end=None, label=None):
    return {'precision': precision, 'start': start, 'end': end, 'original_label': label or str(start)}


def event(kind, label, when, source='supranowicz:1995'):
    return {'event_type': kind, 'subject_label': label, 'date': when, 'source_id': source}


def person(name, birth=None, death=None, basis='document', role=None, wiki=None, image=None):
    return {'name': name, 'role': role, 'birth_year': birth, 'death_year': death,
            'wiki_url': f'https://pl.wikipedia.org/wiki/{wiki}' if wiki else None, 'basis': basis, 'image': image}


def act(source_id, relation, number, day, pdf=True):
    page = f'https://www.bip.krakow.pl/?dok_id=167&sub_dok_id=167&sub=uchwala&query={source_id[4:]}'
    return {'source_id': source_id, 'relation': relation, 'number': number, 'date': day, 'url': page,
            'pdf_url': page + '&typ=pdf' if pdf else None}


# id -> overrides; name/full_name default to the real ones from data/.
STREETS = {
    'florianska': dict(  # documented, indirect patronage, centuries and an attestation
        knowledge='documented', category_key='building', districts=[('1', 1)], patronage_kind='indirect',
        etymology=tri('Test: nazwa od kościoła św. Floriana, do którego prowadziła ulica.',
                      "Test: named after St Florian's Church, to which the street led.",
                      'Test: benannt nach der Florianskirche, zu der die Straße führte.'),
        literal_meaning={'pl': None, 'en': "St Florian's Street", 'de': 'Florianstraße'},
        attested=1363, sources=[MONO],
        events=[event('name_changed', 'ulica Floriańska', date('range', 1880, 1885, 'lata 1880–1885')),
                event('name_attested', 'platea sancti Floriani', date('year', 1363)),
                event('object_created', 'trakt ku Kleparzowi', date('century', 1201, 1300, 'XIII w.'))]),
    'augustianska': dict(  # attestation only, several former names, two centuries, circa
        knowledge='documented', category_key='religious', districts=[('1', 1)], patronage_kind='none',
        etymology=tri('Test: nazwa od klasztoru augustianów.', 'Test: named after the Augustinian friary.', 'Test: benannt nach dem Augustinerkloster.'),
        literal_meaning={'pl': None, 'en': "Augustinian Friars' Street", 'de': 'Augustinergasse'},
        attested=1369, sources=[MONO],
        events=[event('name_attested', 'Platea sancti Stanislai', date('year', 1369)),
                event('name_attested', 'Platea sancte Katherine', date('circa', 1385, None, 'ok. 1385')),
                event('name_attested', 'ulica św. Katarzyny', date('century', 1501, 1700, 'XVI–XVII w.'))]),
    'dietla': dict(  # documented person with portrait, two acts
        knowledge='documented', category_key='person', districts=[('1', 1)], patronage_kind='person', year=1880,
        etymology=tri('Test: ulica upamiętnia prezydenta miasta Józefa Dietla.', 'Test: the street commemorates mayor Józef Dietl.', 'Test: die Straße erinnert an Bürgermeister Józef Dietl.'),
        patrons=[person('Józef Dietl', 1804, 1878, role=tri('lekarz, prezydent Krakowa', 'physician, mayor of Kraków', 'Arzt, Präsident von Krakau'),
                        wiki='J%C3%B3zef_Dietl', image={
                            'url': 'https://commons.wikimedia.org/wiki/Special:FilePath/J%C3%B3zef%20Dietl.jpg?width=360',
                            'file_page_url': 'https://commons.wikimedia.org/wiki/File:J%C3%B3zef_Dietl.jpg',
                            'author': 'Autor testowy', 'license': 'CC BY-SA 4.0', 'license_url': 'https://creativecommons.org/licenses/by-sa/4.0/'})],
        sources=[MONO], events=[event('name_assigned', 'ulica Dietlowska', date('year', 1880))]),
    'lema': dict(  # council act with page and PDF, justification, no portrait
        knowledge='documented', category_key='person', districts=[('14', 1)], patronage_kind='person', year=2009,
        etymology=tri('Test: nazwę nadano na cześć Stanisława Lema.', 'Test: named in honour of Stanisław Lem.', 'Test: zu Ehren von Stanisław Lem benannt.'),
        patrons=[person('Stanisław Lem', 1921, 2006, role=tri('pisarz', 'writer', 'Schriftsteller'), wiki='Stanis%C5%82aw_Lem')],
        documents=[act('bip:1001', 'names', 'LXXV/1051/09', '2009-06-12')],
        sources=[{'source_id': 'bip:1001', 'name': 'Uchwała nr LXXV/1051/09 Rady Miasta Krakowa z dnia 2009-06-12', 'url': 'https://www.bip.krakow.pl/?dok_id=167', 'locator': '§ 1'},
                 {'source_id': 'bip:1001:uzasadnienie', 'name': 'Uzasadnienie do uchwały nr LXXV/1051/09', 'url': 'https://www.bip.krakow.pl/?dok_id=167&uzasadnienie', 'locator': 'uzasadnienie'}],
        events=[event('name_assigned', 'ulica Stanisława Lema', date('day', '2009-06-12', None, '12 czerwca 2009 r.'), 'bip:1001'),
                event('act_adopted', 'uchwała nr LXXV/1051/09', date('day', '2009-06-12', None, '12 czerwca 2009 r.'), 'bip:1001')]),
    'slowackiego': dict(  # three districts, primary is not the first entry
        knowledge='documented', category_key='person', districts=[('4', 0.1), ('5', 0.7), ('1', 0.2)], primary_district='5',
        patronage_kind='person', year=1912, attested=1910,
        etymology=tri('Test: aleja nosi imię Juliusza Słowackiego.', 'Test: the avenue is named after Juliusz Słowacki.', 'Test: die Allee ist nach Juliusz Słowacki benannt.'),
        patrons=[person('Juliusz Słowacki', 1809, 1849, role=tri('poeta', 'poet', 'Dichter'), wiki='Juliusz_S%C5%82owacki')],
        sources=[MONO], events=[event('name_assigned', 'aleja Słowackiego', date('year', 1912))]),
    'kwiatowa': dict(  # name_only, no person, literal meaning
        knowledge='name_only', category_key='nature', districts=[('8', 1)], patronage_kind='none',
        etymology=tri('Test: nazwa pochodzi od słowa „kwiat”.', 'Test: the name comes from the Polish word for flower.', 'Test: der Name kommt vom polnischen Wort für Blume.'),
        literal_meaning={'pl': None, 'en': 'Flower Street', 'de': 'Blumenstraße'}),
    'zwirki_i_wigury': dict(  # several people, circa life dates, one without a biography
        knowledge='documented', category_key='person', districts=[('3', 1)], patronage_kind='multiple_people', year=1933,
        etymology=tri('Test: ulica dwóch lotników.', 'Test: a street of two airmen.', 'Test: Straße zweier Flieger.'),
        patrons=[person('Franciszek Żwirko', 1895, 1932, role=tri('pilot', 'pilot', 'Pilot'), wiki='Franciszek_%C5%BBwirko') | {'birth_circa': True},
                 person('Stanisław Wigura', None, 1932, role=tri('konstruktor', 'aircraft designer', 'Konstrukteur'))],
        flags=['circa_life_dates', 'no_biography'], sources=[dict(MONO, locator='s. 201–202')]),
    'tadeusza_rogalskiego': dict(  # inferred person with a homonym risk
        knowledge='name_only', category_key='person', districts=[('8', 1)], patronage_kind='person',
        etymology=tri('Test: nazwa wskazuje na Tadeusza Rogalskiego.', 'Test: the name points to Tadeusz Rogalski.', 'Test: der Name verweist auf Tadeusz Rogalski.'),
        patrons=[person('Tadeusz Rogalski', 1881, 1957, basis='name_only', role=tri('anatom', 'anatomist', 'Anatom'), wiki='Tadeusz_Rogalski')],
        flags=['homonym_risk']),
    'pana_tadeusza': dict(  # fictional character
        knowledge='name_only', category_key='fiction_culture', districts=[('11', 1)], patronage_kind='fictional',
        etymology=tri('Test: nazwa odsyła do bohatera poematu.', 'Test: the name refers to a character of an epic poem.', 'Test: der Name verweist auf eine Dichtungsfigur.'),
        patrons=[person('Tadeusz Soplica', basis='name_only', role=tri('postać literacka', 'literary character', 'literarische Figur'))]),
    'rozrywka': dict(knowledge='unresolved', category_key='other', districts=[('4', 1)], patronage_kind='unknown', sources=[MONO],
                     etymology=None),
    'most_debnicki': dict(  # same id exists as a landmark
        knowledge='unresolved', category_key='local_place', districts=[('1', 0.5), ('8', 0.5)], patronage_kind='none', length_meters=None),
    'jana_matejki': dict(  # hostile strings and links in every field
        name=tri(XSS + ' Matejki'), full_name=tri('ulica ' + XSS + ' Matejki'), knowledge='documented', category_key=XSS,
        districts=[(XSS, 1)], district=tri(XSS), patronage_kind=XSS, year=1900, etymology=tri(XSS), literal_meaning={'pl': None, 'en': XSS, 'de': XSS},
        patrons=[{'name': XSS, 'role': tri(XSS), 'birth_year': XSS, 'death_year': None, 'wiki_url': 'javascript:window.__xss=1', 'basis': 'document',
                  'image': {'url': 'https://evil.example/x.png', 'file_page_url': 'javascript:window.__xss=1', 'author': XSS, 'license': XSS, 'license_url': 'http://creativecommons.org/x'}}],
        documents=[{'source_id': XSS, 'relation': XSS, 'number': XSS, 'date': XSS, 'url': 'javascript:window.__xss=1', 'pdf_url': 'https://www.bip.krakow.pl.evil.example/'}],
        sources=[{'source_id': 'x', 'name': XSS, 'url': 'data:text/html,x', 'locator': XSS}],
        events=[event('name_changed', XSS, date('day', XSS, None, XSS), 'x'), event(XSS, XSS, None, None)]),
}
LANDMARKS = {
    'os_wandy': dict(knowledge='name_only', category_key='fiction_culture', districts=[('18', 1)], patronage_kind='fictional',
                     etymology=tri('Test: nazwa odsyła do legendarnej Wandy.', 'Test: the name refers to the legendary Wanda.', 'Test: der Name verweist auf die legendäre Wanda.'),
                     patrons=[person('Wanda', basis='name_only', role=tri('postać legendarna', 'legendary figure', 'Sagengestalt'), wiki='Wanda_(posta%C4%87_legendarna)')]),
    'most_debnicki': dict(knowledge='documented', category_key='local_place', districts=[('1', 1)], patronage_kind='none',
                          etymology=tri('Test: most prowadzi do Dębnik.', 'Test: the bridge leads to Dębniki.', 'Test: die Brücke führt nach Dębniki.'), sources=[MONO],
                          events=[event('object_created', 'most drogowy', date('year', 1888))]),
    'bulwar_czerwienski': dict(knowledge='documented', category_key='military', districts=[('1', 1)], patronage_kind='collective',
                               etymology=tri('Test: nazwa upamiętnia obrońców.', 'Test: the name commemorates the defenders.', 'Test: der Name erinnert an die Verteidiger.'), sources=[MONO]),
    'most_wandy': dict(knowledge='unresolved', category_key='other', districts=[], patronage_kind='unknown', landmark_group=None),
}
LEGACY = ['szewska']  # one record copied as it is today


def build(feature, spec, number, landmark):
    old = feature['properties']
    spec = dict(spec)
    districts = spec.pop('districts')
    documents = spec.pop('documents', [])
    props = {
        'id': old['id'], 'entity_key': f'krk:{number:06d}', 'is_landmark': landmark, 'landmark_group': old.get('landmark_group'),
        'name': old['name'], 'prefix': old['prefix'], 'full_name': old['full_name'], 'district': old['district'],
        'districts': [{'id': d, 'share': s} for d, s in districts],
        'primary_district': spec.pop('primary_district', districts[0][0] if districts else None),
        'district_status': 'assigned' if districts else 'unknown', 'length_meters': old.get('length_meters'),
        'year': spec.pop('year', None), 'patrons': [], 'sources': [], 'flags': [], 'reviewed': True,
        'resolution': {'has_resolution': bool(documents), 'documents': documents},
    }
    props['chronology'] = {'naming_year': props['year'], 'earliest_attestation_year': spec.pop('attested', None), 'events': spec.pop('events', [])}
    props.update(spec)
    if props['knowledge'] != 'unresolved':
        props['etymology_basis'] = 'document' if props['knowledge'] == 'documented' else 'name_only'
    return {'type': 'Feature', 'id': old['id'], 'geometry': feature['geometry'], 'properties': {k: v for k, v in props.items() if not (k == 'etymology' and v is None)}}


def main():
    OUT.mkdir(exist_ok=True)
    counts = {'documented': 0, 'name_only': 0, 'unresolved': 0}
    number = 0
    for collection, specs in (('streets', STREETS), ('landmarks', LANDMARKS)):
        real = {f['properties']['id']: f for f in json.loads((OUT / f'krakow_{collection}.geojson')  # geometry, names and the legacy record come from the fixture itself, not from the released data
               .read_text(encoding='utf-8'))['features']}
        features = []
        for key, spec in specs.items():
            number += 1
            features.append(build(real[key], spec, number, collection == 'landmarks'))
            counts[spec['knowledge']] += 1
        if collection == 'streets':
            features += [real[key] for key in LEGACY]
        write(f'krakow_{collection}.geojson', {'type': 'FeatureCollection', 'note': 'UI test data, not research results', 'features': features})
    write('release_summary.json', {'generated': '2026-12-24', 'streets': len(STREETS) + len(LEGACY), 'landmarks': len(LANDMARKS), **counts, 'sources': [
        {'name': MONO['name'], 'url': MONO['url'], 'count': 8}, {'name': 'BIP Miasta Krakowa', 'url': 'https://www.bip.krakow.pl/', 'count': 1},
        {'name': XSS, 'url': 'javascript:window.__xss=1', 'count': 1}]})


def write(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
