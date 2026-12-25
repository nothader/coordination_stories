"""Builds scenes.py from the automatic plan (scenes_auto.py) for "5 Places People Keep Vanishing From".
Real places for each chapter (free-licence Commons photos), snow / desert / road b-roll for the pauses, and the
case on paper: maps of each place, the growing evidence board, stats, a timeline per place.
Rules: no photos of the missing (none is free-licensed); Hale Boggs / Lindy Boggs public-domain portraits only
where the narration names them; stock footage is labelled and never presented as the case; legal status exact
(Gaudette and Fowler NEVER CHARGED; Legebokoff and Arp CONVICTED).
Special scenes are keyed by the opening words of their paragraph, so they survive script edits.
Re-run after `make.py plan vanishing-places --force` (copy scenes.py to scenes_auto.py first)."""
import json, re, os, subprocess
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ix = json.load(open(os.path.join(HERE, 'build/tts/index.json')))
ns = {}; exec(open(os.path.join(HERE, 'scenes_auto.py')).read(), ns); AUTO = ns['S']
have = {int(k) for k, v in json.load(open(os.path.join(HERE, 'assets/images.json'))).items()
        if os.path.exists(os.path.join(HERE, v['file']))}
CJ = json.load(open(os.path.join(HERE, 'assets/clips.json')))
clips = {int(k) for k, v in CJ.items() if os.path.exists(os.path.join(HERE, v['file']))}
CDUR = {c: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                 os.path.join(HERE, CJ[str(c)]['file'])], capture_output=True, text=True).stdout or 0)
        for c in clips}
fit = lambda c, st: max(0.0, min(float(st or 0), CDUR.get(c, 0) - 5.0))
TXT = lambda ps: ' '.join(ix[p].get('text', '') for p in ps)
W = 'white'


def P(prefix):
    """Index of the paragraph that starts with these words."""
    hits = [i for i, e in enumerate(ix) if (e.get('text') or '').strip().startswith(prefix)]
    if len(hits) != 1:
        raise SystemExit(f'paragraph {prefix!r}: {len(hits)} matches')
    return hits[0]


def PS(*prefixes):
    return [P(x) for x in prefixes]


PORTRAIT = {918, 919, 920}       # Hale and Lindy Boggs: only where they are named
# --- images -------------------------------------------------------------------------------------------------------
VT = [900, 901, 902, 904, 0, 903, 905, 906]
AZ = [907, 908, 909, 910, 911, 912, 913, 914, 915, 916, 917, 10]
AK = [923, 924, 925, 926, 927]
SM = [928, 929, 930, 931, 932, 933, 934, 935, 936]
HW = [937, 938, 939, 940, 941, 942, 943, 944, 945, 946]
KW = [
    (r'Dewey House|Bennington College|college|dining hall|dormitory', [906]),
    (r'Long Trail|trail shelter|Harbour Road|Route 9', [0, 904]),
    (r'Woodford', [905]),
    (r'town dump|town|Bennington', [903, 900, 901, 902]),
    (r'Glastenbury|Somerset|ghost town|forest|woods', [904, 902, 901]),
    (r'Waltz|deathbed|Phoenix', [10, 915]),
    (r"Weaver's Needle|rock tower", [907, 908, 910]),
    (r'Superstition|desert|heat|crevice|cliff|trailhead', AZ),
    (r'Cessna|plane|aircraft|took off|beacon', [921, 922]),
    (r'glacier|mountains|clouds|sea|Anchorage|Juneau', AK),
    (r'Andrews Bald|Clingmans|meadow', [928, 929, 930, 931]),
    (r'thick|forest|creek|ravine|slope', [936, 933, 932]),
    (r'Smoky|park|ridge', SM),
    (r'Prince Rupert', [941, 942]),
    (r'Prince George', [940]),
    (r'Terrace|Skeena', [943, 939, 937, 938]),
    (r'Highway 16|road|highway|hitchhik', [937, 945, 946, 938]),
]
CH = {'COLD': [902, 904, 926, 908, 932, 937], 'BENNINGTON': VT, 'SUPERSTITION': AZ, 'ALASKA': AK + [921],
      'SMOKY': SM, 'HIGHWAY': HW, 'SHARE': [902, 908, 926, 932, 946, 944]}
