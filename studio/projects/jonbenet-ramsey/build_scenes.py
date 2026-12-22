"""Builds scenes.py from the automatic plan (scenes_auto.py): real places matched to what each paragraph names,
archive / b-roll footage for night, snow, Christmas and the lab, and the case on paper (the note, the letter, the
grand jury vote, the boards, a schematic cross-section of the house, maps and timelines).
Rules: no photo of JonBenét or her family (none is free-licensed); nobody is shown as guilty; every board stamp
states the legal record (NEVER CHARGED). Stock and archive footage is labelled and never presented as the case.
Re-run after `make.py plan jonbenet-ramsey` (copy scenes.py to scenes_auto.py first)."""
import json, re, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ix = json.load(open(os.path.join(HERE, 'build/tts/index.json')))
ns = {}; exec(open(os.path.join(HERE, 'scenes_auto.py')).read(), ns); AUTO = ns['S']
have = {int(k) for k, v in json.load(open(os.path.join(HERE, 'assets/images.json'))).items()
        if os.path.exists(os.path.join(HERE, v['file']))}
clips = {int(k) for k, v in json.load(open(os.path.join(HERE, 'assets/clips.json'))).items()
         if os.path.exists(os.path.join(HERE, v['file']))}
import subprocess
CDUR = {}
for c in clips:
    f = os.path.join(HERE, json.load(open(os.path.join(HERE, 'assets/clips.json')))[str(c)]['file'])
    CDUR[c] = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                   capture_output=True, text=True).stdout or 0)
fit = lambda c, st: max(0.0, min(float(st or 0), CDUR.get(c, 0) - 5.0))   # a start the clip actually has
TXT = lambda ps: ' '.join(ix[p].get('text', '') for p in ps)
W = 'white'
# portraits appear only in the hand-placed scenes that name them, never as a backdrop to someone else's line
PORTRAIT = {900, 902, 908, 909, 907, 901}   # 907 has a child in frame; 901 (the grave) only where placed
BANNED_CLIPS = {377}      # opens on a photosensitive-epilepsy warning card

# --- images (ids from assets/images.json) ---------------------------------------------------------------------
NIGHT = [0, 5, 17, 70]                      # Boulder at night / winter, black and white
BOULDER = [29, 25, 50, 62, 71, 83, 54, 56, 64, 49]
FLAT = [77, 97, 99, 103, 83, 73, 78, 90, 96, 98, 100, 69, 7, 82, 86, 14]
EXTRA = [54, 56, 64, 73, 78, 90, 96, 98, 100, 69, 86, 7]   # more of Boulder, so no picture repeats too often
KW = [
    (r'Charlevoix|Michigan', [903]),
    (r'Bangkok|Thai|Thailand', [904]),
    (r'Flatirons|Rocky Mountains|mountains', FLAT),
    (r'university|University of Colorado|journalism professor', [71]),
    (r'governor|petition', [906]),
    (r'grand jury|jurors|indict|court|judge|Judge|lawsuit|libel|ruling|District Attorney|prosecutor', [905, 62]),
    (r'Boulder|city|town|neighbourhood|15th Street', BOULDER + NIGHT),
]
CH = {   # chapter fallbacks (keys are words in the chapter heading)
    'COLD': NIGHT + [29], 'JONBEN': BOULDER + FLAT, 'DECEMBER': NIGHT, '755': NIGHT, 'NOTE': NIGHT + [62],
    'TWO THEORIES': [5, 50, 62, 905, 17, 70], 'GRAND JURY': [905, 62, 906, 50, 70], 'SILENCE': [905, 70, 17, 96, 78],
    'LETTER': [905, 62, 17, 70], 'SECRET': [905, 62, 50, 17], 'TELEVISION': [70, 5, 17, 50], 'WITNESS': [29, 25, 97, 103],
    'REVIEW': [906, 905, 25, 29, 50], 'RETEST': [905, 17, 0, 70], 'CASE STATUS': [0, 17, 99, 70, 100],
}
# --- footage (ids from assets/clips.json): (regex, [clip ids], chip, chapters or None) ------------------------------
ARCHIVE_LAB = 'ARCHIVE FILM · FBI LABORATORY, 1969 · ILLUSTRATIVE'
CKW = [
    (r'Christmas|presents|party|lights', [379], 'CHRISTMAS LIGHTS · STOCK FOOTAGE', None),
    (r'handwriting|Handwriting|analysts|wrote it|writer', [558], 'ARCHIVE FILM · FBI DOCUMENT EXAMINATION, 1969 · ILLUSTRATIVE', None),
    (r'lab\b|laboratory|touch DNA|skin cells|samples|tested|retest|sequenc|mixture|DNA experts', [555], ARCHIVE_LAB, None),
    (r'911|officer|police arrived|police cars', [369, 370], 'NIGHT · STOCK FOOTAGE', {'COLD', 'DECEMBER'}),
    (r'night|dark|asleep|bed|snow|winter|Christmas night', [442, 364, 359, 0], 'BOULDER COUNTY · WINTER', None),
]
use = Counter(); cuse = Counter()


