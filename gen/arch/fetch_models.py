"""Furniture for the rooms behind the windows: CC0 models from Poly Haven, 1k glTF, into ~/data/models/ph/<name>/.   usage: python3 gen/arch/fetch_models.py"""
import json, os, urllib.request, concurrent.futures as cf
OUT = os.path.expanduser('~/data/models/ph'); UA = {'User-Agent': 'texture-research/1.0'}
NAMES = '''SchoolChair_01 dining_chair_02 WoodenChair_01 painted_wooden_chair_01 ArmChair_01 modern_arm_chair_01 mid_century_lounge_chair sofa_02 sofa_03 Sofa_01 bar_chair_round_01 metal_stool_01 metal_stool_02 GreenChair_01 Ottoman_01
metal_office_desk WoodenTable_01 WoodenTable_02 WoodenTable_03 dining_table round_wooden_table_01 SchoolDesk_01 CoffeeTable_01 modern_coffee_table_01 side_table_01 wooden_table_02 ClassicNightstand_01
Shelf_01 wooden_bookshelf_worn steel_frame_shelves_01 steel_frame_shelves_02 steel_frame_shelves_03 wooden_display_shelves_01 drawer_cabinet modern_wooden_cabinet vintage_cabinet_01
desk_lamp_arm_01 modern_ceiling_lamp_01 mounted_fluorescent_lights hanging_industrial_lamp Chandelier_01 Chandelier_02 Chandelier_03 caged_hanging_light
classic_laptop Television_01 television_02 vintage_microwave electric_stove industrial_microscope CoffeeCart_01 CashRegister_01
book_encyclopedia_set_01 decorative_book_set_01 hanging_picture_frame_01 hanging_picture_frame_02 hanging_picture_frame_03 fancy_picture_frame_01 fancy_picture_frame_02 potted_plant_01 potted_plant_02 potted_plant_04 pachira_aquatica_01 ceramic_vase_01 ceramic_vase_02 ceramic_vase_03 wall_clock standing_chalkboard_01 throw_pillows_01 marble_bust_01 cardboard_box_01 metal_trash_can GothicBed_01 old_bed_frame vintage_day_bed ceiling_fan boombox plastic_crate_01'''.split()
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
def one(n):
    d = f'{OUT}/{n}'
    try:
        g = json.loads(get(f'https://api.polyhaven.com/files/{n}'))['gltf']; e = (g.get('1k') or g['2k'])['gltf']; os.makedirs(d, exist_ok=True)
        for p, q in [(f'{n}.gltf', e)]+list(e['include'].items()):
            t = f'{d}/{p}'; os.makedirs(os.path.dirname(t), exist_ok=True)
            if not os.path.exists(t): open(t+'.part', 'wb').write(get(q['url'])); os.rename(t+'.part', t)
    except Exception as x: return f'{n}: {x}'
with cf.ThreadPoolExecutor(12) as ex: bad = [r for r in ex.map(one, NAMES) if r]
print(len(NAMES)-len(bad), 'models; failed:', bad)
