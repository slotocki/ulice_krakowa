"""Independent checks on positions.json."""
from common import *
import collections
it=load(E+'positions.json')['items']; lm={f['properties']['id']:f for f in landmarks()}
refs=[x['legacy_ref'] for x in it]; assert len(refs)==150==len(set(refs))==len({x['entity_key'] for x in it}); assert {r[10:] for r in refs}==set(lm)
R={'I':1,'II':2,'III':3,'IV':4,'V':5,'VI':6,'VII':7,'VIII':8,'IX':9,'X':10,'XI':11,'XII':12,'XIII':13,'XIV':14,'XV':15,'XVI':16,'XVII':17,'XVIII':18}
mo=mn=0
for x in it:
    i=x['legacy_ref'][10:]; assert x['old']==lm[i]['geometry']['coordinates']; assert x['evidence'] and x['reason']; assert (x['new'] is None)==(x['decision']!='move')
    if x['new']: assert city_dist(x['new'])==0
    lab=R[x['record_district_label'].split()[0]]
    if x['district_old']!=lab: mo+=1
    if x['district_new']!=lab: mn+=1; print('DISTRICT',x['decision'],i,x['record_district_label'],'old',x['district_old'],'new',x['district_new'])
    if x['decision']!='unresolved' and len(x['evidence'])<2: print('ONE-EV',x['decision'],i,x['evidence'][0]['object_ref'],x['evidence'][0]['object_type'])
    if x['decision']=='keep':
        far=[e for e in x['evidence'] if (m:=re.search(r'punktu (?:od najbliższego adresu )?(\d+) m',e['detail'])) and int(m[1])>400]
        for e in far: print('FAR',i,e['source'][:25],e['object_ref'][:30],e['detail'][-60:])
print('district mismatches',mo,'->',mn, collections.Counter(x['decision'] for x in it))
pts=collections.defaultdict(list)
for x in it: pts[tuple(x['new'] or x['old'])].append(x['legacy_ref'][10:])
print([v for v in pts.values() if len(v)>1])
A=collections.defaultdict(list)
for f in load(E+'cache/msip_addr_estates.json')['features']:
    if f['geometry']: A[f['properties']['ulica']].append(shape(f['geometry']))
for x in it:
    if x['decision']=='move' and x['name'] in A:
        g=M(shapely.MultiPoint(A[x['name']]));p=M(Point(x['new'])); print('addr',x['name'],len(A[x['name']]),'in hull' if g.convex_hull.covers(p) else f'{g.convex_hull.distance(p):.0f} m from hull')