def chapkey(p):
    c = (ix[p].get('chapter_name', '') or '').upper()
    for k in CH:
        if k in c:
            return k
    return 'COLD'


PGAP, TAIL = 1.05, 1.4      # more air between paragraphs and at scene ends: this voice reads fast (~180 wpm)


def pick(ps, n):
    t = TXT(ps); out = []
    hits = sorted(((m.start(), e[1]) for e in KW for m in [re.search(e[0], t)] if m), key=lambda x: x[0])
    for _, imgs in hits:
        c = [i for i in imgs if i in have and i not in out and use[i] < 7]
        if c:
            out.append(min(c, key=lambda i: (use[i], imgs.index(i))))
        if len(out) >= n:
            break
    pool = [i for i in CH[chapkey(ps[0])] + EXTRA if i in have and i not in out]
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
            c = [i for i in ids if i in clips]
            if c:
                i = min(c, key=lambda i: cuse[i]); cuse[i] += 1
                return i, chip
    return None, None


SPECIAL = {}
claimed = set()


def special(paras, vis, **kw):
    d = dict(paras=list(paras), vis=vis, _sp=True); d.update(kw); SPECIAL[paras[0]] = d; claimed.update(paras)


BOULDER_LL = (-105.27, 40.015)
HOUSE_LL = (-105.274, 40.003)            # 700 block of 15th Street (approximate, per Boulder police)

# ---- cold open -------------------------------------------------------------------------------------------------
special([1], 'clock', time='05:52', label='Thursday 26 December 1996 · Boulder, Colorado', mood='dread', show_sec=False,
        sfx=[(0.2, 'phone', 0.5)], amb='night')
special([3], 'stat', clip=442, mood='tension', items=[
    dict(value=118000, fmt='${:,.0f}', label='Ransom demanded', at='@one', color='red', size=120)])
special([7, 8], 'clip', clip=555, start=2.0, speed=0.85, loop=True, chip=ARCHIVE_LAB, mood='tension',
        kb=dict(z0=1.02, z1=1.12),
        ann=[dict(type='label', xy=(0.06, 0.80), text='An unknown man\'s DNA · kept since 1996', at='@stain', color='red', size=36),
             dict(type='label', xy=(0.06, 0.87), text='Retesting announced · November 2026', at='@November', color='white', size=30)])

# ---- 1990 -------------------------------------------------------------------------------------------------------
special([14], 'map', mood='calm', chip='ATLANTA TO BOULDER · 1991',
        view=[(0, -95.0, 37.0, 26.0), ('end', -98.0, 37.5, 24.0)],
        markers=[dict(lon=-84.39, lat=33.75, label='Atlanta, Georgia', at=0.3, color='white'),
                 dict(lon=BOULDER_LL[0], lat=BOULDER_LL[1], label='Boulder, Colorado', at='@Boulder', color='amber', side='l')],
        routes=[dict(pts=[(-84.39, 33.75), (-95.0, 37.5), BOULDER_LL], color='amber', at=0.8, until='end-1', plane=True,
                     label='The move west')])
