# Opens a carriageway the map data is missing, by cutting it out of the islands and parks. Called by blender/casa_layout.py; needs shapely: python3 -m pip install --target .pydeps shapely (run in unreal/).
# stdin: {"rings": [[outer, hole, ...], ...], "cut": polygon} in scene metres -> stdout: the same rings after the cut
import json, sys
from shapely.geometry import Polygon
d = json.load(sys.stdin); C = Polygon(d['cut']).buffer(0); out = []
for r in d['rings']:
    p = Polygon(r[0], r[1:]).buffer(0)
    if p.intersects(C): p = p.difference(C.buffer(1.5, join_style=1).buffer(-1.5)).simplify(.02)
    out += [[list(g.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in g.interiors] for g in getattr(p, 'geoms', [p]) if g.area > 2]
json.dump(out, sys.stdout)
