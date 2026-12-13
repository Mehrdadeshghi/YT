#!/usr/bin/env python3
"""Scene data for the Alcatraz 3D test (scripts/alc3d): island outline + building footprints from OpenStreetMap (© OSM contributors, ODbL)
in local metres, plus where Alcatraz / Angel Island sit on the paper map plate (scripts/explainer/ep243/bay.jpg). Run: .venv/bin/python scripts/alc3d/prep.py"""
import json, math, sys
sys.path.insert(0, 'scripts'); import plates243 as PL
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import linemerge, polygonize
LON0, LAT0 = -122.4230, 37.8267; KX, KZ = math.cos(math.radians(LAT0)) * 111320, 110540
M = lambda lon, lat: [round((lon - LON0) * KX, 2), round(-(lat - LAT0) * KZ, 2)]   # x east, z south
import os
if os.path.exists('out/ep243src/coast_osm.json'):   # CI has no raw OSM dumps: reuse the committed alc.json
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
else: D = json.load(open('scripts/alc3d/alc.json')); bl = D['buildings']
xs = [p[0] for p in D['island']]; zs = [p[1] for p in D['island']]
print(len(D['island']), 'pts', round(min(xs)), round(max(xs)), round(min(zs)), round(max(zs)), len(bl), 'buildings')

# terrain heightfield for Blender (1 m grid, same shape as the Three.js test): out/alc3d_terrain.npy, rows = z (south +), cols = x (east +)
import numpy as np, shapely
poly = Polygon(D['island']); X0, Z0, NX, NZ, STEP = -300, -250, 601, 501, 1.0
xs, zs = np.meshgrid(np.arange(NX) * STEP + X0, np.arange(NZ) * STEP + Z0)
inside = shapely.contains_xy(poly, xs, zs); d = shapely.distance(poly.exterior, shapely.points(xs, zs))
rng = np.random.default_rng(3)
def noise(scale, seed):   # smooth value noise from a coarse random grid
    g = np.random.default_rng(seed).random((int(NZ / scale) + 3, int(NX / scale) + 3))
    from scipy.ndimage import zoom
    return zoom(g, scale, order=3)[:NZ, :NX]
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
n1, n2, n3 = noise(30, 1), noise(7, 2), noise(2.5, 3)
rug = (n2 - .5) * 9 * ss(0, 5, d) * (1 - ss(12, 30, d)) + (n3 - .5) * 2.5 * ss(0, 3, d)
h = np.where(inside, 21 * ss(0, 12, d) + 15 * ss(12, 120, d) + (n1 - .4) * 4 * ss(0, 9, d) + rug, -2.5 - np.minimum(d, 40) * .25 + n1 * 2)
np.save('out/alc3d_terrain.npy', np.stack([h.astype(np.float32)]))
json.dump({'x0': X0, 'z0': Z0, 'nx': NX, 'nz': NZ, 'step': STEP}, open('out/alc3d_terrain.json', 'w'))
print('terrain', h.shape, round(float(h.max()), 1))