EXTRA = []
# --- footage: (regex, [clip ids], chip, chapters or None) ----------------------------------------------------------
SNOW = 'VERMONT-STYLE WINTER WOODS · STOCK FOOTAGE'
CKW = [
    (r'snow|cold|winter|December|darkness|dark', [99, 103, 106, 110], 'WINTER WOODS · STOCK FOOTAGE', {'BENNINGTON', 'COLD'}),
    (r'bus|depot', [147], 'ARCHIVE FILM · 1951 · ILLUSTRATIVE', {'BENNINGTON'}),
    (r'walk|trail|hik', [21], 'A TRAIL · STOCK FOOTAGE · ILLUSTRATIVE', {'BENNINGTON', 'SMOKY', 'COLD'}),
    (r'rock|terrain|treacherous', [13], 'VOLCANIC ROCK · STOCK FOOTAGE', {'SUPERSTITION'}),
    (r'glacier|snow|mountains|clouds', [75], 'DENALI · NPS FOOTAGE · ILLUSTRATIVE', {'ALASKA'}),
    (r'drove|hitchhik|road|night|cars', [140], 'A HIGHWAY AT NIGHT · STOCK FOOTAGE', {'HIGHWAY'}),
    (r'bus', [74], 'A BUS IN THE NORTH · STOCK FOOTAGE · ILLUSTRATIVE', {'HIGHWAY', 'SHARE'}),
]
use = Counter(); cuse = Counter()


def chapkey(p):
    c = (ix[p].get('chapter_name', '') or '').upper()
    for k in CH:
        if k in c:
            return k
    return 'COLD'


PGAP, TAIL = 1.05, 1.4


def pick(ps, n):
    t = TXT(ps); out = []; ck = chapkey(ps[0]); pool0 = CH[ck]
    hits = sorted(((m.start(), e[1]) for e in KW for m in [re.search(e[0], t)] if m), key=lambda x: x[0])
    for _, imgs in hits:
        c = [i for i in imgs if i in have and i not in out and use[i] < 6 and (i in pool0 or ck == 'COLD')]
        if c:
            out.append(min(c, key=lambda i: (use[i], imgs.index(i))))
        if len(out) >= n:
            break
    pool = [i for i in pool0 if i in have and i not in out]
    while len(out) < n and pool:
        b = min(pool, key=lambda i: use[i]); out.append(b); pool.remove(b)
    for i in out:
        use[i] += 1
    return out


def footage(ps):
    t = TXT(ps); ck = chapkey(ps[0])
    for rx, ids, chip, chs in CKW:
        if chs and ck not in chs:
            continue
        if re.search(rx, t):
            c = [i for i in ids if i in clips and cuse[i] < 2]
            if c:
                i = min(c, key=lambda i: cuse[i]); cuse[i] += 1
                return i, chip
    return None, None


SPECIAL = {}
claimed = set()


def special(paras, vis, **kw):
    paras = [P(x) if isinstance(x, str) else x for x in paras]
    d = dict(paras=list(paras), vis=vis, _sp=True); d.update(kw); SPECIAL[paras[0]] = d; claimed.update(paras)


# places (lon, lat)
BEN = (-73.197, 42.878); GLAS = (-73.087, 42.977); WOOD = (-73.09, 42.887); SOM = (-72.94, 42.98)
PHX = (-112.07, 33.45); NEEDLE = (-111.37, 33.43); APJ = (-111.55, 33.415)
ANC = (-149.9, 61.22); JNU = (-134.42, 58.30); FAI = (-147.72, 64.84)
SPENCE = (-83.73, 35.565); ANDREWS = (-83.494, 35.539); DEEP = (-83.43, 35.46); KNOX = (-83.92, 35.96)
PG = (-122.75, 53.92); VAN = (-124.0, 54.01); BURNS = (-125.76, 54.23); SMI = (-127.17, 54.78)
TER = (-128.6, 54.52); PR = (-130.32, 54.31)
FIVE = [(BEN, 'Bennington, Vermont'), (NEEDLE, 'Superstition Mountains, Arizona'), (ANC, 'Alaska'),
        (SPENCE, 'Great Smoky Mountains'), (PG, 'Highway 16, British Columbia')]

# ---- cold open: the strangest detail first, no date card --------------------------------------------------------
special(['December 1st, 1946.'], 'clip', clip=99, start=0.0, speed=0.75, loop=True, chip=SNOW, mood='tension',
        kb=dict(z0=1.0, z1=1.1),
        ann=[dict(type='label', xy=(0.06, 0.78), text='18 · a red parka', at='@red', color='red', size=44),
             dict(type='label', xy=(0.06, 0.86), text='Asked how far the trail goes', at='@asks', color='white', size=32)],
        amb='wind')
special(['Nobody ever sees her again.'], 'stat', img=933, mood='dread', items=[
    dict(value=0, fmt='{:.0f}', label='Traces ever found', at='@trace', color='red', size=130)])
