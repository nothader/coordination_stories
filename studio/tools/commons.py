#!/usr/bin/env python3
"""Wikimedia Commons image sourcing for a studio project (free licences only).

  commons.py search <project_dir> --cat "Murder of <Name>" --group night
  commons.py search <project_dir> --query "Giglio harbour" --group island --limit 30
  commons.py list   <project_dir>                      # what was found (id, size, licence, title)
  commons.py fetch  <project_dir> [--ids 3,7,12] [--width 2560]
  commons.py import-zip <project_dir> <zip url or path>  # images relayed from another machine (NNN.jpg)
  commons.py urls   <project_dir> --ids ... > urls.json   # input for relay_fetch.py
  commons.py relay-upload <project_dir>                  # zip list + images, upload (1 h expiry), print URL

Relay mode (Wikimedia throttles cloud IPs): copy this file to the user's attached computer, run
search/fetch there against a scratch project dir, then `relay-upload` there and `import-zip` here.
Standard library + curl only (Pillow optional; macOS `sips` is used to cap large originals).

Only CC0 / public domain / CC BY / CC BY-SA files are kept (no NC, ND, fair use or unknown).
Downloads are polite: one at a time, an identifying User-Agent, backoff on HTTP 429.
"""
import argparse, io, json, os, re, shutil, subprocess, sys, time, urllib.parse, urllib.request, zipfile

UA = os.environ.get('COMMONS_UA', 'CoordinationStoriesDocBuilder/1.0 (https://github.com/nothader/coordination_stories)')
API = 'https://commons.wikimedia.org/w/api.php?'
FREE = re.compile(r'^(cc0|public domain|pd|cc by(-sa)?( \d\.\d)?|cc-by(-sa)?|attribution|no restrictions)', re.I)


WP_API = 'https://en.wikipedia.org/w/api.php?'


def api(_host=None, **p):
    p.update(format='json')
    for n in range(6):
        r = subprocess.run(['curl', '-s', '-A', UA, '-w', '\n%{http_code}', (_host or API) + urllib.parse.urlencode(p)], capture_output=True, text=True)
        body, _, code = r.stdout.rpartition('\n')
        if code == '200':
            return json.loads(body)
        print(f'  api HTTP {code}, backing off', file=sys.stderr); time.sleep(10 * (n + 1))
    raise RuntimeError('Commons API unavailable')


def _paths(proj):
    a = os.path.join(proj, 'assets'); os.makedirs(os.path.join(a, 'img'), exist_ok=True)
    return os.path.join(a, 'commons_list.json'), os.path.join(a, 'images.json'), os.path.join(a, 'img')


def _meta(pages, group):
    out = []
    for pg in pages:
        if 'imageinfo' not in pg:
            continue
        ii = pg['imageinfo'][0]; m = ii.get('extmetadata', {})
        g = lambda k: re.sub('<[^>]+>', '', (m.get(k, {}) or {}).get('value') or '').strip()
        lic = g('LicenseShortName')
        if not FREE.match(lic) or re.search(r'\b(nc|nd)\b', lic, re.I):
            continue
        if not pg['title'].lower().endswith(('.jpg', '.jpeg', '.png', '.tif', '.tiff', '.webp')):
            continue
        out.append(dict(group=group, title=pg['title'], w=ii['width'], h=ii['height'], url=ii['url'].split('?')[0],
                        page=ii.get('descriptionurl', ''), lic=lic, artist=g('Artist')[:120], desc=g('ImageDescription')[:200]))
    return out


