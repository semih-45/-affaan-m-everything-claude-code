"""Prépare les données géographiques (IGN BD TOPO, contours des communes) pour le moteur 3D.
Coordonnées locales en mètres autour d'Orléans (place du Martroi) : x vers l'est, y vers le nord.
Sorties : assets/geo/ville.json, assets/geo/carte.json, assets/geo/nuit-region.jpg"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from shapely.geometry import shape, Polygon, MultiPolygon, LineString
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
B = os.path.join(R, 'donnees/brut'); O = os.path.join(R, 'assets/geo')
C = (47.9025, 1.9090)
KX = math.cos(math.radians(C[0])) * 111320.0; KY = 110574.0
def xy(lon, lat): return ((lon - C[1]) * KX, (lat - C[0]) * KY)
def charger(n): return json.load(open(os.path.join(B, n)))['features']
random.seed(7)

# ---------- 1. ville 3D : bâtiments, rues, eau ----------
RV = 2300.0                                   # rayon conservé (m)
bats = []
for f in charger('batiments-ville.geojson'):
    g = f['geometry']
    if not g: continue
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    h = f['properties'].get('hauteur') or 0
    if not h or h < 2: h = 4 + random.random() * 4
    for poly in polys:
        ext = [xy(p[0], p[1]) for p in poly[0]]
        cx = sum(p[0] for p in ext) / len(ext); cy = sum(p[1] for p in ext) / len(ext)
        if math.hypot(cx, cy) > RV: continue
        P = Polygon(ext)
        if not P.is_valid: P = P.buffer(0)
        if P.is_empty or P.area < 18: continue
        P = P.simplify(0.6, preserve_topology=True)
        if P.geom_type == 'MultiPolygon': P = max(P.geoms, key=lambda q: q.area)
        cs = list(P.exterior.coords)[:-1]
        if len(cs) < 3: continue
        if Polygon(cs).exterior.is_ccw is False: cs = cs[::-1]       # anti-horaire (vu du ciel)
        bats.append([round(h, 1)] + [round(v, 1) for p in cs for v in p])
print('bâtiments', len(bats), 'sommets', sum((len(b) - 1) // 2 for b in bats))

rues = []
for f in charger('routes-ville.geojson'):
    g = f['geometry']
    if not g: continue
    imp = int(f['properties'].get('importance') or 5)
    lignes = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
    for l in lignes:
        pts = [xy(p[0], p[1]) for p in l]
        if all(math.hypot(*p) > RV + 300 for p in pts): continue
        ls = LineString(pts).simplify(0.8)
        rues.append([imp] + [round(v, 1) for p in ls.coords for v in p])
print('rues', len(rues))

eau_ville = []
for f in charger('eau-region.geojson'):
    g = shape(f['geometry'])
    lon0, lat0, lon1, lat1 = g.bounds
    x0, y0 = xy(lon0, lat0); x1, y1 = xy(lon1, lat1)
    if x1 < -RV - 600 or x0 > RV + 600 or y1 < -RV - 600 or y0 > RV + 600: continue
    polys = g.geoms if g.geom_type == 'MultiPolygon' else [g]
    for p in polys:
        q = Polygon([xy(*c[:2]) for c in p.exterior.coords]).simplify(1.0)
        if q.area < 400: continue
        eau_ville.append([round(v, 1) for c in list(q.exterior.coords)[:-1] for v in c])
print('eau ville', len(eau_ville))
json.dump({'centre': C, 'batiments': bats, 'rues': rues, 'eau': eau_ville}, open(os.path.join(O, 'ville.json'), 'w'), separators=(',', ':'))

# ---------- 2. texture « lumières de nuit » de la région ----------
import sys
FAIRE_TEXTURE = '--sans-texture' not in sys.argv
N = 8192; HALF = 36500.0                       # 73 km de côté
def px(x, y): return ((x + HALF) / (2 * HALF) * N, (HALF - y) / (2 * HALF) * N)
if FAIRE_TEXTURE:
    eau = Image.new('L', (N, N), 0); de = ImageDraw.Draw(eau)
    for f in charger('eau-region.geojson'):
        g = shape(f['geometry'])
        for p in (g.geoms if g.geom_type == 'MultiPolygon' else [g]):
            de.polygon([px(*xy(*c[:2])) for c in p.exterior.coords], fill=255)
    couches = {k: Image.new('L', (N, N), 0) for k in ('grandes', 'locales', 'grain', 'grain5', 'bati')}
    dr = {k: ImageDraw.Draw(v) for k, v in couches.items()}
    LARG = {1: 5, 2: 4, 3: 3, 4: 2, 5: 2}
    VAL = {1: 255, 2: 235, 3: 190, 4: 150, 5: 170}
    def tracer(features, imp_fixe=None):
        for f in features:
            g = f['geometry']
            if not g: continue
            imp = imp_fixe or int(f['properties'].get('importance') or 4)
            cible = 'locales' if imp == 5 else 'grandes'
            for l in (g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]):
                pts = [px(*xy(p[0], p[1])) for p in l]
                dr[cible].line(pts, fill=VAL[imp], width=LARG[imp])
                if imp == 5 or random.random() < 0.5:
                    for p in pts:
                        if random.random() < 0.4:
                            r = 0.8 + random.random() * 1.4; dr['grain5' if imp == 5 else 'grain'].ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=200 + int(random.random() * 55))
    tracer(charger('routes-region.geojson')); tracer(charger('routes-agglo.geojson'), 5); tracer(charger('routes-ville.geojson'))
    for b in bats:
        dr['bati'].polygon([px(b[i], b[i + 1]) for i in range(1, len(b), 2)], fill=255)
    # villages hors agglomération : grappes de lumières autour du centre de chaque commune
    for f in charger('communes-45.geojson'):
        g = shape(f['geometry']); c = g.representative_point(); x, y = xy(c.x, c.y)
        if math.hypot(x, y) < 9000 or abs(x) > HALF or abs(y) > HALF: continue
        rr = 250 + math.sqrt(g.area) * 2500 * 0.35
        for _ in range(int(25 + random.random() * 45)):
            ang = random.random() * 6.283; d = rr * random.random() ** 0.7
            p = px(x + math.cos(ang) * d, y + math.sin(ang) * d); r = 1 + random.random() * 1.6
            dr['grain'].ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=150 + int(random.random() * 100))
            dr['locales'].ellipse((p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3), fill=90)
    A = {k: np.asarray(v, np.float32) / 255.0 for k, v in couches.items()}
    Wm = np.asarray(eau, np.float32) / 255.0
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    rk = np.hypot((xx / N * 2 - 1) * HALF, (yy / N * 2 - 1) * HALF) / 1000.0
    fondu = np.clip((13.5 - rk) / 4.0, 0, 1); fondu = fondu * fondu * (3 - 2 * fondu)
    f5 = np.where(rk < 9.5, 1.0, fondu)                    # fondu radial des rues locales (pas de bord carré)
    A['locales'] = A['locales'] * f5; A['grain'] = np.maximum(A['grain'], A['grain5'] * f5)
    del xx, yy
    print('flous…', flush=True)
    U = ndimage.gaussian_filter(A['locales'] + 0.6 * A['bati'], 28.0); U = np.clip(U / 0.22, 0, 1)
    U = U * U * (3 - 2 * U)
    routes = A['grandes'] * (0.28 + 0.72 * U) + A['locales'] * (0.55 + 0.45 * U)
    G = A['grain']
    I = (0.60 * routes + 0.55 * ndimage.gaussian_filter(routes, 1.5) + 0.55 * ndimage.gaussian_filter(routes, 6.0)
         + 0.55 * ndimage.gaussian_filter(G, 1.0) + 0.45 * ndimage.gaussian_filter(routes + 0.5 * G, 22.0) * (0.3 + U)
         + 0.55 * ndimage.gaussian_filter(U, 60.0) + 0.10 * A['bati'] * U)
    I = 1 - np.exp(-I * 1.15)
    I *= (1 - 0.9 * ndimage.gaussian_filter(Wm, 1.5))
    blanc = np.clip(ndimage.gaussian_filter(A['grandes'] * (A['grandes'] > 0.85), 1.0) * U, 0, 1)   # grands axes : plus blancs
    r = 0.015 + I * 1.00; gch = 0.02 + I * (0.66 + 0.25 * blanc); bl = 0.045 + I * (0.26 + 0.45 * blanc)
    r = r + 0.01 * Wm; gch = gch + 0.025 * Wm; bl = bl + 0.06 * Wm
    img = np.stack([r, gch, bl], -1); img = np.clip(img, 0, 1)
    Image.fromarray((img * 255).astype(np.uint8)).save(os.path.join(O, 'nuit-region.jpg'), quality=90)
    Image.fromarray((np.clip(Wm, 0, 1) * 255).astype(np.uint8)).resize((4096, 4096), Image.BILINEAR).save(os.path.join(O, 'eau-region.png'))
    print('texture nuit ok', flush=True)

# ---------- 3. carte des livraisons ----------
LIEUX = {   # nom affiché : (lat, lon) du centre-bourg, code commune ou None
    'ORLÉANS': (47.9025, 1.9090, '45234'), 'SAINT-JEAN-DE-BRAYE': (47.9130, 1.9740, '45284'), 'SARAN': (47.9510, 1.8770, '45302'),
    'FLEURY-LES-AUBRAIS': (47.9330, 1.9180, '45147'), 'LA SOURCE': (47.8450, 1.9400, None), 'SAINT-JEAN-DE-LA-RUELLE': (47.9110, 1.8660, '45285'),
    'CHÂTEAUNEUF-SUR-LOIRE': (47.8650, 2.2190, '45082'), 'BOULAY-LES-BARRES': (47.9880, 1.7840, '45046'), 'PATAY': (48.0480, 1.6950, '45248'),
    'ARTENAY': (48.0820, 1.8810, '45008'), 'JARGEAU': (47.8640, 2.1240, '45173'), "SAINT-MARTIN-D'ABBAT": (47.8570, 2.2680, '45290'),
    'LA FERTÉ-SAINT-AUBIN': (47.7180, 1.9400, '45146'), 'SANDILLON': (47.8450, 2.0320, '45300'),
}
contours = {}
for f in charger('communes-45.geojson'):
    code = f['properties']['code']
    g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    contours[code] = [[round(v, 0) for c in poly[0] for v in xy(c[0], c[1])] for poly in polys]
lieux = []
for nom, (lat, lon, code) in LIEUX.items():
    x, y = xy(lon, lat); d = math.hypot(x, y) / 1000
    lieux.append({'nom': nom, 'x': round(x), 'y': round(y), 'km': round(d, 1), 'contour': contours.get(code, [])})
    print(f'  {nom:26s} {d:5.1f} km')
autres = [c for code, c in contours.items() if code not in {v[2] for v in LIEUX.values()}]
json.dump({'centre': C, 'demiCote': HALF, 'lieux': lieux, 'autresCommunes': autres}, open(os.path.join(O, 'carte.json'), 'w'), separators=(',', ':'))
print('FINI')