special(['She is not the only one.'], 'map', mood='tension', chip='FIVE PLACES · NORTH AMERICA',
        view=[(0, -111.5, 48.0, 100.0), ('end', -111.0, 47.5, 94.0)],
        markers=[dict(lon=ll[0], lat=ll[1], label=n, at=f'f{0.12 + k * 0.16:.2f}', color='red' if k == 4 else 'white',
                      side='l' if k in (0, 3) else 'r') for k, (ll, n) in enumerate(FIVE)])

# ---- place one ----------------------------------------------------------------------------------------------------
special(['She took no bag.'], 'stat', img=906, mood='calm', items=[
    dict(value=8.26, fmt='${:.2f}', label='Left in her room', at='@eight', color=W, size=110),
    dict(value=10, fmt='${:.0f}', label='Uncashed cheque', at='@cheque', color='amber', size=90)])
special(['A local contractor gave her a lift'], 'map', mood='tension', chip='BENNINGTON · ROUTES APPROXIMATE',
        view=[(0, -73.13, 42.92, 0.45), ('end', -73.12, 42.93, 0.32)],
        markers=[dict(lon=BEN[0], lat=BEN[1], label='Bennington College', at=0.3, color='white', side='l'),
                 dict(lon=-73.11, lat=42.88, label='Long Trail · Route 9', at='@Long', color='amber')],
        routes=[dict(pts=[BEN, (-73.15, 42.885), (-73.11, 42.88)], color='amber', at='@lift', until='@Long', car=True,
                     label='The lift east (approx.)', dash=(12, 8))])
special(['They searched for weeks.'], 'map', mood='tension', chip='THE SEARCH · AREA APPROXIMATE',
        view=[(0, -73.12, 42.93, 0.32), ('end', -73.1, 42.95, 0.28)],
        markers=[dict(lon=-73.11, lat=42.88, label='Long Trail', at=0.2, color='white'),
                 dict(lon=GLAS[0], lat=GLAS[1], label='Glastenbury Mountain', at='@Glastenbury', color='red', side='l')],
        routes=[dict(pts=[(-73.11, 42.88), (-73.10, 42.92), GLAS], color='white', at=0.6, until='end-1', walk=True,
                     label='Long Trail, 10 miles north', dash=(10, 8))],
        areas=[dict(pts=[(-73.16, 42.87), (-73.05, 42.87), (-73.04, 43.0), (-73.14, 43.0)], color='amber', at='@ground',
                    label='SEARCHED')])
special(['Her father offered a reward.'], 'stat', img=903, mood='sad', items=[
    dict(value=5000, fmt='${:,.0f}', label='Reward', at='@five', color='amber', size=120)])
special(['The local sheriffs were criticised'], 'stat', img=903, mood='hope', items=[
    dict(value=7, fmt='{:.0f}', label='Months to create a state police force', at='@seven', color=W, size=120)])
special(['Investigators did have one man', 'Later he said it was idle talk.'], 'board', head='Paula Welden · 1946',
        title='The man they kept coming back to', mood='tension',
        items=[dict(tag='FRED GAUDETTE', text='Lived on Harbour Road · lied to police', note='Reportedly said he knew where she was',
                    stamp='NEVER CHARGED', stamp_at='@never', stamp_color='white'),
               dict(tag='1968 REMAINS', text='Found elsewhere in Vermont', stamp='NOT HERS', stamp_at='@hers', stamp_color='green')])
special(['Five people in five years'], 'timeline', img=904, head='Bennington · 1945–1950', title='Five people in five years',
        mood='dread', range=(1945.4, 1951.6),
        events=[('1945', 1945.9, 'Middie Rivers, 74', 0.2, W), ('1946', 1946.92, 'Paula Welden, 18', 0.6, 'red'),
                ('1949', 1949.92, 'James Tedford, 68', 1.0, W), ('1950', 1950.8, 'A boy, 8', 1.4, W),
                ('1950', 1950.87, 'Frieda Langer, 53 · found 1951', 1.8, 'amber')])
special(['At the centre of it all is Glastenbury Mountain.'], 'map', mood='dread', chip='THE "BENNINGTON TRIANGLE" · A MODERN NAME',
        view=[(0, -73.06, 42.93, 0.4), ('end', -73.05, 42.94, 0.34)],
        markers=[dict(lon=BEN[0], lat=BEN[1], label='Bennington', at=0.2, color='white', side='l'),
                 dict(lon=GLAS[0], lat=GLAS[1], label='Glastenbury', at='@Glastenbury', color='red'),
                 dict(lon=WOOD[0], lat=WOOD[1], label='Woodford', at=0.5, color='white'),
                 dict(lon=SOM[0], lat=SOM[1], label='Somerset', at='@Somerset', color='red')],
        areas=[dict(pts=[BEN, GLAS, SOM], color='red', at='@Triangle', label='"THE TRIANGLE"')])


