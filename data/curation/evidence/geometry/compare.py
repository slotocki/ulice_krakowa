"""For every group: distance to the same-named MSIP axis, share of its length within 30 m of it, and other MSIP axes it runs on."""
from groups import *
import collections
from shapely.strtree import STRtree
ALIAS = {}
ms = load(CACHE / 'msip_streets.json')['features']
MS = [(f['properties']['ulica'] or '', f['properties']['ul_id'], k.metric(shape(f['geometry']))) for f in ms if f['geometry']]
T = STRtree([g for _, _, g in MS])
def same(name):
    n = norm(name); return [i for i, (u, _, _) in enumerate(MS) if norm(re.sub(r'(?i)^(ulica|ul\.|aleja|al\.|plac|rondo|rynek)\s+', '', u)) == n or norm(u) == n]
def cover(u, g, d=30): return u.intersection(g.buffer(d)).length / u.length if u.length else 0
def analyse(f):
    ps, gs = groups(f['geometry']); name = tr(f['properties'], 'name'); idx = same(name); out = []
    main = unary_union([ps[i] for i in gs[0]])
    for g in gs:
        u = unary_union([ps[i] for i in g])
        s = [(MS[i][0], round(MS[i][2].distance(u)), round(cover(u, MS[i][2]), 2)) for i in idx]
        o = sorted(((round(cover(u, MS[i][2], 15), 2), MS[i][0]) for i in T.query(u, 'dwithin', 15) if i not in idx), reverse=True)[:4]
        out.append({'ix': g, 'length': sum(ps[i].length for i in g), 'dist': u.distance(main), 'same': s, 'other': o, 'u': u})
    return out
if __name__ == '__main__':
    for f in streets():
        if f['geometry']['type'] != 'MultiLineString': continue
        if len(groups(f['geometry'])[1]) < 2: continue
        print(f['properties']['id'])
        for a in analyse(f): print('   ', round(a['length']), round(a['dist']), 'SAME', a['same'], 'OTHER', a['other'])
