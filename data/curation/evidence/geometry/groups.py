"""Group street parts: two parts belong together when their EPSG:2180 distance is <= THR metres."""
from common import *
THR = 400
def groups(geom):
    ps = [p for p in k.parts(k.metric(shape(geom)))]
    par = list(range(len(ps)))
    def f(i):
        while par[i] != i: i = par[i]
        return i
    for i in range(len(ps)):
        for j in range(i):
            if f(i) != f(j) and ps[i].distance(ps[j]) <= THR: par[f(i)] = f(j)
    g = {}
    for i in range(len(ps)): g.setdefault(f(i), []).append(i)
    return ps, sorted(g.values(), key=lambda ix: -sum(ps[i].length for i in ix))
if __name__ == '__main__':
    _, city, _ = layers()
    n = 0
    for f in streets():
        if f['geometry']['type'] != 'MultiLineString': continue
        ps, gs = groups(f['geometry'])
        if len(gs) < 2: continue
        n += 1; print(n, f['properties']['id'], tr(f['properties'], 'full_name'), f['properties']['length_meters'])
        main = unary_union([ps[i] for i in gs[0]])
        for g in gs:
            u = unary_union([ps[i] for i in g]); q = f['geometry']['coordinates'][g[0]][0]
            print('   ', round(sum(ps[i].length for i in g)), 'm; dist', round(u.distance(main)), q, '; city dist', round(u.distance(city)), 'to border', round(u.distance(city.boundary)))
