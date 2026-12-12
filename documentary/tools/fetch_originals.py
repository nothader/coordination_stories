#!/usr/bin/env python3
"""Download full-resolution originals of the film's Wikimedia Commons images.

Run this on your own computer (Wikimedia throttles the cloud build server):

    cd documentary
    python3 tools/fetch_originals.py            # images used in the film
    python3 tools/fetch_originals.py --all      # every image in the list
    git add assets/img && git commit -m "Original-resolution images" && git push

Files overwrite assets/img/NNN.jpg. Large originals are scaled down to
3840 px on the long side (4K: room for Ken Burns zooms, sane repo size)
when Pillow is installed; otherwise they are saved as-is.
Polite: one file at a time, identifying User-Agent, backs off on HTTP 429.
"""
import json, os, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
UA = 'CoordinationStoriesDocBuilder/1.0 (https://github.com/nothader/coordination_stories)'
USED = [1, 5, 9, 13, 14, 16, 17, 19, 20, 21, 25, 26, 27, 28, 33, 45, 52, 53, 54, 62, 66, 82,
        115, 116, 117, 126, 131, 132, 164, 183, 193, 200, 205, 292, 301, 312, 342]
MAX_SIDE = 3840


def get(url, tries=8):
    for n in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                wait = 10 * (n + 1)
                print(f'    HTTP {e.code}, waiting {wait}s')
                time.sleep(wait)
                continue
            raise
        except urllib.error.URLError as e:
            print(f'    network error {e.reason}, retrying')
            time.sleep(5)
    raise RuntimeError('gave up on ' + url)


def save(data, path):
    tmp = path + '.part'
    open(tmp, 'wb').write(data)
    try:
        from PIL import Image
        im = Image.open(tmp)
        im = im.convert('RGB')
        if max(im.size) > MAX_SIDE:
            s = MAX_SIDE / max(im.size)
            im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        im.save(path, quality=92)
        os.remove(tmp)
        return im.size
    except ImportError:
        os.replace(tmp, path)
        return None


def main():
    items = json.load(open(os.path.join(ROOT, 'assets', 'commons_list.json')))
    ids = range(len(items)) if '--all' in sys.argv else USED
    os.makedirs(os.path.join(ROOT, 'assets', 'img'), exist_ok=True)
    ok = fail = 0
    for i in ids:
        e = items[i]
        url = e['url'].split('?')[0]
        out = os.path.join(ROOT, 'assets', 'img', f'{i:03d}.jpg')
        print(f'[{i:03d}] {e["title"]}  ({e["w"]}x{e["h"]})')
        try:
            size = save(get(url), out)
            print(f'    saved {size or ""}')
            ok += 1
        except Exception as ex:
            print(f'    FAILED: {ex}')
            fail += 1
        time.sleep(1.5)
    print(f'\nDone: {ok} saved, {fail} failed. Now commit assets/img and push.')


if __name__ == '__main__':
    main()