def board(n, at_last='@board'):
    cards = [dict(tag='BENNINGTON, VERMONT', text='Five people · 1945–1950', note='Woods · cold · minutes alone'),
             dict(tag='SUPERSTITION MOUNTAINS', text='A legend that sends people in', note='Terrain · heat'),
             dict(tag='ALASKA', text='Four men · one plane · 39 days', note='Never found'),
             dict(tag='GREAT SMOKY MOUNTAINS', text='Three people · gone in minutes', note='Dense forest · steep ground'),
             dict(tag='HIGHWAY 16', text='Women and girls · since about 1969', note='Many taken')]
    return [dict(c, stamp='NEW', stamp_at=at_last, stamp_color='red') if k == n - 1 else c for k, c in enumerate(cards[:n])]


special(['So we pin the first card'], 'board', head='The board', title='Place one', question='WHERE DID THEY GO?',
        mood='dread', items=board(1, '@pin'))

# ---- place two ----------------------------------------------------------------------------------------------------
special(['East of Phoenix'], 'map', mood='tension', chip='SUPERSTITION WILDERNESS · ARIZONA',
        view=[(0, -111.75, 33.45, 1.2), ('end', -111.45, 33.45, 0.7)],
        markers=[dict(lon=PHX[0], lat=PHX[1], label='Phoenix', at=0.2, color='white', side='l'),
                 dict(lon=NEEDLE[0], lat=NEEDLE[1], label="Weaver's Needle", at='@Superstition', color='red')],
        areas=[dict(pts=[(-111.5, 33.36), (-111.1, 33.36), (-111.05, 33.6), (-111.45, 33.62)], color='amber',
                    at='@Wilderness', label='~160,000 ACRES')])
special(['In the eighteen-eighties, a German miner'], 'photo', img=10, kb=dict(z0=1.04, z1=1.14),
        chip='JACOB WALTZ\'S GRAVE · PIONEER CEMETERY, PHOENIX', mood='calm',
        ann=[dict(type='label', xy=(0.06, 0.82), text='Died October 1891', at='@died', color='white', size=34)])
special(['When Waltz died'], 'stat', img=915, mood='calm', items=[
    dict(value=7, fmt='${:.0f}', label='Price of a map to the mine', at='@seven', color='amber', size=120)])
special(['Nobody has ever proved that mine exists.'], 'stat', img=913, mood='tension', items=[
    dict(value=62, fmt='{:.0f}', label='Versions of the story', at='@sixty', color=W, size=120)])
special(['In December 1931, a newspaper'], 'photo', img=911, kb=dict(z0=1.05, z1=1.15), chip='SUPERSTITION MOUNTAINS',
        mood='dread', ann=[dict(type='label', xy=(0.06, 0.82), text='December 1931 · a skull', at='@skull', color='red', size=40)])
special(['The skull had two holes in it.', 'In January 1932'], 'board', head='Adolph Ruth · 1931', title='What was found',
        question='WHO TOOK THE MAP?', mood='dread',
        items=[dict(tag='THE SKULL', text='Two holes', note='"Shotgun or high-powered rifle" (Hrdlička)'),
               dict(tag='HIS PISTOL', text='Found with his remains', stamp='NOT FIRED', stamp_at='@fired', stamp_color='amber'),
               dict(tag='HIS MAP', text='Never recovered', stamp='GONE', stamp_at='end-2', stamp_color='red')],
        sfx=[('@holes', 'hit', 0.4)])
special(['"Veni, vidi, vici."', 'I came, I saw, I conquered.'], 'quote', img=909, mood='dread',
        lines=[dict(text="ADOLPH RUTH'S CHEQUEBOOK · 1931", at=0.2, size=38, color='dim'),
               dict(text='"Veni, vidi, vici."', at=0.5, size=96, weight='Bold', color='amber'),
               dict(text='I came, I saw, I conquered.', at='@came', size=44, color='white')],
        attrib='As reported at the time', attrib_at='end-2')
special(['Arizona authorities never held'], 'board', head='Adolph Ruth · 1932', title='The official answer', mood='tension',
        items=[dict(tag='AUTHORITIES', text='Thirst or heart disease', stamp='NO INQUEST', stamp_at='@inquest', stamp_color='white'),
               dict(tag='HIS FAMILY', text='Killed for the map', note='Never proven')])
