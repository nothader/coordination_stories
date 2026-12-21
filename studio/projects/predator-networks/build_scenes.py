"""Builds scenes.py from the automatic plan (scenes_auto.py): pictures matched to what each paragraph names,
evidence graphics at the key numbers, maps for the places. Re-run after `make.py plan` > scenes_auto.py.
Never used: EFTA photos of people, photos of people never charged (see brief notes)."""
import json, re, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ix = json.load(open(os.path.join(HERE, 'build/tts/index.json')))
ns = {}; exec(open(os.path.join(HERE, 'scenes_auto.py')).read(), ns); AUTO = ns['S']
have = {int(k) for k, v in json.load(open(os.path.join(HERE, 'assets/images.json'))).items()
        if os.path.exists(os.path.join(HERE, v['file']))}
TXT = lambda ps: ' '.join(ix[p].get('text', '') for p in ps)

# keyword -> images (first match in the text wins the first slot)
KW = [
    (r'Teterboro|jet lands|tarmac|plane', [23, 32, 30, 25, 33, 28]),
    (r'Little Saint James|the island|islands|Virgin Islands', [308, 291, 296, 292, 293, 297, 298, 317, 312]),
    (r'temple', [303]), (r'garden|map of the island', [302, 307]),
    (r'Palm Beach|mansion|massage', [123, 16], {'COLD', 'FINANCIER', 'RECRUITER', 'REDACTED', 'CASE'}),
    (r'New Mexico|ranch in New Mexico|Zorro', [132, 136]),
    (r'townhouse|Manhattan home|safe', [18, 19]),
    (r'indict|charged with', [20, 19, 18], {'RECRUITER'}),
    (r'signature|signed', [17], {'RECRUITER', 'REDACTED'}),
    (r'Maxwell', [14, 162, 337]),
    (r'New Hampshire|Bradford', [162, 165]),
    (r'cell|jail|Correctional|suicide watch|guards', [321, 323, 322, 329]),
    (r'jury|trial|judge|courtroom|sentenc|convict|pleads guilty|testif', [337, 100, 108, 110, 113]),
    (r'Congress|House|Senate|veto|president signs|law\b|Act\b', [151, 155, 152]),
    (r'Justice Department|prosecutor|Attorney|Labor Secretary|Acosta|Inspector General', [139, 140]),
    (r'Epstein files|Transparency|million pages|client list|blacked out', [0, 17]),
    (r'FBI', [229, 236]),
    (r'Rotherham|council|town hall', [48, 34, 50, 51]),
    (r'bus station|shopping|taxi|takeaway|streets', [34, 176], {'TOWN'}),
    (r'Telford', [176, 180, 182]), (r'Rochdale|Oxford|northern England|towns', [180, 182, 176], {'TOWN', 'CASE'}),
    (r'Stovewood|National Crime Agency|NCA', [188]),
    (r'Savile', [58, 54, 61, 59]),
    (r'Stoke Mandeville|spinal', [70, 72, 68]), (r'Broadmoor', [86, 73, 81]),
    (r'BBC|Top of the Pops|television|broadcaster', [192]),
    (r'Leeds|Infirmary|hospital', [195, 202, 70]), (r'Scarborough|seaside', [207], {'STAR'}),
    (r'Nassar', [87, 92, 236]), (r'Michigan State|university|MSU|East Lansing', [92, 218], {'DOCTOR'}),
    (r'Boston|Globe|archdiocese|cardinal|priest|church|diocese|bishop|Pope', [243, 242, 239]),
    (r'Europol|countries|international', [244]),
    (r'seized|shut down|taken down|banner', [248]),
    (r'Bitcoin|cryptocurrency|wallet|follow the money', [260, 263, 266], {'NETWORK'}),
    (r'dark web|Tor|server|site|website|users|internet|online|accounts', [276, 248]),
    (r'Stephenville|Texas', [279, 289]),
]
CH = {  # chapter-word fallbacks
    'COLD': [23, 32, 337, 151, 48, 192, 92, 243, 276], 'FINANCIER': [123, 16, 308, 291, 0, 132, 18],
    'RECRUITER': [321, 337, 108, 139, 151, 0, 14], 'TOWN': [48, 34, 50, 51, 176, 188],
    'STAR': [192, 54, 58, 70, 86, 195, 207], 'DOCTOR': [92, 218, 87, 229, 236, 337],
    'CHURCH': [243, 242, 239], 'NETWORK': [276, 244, 248, 260, 263, 266],
    'REDACTED': [0, 17, 20, 139, 337], 'WHAT': [151, 155, 139, 337, 243, 92, 0, 276, 140],
    'CASE': [337, 0, 321, 48, 92, 151],
}
use = Counter()


