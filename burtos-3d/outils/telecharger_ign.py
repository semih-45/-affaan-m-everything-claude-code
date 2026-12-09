"""Télécharge les données IGN BD TOPO (Licence Ouverte Etalab 2.0) autour d'Orléans via le WFS de la Géoplateforme.
Usage : python3 outils/telecharger_ign.py   -> donnees/brut/*.geojson"""
import json, os, subprocess, sys, time
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(R, 'donnees/brut')
URL = 'https://data.geopf.fr/wfs/ows'
C = (47.9025, 1.9090)                       # Orléans, place du Martroi (lat, lon)

def bbox(dlat, dlon): return (C[1] - dlon, C[0] - dlat, C[1] + dlon, C[0] + dlat)   # lon/lat

def wfs(typ, bb, props, filtre=None, page=5000):
    cql = "BBOX(geometrie,%f,%f,%f,%f,'EPSG:4326')" % bb + (' AND ' + filtre if filtre else '')
    feats, start = [], 0
    while True:
        args = ['curl', '-sS', '--max-time', '300', '--retry', '4', '--retry-delay', '5', '-G', URL,
                '--data-urlencode', 'SERVICE=WFS', '--data-urlencode', 'VERSION=2.0.0', '--data-urlencode', 'REQUEST=GetFeature',
                '--data-urlencode', 'TYPENAMES=' + typ, '--data-urlencode', 'OUTPUTFORMAT=application/json',
                '--data-urlencode', 'COUNT=%d' % page, '--data-urlencode', 'STARTINDEX=%d' % start,
                '--data-urlencode', 'SORTBY=cleabs', '--data-urlencode', 'PROPERTYNAME=' + props, '--data-urlencode', 'CQL_FILTER=' + cql]
        for essai in range(5):
            p = subprocess.run(args, capture_output=True)
            try: d = json.loads(p.stdout); break
            except Exception: print('  réessai', essai, p.stdout[:200], p.stderr[:200], flush=True); time.sleep(5 * (essai + 1))
        else: sys.exit('échec ' + typ)
        feats += d['features']; n = d.get('numberMatched')
        print(f'  {typ} {len(feats)}/{n}', flush=True)
        if d.get('numberReturned', 0) < page: break
        start += page
    return {'type': 'FeatureCollection', 'features': feats}

def sauver(nom, fc):
    with open(os.path.join(OUT, nom), 'w') as f: json.dump(fc, f, separators=(',', ':'))

os.makedirs(OUT, exist_ok=True)
VILLE = bbox(0.0200, 0.0300)        # ~ 4,4 km x 4,5 km autour du centre
REGION = bbox(0.330, 0.490)         # ~ 73 km x 73 km
AGGLO = bbox(0.110, 0.165)          # ~ 24 km x 24 km
taches = [
    ('batiments-ville.geojson', 'BDTOPO_V3:batiment', VILLE, 'geometrie,hauteur,nature,usage_1', None),
    ('routes-ville.geojson', 'BDTOPO_V3:troncon_de_route', VILLE, 'geometrie,importance,nature,largeur_de_chaussee', "importance IN ('1','2','3','4','5')"),
    ('routes-region.geojson', 'BDTOPO_V3:troncon_de_route', REGION, 'geometrie,importance,nature', "importance IN ('1','2','3','4')"),
    ('routes-agglo.geojson', 'BDTOPO_V3:troncon_de_route', AGGLO, 'geometrie,importance', "importance='5'"),
    ('eau-region.geojson', 'BDTOPO_V3:surface_hydrographique', REGION, 'geometrie,nature', None),
]
for nom, typ, bb, props, filtre in taches:
    if len(sys.argv) > 1 and sys.argv[1] not in nom: continue
    if os.path.exists(os.path.join(OUT, nom)): print('déjà là :', nom); continue
    print('->', nom, flush=True); sauver(nom, wfs(typ, bb, props, filtre))
print('FINI')
