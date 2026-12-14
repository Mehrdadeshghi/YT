#!/usr/bin/env python3
"""Download the CC0 Poly Haven assets for the Blender scenes (scripts/alc3d/blend_*.py) into out/ph/ (gitignored; CI runs this too).
Poly Haven assets are CC0 (polyhaven.com/license). Run: python3 scripts/alc3d/fetch_assets.py"""
import json, os, urllib.request
TEX = ['cliff_side', 'aerial_grass_rock', 'concrete_wall_008', 'wood_table_worn', 'coast_land_rocks_01', 'plywood',
       'painted_concrete_02', 'concrete_floor_worn_001', 'rusty_metal_02', 'poly_wool_herringbone', 'painted_metal_shutter',
       'brown_mud_02', 'rough_linen', 'sandstone_blocks_05', 'clay_plaster', 'mud_cracked_dry_riverbed_002']   # 2nd row: #244 ring3d
MODELS = ['vintage_flashlight', 'rusted_hacksaw', 'modular_chainlink_fence', 'modular_industrial_pipes_01', 'metal_toolbox', 'vintage_hand_drill', 'namaqualand_boulder_02']
HDRI = ['kloppenheim_02_puresky', 'belfast_sunset_puresky']
UA = {'User-Agent': 'wr-render/1.0'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
os.makedirs('out/ph', exist_ok=True)
for a in TEX:
    f = json.loads(get(f'https://api.polyhaven.com/files/{a}'))
    for m, key in (('diff', 'Diffuse'), ('nor', 'nor_gl'), ('rough', 'Rough'), ('disp', 'Displacement')):
        node = f.get(key) or f.get(m)
        if not node: continue
        url = node['2k']['jpg']['url'] if 'jpg' in node['2k'] else node['2k']['png']['url']
        dst = f'out/ph/{a}_{m}.{url.rsplit(".", 1)[1]}'
        if not os.path.exists(dst): open(dst, 'wb').write(get(url)); print('got', dst)
for a in HDRI:
    dst = f'out/ph/{a}.hdr'
    if not os.path.exists(dst): open(dst, 'wb').write(get(json.loads(get(f'https://api.polyhaven.com/files/{a}'))['hdri']['2k']['hdr']['url'])); print('got', dst)
for a in MODELS:   # glTF 1k with its texture files, imported by the set builders
    d = f'out/ph/models/{a}'
    if os.path.exists(f'{d}/{a}.gltf'): continue
    g = json.loads(get(f'https://api.polyhaven.com/files/{a}'))['gltf']['1k']['gltf']; os.makedirs(d, exist_ok=True)
    open(f'{d}/{a}.gltf', 'wb').write(get(g['url']))
    for rel, inc in g.get('include', {}).items():
        os.makedirs(os.path.dirname(f'{d}/{rel}') or d, exist_ok=True); open(f'{d}/{rel}', 'wb').write(get(inc['url']))
    print('got model', a)
