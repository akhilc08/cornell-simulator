"""Download CC0 scans from Poly Haven into ~/data/tex/ph/<name>/{col,hgt,nor,rgh,ao}.*   usage: fetch.py
Everything on Poly Haven is CC0. 16-bit displacement, JPG for the rest."""
import json, os, sys, urllib.request, concurrent.futures as cf
OUT = os.path.expanduser('~/data/tex/ph'); UA = {'User-Agent': 'texture-research/1.0'}
R4 = ['rock_face_03','rock_face_04','rock_face','quarry_wall','quarry_wall_02','cliff_side','rock_surface','dark_rock','worn_rock_natural_01','rock_boulder_dry','sandstone_cracks','old_sandstone_02','mossy_rock']
R2 = ['wood_textured_concrete','concrete_wall_008','concrete_wall_003','concrete_wall_007','granular_concrete','brushed_concrete_03','concrete_panels','rough_concrete',
 'red_brick_03','large_red_bricks','red_bricks_04','brick_wall_006','yellow_bricks','painted_brick','roof_slates_02','roof_slates_03','grey_roof_01','red_slate_roof_tiles_01','clay_roof_tiles_02',
 'asphalt_02','asphalt_04','asphalt_05','worn_asphalt','gravel_floor_02','gravel_ground_01','gravel_floor_03','park_dirt','dirt_floor','wood_chips','wood_chip_path','grass_ground','leafy_grass','sparse_grass','withered_grass',
 'forest_leaves_02','forest_leaves_03','leaves_forest_ground','dry_decay_leaves','forest_ground_04','forest_floor','forrest_ground_01','sand_02','sand_03','snow_02','snow_03','snow_04','cobblestone_floor_08','cobblestone_pavement','river_small_rocks','dry_riverbed_rock',
 'oak_veneer_01','weathered_planks','wood_planks_grey','weathered_plank_siding','rough_wood','rusty_metal_sheet','rusty_metal_04','rust_coarse_01','white_stucco_02','painted_plaster_wall','plastered_wall_04','granite_wall','granite_tile','marble_01',
 'stone_pavers','slate_floor_02','slate_floor_03','rock_tile_floor','stacked_stone_wall','rock_wall_05','medieval_blocks_02','rough_linen','concrete_pavers_02','red_brick_pavers','running_track' ,'asphalt_track','mossy_stone_wall','lichen_rock','red_sandstone_wall','sandstone_blocks_05']
MAPS = {'Diffuse':('col','jpg'),'Displacement':('hgt','png'),'nor_gl':('nor','png'),'Rough':('rgh','jpg'),'AO':('ao','jpg')}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
def one(a):
    n, res = a; d = f'{OUT}/{n}'; os.makedirs(d, exist_ok=True)
    try: f = json.loads(get(f'https://api.polyhaven.com/files/{n}'))
    except Exception as e: os.rmdir(d) if not os.listdir(d) else 0; return f'{n}: {e}'
    for k,(s,ext) in MAPS.items():
        if k not in f: continue
        e = f[k].get(res) or f[k].get('2k'); e = e.get(ext) or e.get('png') or e.get('jpg'); p = f"{d}/{s}.{e['url'].rsplit('.',1)[1]}"
        if not os.path.exists(p): open(p+'.part','wb').write(get(e['url'])); os.rename(p+'.part', p)
    return None
with cf.ThreadPoolExecutor(12) as ex: bad = [r for r in ex.map(one, [(n,'4k') for n in R4]+[(n,'2k') for n in R2]) if r]
print(len(os.listdir(OUT)), 'sets', 'failed:', bad)
