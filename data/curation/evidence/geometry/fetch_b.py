"""Task B evidence: OSM objects named like the suspicious registry records (tags only)."""
from common import *
from fetch_a import overpass
IDS = 'krakowiakow turzymy_marii osiedle zaulek do_zamku b3 amfiteatr dziedziniec_batorego dziedziniec_arkadowy wielkie_kolo teren_do_jazdy_konnej alejka_m_lewinskiego alejka_ochrony_przyrody pasaz_fi autostrada_ms_agh zjazd_rogoziany trakt_papieski trasa_lagiewnicka szymborskiej wojciecha_mlynarskiego niewiernego_tomasza zasluzonych szeroka mlynskie kieszonkowy_przy_ul_jahody okrezna_boczna pachonskiego_boczna zywiecka_boczna przystanek polsad most_debnicki most_grunwaldzki most_kotlarski most_marszalka_jozefa_pilsudskiego most_powstancow_slaskich most_zwierzyniecki estakada_im_jacka_kaczmarskiego estakada_obroncow_lwowa estakada_generala_tadeusza_rozwadowskiego estakada_im_generala_pilota_mateusza_izyckiego wezel_lagiewnicki_imienia_ksiedza_kardynala_adama_stefana_sapiehy glowny ksiazat_czartoryskich wilenski rokadowa czeslawa_marchewczyka jana_pawla_ii bohaterow_getta wszystkich_swietych'.split()
if __name__ == '__main__':
    d = {f['properties']['id']: f for f in streets()}; q = ''
    for i in IDS:
        ps = shape(d[i]['geometry']); m = ps.interpolate(.5, normalized=True) if ps.geom_type == 'LineString' else max(ps.geoms, key=lambda g: g.length).interpolate(.5, normalized=True)
        q += f'nwr(around:30,{m.y:.6f},{m.x:.6f})["name"][~"^(highway|leisure|place|man_made|bridge|landuse|tourism)$"~"."];'
    overpass('(' + q + ');out tags center;', 'osm_names.json')
    for i in IDS:
        n = set(norm(tr(d[i]['properties'], 'name')).split()); n -= {'im', 'ulica', 'most', 'ks'}
        for e in load(CACHE / 'osm_names.json')['elements']:
            t = e['tags']; x = set(norm(' '.join(t.get(z, '') for z in ('name', 'bridge:name', 'official_name'))).split())
            if len(n & x) >= max(1, len(n) - 1): print(i, '|', e['type'], e['id'], {z: v for z, v in t.items() if z in ('name', 'highway', 'leisure', 'place', 'man_made', 'official_name', 'old_name', 'bridge:name', 'name:en', 'name:de', 'landuse', 'junction', 'description')})
