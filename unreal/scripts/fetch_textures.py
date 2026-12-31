# Downloads the CC0 photoscans used by the slice from Poly Haven into unreal/textures.   python3 unreal/scripts/fetch_textures.py
import os, subprocess
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); os.makedirs(OUT, exist_ok=True)
RES = {'painted_plaster_wall': '4k', 'asphalt_04': '4k', 'asphalt_02': '4k', 'concrete_pavement': '4k', 'rough_plaster_broken': '4k', 'rough_plasterbrick_05': '4k', 'rough_plaster_brick_02': '2k', 'sandstone_cracks': '2k', 'cobblestone_05': '4k', 'old_planks_02': '2k', 'rusty_metal_02': '1k', 'dense_sand': '2k', 'leafy_grass': '2k'}
for n, r in RES.items():
    for m in ('diff', 'nor_dx', 'arm', 'disp'):
        p = f'{OUT}/{n}_{m}.jpg'
        if not os.path.exists(p): subprocess.run(['curl', '-sf', '-A', 'asset-fetch/1.0', '-o', p, f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/{r}/{n}/{n}_{m}_{r}.jpg'], check=True)
