#!/usr/bin/env python3
"""Scene data for the Alcatraz 3D test (scripts/alc3d): island outline + building footprints from OpenStreetMap (© OSM contributors, ODbL)
in local metres, plus where Alcatraz / Angel Island sit on the paper map plate (scripts/explainer/ep243/bay.jpg). Run: .venv/bin/python scripts/alc3d/prep.py"""
import json, math, sys
sys.path.insert(0, 'scripts'); import plates243 as PL
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import linemerge, polygonize
LON0, LAT0 = -122.4230, 37.8267; KX, KZ = math.cos(math.radians(LAT0)) * 111320, 110540
M = lambda lon, lat: [round((lon - LON0) * KX, 2), round(-(lat - LAT0) * KZ, 2)]   # x east, z south
coast = json.load(open('out/ep243src/coast_osm.json'))['elements']; a = Point(LON0, LAT0)
ways = [LineString([(g['lon'], g['lat']) for g in e['geometry']]) for e in coast if len(e.get('geometry', [])) > 3]
near = [w for w in ways if w.distance(a) < .004]
isl = max(polygonize(linemerge(near)), key=lambda p: p.area)
HEIGHT = {'Main Prison': 13, 'Alcatraz Island Lighthouse': 26, 'Water Tower': 4, 'Building 64': 12, 'New Industries Building': 9, 'Model Industries Building': 8,
          'Powerhouse': 8, 'Guard Tower': 9, 'Dining Hall': 11, 'Administration Block': 12, 'Former Military Chapel': 9, 'Sally Port': 7}
bl = []
for e in json.load(open('out/ep243src/alc_bld.json'))['elements']:
    t = e.get('tags', {}); g = e.get('geometry', [])
    if t.get('man_made') in ('pier',) or len(g) < 4: continue
    ring = [M(p['lon'], p['lat']) for p in g]
    if ring[0] == ring[-1]: ring = ring[:-1]
    h = float(t.get('height') or 0) or HEIGHT.get(t.get('name', ''), 6 if t.get('building') != 'ruins' else 3)
    bl.append({'name': t.get('name', ''), 'h': h, 'ruin': t.get('building') == 'ruins', 'ring': ring})
mx = lambda lon, lat: [round(v, 4) for v in (PL.P(lon, lat)[0] / PL.W, PL.P(lon, lat)[1] / PL.H)]
D = {'island': [M(*c) for c in isl.exterior.coords][:-1], 'buildings': bl,
     'map': {k: mx(*PL.PLACES[k]) for k in ('alcatraz', 'angel_s', 'angel', 'mainland_n', 'fortpoint', 'horseshoe', 'cronkite')}}
json.dump(D, open('scripts/alc3d/alc.json', 'w'))
xs = [p[0] for p in D['island']]; zs = [p[1] for p in D['island']]
print(len(D['island']), 'pts', round(min(xs)), round(max(xs)), round(min(zs)), round(max(zs)), len(bl), 'buildings')
