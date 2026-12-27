import hashlib, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

root = Path('.local/android/minecraft')

def get(url):
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read()

def save(item):
    path, url, sha1 = item
    data = get(url)
    assert hashlib.sha1(data).hexdigest() == sha1, url
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)

base = 'https://piston-meta.mojang.com/mc/game/'
manifest = json.loads(get(base + 'version_manifest_v2.json'))
entry = next(v for v in manifest['versions'] if v['id'] == '26.3')
version = json.loads(get(entry['url']))

files = []
for lib in version['libraries']:
    a = lib.get('downloads', {}).get('artifact')
    if a:
        files.append((root / 'libraries' / a['path'], a['url'], a['sha1']))

index = version['assetIndex']
index_path = root / 'assets/indexes' / (index['id'] + '.json')
save((index_path, index['url'], index['sha1']))
res = 'https://resources.download.minecraft.net/'
for obj in json.loads(index_path.read_text())['objects'].values():
    h = obj['hash']
    files.append((root / 'assets/objects' / h[:2] / h, res + h[:2] + '/' + h, h))

with ThreadPoolExecutor(16) as pool:
    list(pool.map(save, files))
print(len(files), 'arquivos prontos')