def chapkey(p):
    c = ix[p].get('chapter_name', '') or ''
    for k in CH:
        if k in c.upper():
            return k
    return 'COLD'


def pick(ps, n):
    t = TXT(ps); out = []
    ck = chapkey(ps[0])
    hits = sorted(((m.start(), e[1]) for e in KW for m in [re.search(e[0], t)] if m and (len(e) < 3 or ck in e[2])),
                  key=lambda x: x[0])
    for _, imgs in hits:
        c = [i for i in imgs if i in have and i not in out]
        if c:
            out.append(min(c, key=lambda i: (use[i], imgs.index(i))))
        if len(out) >= n:
            break
    pool = [i for i in CH[chapkey(ps[0])] if i in have and i not in out]
    while len(out) < n and pool:
        b = min(pool, key=lambda i: use[i]); out.append(b); pool.remove(b)
    for i in out:
        use[i] += 1
    return out


S = []
claimed = set()


def special(paras, vis, **kw):
    d = dict(paras=list(paras), vis=vis); d.update(kw); SPECIAL[paras[0]] = d; claimed.update(paras)


SPECIAL = {}
W = 'white'
special([28], 'stat', img=123, mood='tension', items=[
    dict(value=13, fmt='{:.0f}', label='Months of investigation', at=0.3, color=W, size=100),
    dict(value=36, fmt='{:.0f}', label='Girls identified', at='@thirty-six', color='red', size=100)])
special([17], 'map', mood='calm', chip='HIS PROPERTIES · APPROXIMATE',
        view=[(0, -84.0, 31.0, 44.0), ('end', -80.0, 29.0, 38.0)],
        markers=[dict(lon=-73.97, lat=40.77, label='Manhattan townhouse', at='@townhouse', color='white'),
                 dict(lon=-106.0, lat=35.1, label='Zorro Ranch, New Mexico', at='@ranch', color='white', side='l'),
                 dict(lon=-80.04, lat=26.70, label='Palm Beach', at=0.3, color='amber'),
                 dict(lon=-64.89, lat=18.30, label='Little Saint James', at='@island', color='red')])
special([99, 100], 'bars', img=0, head='What was paid', title='Settlements (US$ millions)', mood='sad',
        rows=[('JPMorgan Chase · victims', 290, '$290M', '@JPMorgan', 'red'),
              ('Epstein estate · US Virgin Islands', 105, '$105M', '@estate', 'amber'),
              ('Deutsche Bank', 75, '$75M', '@Deutsche', 'amber')],
        note='Court settlements, 2022-2023', note_at=2.0)
special([105], 'stat', img=151, mood='tension', items=[
    dict(value=427, fmt='{:.0f}', label='House votes for', at='@four', color=W, size=100),
    dict(value=1, fmt='{:.0f}', label='Against', at='@one', color='red', size=100)])
special([115], 'stat', img=152, mood='tension', items=[
    dict(value=415, fmt='{:.0f}', label='House: override the veto', at='@House', color=W, size=90),
    dict(value=98, fmt='{:.0f}', label='Senate: override', at='@Senate', color='amber', size=90)])
special([116], 'timeline', img=0, head='File 01 · 02', title='Fourteen years', mood='sad', range=(2004.5, 2020),
        events=[('2005', 2005.2, 'First police report', 0.3, W), ('2006', 2006.5, 'Grand jury: one charge', 0.9, 'amber'),
                ('2008', 2008.5, 'The deal · guilty plea', 1.5, 'amber'), ('2018', 2018.9, '"Perversion of Justice"', 2.1, W),
                ('2019', 2019.5, 'Arrested', '@arrest', 'red')])
