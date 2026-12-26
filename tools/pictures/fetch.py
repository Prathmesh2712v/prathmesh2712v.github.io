"""Downloads the public-domain (CC0) models, materials and light sources the scenes use from polyhaven.com.
usage: python3 fetch.py <folder>"""
import concurrent.futures as cf, hashlib, json, os, sys, urllib.request
from assets import MODELS, TEXTURES, HDRIS
ROOT = sys.argv[1]; UA = {'User-Agent': 'asset-fetch-script/1.0'}

def read(url):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception as e: err = e
    raise err

def save(f, path):
    if os.path.exists(path) and os.path.getsize(path) == f['size']: return 0
    os.makedirs(os.path.dirname(path), exist_ok=True); data = read(f['url'])
    if hashlib.md5(data).hexdigest() != f['md5']: raise RuntimeError('checksum differs: ' + path)
    open(path, 'wb').write(data); return len(data)

def files(kind, slug, res):
    d = json.loads(read('https://api.polyhaven.com/files/' + slug)); base = os.path.join(ROOT, slug)
    if kind == 'model':
        b = d['blend']; b = b.get(res) or b[sorted(b)[0]]; b = b['blend']
        return [(b, f'{base}/{slug}.blend')] + [(f, f'{base}/{n}') for n, f in b.get('include', {}).items()]
    if kind == 'hdri': return [(d['hdri'][res]['hdr'], f'{base}/{slug}.hdr')]
    names = {'Diffuse': 'diff', 'Rough': 'rough', 'nor_gl': 'nor', 'Displacement': 'disp'}
    return [((d[k][res].get('jpg') or d[k][res]['png']), f'{base}/{v}.' + ('jpg' if 'jpg' in d[k][res] else 'png')) for k, v in names.items() if k in d]

jobs = [('model', s, r) for s, r in MODELS.items()] + [('texture', s, r) for s, r in TEXTURES.items()] + [('hdri', s, r) for s, r in HDRIS.items()]
with cf.ThreadPoolExecutor(6) as ex:
    todo = [x for l in ex.map(lambda j: files(*j), jobs) for x in l]; done = sum(ex.map(lambda x: save(*x), todo))
print(len(jobs), 'items,', len(todo), 'files,', round(sum(f['size'] for f, _ in todo) / 1e6), 'MB in total,', round(done / 1e6), 'MB downloaded now')