special([16, 17], 'map', mood='calm', chip='15TH STREET · LOCATION APPROXIMATE',
        view=[(0, -105.27, 40.01, 0.35), ('end', HOUSE_LL[0], HOUSE_LL[1] + 0.002, 0.08)],
        markers=[dict(lon=HOUSE_LL[0], lat=HOUSE_LL[1], label='The Ramsey house (approx.)', at='@15th', color='red'),
                 dict(lon=-105.2705, lat=40.0076, label='University of Colorado', at='@university', color='white', side='l')],
        places=[(-105.285, 40.018, 'BOULDER', 0.3, 26)])
special([22], 'stat', img=29, mood='hope', items=[
    dict(value=1, fmt='${:.0f} billion', label='Access Graphics sales, 1996', at='@billion', color='amber', size=110)])
special([28], 'map', mood='calm', chip='THE PLANNED TRIP · 26 DECEMBER 1996',
        view=[(0, -95.0, 42.5, 26.0), ('end', -94.0, 42.5, 24.0)],
        markers=[dict(lon=BOULDER_LL[0], lat=BOULDER_LL[1], label='Boulder', at=0.2, color='white', side='l'),
                 dict(lon=-85.26, lat=45.32, label='Charlevoix, Michigan', at='@Charlevoix', color='amber')],
        routes=[dict(pts=[BOULDER_LL, (-95.0, 44.0), (-85.26, 45.32)], color='amber', at='@Michigan', until='end-1',
                     plane=True, dash=(12, 8), label='Flight booked · never taken')])

# ---- December 26 ------------------------------------------------------------------------------------------------
special([36, 37, 38], 'document', mood='dread', clip=364,
        doc='Ransom note · found in the Ramsey home, 26 December 1996 · excerpts',
        doc_title='Addressed to "Mr. Ramsey" · two and a half pages',
        text=['"Listen carefully! We are a group of individuals that represent a small foreign faction."',
              '"At this time we have your daughter in our posession. She is safe and un harmed..."',
              'It demanded {{$118,000.00}} and promised a call {{"between 8 and 10 am tomorrow"}}.',
              '"If we catch you talking to a stray dog, she dies."'],
        highlight_at=['@hundred', '@call'], source='Text of the note as released publicly (original spelling)', type_dur=2.0,
        sfx=[(0.5, 'type', 0.25)])
special([39, 40], 'clip', clip=369, start=1.0, speed=0.8, loop=True, chip='NIGHT · STOCK FOOTAGE', mood='dread',
        ann=[dict(type='label', xy=(0.06, 0.82), text='911 call · 05:52', at='@5:52', color='red', size=40)],
        sfx=[('@dialled', 'phone', 0.4)])
special([46, 47, 48], 'timeline', clip=442, head='26 December 1996', title='Waiting for a call', mood='dread', range=(5.5, 14.0),
        events=[('05:52', 5.87, '911 call', 0.3, 'red'), ('~08:00', 8.0, 'Detective arrives', '@Linda', W),
                ('10:00', 10.0, 'Deadline in the note passes', '@ten', 'amber'), ('13:00', 13.0, 'Second search', 'end-1.5', 'red')],
        sfx=[('@ten', 'tick', 0.3)])
special([50, 51], 'clip', clip=359, start=0.0, speed=0.7, loop=True, chip='BOULDER COUNTY · WINTER', mood='dread',
        ann=[dict(type='label', xy=(0.06, 0.82), text='Basement storage room · about 1:00 p.m.', at='@opened', color='white', size=34)])

