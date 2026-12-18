#!/usr/bin/env python3
"""Free-licence video clips and found media for a project.

  clips.py search <project> --query "police chase" [--cat "<Commons category>"] [--group chase]
                  [--ia | --pexels | --pixabay]   # source (default Wikimedia Commons)
  clips.py list   <project>
  clips.py fetch  <project> --ids 2,5@120+15     # ID@START+LEN: cut only those seconds, straight from the URL
                                                 # (ffmpeg seeks remotely: a 15 s cut of a 2 GB reel is a few MB)
  clips.py add    <project> <file-or-url> --lic "Public domain" --artist "FBI" --page <source page> \
                  --title "..." [--group trial] [--frame 12.5 | --pdf-page 3] [--as image|clip]

Sources: Wikimedia Commons video (filetype:video), the Internet Archive (mediatype movies) and, for pure
b-roll (night streets, rain, sirens, woods, a courthouse), Pexels and Pixabay stock video when the environment
has PEXELS_API_KEY / PIXABAY_API_KEY. Commons and IA: only CC0, public domain (incl. US government works),
CC BY and CC BY-SA are kept: no NC, ND, fair use or unknown. Pexels and Pixabay footage is under their own
free-use licences (no attribution required; we credit anyway). Stock b-roll is atmosphere only: never present
it as footage of the real people, places or events in the case.
A source longer than --max-whole (default 180 s) is never downloaded whole: without @START+LEN the first
60 s are cut.
`add` registers media found during research (a government video, a PD photo, a video frame, a page of a
public-domain PDF) with its licence and source, as an image (assets/images.json, id 900+) or a clip
(assets/clips.json). The licence is checked; anything not free is refused.
Fetched clips go to assets/clips/NNN.<ext>; `make.py cleanup` deletes them with the images.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commons import api, FREE, UA  # noqa: E402

GOV = re.compile(r'\b(us|u\.s\.)\s+(federal\s+)?government\s+work\b', re.I)
NONFREE = re.compile(r'\b(nc|nd)\b|non-?commercial|no-?deriv|fair use', re.I)


def _paths(proj):
    a = os.path.join(proj, 'assets')
    os.makedirs(os.path.join(a, 'clips'), exist_ok=True); os.makedirs(os.path.join(a, 'img'), exist_ok=True)
    return os.path.join(a, 'clip_list.json'), os.path.join(a, 'clips.json'), os.path.join(a, 'clips')


def _load(p, default):
    return json.load(open(p)) if os.path.exists(p) else default


def free_licence(lic):
    """-> normalised licence string, or None if not free."""
    lic = (lic or '').strip()
    if not lic or NONFREE.search(lic):
        return None
    if GOV.search(lic):
        return 'Public domain (US government work)'
    return lic if FREE.match(lic) else None


def _ia_licence(url):
    u = (url or '').lower()
    if 'publicdomain/zero' in u: return 'CC0 1.0'
    if 'publicdomain' in u: return 'Public domain'
    m = re.search(r'creativecommons\.org/licenses/(by(?:-sa)?)/([\d.]+)', u)
    return f'CC {m.group(1).upper()} {m.group(2)}' if m else None


def _strip(html):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', html or '')).strip()


# ---------------------------------------------------------------------------------------------
def search(a):
    lst, _, _ = _paths(a.project)
    L = _load(lst, []); seen = {x['page'] for x in L}; new = []
    if a.pexels or a.pixabay:
        new = _stock(a, seen)
    elif a.ia:
        # IA's search backend fails on wildcards containing '/', so ask broadly; _ia_licence drops NC/ND.
        q = f'({a.query}) AND mediatype:movies AND (licenseurl:*publicdomain* OR licenseurl:*by*)'
        url = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode(
            [('q', q), ('fl[]', 'identifier'), ('fl[]', 'title'), ('fl[]', 'licenseurl'), ('fl[]', 'creator'),
             ('fl[]', 'description'), ('rows', a.limit * 3), ('output', 'json')])
        r = subprocess.run(['curl', '-s', '-A', UA, '--max-time', '60', url], capture_output=True, text=True)
        try:
            docs = json.loads(r.stdout)['response']['docs']
        except Exception:
            sys.exit('Internet Archive search failed: ' + r.stdout[:200])
        for d in docs:
            lic = _ia_licence(d.get('licenseurl'))
            page = 'https://archive.org/details/' + d['identifier']
            if not lic or page in seen: continue
            cr = d.get('creator'); cr = cr[0] if isinstance(cr, list) else cr
            ds = d.get('description'); ds = ds[0] if isinstance(ds, list) else ds
            new.append(dict(source='ia', ident=d['identifier'], title=d.get('title', d['identifier']), page=page, lic=lic,
                            artist=(cr or 'Internet Archive')[:120], desc=_strip(ds)[:200], w=0, h=0, dur=0, group=a.group))
    else:
        props = dict(prop='imageinfo', iiprop='url|size|mime|extmetadata', iiextmetadatafilter='LicenseShortName|Artist|ImageDescription')
        if a.cat:
            cat = a.cat if a.cat.startswith('Category:') else 'Category:' + a.cat
            d = api(action='query', generator='categorymembers', gcmtitle=cat, gcmtype='file', gcmlimit=a.limit, **props)
        else:
            d = api(action='query', generator='search', gsrsearch='filetype:video ' + a.query, gsrnamespace=6, gsrlimit=a.limit, **props)
        for p in sorted((d or {}).get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 0)):
            ii = (p.get('imageinfo') or [{}])[0]
            if not str(ii.get('mime', '')).startswith('video/'): continue
            g = lambda k: _strip(ii.get('extmetadata', {}).get(k, {}).get('value', ''))
            lic = free_licence(g('LicenseShortName'))
            if not lic or ii.get('descriptionurl') in seen: continue
            if ii.get('width', 0) < a.min_width or not (a.min_dur <= ii.get('duration', 0) <= a.max_dur): continue
            if not a.portrait and ii.get('height', 0) > ii.get('width', 0): continue   # phone-vertical: no use in a 16:9 film
            new.append(dict(source='commons', title=p['title'][5:], page=ii['descriptionurl'], url=ii['url'].split('?')[0],
                            lic=lic, artist=g('Artist')[:120], desc=g('ImageDescription')[:200], w=ii.get('width', 0),
                            h=ii.get('height', 0), dur=round(ii.get('duration', 0), 1), group=a.group))
    for x in new:
        x['id'] = len(L); L.append(x)
        size = f"{x['w']}x{x['h']}" if x['w'] else 'IA'
        print(f"{x['id']:4d} {size:>9} {x['dur']:6.1f}s {x['lic'][:16]:16} {x['title'][:70]}")
    json.dump(L, open(lst, 'w'), indent=1)
    print(f'{len(new)} new free-licence clips ({len(L)} total)')


def _stock(a, seen):
    """Pexels / Pixabay stock video (needs an API key in the environment)."""
    out = []
    if a.pexels:
        key = os.environ.get('PEXELS_API_KEY') or sys.exit('set PEXELS_API_KEY (free at pexels.com/api) to search Pexels')
        url = 'https://api.pexels.com/videos/search?' + urllib.parse.urlencode(
            dict(query=a.query, per_page=min(80, a.limit), orientation='landscape', size='medium'))
        r = subprocess.run(['curl', '-s', '--max-time', '60', '-H', 'Authorization: ' + key, url], capture_output=True, text=True)
        try:
            vids = json.loads(r.stdout)['videos']
        except Exception:
            sys.exit('Pexels search failed: ' + r.stdout[:200])
        for v in vids:
            files = [f for f in v.get('video_files', []) if f.get('file_type') == 'video/mp4' and (f.get('width') or 0) >= a.min_width]
            if not files or v['url'] in seen or not (a.min_dur <= v.get('duration', 0) <= a.max_dur):
                continue
            f = min(files, key=lambda f: abs((f.get('height') or 0) - 1080))
            out.append(dict(source='pexels', title=re.sub(r'[-/]+', ' ', v['url'].rstrip('/').rsplit('/', 1)[-1]).strip()[:90],
                            page=v['url'], url=f['link'], lic='Pexels License (free use)', artist=v.get('user', {}).get('name', 'Pexels'),
                            desc='', w=f.get('width', 0), h=f.get('height', 0), dur=float(v.get('duration', 0)), group=a.group))
    else:
        key = os.environ.get('PIXABAY_API_KEY') or sys.exit('set PIXABAY_API_KEY (free at pixabay.com/api/docs) to search Pixabay')
        url = 'https://pixabay.com/api/videos/?' + urllib.parse.urlencode(dict(key=key, q=a.query, per_page=max(3, min(200, a.limit))))
        r = subprocess.run(['curl', '-s', '--max-time', '60', url], capture_output=True, text=True)
        try:
            hits = json.loads(r.stdout)['hits']
        except Exception:
            sys.exit('Pixabay search failed: ' + r.stdout[:200])
        for v in hits:
            vs = v.get('videos', {}); f = vs.get('large') if (vs.get('large') or {}).get('url') else vs.get('medium')
            if not f or not f.get('url') or v['pageURL'] in seen or (f.get('width') or 0) < a.min_width:
                continue
            if not (a.min_dur <= v.get('duration', 0) <= a.max_dur):
                continue
            out.append(dict(source='pixabay', title=v.get('tags', 'Pixabay video')[:90], page=v['pageURL'], url=f['url'],
                            lic='Pixabay Content License (free use)', artist=v.get('user', 'Pixabay'), desc=v.get('tags', ''),
                            w=f.get('width', 0), h=f.get('height', 0), dur=float(v.get('duration', 0)), group=a.group))
    return out


def _cut(url, dest, start, length):
    """Cut [start, start+length] from a local or remote video (ffmpeg seeks over HTTP range requests), 1080p max."""
    tmp = dest + '.part.mp4'
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-user_agent', UA, '-ss', str(start), '-i', url, '-t', str(length),
                        '-vf', "scale='min(1920,iw)':-2", '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                        '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', tmp], capture_output=True, text=True)
    if r.returncode == 0 and os.path.exists(tmp) and os.path.getsize(tmp) > 10000:
        os.replace(tmp, dest); return True
    if os.path.exists(tmp):
        os.remove(tmp)
    print('    cut failed:', (r.stderr or '').strip()[-200:])
    return False


def _remote_dur(url):
    r = subprocess.run(['ffprobe', '-v', 'error', '-user_agent', UA, '-show_entries', 'format=duration', '-of', 'csv=p=0', url],
                       capture_output=True, text=True, timeout=120)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def show(a):
    lst, idx, _ = _paths(a.project)
    have = _load(idx, {})
    for x in _load(lst, []):
        mark = '*' if str(x['id']) in have else ' '
        size = f"{x['w']}x{x['h']}" if x['w'] else x['source']
        print(f"{x['id']:4d} {mark} {x['group']:10} {size:>9} {x['dur']:6.1f}s {x['lic'][:16]:16} {x['title'][:60]} | {x['desc'][:50]}")
    for k, v in have.items():
        if int(k) >= 900:
            print(f"{int(k):4d} * {v['group']:10} {'added':>9} {v.get('dur', 0):6.1f}s {v['lic'][:16]:16} {v['title'][:60]}")


def _curl(url, dest, tries=6):
    import time
    for n in range(tries):
        r = subprocess.run(['curl', '-s', '-L', '-A', UA, '--max-time', '900', '-o', dest + '.part', '-w', '%{http_code}', url],
                           capture_output=True, text=True)
        code = r.stdout.strip()
        if code in ('200', '206') and os.path.getsize(dest + '.part') > 10000:
            os.replace(dest + '.part', dest); return True
        if code in ('404', '403'):
            break
        time.sleep(min(60, 5 * 2 ** n))
    if os.path.exists(dest + '.part'):
        os.remove(dest + '.part')
    return False


def _probe(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
                        '-of', 'json', f], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout); s = j['streams'][0]
        return s['width'], s['height'], float(j['format']['duration'])
    except Exception:
        return 0, 0, 0.0


def _source_url(x):
    """Direct URL of the best rendition (for ranged cuts); None if it cannot be resolved."""
    if x['source'] in ('pexels', 'pixabay'):
        return x['url']
    if x['source'] == 'commons':
        u = x['url']
        if x.get('h') and x['h'] > 1080:
            name = u.rsplit('/', 1)[1]; h = u.split('/commons/')[1].rsplit('/', 1)[0]
            return f'https://upload.wikimedia.org/wikipedia/commons/transcoded/{h}/{name}/{name}.1080p.vp9.webm'
        return u
    r = subprocess.run(['curl', '-s', '-A', UA, '--max-time', '60', 'https://archive.org/metadata/' + x['ident']],
                       capture_output=True, text=True)
    files = json.loads(r.stdout or '{}').get('files', [])
    mp4 = [f for f in files if f['name'].lower().endswith('.mp4')]
    mp4.sort(key=lambda f: int(f.get('size', 0) or 0), reverse=True)
    if not mp4:
        return None
    f = mp4[0]
    try:
        x['dur'] = float(f.get('length') or 0)
    except ValueError:
        pass
    return f"https://archive.org/download/{x['ident']}/{urllib.parse.quote(f['name'])}"


def fetch(a):
    lst, idx, cdir = _paths(a.project)
    L = {x['id']: x for x in _load(lst, [])}; I = _load(idx, {})
    for spec in [s.strip() for s in a.ids.split(',') if s.strip()]:
        m = re.match(r'^(\d+)(?:@([\d.]+)(?:\+([\d.]+))?)?$', spec)
        if not m:
            sys.exit(f'bad id "{spec}": use ID or ID@START+LEN (seconds)')
        i = int(m.group(1)); x = L[i]; done = False
        rng = (float(m.group(2)), float(m.group(3) or 20)) if m.group(2) else None
        url = _source_url(x)
        if url:
            sdur = x.get('dur') or _remote_dur(url)
            if not rng and sdur > a.max_whole:
                rng = (0.0, 60.0); print(f'{i:3d}: source is {sdur:.0f}s, cutting the first 60 s (use {i}@START+LEN to choose)')
        if rng and url:
            dest = os.path.join(cdir, f'{i:03d}.mp4')
            print(f'{i:3d} <- {url[:100]}  [{rng[0]:.1f}s +{rng[1]:.1f}s]', flush=True)
            done = _cut(url, dest, *rng)
        elif x['source'] in ('pexels', 'pixabay'):
            dest = os.path.join(cdir, f'{i:03d}.mp4')
            print(f'{i:3d} <- {x["url"][:100]}', flush=True)
            done = _curl(x['url'], dest)
        elif x['source'] == 'commons':
            u = x['url']; name = u.rsplit('/', 1)[1]; h = u.split('/commons/')[1].rsplit('/', 1)[0]
            cands = [f'https://upload.wikimedia.org/wikipedia/commons/transcoded/{h}/{name}/{name}.{q}.vp9.webm' for q in ('1080p', '720p')]
            if x['h'] and x['h'] <= 1080:
                cands.insert(0, u)
            else:
                cands.append(u)
            for c in cands:
                ext = os.path.splitext(c)[1] or '.webm'
                dest = os.path.join(cdir, f'{i:03d}{ext}')
                print(f'{i:3d} <- {c[:110]}', flush=True)
                if _curl(c, dest): done = True; break
        else:
            r = subprocess.run(['curl', '-s', '-A', UA, '--max-time', '60', 'https://archive.org/metadata/' + x['ident']],
                               capture_output=True, text=True)
            files = json.loads(r.stdout or '{}').get('files', [])
            mp4 = [f for f in files if f['name'].lower().endswith('.mp4') and int(f.get('size', 0) or 0) < 900e6]
            mp4.sort(key=lambda f: int(f.get('size', 0) or 0), reverse=True)
            for f in mp4[:3]:
                c = f"https://archive.org/download/{x['ident']}/{urllib.parse.quote(f['name'])}"
                dest = os.path.join(cdir, f'{i:03d}.mp4')
                print(f'{i:3d} <- {c[:110]}', flush=True)
                if _curl(c, dest): done = True; break
        if not done:
            print(f'{i:3d} FAILED (Wikimedia 429s come and go: retry later, or relay through an attached computer)'); continue
        w, hh, dur = _probe(dest)
        where = dict(commons='Wikimedia Commons', ia='Internet Archive', pexels='Pexels', pixabay='Pixabay')[x['source']]
        short = f"{x['artist'] or 'Unknown'} / {x['lic'].replace(' (free use)', '')} ({where})"
        I[str(i)] = dict(file=os.path.relpath(dest, a.project), group=x['group'], title=x['title'], artist=x['artist'],
                         lic=x['lic'], page=x['page'], short=short[:90], w=w, h=hh, dur=round(dur, 2),
                         excerpt=list(rng) if rng else None)
        print(f'    ok {w}x{hh} {dur:.1f}s')
    json.dump(I, open(idx, 'w'), indent=1)


# ---------------------------------------------------------------------------------------------
def add(a):
    lic = free_licence(a.lic)
    if not lic:
        sys.exit(f'refused: "{a.lic}" is not a free licence (CC0, public domain, US government work, CC BY, CC BY-SA)')
    lst, cidx, cdir = _paths(a.project)
    iidx = os.path.join(a.project, 'assets', 'images.json'); idir = os.path.join(a.project, 'assets', 'img')
    I, C = _load(iidx, {}), _load(cidx, {})
    nid = max([899] + [int(k) for k in list(I) + list(C)]) + 1
    tmp = tempfile.mkdtemp(prefix='add_')
    try:
        src = a.src
        if re.match(r'https?://', src):
            dest = os.path.join(tmp, 'src' + (os.path.splitext(urllib.parse.urlparse(src).path)[1] or '.bin'))
            if not _curl(src, dest, tries=4):
                sys.exit('download failed: ' + src)
            src = dest
        kind = a.as_ or ('image' if (a.frame is not None or a.pdf_page or re.search(r'\.(jpe?g|png|tiff?|webp|gif|bmp)$', src, re.I)) else 'clip')
        short = f'{a.artist} / {lic}'
        if kind == 'image':
            out = os.path.join(idir, f'{nid:03d}.jpg')
            if a.pdf_page:
                subprocess.run(['pdftoppm', '-r', '200', '-f', str(a.pdf_page), '-l', str(a.pdf_page), '-jpeg', src,
                                os.path.join(tmp, 'pg')], check=True)
                src = os.path.join(tmp, sorted(f for f in os.listdir(tmp) if f.startswith('pg'))[0])
            if a.frame is not None:
                subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(a.frame), '-i', src, '-frames:v', '1', '-q:v', '2', out], check=True)
            else:
                from PIL import Image
                Image.open(src).convert('RGB').save(out, quality=93)
            I[str(nid)] = dict(file=os.path.relpath(out, a.project), group=a.group, title=a.title, artist=a.artist, lic=lic,
                               page=a.page, short=short[:90], added=True)
            json.dump(I, open(iidx, 'w'), indent=1)
            print(f'image {nid}: {out}  ({short})')
        else:
            ext = os.path.splitext(src)[1] or '.mp4'
            out = os.path.join(cdir, f'{nid:03d}{ext}')
            shutil.copy(src, out)
            w, h, dur = _probe(out)
            if not w:
                os.remove(out); sys.exit('not a readable video: ' + a.src)
            C[str(nid)] = dict(file=os.path.relpath(out, a.project), group=a.group, title=a.title, artist=a.artist, lic=lic,
                               page=a.page, short=short[:90], w=w, h=h, dur=round(dur, 2), added=True)
            json.dump(C, open(cidx, 'w'), indent=1)
            print(f'clip {nid}: {out}  {w}x{h} {dur:.1f}s  ({short})')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('search'); s.add_argument('project'); s.add_argument('--query', default=''); s.add_argument('--cat')
    s.add_argument('--ia', action='store_true', help='search the Internet Archive instead of Wikimedia Commons')
    s.add_argument('--pexels', action='store_true', help='Pexels stock video (needs PEXELS_API_KEY)')
    s.add_argument('--pixabay', action='store_true', help='Pixabay stock video (needs PIXABAY_API_KEY)')
    s.add_argument('--group', default='misc'); s.add_argument('--limit', type=int, default=30)
    s.add_argument('--min-width', type=int, default=640); s.add_argument('--min-dur', type=float, default=2)
    s.add_argument('--max-dur', type=float, default=3600)
    s.add_argument('--portrait', action='store_true', help='keep vertical videos (dropped by default)'); s.set_defaults(fn=search)
    f = sp.add_parser('fetch'); f.add_argument('project'); f.add_argument('--ids', required=True)
    f.add_argument('--max-whole', type=float, default=180, help='longer sources are cut, never downloaded whole')
    f.set_defaults(fn=fetch)
    l = sp.add_parser('list'); l.add_argument('project'); l.set_defaults(fn=show)
    d = sp.add_parser('add'); d.add_argument('project'); d.add_argument('src')
    d.add_argument('--lic', required=True); d.add_argument('--artist', required=True); d.add_argument('--page', required=True)
    d.add_argument('--title', required=True); d.add_argument('--group', default='misc')
    d.add_argument('--frame', type=float, help='take one frame at this second of a video, as an image')
    d.add_argument('--pdf-page', type=int, help='render this page of a PDF as an image')
    d.add_argument('--as', dest='as_', choices=['image', 'clip'])
    d.set_defaults(fn=add)
    a = ap.parse_args()
    if a.cmd == 'search' and not (a.query or a.cat):
        ap.error('search needs --query or --cat')
    a.fn(a)