special([139], 'stat', img=48, mood='dread', items=[
    dict(value=1400, fmt='{:,.0f}', label='Children exploited in Rotherham, 1997-2013', at='@thousand', color='red', size=120)])
special([155, 156], 'map', mood='dread', chip='NOT ALONE · ENGLAND',
        view=[(0, -1.7, 53.0, 7.0), ('end', -1.8, 52.9, 6.0)],
        markers=[dict(lon=-1.36, lat=53.43, label='Rotherham', at=0.2, color='red'),
                 dict(lon=-2.16, lat=53.61, label='Rochdale', at=0.5, color='amber', side='l'),
                 dict(lon=-1.26, lat=51.75, label='Oxford', at='@Oxford', color='amber'),
                 dict(lon=-2.45, lat=52.68, label='Telford', at='@Telford', color='amber', side='l')])
special([167], 'map', mood='calm', chip='KEYS AND ROOMS · HOSPITALS',
        view=[(0, -1.3, 52.6, 6.5), ('end', -1.2, 52.5, 5.5)],
        markers=[dict(lon=-0.80, lat=51.80, label='Stoke Mandeville', at='@Stoke', color='amber'),
                 dict(lon=-1.55, lat=53.80, label='Leeds General Infirmary', at='@Leeds', color='amber', side='l'),
                 dict(lon=-0.78, lat=51.37, label='Broadmoor', at='@Broadmoor', color='red', side='l')])
special([177, 178], 'stat', img=192, mood='dread', items=[
    dict(value=450, fmt='{:.0f}', label='People came forward', at='@Four', color=W, size=100),
    dict(value=214, fmt='{:.0f}', label='Crimes recorded', at='@Two', color='red', size=100)])
special([201], 'map', mood='calm', chip='EAST LANSING · MICHIGAN',
        view=[(0, -85.0, 43.5, 9.0), ('end', -84.48, 42.73, 3.0)],
        markers=[dict(lon=-84.48, lat=42.73, label='Michigan State University', at=0.6, color='red')])
special([229], 'stat', img=87, mood='dread', items=[
    dict(value=265, fmt='{:.0f}', label='Survivors identified', at='@two', color='red', size=120)])
special([233, 234, 235], 'bars', img=92, head='What was paid', title='Nassar settlements (US$ millions)', mood='sad',
        rows=[('Michigan State University', 500, '$500M', '@Michigan', 'red'),
              ('USA Gymnastics and USOPC', 380, '$380M', '@USA', 'amber'),
              ('US Justice Department (FBI)', 138.7, '$138.7M', '@Justice', 'amber')],
        note='Settlements, 2018-2024', note_at=2.0)
special([248], 'stat', img=243, mood='dread', items=[
    dict(value=4000, fmt='{:,.0f}+', label='US priests accused, 1950-2002', at='@four', color='red', size=110)])
special([277], 'stat', img=244, mood='tension', items=[
    dict(value=337, fmt='{:.0f}', label='Arrests', at='@Three', color=W, size=90),
    dict(value=38, fmt='{:.0f}', label='Countries', at='@thirty-eight', color=W, size=90),
    dict(value=23, fmt='{:.0f}', label='Children rescued', at='@twenty', color='green', size=90)])
special([283], 'stat', img=276, mood='dread', items=[
    dict(value=1.8, fmt='{:.1f}M', label='Kidflix users', at='@one', color='red', size=110)])
special([285], 'stat', img=244, mood='tension', items=[
    dict(value=35, fmt='{:.0f}', label='Countries', at='@thirty', color=W, size=90),
    dict(value=79, fmt='{:.0f}', label='Arrests', at='@Seventy', color='amber', size=90),
    dict(value=1400, fmt='{:,.0f}', label='Suspects identified', at='@thousand', color='red', size=90)])