def search(a):
    lst, _, _ = _paths(a.project)
    L = json.load(open(lst)) if os.path.exists(lst) else []
    seen = {x['title'] for x in L}
    props = dict(prop='imageinfo', iiprop='url|size|extmetadata', iiextmetadatafilter='LicenseShortName|Artist|ImageDescription')
    if getattr(a, 'article', None):
        # the images used in an English Wikipedia article: served by en.wikipedia.org's API (it reads Commons
        # file metadata too), for when commons.wikimedia.org returns 429 to this IP
        d = api(_host=WP_API, action='query', generator='images', titles=a.article, gimlimit=a.limit, **props)
    elif a.cat:
        cat = a.cat if a.cat.startswith('Category:') else 'Category:' + a.cat
        d = api(action='query', generator='categorymembers', gcmtitle=cat, gcmtype='file', gcmlimit=a.limit, **props)
    else:
        d = api(action='query', generator='search', gsrsearch=a.query, gsrnamespace=6, gsrlimit=a.limit, **props)
    pages = sorted((d or {}).get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 0))
    new = [x for x in _meta(pages, a.group) if x['title'] not in seen and x['w'] >= a.min_width]
    for x in new:
        x['id'] = len(L); L.append(x)
        print(f"{x['id']:4d} {x['w']}x{x['h']:<5} {x['lic'][:14]:14} {x['title'][5:90]}")
    json.dump(L, open(lst, 'w'), indent=1)
    print(f'{len(new)} new free-licence images ({len(L)} total)')


def _index(proj):
    lst, idx, img = _paths(proj)
    L = json.load(open(lst))
    # keep media added by hand (`clips add --as image`, ids 900+): they are not in the Commons search list
    out = {k: v for k, v in (json.load(open(idx)) if os.path.exists(idx) else {}).items() if int(k) >= 900}
    for x in L:
        f = os.path.join(img, f"{x['id']:03d}.jpg")
        short = f"{x['artist'] or 'Unknown'} / {x['lic']} (Wikimedia Commons)"
        out[str(x['id'])] = dict(file=os.path.relpath(f, proj), group=x['group'], title=x['title'][5:], artist=x['artist'],
                                 lic=x['lic'], page=x['page'], short=short[:90])
    json.dump(out, open(idx, 'w'), indent=1)
    return L


def _get(url, dest):
    cdn = 'upload.wikimedia.org' not in url.split('/')[2]
    for n in range(2 if cdn else 8):  # a CDN error is final for that size; don't wait minutes on it
        r = subprocess.run(['curl', '-s', '-L', '-A', UA, '--max-time', '180', '-o', dest + '.part', '-w', '%{http_code}', url],
                           capture_output=True, text=True)
        if r.stdout == '200':
            os.replace(dest + '.part', dest); return True
        if r.stdout not in ('429', '500', '502', '503', '504'):
            break
        time.sleep(5 if cdn else 15 * (n + 1))
    if os.path.exists(dest + '.part'):
        os.remove(dest + '.part')
    return False


def _to_jpeg(path, max_side=3840):
    try:
        from PIL import Image
    except ImportError:
        return  # no PIL (the Mac relay): keep the original bytes; import-zip converts them here, rotation included
    from PIL import ImageOps
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(path); im.load()
    im = ImageOps.exif_transpose(im).convert('RGB')  # phone photos store rotation in EXIF
    if max(im.size) > max_side:
        s = max_side / max(im.size); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im.save(path, 'JPEG', quality=92)


def fetch(a):
    L = _index(a.project); _, _, img = _paths(a.project)
    ids = [int(x) for x in a.ids.split(',')] if a.ids else [x['id'] for x in L]
    bad = []
    for i in ids:
        x = L[i]; dest = os.path.join(img, f'{i:03d}.jpg')
        if os.path.exists(dest) and not a.force:
            continue
        rel = x['url'].split('/commons/', 1)[1]; name = rel.split('/')[-1]
        if a.cdn:  # Wikimedia throttles cloud IPs (429): fetch the same file through a public image CDN
            base = f'upload.wikimedia.org/wikipedia/commons/{rel}'
            tries = [f'https://i0.wp.com/{base}' + (f'?w={a.width}' if x['w'] > a.width else ''),
                     f'https://i0.wp.com/{base}?w=2560', f'https://i0.wp.com/{base}?w=1920',
                     f'https://images.weserv.nl/?url={base}&w=2560']  # very large originals fail on i0 at full size
        else:
            tries = [x['url']] if x['w'] <= a.width else []
            tries += [f'https://upload.wikimedia.org/wikipedia/commons/thumb/{rel}/{w}px-{name}' for w in (a.width, 1920, 1280) if w < x['w']]
        ok = any(_get(u, dest) for u in tries)
        if ok:
            _to_jpeg(dest); print(f'ok   {i:03d} {x["title"][5:70]}', flush=True)
        else:
            bad.append(i); print(f'FAIL {i:03d} (throttled?)', flush=True)
        time.sleep(1.0)
    print(f'done, {len(ids) - len(bad)} ok' + (f', failed: {",".join(map(str, bad))}  -> use relay_fetch.py' if bad else ''))