special(['Ruth was the beginning'], 'photo', img=907, kb=dict(z0=1.04, z1=1.16, c0=(0.5, 0.5), c1=(0.78, 0.3)),
        chip="WEAVER'S NEEDLE · SUPERSTITION WILDERNESS", mood='dread',
        ann=[dict(type='label', xy=(0.06, 0.74), text='1949 · James Kidd · never found', at='@Kidd', color='white', size=32),
             dict(type='label', xy=(0.06, 0.81), text='1961 · Walter Mowry · "shot by persons unknown"', at='@Mowry', color='red', size=32)])
special(['In 2009, a thirty-five-year-old'], 'timeline', img=912, head='The Superstitions · since 2009', title='It has not stopped',
        mood='dread', range=(2008.6, 2021.2),
        events=[('2009', 2009.5, 'Jesse Capen goes in', 0.3, W), ('2010', 2010.53, 'Three Utah men go in', 1.0, 'red'),
                ('2011', 2011.05, 'Utah men found', 1.6, 'amber'), ('2012', 2012.9, 'Capen found', 2.2, 'amber'),
                ('2020', 2020.6, 'Khayman Welch · missing', 2.8, 'red')])
special(['So our second card goes on the board.'], 'board', head='The board', title='Place two', question='WHERE DID THEY GO?',
        mood='dread', items=board(2, '@second'))

# ---- place three ---------------------------------------------------------------------------------------------------
special(['Alaska is bigger than Texas'], 'stat', img=924, mood='tension', items=[
    dict(value=1, fmt='#{:.0f}', label='US state for missing-person reports per person', at='@highest', color='red', size=130)])
special(['On October 16th, 1972'], 'map', mood='dread', chip='16 OCTOBER 1972 · ROUTE APPROXIMATE',
        view=[(0, -143.0, 60.5, 12.0), ('end', -141.0, 60.0, 10.5)],
        markers=[dict(lon=ANC[0], lat=ANC[1], label='Anchorage · took off', at=0.3, color='white', side='l'),
                 dict(lon=JNU[0], lat=JNU[1], label='Juneau · never arrived', at='@Juneau', color='red')],
        routes=[dict(pts=[ANC, (-148.7, 60.8), (-145.0, 60.3), (-139.5, 59.4), JNU], color='red', at=0.8, until='end-1',
                     plane=True, dash=(12, 8), label='Planned route (approx.)')])
special(['There were four men on board.'], 'photo', img=922, kb=dict(z0=1.03, z1=1.1),
        chip='A CESSNA 310 · SAME TYPE · NOT THE LOST AIRCRAFT', mood='dread',
        ann=[dict(type='label', xy=(0.06, 0.70), text='Don Jonz · pilot', at='@Jonz', color='white', size=30),
             dict(type='label', xy=(0.06, 0.76), text='Russell Brown · aide', at='@Brown', color='white', size=30),
             dict(type='label', xy=(0.06, 0.82), text='Rep. Nick Begich · Alaska', at='@Begich', color='white', size=30),
             dict(type='label', xy=(0.06, 0.88), text='Rep. Hale Boggs · House Majority Leader', at='@Boggs', color='amber', size=30)])
special(['Boggs was one of the most powerful'], 'photo', img=919, kb=dict(z0=1.03, z1=1.12, c0=(0.5, 0.35), c1=(0.5, 0.3)),
        chip='HALE BOGGS · 1971 · LIBRARY OF CONGRESS', mood='dread',
        ann=[dict(type='label', xy=(0.06, 0.82), text='Warren Commission member', at='@Warren', color='white', size=34)])
special(['They searched for 39 days.'], 'stat', clip=75, mood='dread', items=[
    dict(value=39, fmt='{:.0f}', label='Days of searching', at=0.3, color=W, size=130)])
special(['They found nothing.'], 'stat', img=925, mood='dread', items=[
    dict(value=0, fmt='{:.0f}', label='Pieces of the aircraft ever found', at='@single', color='red', size=130)])
special(['Federal investigators later found'], 'board', head='NTSB · 1973', title='The beacon', mood='dread',
        items=[dict(tag='THE PILOT\'S PORTABLE BEACON', text='Found in another aircraft · Fairbanks', stamp='NOT ON BOARD',
                    stamp_at='@Fairbanks', stamp_color='red'),
               dict(tag='SIGNALS', text='None ever heard from the plane')])
special(['By then, Alaskan voters'], 'stat', img=927, mood='sad', items=[
    dict(value=56, fmt='{:.0f}%+', label='Begich\'s vote · missing for three weeks', at='@fifty', color='amber', size=120)])
special(["Hale Boggs's wife, Lindy"], 'photo', img=920, kb=dict(z0=1.02, z1=1.08, c0=(0.5, 0.2), c1=(0.5, 0.24)), chip='LINDY BOGGS · U.S. HOUSE PORTRAIT', mood='sad',
        ann=[dict(type='label', xy=(0.06, 0.82), text='Held the seat 18 years', at='@eighteen', color='white', size=34)])