# ---- 755 15th Street: the house as a schematic cross-section ---------------------------------------------------
ROOMS = [dict(box=(700, 170, 1220, 330), label="3rd floor · parents' bedroom"),
         dict(box=(300, 330, 760, 500), label="2nd floor · JonBenét's room"),
         dict(box=(760, 330, 1180, 500), label="2nd floor · Burke's room"),
         dict(box=(1180, 330, 1340, 670), label='Spiral stair'),
         dict(box=(300, 500, 1180, 670), label='Ground floor · living room'),
         dict(box=(1340, 500, 1620, 670), label='Kitchen'),
         dict(box=(300, 670, 700, 900), label='Basement · train room'),
         dict(box=(700, 670, 1000, 900), label='Boiler room'),
         dict(box=(1000, 670, 1300, 900), label='Corridor'),
         dict(box=(1300, 670, 1620, 900), label='Storage room')]
HOUSE = dict(head='755 15th Street · schematic', title='Not to scale · from published descriptions', rooms=ROOMS,
             doors=[dict(x=1300, y=780, w=60, side='v')])
special([59, 60, 61, 62], 'floorplan', mood='dread', **HOUSE,
        items=[dict(x=1000, y=250, num=1, label='Parents', at='@third'),
               dict(x=520, y=420, num=2, label='JonBenét', at='@JonBenét'),
               dict(x=1300, y=640, num=3, label='The note (per Patsy)', at='@note')],
        paths=[dict(pts=[(1260, 420), (1260, 520), (1260, 640), (1420, 640)], at='@spiral', until='end-1', label='Spiral stair to kitchen')],
        sfx=[(0.5, 'shutter', 0.5)], amb='room')
special([63, 64, 65, 66, 67, 68], 'floorplan', mood='dread', **HOUSE,
        items=[dict(x=330, y=720, num=4, label='Broken window', at='@window'),
               dict(x=1460, y=800, num=5, label='Where she was found', at='@far', color='red')],
        paths=[dict(pts=[(330, 740), (520, 820), (850, 830), (1150, 830), (1440, 800)], at='@outside', until='@already',
                    label='Intruder theory · route unknown', dash=(10, 8)),
               dict(pts=[(520, 450), (1260, 450), (1260, 760), (1440, 790)], at='@already', until='end-1',
                    label='From inside · route unknown', dash=(10, 8))],
        amb='room')

# ---- the note ----------------------------------------------------------------------------------------------------
special([71], 'stat', clip=455, mood='tension', items=[
    dict(value=2.5, fmt='{:.1f}', label='Pages', at='@two', color=W, size=110)])
special([74], 'quote', mood='dread', clip=364,
        lines=[dict(text='THE SIGN-OFF', at=0.3, size=40, color='dim'),
               dict(text='"Victory!  S.B.T.C"', at='@Victory', size=80, weight='Bold', color='red')],
        attrib='Ransom note, 26 December 1996', attrib_at='end-2')
special([77], 'stat', img=17, mood='tension', items=[
    dict(value=118000, fmt='${:,.0f}', label='Ransom demand', at=0.3, color='red', size=100),
    dict(value=118117, fmt='${:,.0f}', label='His bonus (reported)', at='@bonus', color='amber', size=100)])
special([82, 83, 84], 'board', head='The note', title='Who wrote it?', question='EXPERTS DID NOT AGREE', mood='tension',
        items=[dict(tag='COLORADO BUREAU OF INVESTIGATION', text='"Indications" Patsy Ramsey may have written it', note='State investigators'),
               dict(tag='OTHER EXAMINERS', text='Could not reach that conclusion', note='Several said she did not'),
               dict(tag='FEDERAL COURT · 2003', text='"Highly unlikely" that she wrote it', note='Wolf v. Ramsey, civil case')])

# ---- 1997 ----------------------------------------------------------------------------------------------------------
special([87], 'photo', img=901, kb=dict(z0=1.04, z1=1.14), chip='ST. JAMES EPISCOPAL CEMETERY · MARIETTA, GEORGIA',
        mood='sad', ann=[dict(type='label', xy=(0.06, 0.82), text='Buried 31 December 1996', at='@buried', color='white', size=34)])