def urls(a):
    L = json.load(open(_paths(a.project)[0]))
    ids = [int(x) for x in a.ids.split(',')] if a.ids else [x['id'] for x in L]
    print(json.dumps({str(i): [L[i]['url'], L[i]['w'], L[i]['h']] for i in ids}))


def import_zip(a):
    _, _, img = _paths(a.project)
    src = a.src
    data = urllib.request.urlopen(urllib.request.Request(src, headers={'User-Agent': UA}), timeout=300).read() \
        if src.startswith('http') else open(src, 'rb').read()
    n = 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if 'commons_list.json' in z.namelist():
            open(_paths(a.project)[0], 'wb').write(z.read('commons_list.json'))
        for info in z.infolist():
            m = re.search(r'(\d{3})\.jpe?g$', info.filename)
            if not m or info.is_dir():
                continue
            dest = os.path.join(img, f'{m.group(1)}.jpg')
            with z.open(info) as f, open(dest, 'wb') as g:
                shutil.copyfileobj(f, g)
            _to_jpeg(dest); n += 1
    _index(a.project)
    print(f'imported {n} images into {img}')


def relay_upload(a):
    lst, _, img = _paths(a.project)
    zp = os.path.join(a.project, 'relay.zip')
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_STORED) as z:
        if os.path.exists(lst):
            z.write(lst, 'commons_list.json')
        for f in sorted(os.listdir(img)):
            if f.endswith('.jpg'):
                z.write(os.path.join(img, f), 'img/' + f)
    r = subprocess.run(['curl', '-sS', '-F', 'reqtype=fileupload', '-F', 'time=1h', '-F', 'fileToUpload=@' + zp,
                        'https://litterbox.catbox.moe/resources/internals/api.php'], capture_output=True, text=True)
    os.remove(zp)
    print(r.stdout.strip() or r.stderr.strip())


def show(a):
    for x in json.load(open(_paths(a.project)[0])):
        have = os.path.exists(os.path.join(a.project, 'assets', 'img', f"{x['id']:03d}.jpg"))
        print(f"{x['id']:4d} {'*' if have else ' '} {x['group']:10} {x['w']}x{x['h']:<5} {x['title'][5:80]} | {x['desc'][:60]}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('search'); s.add_argument('project'); s.add_argument('--cat'); s.add_argument('--query')
    s.add_argument('--article', help='English Wikipedia article title: take the images it uses (works when Commons returns 429)')
    s.add_argument('--group', default='misc'); s.add_argument('--limit', type=int, default=40); s.add_argument('--min-width', type=int, default=1000)
    s.set_defaults(fn=search)
    f = sp.add_parser('fetch'); f.add_argument('project'); f.add_argument('--ids'); f.add_argument('--width', type=int, default=3840)
    f.add_argument('--force', action='store_true')
    f.add_argument('--cdn', action='store_true', help='fetch through i0.wp.com when Wikimedia returns 429 to this IP')
    f.set_defaults(fn=fetch)
    u = sp.add_parser('urls'); u.add_argument('project'); u.add_argument('--ids'); u.set_defaults(fn=urls)
    z = sp.add_parser('import-zip'); z.add_argument('project'); z.add_argument('src'); z.set_defaults(fn=import_zip)
    r = sp.add_parser('relay-upload'); r.add_argument('project'); r.set_defaults(fn=relay_upload)
    l = sp.add_parser('list'); l.add_argument('project'); l.set_defaults(fn=show)
    a = ap.parse_args()
    if a.cmd == 'search' and not (a.cat or a.query or a.article):
        ap.error("search needs --cat, --query or --article")
    a.fn(a)
