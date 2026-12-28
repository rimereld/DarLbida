# Opens a carriageway the map data is missing, by cutting it out of the islands and parks, then adds pavements the map lacks. Called by blender/casa_layout.py; needs shapely: python3 -m pip install --target .pydeps shapely (run in unreal/).
# stdin: {"rings": [[outer, hole, ...], ...], "cut": polygon, "fill": [polygon, ...]} in scene metres -> stdout: the rings after both
import json, sys
from shapely.geometry import Polygon
from shapely.ops import unary_union
d = json.load(sys.stdin); C = unary_union([Polygon(c).buffer(0) for c in d['cut']]); out = []
split = lambda p, least: [[list(g.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in g.interiors] for g in getattr(p, 'geoms', [p]) if g.area > least]
for r in d['rings']:
    p = Polygon(r[0], r[1:]).buffer(0)
    if p.intersects(C): p = p.difference(C.buffer(1.5, join_style=1).buffer(-1.5)).simplify(.02)
    out += split(p, 2)
if d.get('fill'): out = split(unary_union([Polygon(r[0], r[1:]).buffer(0) for r in out] + [Polygon(f).buffer(0) for f in d['fill']]).buffer(.05).buffer(-.05).simplify(.02), 2)
json.dump(out, sys.stdout)