special(['So the third card goes up.'], 'board', head='The board', title='Place three', question='WHERE DID THEY GO?',
        mood='dread', items=board(3, '@third'))

# ---- place four ----------------------------------------------------------------------------------------------------
special(['Great Smoky Mountains National Park sits'], 'stat', img=934, mood='tension', items=[
    dict(value=11.5, fmt='{:.1f} million', label='Visitors in 2025', at='@eleven', color=W, size=110)])
special(['On June 14th, 1969'], 'map', mood='dread', chip='GREAT SMOKY MOUNTAINS · LOCATIONS APPROXIMATE',
        view=[(0, -83.65, 35.6, 0.75), ('end', -83.58, 35.56, 0.6)],
        markers=[dict(lon=SPENCE[0], lat=SPENCE[1], label='Spence Field · 1969', at='@Spence', color='red', side='l'),
                 dict(lon=ANDREWS[0], lat=ANDREWS[1], label='Andrews Bald · 1976', at=0.6, color='white'),
                 dict(lon=DEEP[0], lat=DEEP[1], label='Deep Creek · 1981', at=0.8, color='white')],
        places=[(-83.5, 35.75, 'TENNESSEE', 0.3, 22), (-83.45, 35.42, 'NORTH CAROLINA', 0.3, 22)])
special(['His father waited about five minutes.'], 'clock', time='16:35', label='Spence Field · about five minutes', mood='dread',
        show_sec=False, sfx=[(0.2, 'tick', 0.5)])
special(['Over the next two weeks'], 'stat', img=930, mood='dread', items=[
    dict(value=1400, fmt='{:,.0f}', label='Searchers, at most', at='@fourteen', color=W, size=110),
    dict(value=56, fmt='{:.0f} sq mi', label='Searched', at='@fifty', color='amber', size=100)])
special(['They hiked from the Clingmans Dome area'], 'photo', img=928, kb=dict(z0=1.04, z1=1.14), chip='ANDREWS BALD',
        mood='dread', ann=[dict(type='label', xy=(0.06, 0.82), text='8 October 1976 · Trenny Gibson, 16', at='@Trenny', color='red', size=36)])
special(['And five years after that'], 'photo', img=933, kb=dict(z0=1.04, z1=1.14), chip='SMOKY MOUNTAIN WOODLAND · ILLUSTRATIVE',
        mood='dread', ann=[dict(type='label', xy=(0.06, 0.82), text='25 September 1981 · Polly Melton, 58', at='@Polly', color='red', size=36)])
special(['A clearing. A school trip.'], 'board', head='Great Smoky Mountains', title='Gone in minutes', mood='dread',
        items=[dict(tag='DENNIS MARTIN · 6', text='Spence Field · 1969', stamp='STILL MISSING', stamp_at='@clearing', stamp_color='red'),
               dict(tag='TRENNY GIBSON · 16', text='Andrews Bald · 1976', stamp='STILL MISSING', stamp_at='@school', stamp_color='red'),
               dict(tag='POLLY MELTON · 58', text='Deep Creek · 1981', stamp='STILL MISSING', stamp_at='@walk', stamp_color='red')])
special(['The fourth card goes on the board.'], 'board', head='The board', title='Place four', question='WHERE DID THEY GO?',
        mood='dread', items=board(4, '@fourth'))

# ---- place five ----------------------------------------------------------------------------------------------------
special(['Highway 16 runs'], 'map', mood='dread', chip='HIGHWAY 16 · PRINCE GEORGE TO PRINCE RUPERT',
        view=[(0, -126.5, 54.3, 7.5), ('end', -126.5, 54.4, 6.8)],
        markers=[dict(lon=PG[0], lat=PG[1], label='Prince George', at=0.3, color='white'),
                 dict(lon=SMI[0], lat=SMI[1], label='Smithers', at=0.6, color='white'),
                 dict(lon=TER[0], lat=TER[1], label='Terrace', at=0.7, color='white', side='l'),
                 dict(lon=PR[0], lat=PR[1], label='Prince Rupert', at='@Rupert', color='white', side='l')],
        routes=[dict(pts=[PG, VAN, BURNS, SMI, TER, PR], color='red', at='@runs', until='end-1', car=True,
                     label='719 km')])
special(['Since around 1969'], 'photo', img=943, kb=dict(z0=1.04, z1=1.14), chip='TERRACE, BRITISH COLUMBIA', mood='dread',
        ann=[dict(type='label', xy=(0.06, 0.82), text='1998 · "The Highway of Tears"', at='@Tears', color='red', size=40)])
