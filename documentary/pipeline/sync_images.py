"""Copy downloaded Commons images into assets/img and write assets/images.json (id -> file + license)."""
import json, os, shutil, sys, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sys.argv[1]  # folder with NNN.jpg
L = json.load(open(os.path.join(ROOT, 'assets', 'commons_list.json')))
os.makedirs(os.path.join(ROOT, 'assets', 'img'), exist_ok=True)
G = {'January 2012': 'night', 'Interiors of': 'interior', 'Isola del Gi': 'giglio', 'Giglio Porto': 'giglio'}
out = {}
for i, o in enumerate(L):
    g = next((v for k, v in G.items() if o['cat'].startswith(k)), None)
    if g is None:
        g = 'salvage' if any(w in o['cat'] for w in ('parbuckling', 'refloating', 'removal')) else ('genoa' if 'scrapping' in o['cat'] else 'ship')
    f = f'assets/img/{i:03d}.jpg'
    s = os.path.join(src, f'{i:03d}.jpg')
    if os.path.exists(s) and not os.path.exists(os.path.join(ROOT, f)):
        shutil.copy(s, os.path.join(ROOT, f))
    artist = (o['artist'] or 'Unknown').replace('\n', ' ').strip()
    out[str(i)] = dict(file=f, group=g, title=o['title'][5:], artist=artist, lic=o['lic'],
                       page='https://commons.wikimedia.org/wiki/' + urllib.parse.quote(o['title'].replace(' ', '_')),
                       short=f"{artist[:40]} / {o['lic']} (Wikimedia Commons)")
json.dump(out, open(os.path.join(ROOT, 'assets', 'images.json'), 'w'), indent=1)
print(sum(os.path.exists(os.path.join(ROOT, v['file'])) for v in out.values()), 'images available')
