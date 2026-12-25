import json, math, re, unicodedata
from shapely.geometry import shape, Point, LineString, Polygon, MultiPolygon, MultiLineString, mapping, GeometryCollection
from shapely.ops import unary_union, polygonize, transform, linemerge
ROOT='C:/Users/Slwstr/Desktop/ulice_krakowa/'
E=ROOT+'data/curation/evidence/landmarks/'
LAT0=50.06; KX=111320*math.cos(math.radians(LAT0)); KY=111250.0   # local metric plane, <0.3% error in city
def M(g): return transform(lambda x,y,z=None:(x*KX,y*KY),g)       # lon/lat -> metres
def L(g): return transform(lambda x,y,z=None:(x/KX,y/KY),g)
def load(p): return json.load(open(p,encoding='utf8'))
def norm(s):
    s=unicodedata.normalize('NFKD',(s or '').lower().replace('ł','l')); s=''.join(c for c in s if not unicodedata.combining(c))
    return ' '.join(re.sub(r'[^a-z0-9]+',' ',s).split())
def osm_geom(e):
    t=e['type']
    if t=='node': return Point(e['lon'],e['lat'])
    if t=='way':
        c=[(p['lon'],p['lat']) for p in e.get('geometry',[]) if p]
        if len(c)<2: return None
        tg=e.get('tags',{})
        if len(c)>3 and c[0]==c[-1] and not ('highway' in tg and tg.get('area')!='yes'): return Polygon(c).buffer(0)
        return LineString(c)
    out=[];inn=[];pts=[]
    for m in e.get('members',[]):
        if m['type']=='node' and 'lon' in m: pts.append(Point(m['lon'],m['lat']));continue
        c=[(p['lon'],p['lat']) for p in m.get('geometry') or [] if p]
        if len(c)<2: continue
        (inn if m.get('role')=='inner' else out).append(LineString(c))
    if not out: return GeometryCollection(pts) if pts else None
    if e['tags'].get('type') in ('multipolygon','boundary'):
        P=unary_union(list(polygonize(unary_union(out))))
        if inn: P=P.difference(unary_union(list(polygonize(unary_union(inn)))))
        if not P.is_empty: return P
    return unary_union(out)
_o=None
def osm():
    global _o
    if _o is None:
        d={}
        for k in ('green','places','bridges'):
            for e in load(E+f'cache/osm_{k}.json')['elements']:
                d.setdefault((e['type'],e['id']),e)
        _o=[]
        for (t,i),e in d.items():
            g=osm_geom(e)
            if g is None or g.is_empty: continue
            _o.append((f'{t}/{i}',e.get('tags',{}),g))
    return _o
def landmarks(): return load(ROOT+'data/krakow_landmarks.geojson')['features']
import shapely, numpy as np
from shapely.prepared import prep
def _inv2000(E_,N_):
    """EPSG:2178 (PL-CS2000 zone 7, GRS80, lon0=21, k0=0.999923, FE=7.5e6) -> lon/lat, Krueger series."""
    a=6378137.0;f=1/298.257222101;n=f/(2-f);k0=0.999923
    A=a/(1+n)*(1+n**2/4+n**4/64)
    b=[n/2-2*n**2/3+37*n**3/96, n**2/48+n**3/15, 17*n**3/480]
    d=[2*n-2*n**2/3-2*n**3, 7*n**2/3-8*n**3/5, 56*n**3/15]
    xi=N_/(k0*A); et=(E_-7500000.0)/(k0*A)
    x1=xi-sum(b[j]*np.sin(2*(j+1)*xi)*np.cosh(2*(j+1)*et) for j in range(3))
    e1=et-sum(b[j]*np.cos(2*(j+1)*xi)*np.sinh(2*(j+1)*et) for j in range(3))
    ch=np.arcsin(np.sin(x1)/np.cosh(e1))
    phi=ch+sum(d[j]*np.sin(2*(j+1)*ch) for j in range(3))
    return 21+np.degrees(np.arctan2(np.sinh(e1),np.cos(x1))), np.degrees(phi)
def from2178(g):
    def f(c):
        lo,la=_inv2000(c[:,0],c[:,1]); return np.column_stack([lo,la])
    return shapely.transform(g,f)
def M(g): return shapely.transform(g,lambda c:c*[KX,KY])
def L(g): return shapely.transform(g,lambda c:c/[KX,KY])
S06=ROOT+'data/curation/patches/S06/r02/source/extracted/'
_d=None;_c=None
def _load_d():
    global _d,_c
    if _d is None:
        _d=[]
        for f in load(S06+'Dzielnice_MapServer_5.geojson')['features']:
            g=from2178(shape(f['geometry'])); _d.append((f['properties'],g,prep(g)))
        _c=unary_union([from2178(shape(f['geometry'])) for f in load(S06+'Granice_miasta_MapServer_6.geojson')['features']])
def district(pt):
    _load_d(); q=Point(pt)
    return [p['id_dzielni'] for p,g,h in _d if h.covers(q)]
def city_dist(pt):
    _load_d(); return M(_c).distance(M(Point(pt)))
def dgeom(i):
    _load_d(); return next(g for p,g,h in _d if p['id_dzielni']==i)
