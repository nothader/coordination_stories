#!/usr/bin/env python3
"""Record uploaded asset URLs in a video manifest, after checking each upload's SHA-256.

  attach_urls.py <site>/videos/<slug>/manifest.json part001.zip=/_blob/<id>@<sha256> ...

<sha256> is the hash upload_asset reported for the stored file; it must equal the local zip's hash,
so a part can only be listed if the server holds exactly the bytes that were split.
"""
import hashlib, json, os, sys


def main():
    mp = sys.argv[1]; d = os.path.dirname(mp)
    m = json.load(open(mp)); by = {p['name']: p for p in m['parts']}
    for arg in sys.argv[2:]:
        name, rest = arg.split('=', 1); url, sha = rest.split('@', 1)
        local = hashlib.sha256(open(os.path.join(d, name), 'rb').read()).hexdigest()
        if local != sha:
            sys.exit(f'{name}: uploaded hash {sha[:12]} != local {local[:12]}; re-upload it')
        by[name]['url'] = url
    json.dump(m, open(mp, 'w'), indent=1)
    missing = [p['name'] for p in m['parts'] if not p.get('url')]
    print('all parts attached' if not missing else 'still missing: ' + ', '.join(missing))
    return 1 if missing else 0


if __name__ == '__main__':
    sys.exit(main())
