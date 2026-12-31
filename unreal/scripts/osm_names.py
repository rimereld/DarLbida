#!/usr/bin/env python3
"""Real place and street names for the Casablanca map, French and Arabic.
Reads source/osm/extract.json (same extract as osm_casa.py) and writes source/osm/names.json:
  places: [name, arabic, x, z, kind]   streets: {french name: arabic name}
Company names (banks, car dealers, shops) are left out on purpose. (c) OpenStreetMap contributors, ODbL."""
import json, math, re
L0, O0 = 33.5945, -7.6150; K = 111320 * math.cos(math.radians(L0))
E = json.load(open('source/osm/extract.json'))['elements']
N = {e['id']: (e['lon'], e['lat']) for e in E if e['type'] == 'node'}
W = {e['id']: e for e in E if e['type'] == 'way'}
xz = lambda p: ((p[0] - O0) * K + 650, 500 - (p[1] - L0) * 110540)
def pts(e):
    if e['type'] == 'node': return [(e['lon'], e['lat'])]
    if e.get('geometry'): return [(q['lon'], q['lat']) for q in e['geometry'] if q]
    if e.get('nodes'): return [N[i] for i in e['nodes'] if i in N]
    out = []
    for m in e.get('members', []):
        if m.get('geometry'): out += [(q['lon'], q['lat']) for q in m['geometry'] if q]
        elif m['type'] == 'way' and m['ref'] in W: out += pts(W[m['ref']])
    return out
ar_ch = lambda s: any('؀' <= c <= 'ۿ' for c in s)
KIND = [('mosque', r'^Mosqu'), ('worship', r'Cath|Synagogue|Temple|church|Eglise|Église'), ('hospital', r'^(H[oô]pital|Polyclinique|Maternit)'), ('park', r'^(Parc|Jardin|Square)\b'),
        ('square', r"^(Place|Rond|Place de)\b"), ('station', r'^(Gare|Port de)\b'), ('market', r'^(March|Souk|Ancienne M|Centre Artisanal|Quartier)'),
        ('culture', r"^(Villa des|Grand Th|Th[ée]|Mus|Conservatoire|Biblio|La coupole|Cin[ée]ma|La Sqala|Sqala|Fondation)"), ('civic', r"^(Wilaya|Tribunal|Consulat|Palais|Hôtel de V|Pr[ée]fecture|Post Office|Poste|Tour Atlas|Cimeti|Stade|Lyc[ée]e|Coll[èe]ge|Ecole|École)"), ('hotel', r'^H[ôo]tel\b')]
FIX = {'Post Office': 'Grande Poste', 'St John Anglican church': 'Église anglicane Saint-Jean'}
FRENCH = {'مسجد باب السلام': 'Mosquée Bab Essalam', 'مستشفى مولاي الحسن': 'Hôpital Moulay Hassan', 'حديقة الجيش الملكي': 'Jardin des FAR'}
best, streets = {}, {}
for e in E:
    t = e.get('tags') or {}; n = t.get('name:fr') or t.get('name')
    if not n: continue
    n = re.sub(r'\s+', ' ', n).strip(); a = t.get('name:ar') or (t['name'] if ar_ch(t.get('name', '')) else '')
    if t.get('highway') and e['type'] == 'way' and t.get('highway') not in ('bus_stop', 'platform') and not ar_ch(n): streets[n] = streets.get(n) or a
    if ar_ch(n):
        if n not in FRENCH: continue
        n = FRENCH[n]
    if t.get('tourism') == 'hotel' and not re.match('H[ôo]tel', n): n = 'Hôtel ' + n
    n = re.sub(r'^Hotel', 'Hôtel', FIX.get(n, n))
    if t.get('shop') or t.get('amenity') in ('bank', 'fuel', 'restaurant', 'cafe', 'fast_food'): continue
    kind = next((k for k, r in KIND if re.search(r, n)), None)
    if not kind or t.get('route') or t.get('railway') in ('tram', 'rail'): continue
    P = [xz(p) for p in pts(e)]
    if not P: continue
    x, z = (min(p[0] for p in P) + max(p[0] for p in P)) / 2, (min(p[1] for p in P) + max(p[1] for p in P)) / 2
    if not (-1400 <= x <= 1400 and -1350 <= z <= 1250): continue
    size = (max(p[0] for p in P) - min(p[0] for p in P)) + (max(p[1] for p in P) - min(p[1] for p in P))
    o = best.get(n)
    if not o or size > o[5]: best[n] = [n, a or (o[1] if o else ''), round(x, 1), round(z, 1), kind, size]
    elif a and not o[1]: o[1] = a
# Two well-known areas that carry no name of their own in the extract. The square is where the Nations Unies tram office is.
best['Place des Nations Unies'] = ['Place des Nations Unies', 'ساحة الأمم المتحدة', 330, 432, 'square', 0]
best['Ancienne Médina'] = ['Ancienne Médina', 'المدينة القديمة', 300, -20, 'area', 0]
# Usual Arabic names where the map has none (standard names, filled in by hand)
HAND = {'Cathédrale du Sacré-Coeur': 'كاتدرائية القلب المقدس', 'Marché central': 'السوق المركزي', 'Grand Théâtre': 'المسرح الكبير', 'Place du 20 Août': 'ساحة 20 غشت', "Consulat d'Espagne": 'قنصلية إسبانيا',
        'Boulevard de Paris': 'شارع باريس', 'Boulevard de Strasbourg': 'شارع ستراسبورغ', 'Avenue Lalla Yacout': 'شارع للا الياقوت', 'Boulevard Houphouët Boigny': 'شارع هوفويت بوانيي',
        'Boulevard des Almohades': 'شارع الموحدين', 'Boulevard Sidi Mohammed Ben Abdellah': 'شارع سيدي محمد بن عبد الله', 'Boulevard de Khouribga': 'شارع خريبكة', 'Rue de Karachi': 'زنقة كراتشي', 'Rue de Doukkala': 'زنقة دكالة'}
for n, a in HAND.items():
    if n in best: best[n][1] = best[n][1] or a
    else: streets[n] = streets.get(n) or a
for a, b in (("Place de l'Unite Africaine", "Place de l'Unité Africaine"), ('Prefecture de Casablanca - Disctrict du Port', 'Préfecture de Police du Port')):
    if a in best: best[b] = [b] + best.pop(a)[1:]
best.pop('Rue de la Synagogue', None)
places = [b[:5] for b in sorted(best.values(), key=lambda b: (b[4], b[0]))]
used = {e[10] for e in json.load(open('source/osm/casablanca.json'))['edges'] if e[10]}
json.dump({'places': places, 'streets': {k: v for k, v in sorted(streets.items()) if v and k in used}}, open('source/osm/names.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for p in places: print(p)
R = {}
for e in json.load(open('source/osm/casablanca.json'))['edges']:
    if e[10]: r = R.setdefault(e[10], [0, 0]); r[0] = max(r[0], e[3]); r[1] += 1
print(len(places), 'places;', sum(1 for k in R if streets.get(k)), 'of', len(R), 'streets have an Arabic name'); print('MAIN WITHOUT ARABIC', [k for k, v in R.items() if v[0] >= 3 and not streets.get(k)]); print('ARABIC-ONLY', [k for k in R if ar_ch(k)])
