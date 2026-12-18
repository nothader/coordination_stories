#!/usr/bin/env python3
"""Commons category pages -> a project's image list, for when the Commons API answers 429 to this IP.

  commons_cat.py <project_dir> "Dumpsters_in_the_United_States:prosecution" "Luray,_Virginia:epilogue" [--per=14]

Reads the category's HTML page (not the API) and each file page for licence, author and size, keeps only
CC0 / public domain / CC BY / CC BY-SA, and appends them to assets/commons_list.json with ids, so
`make.py images <slug> list` shows them and `make.py images <slug> fetch --cdn --ids ...` downloads them."""
import sys, re, json, time, hashlib, html, urllib.parse, urllib.request
UA = 'coordination_stories/1.0 (https://github.com/nothader/coordination_stories)'
OK = re.compile(r'^(CC0|Public domain|PD|CC BY(-SA)? [\d.]+)', re.I)
def get(u):
    for k in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=30).read().decode('utf8', 'replace')
        except Exception as e:
            err = e; time.sleep(5)
    print('  ERR', u, err); return ''
import os
args = [a for a in sys.argv[2:] if not a.startswith('--per')]
PER = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--per=')), 14))
LIST = os.path.join(sys.argv[1], 'assets', 'commons_list.json')
cl = json.load(open(LIST)) if os.path.exists(LIST) else []
out = []; seen = {x['title'].replace(' ', '_') for x in cl}
for arg in args:
    cat, _, group = arg.partition(':')
    h = get('https://commons.wikimedia.org/wiki/Category:' + urllib.parse.quote(cat))
    files = []
    for m in re.finditer(r'href="/wiki/(File:[^"#?]+)"', h):
        f = urllib.parse.unquote(m.group(1))
        if f not in files and re.search(r'\.(jpe?g|png|webm|ogv)$', f, re.I): files.append(f)
    print(f'== {cat}: {len(files)} files', flush=True)
    for f in files[:PER]:
        if f.replace(' ', '_') in seen: continue
        seen.add(f.replace(' ', '_'))
        p = get('https://commons.wikimedia.org/wiki/' + urllib.parse.quote(f))
        lic = re.search(r'class="licensetpl(?:_|&#95;)short"[^>]*>([^<]+)<', p)
        lic = html.unescape(lic.group(1)).strip() if lic else ''
        if not lic and re.search(r'licensetpl(?:_|&#95;)short[^>]*>\s*<[^>]+>\s*Public domain', p): lic = 'Public domain'
        if not lic and 'Public domain' in p and 'licensetpl' in p: lic = 'Public domain'
        aut = re.search(r'id="fileinfotpl(?:_|&#95;)aut"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', p, re.S)
        aut = re.sub(r'<[^>]+>', '', html.unescape(aut.group(1))).strip().split('\n')[0][:80] if aut else ''
        szs = [(int(a.replace(',', '')), int(b.replace(',', ''))) for a, b in re.findall(r'([\d,]+)\s*(?:&#215;|×)\s*([\d,]+)\s*pixels', p)]
        w, hh = max(szs) if szs else (0, 0)
        name = f[5:].replace(' ', '_'); md = hashlib.md5(name.encode()).hexdigest()
        url = f'https://upload.wikimedia.org/wikipedia/commons/{md[0]}/{md[:2]}/{urllib.parse.quote(name)}'
        good = bool(OK.match(lic)) and 'NC' not in lic.upper() and 'ND' not in lic.upper()
        print(f"  {'OK ' if good else 'no '} {w}x{hh} {lic[:16]:16} {aut[:24]:24} | {f[5:90]}", flush=True)
        if good:
            out.append(dict(group=group or 'misc', title=f.replace('_', ' '), w=w, h=hh, url=url, page='https://commons.wikimedia.org/wiki/' + urllib.parse.quote(f.replace(' ', '_')),
                            lic=lic, artist=aut or 'Unknown', desc=''))
        time.sleep(0.6)
for x in out:
    x['id'] = len(cl); x['thumb'] = x['url']; cl.append(x)
    print(f"  id {x['id']:4d}  {x['lic']:14} {x['title'][5:80]}")
os.makedirs(os.path.dirname(LIST), exist_ok=True)
json.dump(cl, open(LIST, 'w'), indent=1)
print(f'{len(out)} free-licence files added ({len(cl)} total)')
