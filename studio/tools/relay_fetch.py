#!/usr/bin/env python3
"""Relay: download Commons originals on another machine, then hand them to the cloud renderer.

Wikimedia throttles shared cloud IPs (HTTP 429 on original files). When that happens, run this on a
machine whose connection is not throttled (e.g. the user's attached computer). Standard library only;
uses macOS `sips` to cap originals at 3840 px when available.

  python3 relay_fetch.py urls.json /tmp/relay        # urls.json from: commons.py urls <project> --ids ...
  -> downloads /tmp/relay/img/NNN.jpg, zips them, uploads the zip to litterbox.catbox.moe
     (deleted automatically after 1 hour) and prints the URL.
Then on the renderer:  commons.py import-zip <project> <url>   and delete /tmp/relay.
"""
import json, os, shutil, subprocess, sys, time, urllib.error, urllib.request, zipfile

UA = 'CoordinationStoriesDocBuilder/1.0 (https://github.com/nothader/coordination_stories)'


def get(url, tries=8):
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(10 * (n + 1)); continue
            raise
        except urllib.error.URLError:
            time.sleep(5)
    raise RuntimeError('gave up on ' + url)


def main(urls_json, work):
    urls = json.load(open(urls_json))
    img = os.path.join(work, 'img'); os.makedirs(img, exist_ok=True)
    ok = 0
    for k, (url, w, h) in urls.items():
        p = os.path.join(img, f'{int(k):03d}.jpg')
        if not os.path.exists(p):
            try:
                open(p, 'wb').write(get(url))
            except Exception as e:
                print('FAILED', k, e); continue
            if max(w, h) > 3840 and shutil.which('sips'):
                subprocess.run(['sips', '-Z', '3840', '-s', 'formatOptions', '92', p], capture_output=True)
            time.sleep(1.5)
        ok += 1; print('ok', k, flush=True)
    z = os.path.join(work, 'img.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_STORED) as zf:
        for f in sorted(os.listdir(img)):
            zf.write(os.path.join(img, f), f'img/{f}')
    r = subprocess.run(['curl', '-sS', '-F', 'reqtype=fileupload', '-F', 'time=1h', '-F', f'fileToUpload=@{z}',
                        'https://litterbox.catbox.moe/resources/internals/api.php'], capture_output=True, text=True)
    print(f'{ok}/{len(urls)} images; relay URL (expires in 1 h):', r.stdout.strip())


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '/tmp/relay')