special([307, 308, 309, 310], 'bars', img=0, head='The redacted line', title='Years from the first report', mood='dread',
        rows=[('Epstein · 2005 to 2019', 14, '14 years', 'p307', 'red'),
              ('Rotherham · 2001 to 2014', 13, '13 years', 'p308', 'red'),
              ('Savile · 1958 to 2012', 54, '54 years', 'p309', 'red'),
              ('Nassar · 1997 to 2016', 19, '19 years', 'p310', 'red')],
        note='Each first report is in the public record', note_at='p310')
special([338, 339, 340], 'circles', head='How grooming works', title='Attention · isolation · the secret', mood='dread',
        rings=[('Attention', 'gifts · flattery · "chosen"', 0.4, 1), ('Isolation', 'alone · away from family', '@isolation', 1),
               ('The secret', '"no one will believe you"', '@secret', 1)])

for s in AUTO:
    s = dict(s)
    if s['paras'] and claimed & set(s['paras']):
        first = min(s['paras'])
        for p in s['paras']:
            if p in SPECIAL:
                S.append(SPECIAL.pop(p))
        s['paras'] = [p for p in s['paras'] if p not in claimed]
        if not s['paras']:
            continue
        s.pop('seq', None)
        s['ann'] = [a for a in s.get('ann', []) if not (isinstance(a.get('at'), str) and a['at'].startswith('@')
                    and a['at'][1:].lower() not in TXT(s['paras']).lower())]
    if s['vis'] == 'stat':                      # automatic date-number stats -> a photo with the date as a label
        s = dict(paras=s['paras'], vis='photo', mood=s.get('mood'), chip='',
                 kb=dict(z0=1.05, z1=1.18, c0=(0.5, 0.5), c1=(0.52, 0.47)))
    if s['vis'] == 'quote' and s['lines'][0]['text'] == '"content"':
        s = dict(paras=s['paras'], vis='photo', mood=s.get('mood'), chip='', kb=dict(z0=1.04, z1=1.15))
    if s['vis'] in ('photo', 'quote') and s['paras']:
        n = len(s['seq']) if s.get('seq') else (2 if len(s['paras']) > 1 and s['vis'] == 'photo' else 1)
        imgs = pick(s['paras'], n)
        if imgs:
            s['img'] = imgs[0]
            if s['vis'] == 'photo' and len(imgs) > 1:
                s['seq'] = [(0, imgs[0])] + [(f'f{k / len(imgs):.2f}', i) for k, i in enumerate(imgs[1:], 1)]
            else:
                s.pop('seq', None)
        if s.get('chip') is not None and s['vis'] == 'photo':
            s['chip'] = s.get('chip', '').split(',')[0]
    if s['vis'] == 'title' and s.get('img') == 0 and s is not AUTO[6]:
        s['img'] = 308
    if s['vis'] == 'chapter' and 'WHAT' in s['title'].upper():
        s['num'] = 'After the files'
    if s['vis'] == 'chapter' and 'CASE STATUS' in s['title'].upper():
        s['num'] = 'Today'
    if s['vis'] == 'breath':
        s['shots'] = [dict(sh, clip=35, start=sh.get('start', 0) + 2) if sh.get('clip') == 14 else (dict(sh, clip=250) if sh.get('clip') == 66 else sh) for sh in s['shots']]
    S.append(s)
for p, d in sorted(SPECIAL.items()):
    raise SystemExit(f'special at p{p} not placed')

S[[i for i, s in enumerate(S) if s['vis'] == 'title'][0]]['img'] = 23
S[0]['img'] = 23; S[0]['seq'] = [(0, 23), ('f0.50', 32)]
with open(os.path.join(HERE, 'scenes.py'), 'w') as f:
    f.write('"""Scene plan, written by build_scenes.py from scenes_auto.py. Edit build_scenes.py, not this."""\n\nS = [\n')
    for s in S:
        f.write('    ' + repr(s) + ',\n')
    f.write(']\n')
print(len(S), 'scenes;', 'images used:', len(use), 'most:', use.most_common(8))