special([94, 95], 'board', head='Inside the house that night', title='Three people · all investigated', mood='tension',
        items=[dict(tag='JOHN RAMSEY', text='Father', stamp='NEVER CHARGED', stamp_at='@None', stamp_color='white'),
               dict(tag='PATSY RAMSEY', text='Mother', stamp='NEVER CHARGED', stamp_at='@None', stamp_color='white'),
               dict(tag='BURKE RAMSEY', text='Brother, aged nine', stamp='NEVER CHARGED', stamp_at='@None', stamp_color='white')])
special([106, 107, 108, 109], 'board', head='Lou Smit · DA investigator', title='The case for an intruder', mood='tension',
        items=[dict(tag='BASEMENT WINDOW', text='Broken · suitcase beneath it', note='John said he broke it months earlier'),
               dict(tag='BOOT PRINT', text='A brand no one in the family owned', note='Basement room'),
               dict(tag='WITNESSES', text='A scream · a light', note='Neighbours; never confirmed'),
               dict(tag='DNA', text='Unknown male DNA', note='Found later on her clothing')])
special([110, 111, 112], 'board', head='Boulder police', title='The case for someone inside', mood='tension',
        items=[dict(tag='THE NOTE', text='Written on a pad from the house', note='With a pen from the house'),
               dict(tag='PINEAPPLE', text='Eaten hours before she died', note='Neither parent recalled it'),
               dict(tag='PAINTBRUSH', text="From Patsy's art supplies", note='Part never found'),
               dict(tag='COBWEBS', text='Undisturbed at the window', note='Disputed by Smit')])

# ---- 1998: the grand jury --------------------------------------------------------------------------------------------
special([124], 'photo', img=909, kb=dict(z0=1.04, z1=1.12), chip='GOVERNOR ROY ROMER · COLORADO',
        mood='dread', ann=[dict(type='label', xy=(0.06, 0.84), text='Grand jury convened · 15 September 1998', at='@convened', color='white', size=32)])
special([127], 'stat', img=905, mood='dread', items=[
    dict(value=13, fmt='{:.0f}', label='Months of secret hearings', at='@thirteen', color=W, size=100),
    dict(value=12, fmt='{:.0f}', label='Boulder citizens', at='@twelve', color='amber', size=100)])
special([129, 130, 131], 'photo', img=905, kb=dict(z0=1.06, z1=1.18, c0=(0.5, 0.45), c1=(0.5, 0.4)),
        chip='BOULDER COUNTY COURTHOUSE', mood='dread',
        ann=[dict(type='label', xy=(0.06, 0.74), text='13 October 1999', at=0.4, color='white', size=34),
             dict(type='label', xy=(0.06, 0.82), text='No charges filed', at='@enough', color='red', size=44)])

# ---- 2003 --------------------------------------------------------------------------------------------------------------
special([139], 'photo', img=908, kb=dict(z0=1.03, z1=1.10), chip='L. LIN WOOD · RAMSEY FAMILY LAWYER (2011 PHOTO)', mood='sad')
special([142], 'photo', img=902, kb=dict(z0=1.03, z1=1.10), chip='JUDGE JULIE E. CARNES · U.S. DISTRICT COURT', mood='hope')
special([143], 'quote', img=902, mood='hope',
        lines=[dict(text='WOLF v. RAMSEY · 2003', at=0.3, size=38, color='dim'),
               dict(text='"...more consistent with a theory that an intruder murdered JonBenét than it is with a theory that Mrs. Ramsey did so."',
                    at=0.8, size=50, weight='Bold', color='amber')],
        attrib='Judge Julie E. Carnes · U.S. District Court, N.D. Georgia · 31 March 2003', attrib_at='end-3')
special([147], 'stat', clip=555, mood='sad', items=[
    dict(value=0, fmt='{:.0f}', label='Matches in the national DNA database since 2003', at='@match', color='red', size=120)])
