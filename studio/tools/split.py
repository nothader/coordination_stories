#!/usr/bin/env python3
"""Split a finished video into byte-exact parts for the Downloads page, with SHA-256 checksums.

  split.py <video.mp4> <site_dir> --slug costa-concordia --title "HARMONY" [--extra desc.txt subs.srt]

Writes <site_dir>/videos/<slug>/partNNN.zip (one stored, uncompressed 31 MiB slice each; artifact assets
are capped at 32 MiB a file and accept archives),
a <slug>.json manifest, and updates <site_dir>/manifest.json (the list the page shows).
The page fetches the parts, checks every part hash and the whole-file hash, and saves one .mp4:
no re-encoding anywhere, so the download is bit-for-bit the render.
"""
import argparse, hashlib, json, os, shutil, zipfile

PART = 31 * 1024 * 1024


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('site'); ap.add_argument('--slug', required=True); ap.add_argument('--title', required=True)
    ap.add_argument('--extra', nargs='*', default=[], help='small text files offered beside the video (description, subtitles)')
    a = ap.parse_args()
    out = os.path.join(a.site, 'videos', a.slug)
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    whole = hashlib.sha256(); parts = []
    with open(a.video, 'rb') as f:
        n = 0
        while True:
            chunk = f.read(PART)
            if not chunk:
                break
            n += 1; name = f'part{n:03d}.zip'
            with zipfile.ZipFile(os.path.join(out, name), 'w', zipfile.ZIP_STORED) as z:
                z.writestr(f'part{n:03d}.bin', chunk)
            whole.update(chunk)
            parts.append(dict(name=name, size=len(chunk), sha256=hashlib.sha256(chunk).hexdigest()))
    extras = []
    for e in a.extra:
        dst = os.path.basename(e) + ('.txt' if not e.endswith('.txt') else '')
        shutil.copy(e, os.path.join(out, dst)); extras.append(dict(name=dst, label=os.path.basename(e)))
    size = os.path.getsize(a.video)
    m = dict(slug=a.slug, title=a.title, filename=f'{a.slug}.mp4', size=size, sha256=whole.hexdigest(), parts=parts, extras=extras)
    json.dump(m, open(os.path.join(out, 'manifest.json'), 'w'), indent=1)
    idx = os.path.join(a.site, 'manifest.json')
    allm = json.load(open(idx)) if os.path.exists(idx) else []
    allm = [x for x in allm if x['slug'] != a.slug] + [dict(slug=a.slug, title=a.title, size=size, parts=len(parts))]
    json.dump(allm, open(idx, 'w'), indent=1)
    print(f'{a.slug}: {size / 2**20:.1f} MiB -> {len(parts)} parts, sha256 {m["sha256"][:16]}...')


if __name__ == '__main__':
    main()