special(['The national police, the RCMP'], 'stat', img=937, mood='dread', items=[
    dict(value=18, fmt='~{:.0f}', label='Cases on the RCMP E-Pana list', at='@eighteen', color=W, size=110)])
special(['Indigenous organisations say'], 'stat', img=944, mood='sad', items=[
    dict(value=40, fmt='{:.0f}+', label='Missing and murdered · Indigenous groups\' count', at='@forty', color='red', size=110)])
special(['In 2010, Cynthia Maas', 'In 1993, Therese Umphrey'], 'board', head='Highway of Tears', title='Some cases solved',
        mood='tension',
        items=[dict(tag='CODY LEGEBOKOFF', text='Cynthia Maas · Natasha Montgomery · 2010', stamp='CONVICTED',
                    stamp_at='@convicted', stamp_color='red'),
               dict(tag='BRIAN ARP', text='Therese Umphrey · 1993', stamp='CONVICTED', stamp_at='@Arp', stamp_color='red')])
special(['On September 25th, 2012'], 'document', mood='dread', img=940,
        doc='RCMP · Project E-Pana · news conference, 25 September 2012',
        doc_title='Colleen MacMillen, 16 · murdered 1974',
        text=['DNA found on her body has been linked to {{Bobby Jack Fowler}}, an American drifter.',
              'Police said he worked for a roofing company in Prince George in {{1974}}.'],
        highlight_at=['@linked', '@linked+2'], source='RCMP announcement as reported (CBC, 2012)', type_dur=2.0,
        sfx=[(0.5, 'type', 0.25)])
special(['But Bobby Jack Fowler was never charged'], 'board', head='Bobby Jack Fowler', title='Named, never tried', mood='dread',
        items=[dict(tag='COLLEEN MACMILLEN · 1974', text='Linked by DNA · RCMP, 2012', stamp='NEVER CHARGED', stamp_at='@never', stamp_color='white'),
               dict(tag='TWO MORE CASES', text='Named a suspect', stamp='NEVER CHARGED', stamp_at='@never', stamp_color='white'),
               dict(tag='FOWLER', text='Died in an Oregon prison, 2006', note='Cannot explain the later cases, experts say')])
special(['So here, at last, the question has an answer.'], 'clip', clip=140, start=2.0, speed=0.8, loop=True,
        chip='A HIGHWAY AT NIGHT · STOCK FOOTAGE', mood='dread',
        ann=[dict(type='label', xy=(0.06, 0.84), text='Where did they go?', at='@Where', color='red', size=44)])

# ---- what the open cases share -------------------------------------------------------------------------------------
special(['Bennington. The Superstitions. Alaska.'], 'board', head='The board', title='Five places', question='WHERE DID THEY GO?',
        mood='sad', items=board(5, '@Highway'))
special(['There is no curse here'], 'map', mood='sad', chip='FIVE PLACES · NORTH AMERICA',
        view=[(0, -111.0, 47.5, 94.0), ('end', -111.5, 48.0, 100.0)],
        markers=[dict(lon=ll[0], lat=ll[1], label=n, at=0.2, color='white', side='l' if k in (0, 3) else 'r')
                 for k, (ll, n) in enumerate(FIVE)])
special(['And in 2006, more than five hundred'], 'stat', img=940, mood='hope', items=[
    dict(value=500, fmt='{:.0f}+', label='People at the 2006 symposium', at='@five', color=W, size=100),
    dict(value=33, fmt='{:.0f}', label='Recommendations', at='@thirty', color='amber', size=100)])
special(['It took ten more years.'], 'clip', clip=74, start=4.0, speed=0.9, loop=True,
        chip='A BUS IN THE NORTH · STOCK FOOTAGE · ILLUSTRATIVE', mood='hope',
        ann=[dict(type='label', xy=(0.06, 0.78), text='2016 · funding agreed', at='@2016', color='white', size=34),
             dict(type='label', xy=(0.06, 0.85), text='2017 · a bus on Highway 16', at='@2017', color='amber', size=40)])
special(['Paula Welden has been missing for eighty years'], 'board', head='December 2026', title='Still missing', mood='sad',
        items=[dict(tag='PAULA WELDEN', text='Vermont · 1946', stamp='80 YEARS', stamp_at='@eighty', stamp_color='red'),
               dict(tag='DENNIS MARTIN · TRENNY GIBSON · POLLY MELTON', text='Great Smoky Mountains', stamp='STILL MISSING',
                    stamp_at='@still', stamp_color='red'),
               dict(tag='BOGGS · BEGICH · BROWN · JONZ', text='Alaska · 1972', stamp='NEVER FOUND', stamp_at='@Boggs', stamp_color='red'),
               dict(tag='HIGHWAY 16', text='Families still waiting', stamp='OPEN', stamp_at='@families', stamp_color='white')])