special([149, 150], 'photo', img=901, kb=dict(z0=1.06, z1=1.16), chip='ST. JAMES EPISCOPAL CEMETERY · MARIETTA', mood='sad',
        ann=[dict(type='label', xy=(0.06, 0.82), text='Patsy Ramsey · 1956–2006', at='@June', color='white', size=34)])
special([154], 'photo', img=904, kb=dict(z0=1.04, z1=1.16), chip='SUVARNABHUMI AIRPORT · BANGKOK', mood='tension')
special([157], 'photo', img=904, kb=dict(z0=1.1, z1=1.2, c0=(0.5, 0.5), c1=(0.45, 0.5)), chip='BANGKOK · AUGUST 2006', mood='tension',
        ann=[dict(type='label', xy=(0.06, 0.82), text='Flown back to Colorado', at=0.5, color='white', size=34)])
special([158, 159], 'board', head='August 2006', title='The confession', mood='tension',
        items=[dict(tag='JOHN MARK KARR', text='Said he was with JonBenét when she died',
                    stamp='DNA: NO MATCH', stamp_at='@DNA', stamp_color='green'),
               dict(tag='28 AUGUST 2006', text='Prosecutors decline to charge him', note='His confession was false',
                    stamp='NEVER CHARGED IN THIS CASE', stamp_at='@never', stamp_color='white')])

# ---- 2008 --------------------------------------------------------------------------------------------------------------
special([169], 'stat', clip=555, mood='hope', items=[
    dict(value=2, fmt='{:.0f}', label='Pieces of clothing', at='@Two', color=W, size=100),
    dict(value=3, fmt='{:.0f}', label='Places', at='@three', color=W, size=100),
    dict(value=1, fmt='{:.0f}', label='Unknown man', at='@one', color='red', size=100)])
special([170, 171, 172], 'document', mood='hope', img=905,
        doc='Office of the District Attorney · Twentieth Judicial District · Boulder, Colorado',
        doc_title='Letter to John Ramsey · 9 July 2008',
        text=['"The Boulder District Attorney\'s Office does not consider {{your immediate family, including you, Patsy, and Burke}},',
              'to be under any suspicion in the commission of this crime."'],
        highlight_at=['@immediate'], source='Letter from DA Mary Lacy (public record)', type_dur=2.5, sfx=[(0.5, 'type', 0.25)])

# ---- 2013 --------------------------------------------------------------------------------------------------------------
special([190, 191, 192, 193, 194, 195], 'board', head='Grand jury · 1999 · released 25 October 2013', title='The vote nobody signed',
        question='WHO WAS THE "PERSON" THEY HELPED? · NOT STATED', mood='dread',
        items=[dict(tag='JOHN RAMSEY', text='Child abuse resulting in death · accessory to a crime', note='Grand jury vote',
                    stamp='NOT SIGNED', stamp_at='@refused', stamp_color='red'),
               dict(tag='PATSY RAMSEY', text='Child abuse resulting in death · accessory to a crime', note='Grand jury vote',
                    stamp='NOT SIGNED', stamp_at='@refused', stamp_color='red'),
               dict(tag='THE RESULT', text='No charge was ever filed', note='An indictment is not a finding of guilt',
                    stamp='NEVER CHARGED', stamp_at='@never', stamp_color='white')],
        sfx=[('@refused', 'gavel', 0.4)])
special([196], 'photo', img=908, kb=dict(z0=1.03, z1=1.1), chip='L. LIN WOOD · RAMSEY FAMILY LAWYER (2011 PHOTO)', mood='dread',
        ann=[dict(type='label', xy=(0.06, 0.82), text='"Nonsensical"', at='@nonsensical', color='amber', size=44)])

