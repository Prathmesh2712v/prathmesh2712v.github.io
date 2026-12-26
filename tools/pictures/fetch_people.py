"""Downloads a few invented 3D people and poses from Microsoft Rocketbox (MIT licence).
usage: python3 fetch_people.py <folder>"""
import concurrent.futures as cf, io, json, os, sys, urllib.request
from PIL import Image
ROOT = sys.argv[1]; RAW = 'https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/'
PEOPLE = ['Adults/Male_Adult_07', 'Adults/Male_Adult_08', 'Adults/Male_Adult_11', 'Adults/Male_Adult_17', 'Adults/Female_Adult_05', 'Adults/Female_Adult_09', 'Adults/Female_Adult_11', 'Professions/Construction_Male_03', 'Professions/Construction_Male_05']
POSES = ['m_drink_idle', 'f_drink_idle', 'm_drink_drinking', 'f_drink_drinking', 'm_sit_table_breathe_01', 'f_sit_table_breathe_01', 'm_sit_chair_idle_neutral_01', 'f_sit_chair_idle_neutral_01', 'm_idle_neutral_01', 'f_idle_neutral_01', 'm_walk_neutral', 'f_walk_neutral']
get = lambda p: urllib.request.urlopen(urllib.request.Request(RAW + urllib.request.quote(p), headers={'User-Agent': 'asset-fetch-script/1.0'}), timeout=120).read()
tree = [x['path'] for x in json.load(urllib.request.urlopen(urllib.request.Request('https://api.github.com/repos/microsoft/Microsoft-Rocketbox/git/trees/master?recursive=1', headers={'User-Agent': 'asset-fetch-script/1.0'}), timeout=60))['tree']]
jobs = []
for p in PEOPLE:
    n = p.split('/')[1]; jobs.append((f'Assets/Avatars/{p}/Export/{n}.fbx', f'{ROOT}/{n}/{n}.fbx'))
    jobs += [(t, f'{ROOT}/{n}/{os.path.basename(t)[:-4]}.png') for t in tree if t.startswith(f'Assets/Avatars/{p}/Textures/') and t.endswith('.tga') and not t.endswith('_specular.tga')]
for n in POSES:
    hit = [t for t in tree if t.startswith('Assets/Animations/') and os.path.basename(t).lower() == n + '.max.fbx']
    if hit: jobs.append((sorted(hit, key=lambda t: 'static' not in t)[0], f'{ROOT}/poses/{n}.fbx'))
    else: print('no pose', n, [os.path.basename(t) for t in tree if t.startswith('Assets/Animations/') and n[:6] in t][:4])
def run(j):
    src, dst = j
    if os.path.exists(dst): return
    os.makedirs(os.path.dirname(dst), exist_ok=True); data = get(src)
    if dst.endswith('.png'): im = Image.open(io.BytesIO(data)); im.thumbnail((2048, 2048)); im.save(dst)
    else: open(dst, 'wb').write(data)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(run, jobs))
print(len(jobs), 'files')