# -------------------------------------------------------------------------------------------------------------------
def split(s):
    if not (s['paras'] and claimed & set(s['paras'])):
        return [s]
    out, run = [], []

    def flush():
        if run:
            r = dict(s, paras=list(run)); r.pop('seq', None)
            r['ann'] = [a for a in r.get('ann', []) if not (isinstance(a.get('at'), str) and a['at'].startswith('@')
                        and a['at'][1:].lower() not in TXT(run).lower())]
            out.append(r); run.clear()
    for p in s['paras']:
        if p in SPECIAL:
            flush(); out.append(SPECIAL.pop(p))
        elif p not in claimed:
            run.append(p)
    flush()
    return out


S = []
for s0 in AUTO:
    for s in split(dict(s0)):
        if s.pop('_sp', False):
            s.setdefault('pgap', PGAP); s.setdefault('tail', TAIL)
            if s.get('clip') == 140:
                s['dark'] = 1.9
            if s.get('clip') is not None:
                s['start'] = fit(s['clip'], s.get('start', 0))
            S.append(s); continue
        if s['vis'] == 'stat':                   # automatic date-number stats -> pictures
            s = dict(paras=s['paras'], vis='photo', mood=s.get('mood'), chip='',
                     kb=dict(z0=1.05, z1=1.18, c0=(0.5, 0.5), c1=(0.52, 0.47)))
        if s['vis'] in ('photo', 'clip') and s['paras']:
            cid, chip = footage(s['paras'])
            if cid is not None and (cuse[cid] <= 3 or s['vis'] == 'clip'):
                s = dict(paras=s['paras'], vis='clip', clip=cid, start=float(cuse[cid] * 4 % 12), speed=0.85, loop=True,
                         mood=s.get('mood'), chip=chip, kb=dict(z0=1.0, z1=1.08), ann=s.get('ann', []))
            else:
                n = len(s['seq']) if s.get('seq') else (2 if len(s['paras']) > 1 else 1)
                imgs = pick(s['paras'], n)
                s = dict(s, vis='photo'); s.pop('clip', None); s.pop('start', None)
                if imgs:
                    s['img'] = imgs[0]
                    if len(imgs) > 1:
                        s['seq'] = [(0, imgs[0])] + [(f'f{k / len(imgs):.2f}', i) for k, i in enumerate(imgs[1:], 1)]
                    else:
                        s.pop('seq', None)
                s['chip'] = ''
        if s.get('img') is not None and (s['img'] in PORTRAIT or s['img'] not in have):
            s['img'] = pick(s['paras'] or [0], 1)[0]
        if s.get('seq'):
            s['seq'] = [(t, i) for t, i in s['seq'] if i not in PORTRAIT and i in have] or [(0, s['img'])]
        if s['vis'] == 'quote' and s.get('img') is not None:
            s['img'] = pick(s['paras'] or [0], 1)[0]
        if s['vis'] == 'title':
            s['img'] = 926
        if s['vis'] == 'breath':
            ok = [99, 103, 106, 110, 75, 13, 21]
            s['shots'] = [dict(sh, clip=ok[(k + len(S)) % len(ok)]) if sh.get('clip') is not None and sh['clip'] not in ok else sh
                          for k, sh in enumerate(s['shots'])]
            s['shots'] = [sh if sh.get('clip') is not None or (sh.get('img') in have and sh.get('img') not in PORTRAIT)
                          else dict(img=CH[chapkey(s['paras'][0] if s['paras'] else 0)][len(S) % 5])
                          for sh in s['shots']]
        if s.get('clip') is not None:
            s['start'] = fit(s['clip'], s.get('start', 0))
        for sh in s.get('shots') or []:
            if sh.get('clip') is not None:
                sh['start'] = fit(sh['clip'], sh.get('start', 0))
        if s.get('clip') == 140:
            s['dark'] = 1.9
        s.setdefault('pgap', PGAP); s.setdefault('tail', TAIL)
        S.append(s)
for p, d in sorted(SPECIAL.items()):
    raise SystemExit(f'special at p{p} not placed')

with open(os.path.join(HERE, 'scenes.py'), 'w') as f:
    f.write('"""Scene plan, written by build_scenes.py from scenes_auto.py. Edit build_scenes.py, not this."""\n\nS = [\n')
    for s in S:
        f.write('    ' + repr(s) + ',\n')
    f.write(']\n')
print(len(S), 'scenes;', 'images used:', len(use), use.most_common(8), '| clips:', dict(cuse))