# ---- 2016 --------------------------------------------------------------------------------------------------------------
special([201, 202, 203], 'board', head='2016 – 2019', title='Trial by television', mood='tension',
        items=[dict(tag='BURKE RAMSEY', text='Named by prosecutors as not a suspect, 1999', stamp='NEVER CHARGED',
                    stamp_at=0.6, stamp_color='white'),
               dict(tag='CBS LAWSUIT', text='$750 million defamation claim', note='Settled January 2019 · terms private',
                    stamp='SETTLED', stamp_at='@settled', stamp_color='amber')])

# ---- 2018 --------------------------------------------------------------------------------------------------------------
special([212, 213], 'stat', clip=555, mood='hope', items=[
    dict(value=20, fmt='~{:.0f}', label='Markers · police DNA profile', at='@twenty', color=W, size=100)])
special([216, 217], 'photo', img=900, kb=dict(z0=1.03, z1=1.1), chip='JOSEPH JAMES DEANGELO · 2018 · PLEADED GUILTY 2020', mood='tension')
special([218], 'stat', clip=555, mood='hope', items=[
    dict(value=20, fmt='~{:.0f}', label='Police profile', at=0.3, color=W, size=90),
    dict(value=100000, fmt='{:,.0f}+', label='Genealogy profile · markers', at='@hundreds', color='amber', size=90)])
special([219], 'network', head='Genetic genealogy', title='From cousins to one name', mood='hope',
        nodes={'dna': (420, 560, 'UNKNOWN DNA'), 'c1': (860, 360, 'DISTANT COUSIN'), 'c2': (860, 760, 'DISTANT COUSIN'),
               'tree': (1260, 560, 'SHARED ANCESTORS'), 'one': (1620, 560, 'ONE MAN')},
        edges=[dict(a='dna', b='c1', msg='partial match', at='@cousins'), dict(a='dna', b='c2', msg='partial match', at='@cousins'),
               dict(a='c1', b='tree', msg='family tree', at='@trees'), dict(a='c2', b='tree', msg='family tree', at='@trees'),
               dict(a='tree', b='one', msg='only one fits', at='@only')],
        hot=['dna', 'one'], truth_at='@only', big='one')

# ---- 2023 --------------------------------------------------------------------------------------------------------------
special([228], 'photo', img=906, kb=dict(z0=1.03, z1=1.12), chip='COLORADO STATE CAPITOL · DENVER', mood='tension')
special([232], 'stat', img=905, mood='tension', items=[
    dict(value=21000, fmt='{:,.0f}+', label='Tips, letters and emails', at=0.3, color=W, size=90),
    dict(value=1000, fmt='{:,.0f}+', label='People interviewed', at='f0.45', color=W, size=90),
    dict(value=19, fmt='{:.0f}', label='States', at='f0.75', color='amber', size=90)])
special([233], 'stat', img=905, mood='tension', items=[
    dict(value=200, fmt='{:,.0f}+', label='People sampled', at=0.3, color=W, size=90),
    dict(value=2500, fmt='~{:,.0f}', label='Pieces of evidence', at='f0.5', color='amber', size=90),
    dict(value=40000, fmt='~{:,.0f}', label='Reports', at='f0.8', color='amber', size=90)])

# ---- 2026: the retest (turn) -------------------------------------------------------------------------------------------
special([255], 'clip', clip=555, start=10.0, speed=0.8, loop=True, chip=ARCHIVE_LAB, mood='dread',
        ann=[dict(type='label', xy=(0.06, 0.74), text='1996 · the stain', at=0.3, color='white', size=34),
             dict(type='label', xy=(0.06, 0.80), text='2008 · the waistband', at='@waistband', color='white', size=34),
             dict(type='label', xy=(0.06, 0.86), text='2026 · tested again', at='@again', color='red', size=40)])

# ---- case status -------------------------------------------------------------------------------------------------------
special([276], 'timeline', clip=442, head='Thirty years', title='No one charged', mood='sad', range=(1995.5, 2027.2),
        events=[('1996', 1996.98, 'Murder', 0.3, 'red'), ('1999', 1999.8, 'Grand jury · no charges', 0.8, W),
                ('2003', 2003.9, 'DNA profile', 1.3, W), ('2006', 2006.6, 'False confession', 1.8, W),
                ('2008', 2008.5, 'DA letter', 2.3, W), ('2013', 2013.8, 'Vote revealed', 2.8, 'amber'),
                ('2023', 2023.5, 'Cold case review', 3.3, W), ('2026', 2026.85, 'Retest', 3.8, 'red')])
special([279, 280, 281, 282], 'board', head='December 2026', title='The legal record', mood='sad',
        items=[dict(tag='PATSY RAMSEY', text='Died 2006', stamp='NEVER CHARGED', stamp_at='p279+1', stamp_color='white'),
               dict(tag='JOHN RAMSEY', text='Cleared by DA letter, 2008', stamp='NEVER CHARGED', stamp_at='p280+1', stamp_color='white'),
               dict(tag='BURKE RAMSEY', text='"Not a suspect," 1999', stamp='NEVER CHARGED', stamp_at='p281+1', stamp_color='white'),
               dict(tag='JOHN MARK KARR', text='Excluded by DNA', stamp='NEVER CHARGED', stamp_at='p282+1', stamp_color='white')])
special([286], 'photo', img=0, kb=dict(z0=1.04, z1=1.12), chip='BOULDER POLICE DEPARTMENT · TIPS', mood='sad',
        ann=[dict(type='label', xy=(0.06, 0.76), text='Boulder Police Department', at=0.4, color='white', size=34),
             dict(type='label', xy=(0.06, 0.83), text='Still taking tips', at=0.9, color='amber', size=44)])
special([292], 'photo', img=901, kb=dict(z0=1.05, z1=1.22, c0=(0.5, 0.5), c1=(0.5, 0.4)), chip='MARIETTA, GEORGIA', mood='sad')

# -------------------------------------------------------------------------------------------------------------------------
def split(s):
    """An automatic scene that shares paragraphs with special scenes becomes, in script order, runs of its own
    paragraphs and the specials."""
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
        if s.get('clip') is not None: s['start'] = fit(s['clip'], s.get('start', 0))
        S.append(s); continue
    if s['vis'] == 'stat':                      # automatic date-number stats -> pictures
        s = dict(paras=s['paras'], vis='photo', mood=s.get('mood'), chip='', kb=dict(z0=1.05, z1=1.18, c0=(0.5, 0.5), c1=(0.52, 0.47)))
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
    if s.get('img') in PORTRAIT:
        s['img'] = pick(s['paras'] or [0], 1)[0]
    if s.get('seq'):
        s['seq'] = [(t, i) for t, i in s['seq'] if i not in PORTRAIT] or [(0, s['img'])]
    if s.get('clip') in BANNED_CLIPS:
        s['clip'] = 379
    if s['vis'] == 'quote' and s.get('img') is not None:      # a backdrop that fits this line, not the plan's guess
        s['img'] = pick(s['paras'] or [0], 1)[0]
    if s['vis'] == 'title':
        s['img'] = 0
    if s['vis'] == 'breath':        # only footage we checked: snow, winter, lights, night
        ok = [442, 364, 359, 451, 379, 370, 435]
        s['shots'] = [dict(sh, clip=ok[(k + len(S)) % len(ok)]) if sh.get('clip') is not None and sh['clip'] not in ok else sh
                      for k, sh in enumerate(s['shots'])]
        s['shots'] = [sh if sh.get('clip') is not None or (sh.get('img') in have and sh.get('img') not in PORTRAIT)
                      else dict(img=FLAT[len(S) % len(FLAT)])
                      for sh in s['shots']]
    if s.get('clip') is not None:
        s['start'] = fit(s['clip'], s.get('start', 0))
    for sh in s.get('shots') or []:
        if sh.get('clip') is not None:
            sh['start'] = fit(sh['clip'], sh.get('start', 0))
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
