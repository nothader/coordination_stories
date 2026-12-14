"""Scene plan for GOOD NIGHT, MALAYSIAN THREE SEVEN ZERO. Paragraph indices refer to build/tts/index.json (chapter headings count).
Image ids refer to assets/images.json (Wikimedia Commons: public domain, CC0, CC BY, CC BY-SA).
Time specs: seconds, 'pN' (+/-), '@word', 'f0.5', 'end-2'.
Look: arctic. Structure: investigation (evidence board grows each chapter; the question is the motif).
Positions of the radar track, satellite arcs and search areas are approximate and labelled so on screen.
"""
import math

# ---- geography (WGS84 lon, lat) --------------------------------------------------------------
KLIA = (101.71, 2.74)
IGARI = (103.59, 6.94)
HCM = (106.65, 10.82)
BEIJING = (116.58, 40.08)
PENANG = (100.33, 5.41)
KOTABHARU = (102.25, 6.13)
LASTRADAR = (97.6, 6.8)          # approx. 02:22, beyond waypoint MEKAR
PERTH = (115.86, -31.95)
SUBSAT = (64.5, 0.0)             # Inmarsat-3 F1 sub-satellite point
CSIRO = (92.8, -35.6)
REUNION = (55.65, -20.96)
VILANCULOS = (35.32, -22.0)
MOSSEL = (22.14, -34.18)
RODRIGUES = (63.42, -19.72)
PEMBA = (39.75, -5.2)
MAURITIUS = (57.55, -20.3)
PINGS = (104.2, -21.0)
HAIXUN = (101.46, -25.98)

PLANNED = [KLIA, IGARI, (105.5, 8.9), HCM, (110.5, 18.0), (113.5, 28.0), BEIJING]
OUTBOUND = [KLIA, (102.6, 4.8), IGARI]
RADAR = [IGARI, (103.75, 7.08), (103.45, 7.12), (102.7, 6.55), KOTABHARU, (101.2, 5.6), (100.45, 5.18), (99.75, 5.55),
         (98.9, 6.15), LASTRADAR]
SOUTH = [LASTRADAR, (95.6, 6.6), (94.4, 5.2), (93.9, 2.0), (93.6, -8.0), (93.3, -20.0), (93.0, -30.0), CSIRO]  # one possible path


def _dest(lon, lat, brg, dist):
    """Point at angular distance dist (deg) and bearing brg (deg) from lon/lat on a sphere."""
    p1, l1, b, d = map(math.radians, (lat, lon, brg, dist))
    p2 = math.asin(math.sin(p1) * math.cos(d) + math.cos(p1) * math.sin(d) * math.cos(b))
    l2 = l1 + math.atan2(math.sin(b) * math.sin(d) * math.cos(p1), math.cos(d) - math.sin(p1) * math.sin(p2))
    return (math.degrees(l2), math.degrees(p2))


def _ang(a, b):
    l1, p1, l2, p2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    return math.degrees(math.acos(math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(l2 - l1)))


R7 = _ang(SUBSAT, CSIRO)
R1 = _ang(SUBSAT, LASTRADAR)


def ring(r, b0=20, b1=170, n=80, lat_min=-60, lat_max=48):
    pts = [_dest(*SUBSAT, b0 + (b1 - b0) * i / n, r) for i in range(n + 1)]
    return [p for p in pts if lat_min <= p[1] <= lat_max]


def band(r, lat0, lat1, half):
    """Polygon hugging the ring of radius r between two latitudes, half-width in degrees."""
    a = [p for p in ring(r - half, 60, 180, 400) if lat0 <= p[1] <= lat1]
    b = [p for p in ring(r + half, 60, 180, 400) if lat0 <= p[1] <= lat1]
    return a + b[::-1]


ARCS = [ring(R1 + (R7 - R1) * k / 6) for k in range(7)]
ARC7 = ARCS[6]
NORTH7 = [p for p in ARC7 if p[1] > 8]
SOUTH7 = [p for p in ARC7 if p[1] < -8]
AREA_1417 = band(R7, -39.4, -32.8, 0.55)
AREA_2018 = band(R7, -35.6, -25.0, 0.35)
AREA_2025 = band(R7, -36.4, -33.2, 0.25)

ASIA = (104.0, 9.0, 26.0)
PENINSULA = (101.0, 5.6, 9.0)
OCEAN = (88.0, -8.0, 72.0)
SIO = (95.0, -30.0, 34.0)
WEST = (62.0, -20.0, 62.0)

S = []


def scene(paras, vis, **kw):
    d = dict(paras=list(paras), vis=vis); d.update(kw); S.append(d)


def chapter(num, title, sub=None, mood=None, stakes=None):
    S.append(dict(paras=[], vis='chapter', num=num, title=title, sub=sub, dur=4.2, stakes=stakes,
                  sfx=[(0.0, 'whoosh', 0.5), (0.7, 'hit', 0.55)], mood=mood))


FILE = 'FILE PHOTO'
MAPCREDIT = 'Map: Natural Earth · tracks, arcs and areas approximate'
Q = 'WHERE IS MH370?'

# ======================================================================================
# COLD OPEN
# ======================================================================================
scene([1], 'clock', time='01:19:30', label='Saturday 8 March 2014 · Malaysia time', mood='tension', show_sec=True,
      sfx=[(0.2, 'static', 0.4)], amb='jet')
scene([2, 3], 'map', view=[(0, 104.5, 7.5, 9.0), ('end', 104.0, 7.4, 7.0)], mood='tension', chip='SOUTH CHINA SEA · 01:21',
      markers=[dict(lon=IGARI[0], lat=IGARI[1], label='IGARI', at=0.4, color='white', mono=True),
               dict(lon=HCM[0], lat=HCM[1], label='Ho Chi Minh City', at=1.2, color='cyan', side='l')],
      routes=[dict(pts=OUTBOUND, color='cyan', at=0.2, until='p3-1', plane=True)],
      clock=[(0.3, '01:19'), ('p3', '01:21')], credit=MAPCREDIT, sfx=[('p3+2', 'hit', 0.6)])
scene([4], 'people', total=239, per=1, cols=24, grid=62, dot=26, x0=230, y0=430, head='On board', title='239 people. No distress call.',
      mood='dread')
scene([5], 'handshake', head='But the aircraft kept talking', title='One electronic handshake, once an hour', mood='dread',
      pulses=[(1.0, 'ping'), (5.0, 'ping'), (9.5, 'ping'), (13.0, 'ping')], sfx=[(1.0, 'tick', 0.4), (5.0, 'tick', 0.4), (9.5, 'tick', 0.4)])
scene([6], 'board', head='The evidence', title='The piece that does not fit', question=Q, mood='dread', cols=1,
      items=[dict(tag='Seven hours', text='A plane that vanished from radar kept signalling a satellite until the fuel ran out.', at=0.6,
                  color='red', size=40)])
scene([7], 'stat', items=[dict(value=12, fmt='{:.0f} years', label='Searching · 2014–2026', at=0.4, color='white'),
                          dict(value=3, fmt='{:.0f} searches', label='No aircraft found', at='@expensive', color='red')], mood='tension')
scene([8], 'photo', img=172, kb=dict(z0=1.05, z1=1.2, c0=(0.5, 0.5), c1=(0.55, 0.5)), chip='SOUTHERN INDIAN OCEAN · ' + FILE, mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.82), text='December 2026: a ship is back.', at=0.8, color='red', size=38)])
scene([], 'title', title='GOOD NIGHT, MALAYSIAN THREE SEVEN ZERO', sub='KUALA LUMPUR · 8 MARCH 2014', img=19, mood='dread',
      dur=6.0, sfx=[(0.0, 'riser', 0.4), (2.2, 'boom', 0.9)])

# ======================================================================================
chapter('Chapter one', 'What We Knew', sub='The flight as the world first heard it', mood='calm', stakes=1)
scene([10], 'photo', img=343, kb=dict(z0=1.0, z1=1.12, c0=(0.4, 0.5), c1=(0.6, 0.5)), chip='KUALA LUMPUR · ' + FILE, mood='calm',
      amb='room')
scene([11], 'map', view=[(0, 108.0, 20.0, 44.0), ('end', 108.0, 21.0, 40.0)], mood='calm', chip='MH370 · KUL → PEK',
      markers=[dict(lon=KLIA[0], lat=KLIA[1], label='Kuala Lumpur', at=0.3, color='white', side='l'),
               dict(lon=BEIJING[0], lat=BEIJING[1], label='Beijing', at=1.0, color='white')],
      routes=[dict(pts=PLANNED, color='cyan', at=0.6, until='end-1', plane=True, dash=(14, 8), label='PLANNED · 5 H 30', label_at=4)],
      places=[(112.0, 13.0, 'SOUTH CHINA SEA', 0.6, 22)], credit=MAPCREDIT)
scene([12], 'photo', img=20, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.45, 0.5)), chip='9M-MRO · ZURICH 2006 · ' + FILE, mood='calm',
      ann=[dict(type='label', xy=(0.06, 0.82), text='The aircraft itself: 9M-MRO', at='@registration', color='white', size=34)])
scene([13, 14], 'bars', head='Passengers · 227', title='Fourteen nationalities', mood='calm',
      rows=[('China', 153, '153', 0.4, 'red'), ('Malaysia', 38, '38', '@Thirty', 'white'), ('Indonesia', 7, '7', '@Indonesia', 'white'),
            ('Australia', 6, '6', '@Australia', 'white'), ('India, France, USA + 7 more countries', 23, '23', '@India', 'dim')])
scene([15], 'photo', img=271, kb=dict(z0=1.0, z1=1.1, c0=(0.5, 0.5), c1=(0.5, 0.45)), chip='BEIJING CAPITAL AIRPORT · ' + FILE, mood='calm')
scene([16, 17], 'board', head='The crew', title='Twelve crew, all Malaysian', mood='calm',
      items=[dict(tag='Captain', text='Zaharie Ahmad Shah, 52, from Penang. 18,365 hours. 777 instructor.', at=0.5, color='white'),
             dict(tag='First officer', text='Fariq Abdul Hamid, 26. Final training flight on the 777.', at='p17', color='cyan')],
      cols=2, glow_newest=False)
scene([18], 'stat', items=[dict(value=4566, fmt='{:,.0f} kg', label='Mangosteens', at=0.6, color='white'),
                           dict(value=221, fmt='{:,.0f} kg', label='Lithium-ion batteries', at='@two', color='amber')], mood='calm')
scene([19, 20], 'photo', img=12, kb=dict(z0=1.05, z1=1.25, c0=(0.5, 0.5), c1=(0.6, 0.45)), chip='9M-MRO · ' + FILE, mood='calm',
      sfx=[(0.5, 'whoosh', 0.35)], amb='jet')
scene([21], 'clock', time='01:07', label='Last ACARS message', mood='calm', show_sec=False, sfx=[(0.3, 'type', 0.4)])
scene([22, 23], 'quote', mood='tension',
      lines=[dict(text='KUALA LUMPUR CONTROL · 01:19:30', at=0.3, size=36, color='dim'),
             dict(text='"Contact Ho Chi Minh."', at=0.6, size=56, color='white'),
             dict(text='"Good night, Malaysian three seven zero."', at='p23', size=68, weight='Bold', color='amber')],
      sfx=[(0.2, 'static', 0.35)])
scene([24], 'map', view=[(0, 104.0, 7.2, 5.0), ('end', 103.6, 6.9, 2.6)], mood='tension', chip='WAYPOINT IGARI',
      markers=[dict(lon=IGARI[0], lat=IGARI[1], label='IGARI', at='@IGARI', color='red', mono=True)],
      places=[(102.7, 6.35, 'MALAYSIAN AIRSPACE', 0.4, 22), (104.6, 7.45, 'VIETNAMESE AIRSPACE', 1.2, 22)], credit=MAPCREDIT)
scene([25, 26], 'clock', time='01:21:13', label='Transponder signal lost', mood='dread', show_sec=True, sfx=[(0.4, 'hit', 0.7)])
scene([27, 28], 'board', head='The official story · March 2014', title='As the world first heard it', question=Q, mood='tension',
      items=[dict(tag='Claim', text='Lost over the South China Sea', at=0.6, stamp='WRONG', stamp_at='p28', color='white'),
             dict(tag='Claim', text='Contact lost: 02:40', at=1.6, stamp='WRONG', stamp_at='p28+0.6', color='white'),
             dict(tag='Claim', text='Vanished without a trace', at=2.6, stamp='WRONG', stamp_at='p28+1.2', color='white')],
      cols=3, glow_newest=False, sfx=[('p28', 'hit', 0.6)])

# ======================================================================================
chapter('Chapter two', 'Where Did It Turn?', sub='Military radar, and a missing hour', mood='tension', stakes=3)
scene([30, 31], 'photo', img=322, kb=dict(z0=1.05, z1=1.2, c0=(0.5, 0.5), c1=(0.5, 0.45)), chip='RADAR SCREEN · ' + FILE, mood='tension')
scene([32], 'photo', img=310, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.55, 0.5)), chip='PRIMARY RADAR · ' + FILE, mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.82), text='Primary radar needs no answer.', at=1.0, color='red', size=36)])
scene([33, 34, 35, 36], 'map', view=[(0, *PENINSULA), ('p35', 100.4, 5.9, 8.0), ('p36', 99.6, 6.2, 9.0)], mood='dread',
      chip='MALAYSIAN MILITARY RADAR', markers=[dict(lon=IGARI[0], lat=IGARI[1], label='IGARI', at=0.3, color='white', mono=True, side='l'),
                                                 dict(lon=PENANG[0], lat=PENANG[1], label='Penang', at='@Penang', color='white', side='l'),
                                                 dict(lon=LASTRADAR[0], lat=LASTRADAR[1], label='Last radar · 02:22', at='p36', color='red', side='l')],
      routes=[dict(pts=RADAR, color='red', at=0.6, until='p36+2', plane=True, label='TRANSPONDER OFF', label_at=3)],
      places=[(101.6, 4.2, 'MALAY PENINSULA', 0.5, 20), (98.2, 4.4, 'STRAIT OF MALACCA', '@Strait', 18), (96.6, 8.3, 'ANDAMAN SEA', 'p36', 18)],
      clock=[(0.3, '01:21'), ('p35', '01:52'), ('p36', '02:22')], credit=MAPCREDIT, sfx=[('p36', 'hit', 0.5)])
scene([37], 'stat', items=[dict(value=61, fmt='{:.0f} min', label='Tracked on military radar', at=0.4, color='white'),
                           dict(value=0, fmt='{:.0f} intercepts', label='Identified as "friendly"', at='@friendly', color='red')], mood='dread')
scene([38, 39, 40, 41, 42], 'timeline', head='The ground · 8 March 2014', title='Nobody knew where it was', mood='tension',
      range=(0, 260), events=[('01:21', 0, 'Signal lost', 0.3, 'red'), ('01:38', 17, 'Ho Chi Minh calls KL', 'p39', 'amber'),
                              ('03:30', 129, 'Airline: positions were projections', '@thirty', 'amber'),
                              ('05:30', 249, 'Rescue centre activated', 'p42', 'red')],
      gap=dict(a=0, b=249, at='p42+3', label='4 HOURS 9 MINUTES'), sfx=[('p42', 'hit', 0.5)])
scene([43, 44], 'photo', img=237, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.5, 0.45)), chip='BEIJING CAPITAL AIRPORT · ' + FILE, mood='sad',
      ann=[dict(type='label', xy=(0.06, 0.82), text='07:24 · "MH370 has lost contact"', at=0.5, color='white', size=34, mono=True)])
scene([45], 'photo', img=5, kb=dict(z0=1.05, z1=1.2, c0=(0.5, 0.5), c1=(0.6, 0.5)), chip='GULF OF THAILAND · MARCH 2014', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.82), text='Searching where the plane was not.', at=1.0, color='red', size=36)])
scene([46], 'stat', items=[dict(value=26, fmt='{:.0f}', label='Countries', at=0.4, color='white'),
                           dict(value=60, fmt='~{:.0f}', label='Ships', at='@sixty', color='white'),
                           dict(value=50, fmt='{:.0f}', label='Aircraft', at='@fifty', color='white')], mood='tension')
scene([47, 48], 'quote', mood='tension',
      lines=[dict(text='TWO STOLEN PASSPORTS', at=0.3, size=40, color='dim'),
             dict(text='Two young Iranian men seeking asylum.', at='p48', size=52, weight='Bold', color='white'),
             dict(text='Interpol: "inclined to conclude that it was not a terrorist incident"', at='@Interpol', size=34, color='amber')])
scene([49, 50, 51], 'board', head='The evidence · chapter two', title='What the radar told us', question=Q, mood='tension',
      items=[dict(tag='Exhibit 1', text='Transponder off at 01:21, just past IGARI', at=0.4, color='white'),
             dict(tag='Exhibit 2', text='A hand-flown turn back across Malaysia', at=1.2, color='amber'),
             dict(tag='Exhibit 3', text='Last seen 02:22, heading into the Andaman Sea', at='p50', color='red')],
      cols=3, sfx=[('p51', 'riser', 0.35)])

# ======================================================================================
chapter('Chapter three', 'Who Was Still Listening?', sub='Seven handshakes with a satellite', mood='tension', stakes=5)
scene([53, 54], 'photo', img=402, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.45), c1=(0.5, 0.4)), chip='INMARSAT GROUND ANTENNA · ' + FILE, mood='calm')
scene([55, 56, 57], 'handshake', head='The satellite link', title='Silent at 01:07. Back at 02:25.', mood='tension',
      pulses=[('p57', 'logon')], log=[('01:07', 'Last ACARS message', 0.4, 'white'), ('~01:2x', 'Link silent', 'p55+3', 'dim'),
                                     ('02:25:27', 'Log-on request', 'p56+2', 'amber')],
      readouts=[dict(text='WHO SWITCHED IT BACK ON?', at='p57+3', color='red')], sfx=[('p57', 'tick', 0.5)])
scene([58, 59], 'handshake', head='Are you still there?', title='The hourly ping', mood='tension',
      pulses=[(1.0, 'ping'), (5.5, 'ping'), (10.0, 'ping'), (14.5, 'ping'), (19.0, 'ping')],
      readouts=[dict(text='NO POSITION · NO SPEED', at='p59', color='dim'), dict(text='JUST TWO NUMBERS', at='p59+5', color='amber')],
      sfx=[(1.0, 'tick', 0.4), (5.5, 'tick', 0.4), (10.0, 'tick', 0.4)])
scene([60, 61], 'map', view=[(0, *OCEAN), ('end', 86.0, -6.0, 76.0)], mood='tension', chip='NUMBER ONE · TIME = DISTANCE',
      markers=[dict(lon=SUBSAT[0], lat=SUBSAT[1], label='Satellite overhead', at=0.4, color='cyan', mono=True)],
      routes=[dict(pts=ARCS[0], color='amber', at='p61', until='end-0.5', label='ONE RING', label_at=30)],
      credit=MAPCREDIT)
scene([62], 'handshake', head='Number two · frequency', title='Doppler: towards, or away?', mood='tension',
      pulses=[(1.0, 'ping'), (6.0, 'ping'), (11.0, 'ping')],
      readouts=[dict(text='TOWARDS → WAVE SQUEEZED', at='@squeezes', color='cyan'), dict(text='AWAY → WAVE STRETCHED', at='@stretches', color='amber')])
scene([63, 64], 'handshake', head='Two phone calls', title='Nobody picked up', mood='dread',
      pulses=[(1.0, 'call'), ('@seven', 'call')],
      log=[('02:39:52', 'Call from the ground · unanswered', '@two', 'red'), ('07:13:58', 'Call from the ground · unanswered', '@seven', 'red')],
      sfx=[(1.0, 'tick', 0.5), ('p64', 'hit', 0.5)])
scene([65, 66, 67], 'map', view=[(0, *OCEAN)], mood='dread', chip='SEVEN ARCS · 02:25 → 08:19',
      markers=[dict(lon=SUBSAT[0], lat=SUBSAT[1], label='Satellite', at=0.3, color='cyan', mono=True)],
      routes=[dict(pts=ARCS[k], color='amber' if k < 6 else 'red', at=0.3 + 2.2 * k if k < 6 else 'p66', until=('p66+3' if k == 6 else 2.2 + 2.2 * k),
                   alpha=0.6 if k < 6 else 1.0, label=('7TH ARC · 08:19' if k == 6 else None), label_at=55) for k in range(7)],
      clock=[(0.3, '02:25'), (2.5, '03:41'), (4.7, '04:41'), (6.9, '05:41'), (9.1, '06:41'), (11.3, '08:10'), ('p66', '08:19'), ('p67', '09:15 · NO ANSWER')],
      credit=MAPCREDIT, sfx=[('p66', 'hit', 0.6)])
scene([68, 69], 'stat', items=[dict(value='7 h 38 m', label='Airborne at the last signal', at=0.4, color='red', size=110),
                               dict(value='5 h 30 m', label='Scheduled flight time', at='@five', color='white', size=80)], mood='dread')
scene([70, 71, 72], 'map', view=[(0, 80.0, 5.0, 95.0)], mood='dread', chip='THE 7TH ARC · NORTH OR SOUTH?',
      markers=[dict(lon=SUBSAT[0], lat=SUBSAT[1], label='Satellite', at=0.3, color='cyan', mono=True)],
      routes=[dict(pts=NORTH7, color='dim', at='p71', until='p71+3', label='NORTH · TOWARDS KAZAKHSTAN', label_at=8),
              dict(pts=SOUTH7, color='red', at='p71+2', until='p71+5', label='SOUTH · INDIAN OCEAN', label_at=20),
              dict(pts=SOUTH, color='amber', at='p72+4', until='end-1', dash=(12, 10), plane=True)],
      places=[(68.0, 46.0, 'KAZAKHSTAN', 'p71', 20)], credit=MAPCREDIT, sfx=[('p72+4', 'whoosh', 0.4)])
scene([73, 74], 'photo', img=412, kb=dict(z0=1.05, z1=1.18, c0=(0.5, 0.4), c1=(0.5, 0.35)), chip='NAJIB RAZAK · ' + FILE, mood='sad',
      ann=[dict(type='label', xy=(0.06, 0.82), text='24 March 2014', at=0.5, color='white', size=34, mono=True)])
scene([75], 'quote', mood='sad',
      lines=[dict(text='TEXT MESSAGE TO FAMILIES · 24 MARCH 2014', at=0.3, size=34, color='dim'),
             dict(text='"...we have to assume beyond any reasonable doubt that MH370 has been lost', at='@we', size=48, weight='Bold', color='white'),
             dict(text='and that none of those on board survived."', at='@none', size=48, weight='Bold', color='red')], sfx=[(0.2, 'type', 0.35)])
scene([76, 77], 'photo', img=2, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.5, 0.45)), chip='MESSAGES OF HOPE · 2014', mood='sad')
scene([78, 79], 'map', view=[(0, *SIO), ('end', 100.0, -30.0, 42.0)], mood='dread', chip='SOUTHERN INDIAN OCEAN',
      markers=[dict(lon=PERTH[0], lat=PERTH[1], label='Perth', at=0.4, color='white')],
      routes=[dict(pts=SOUTH7, color='red', at=0.3, until=3.0, label='7TH ARC', label_at=8)],
      measures=[dict(a=PERTH, b=(94.0, -36.5), label='~2,000 KM', at=2.5)], credit=MAPCREDIT)

# ======================================================================================
chapter('Chapter four', 'What Is Down There?', sub='The deepest search in aviation history', mood='tension', stakes=6)
scene([81, 82], 'photo', img=79, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.45, 0.5)), chip='US NAVY P-8A · PERTH · MARCH 2014', mood='tension',
      amb='jet')
scene([83], 'photo', img=71, kb=dict(z0=1.05, z1=1.2, c0=(0.5, 0.4), c1=(0.5, 0.5)), chip='SEARCH FLIGHT · INDIAN OCEAN · MARCH 2014', mood='tension')
scene([84], 'stat', items=[dict(value=334, fmt='{:,.0f}', label='Search flights · southern ocean', at=0.4, color='white'),
                           dict(value=4.5, fmt='{:.1f}M km²', label='Ocean surface searched', at='@four', color='amber')], mood='tension')
scene([85, 86], 'stat', items=[dict(value=30, fmt='{:.0f} days', label='Black-box beacon battery · 8 March → 7 April', at='@thirty', color='red', size=150)],
      mood='dread', sfx=[(0.3, 'heartbeat', 0.5)])
scene([87, 88], 'photo', img=68, kb=dict(z0=1.05, z1=1.2, c0=(0.5, 0.5), c1=(0.55, 0.5)), chip='US NAVY TOWED PINGER LOCATOR · ' + FILE, mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.82), text='5–8 April: pulses in the deep', at='p88', color='amber', size=34)], sfx=[('p88', 'tick', 0.6), ('p88+1', 'tick', 0.6)])
scene([89], 'quote', mood='hope',
      lines=[dict(text='TONY ABBOTT · AUSTRALIAN PRIME MINISTER · APRIL 2014', at=0.2, size=30, color='dim'),
             dict(text='"very confident"', at=0.8, size=84, weight='Bold', color='amber')])
scene([90, 91], 'photo', img=56, kb=dict(z0=1.0, z1=1.18, c0=(0.5, 0.5), c1=(0.5, 0.45)), chip='BLUEFIN-21 · OCEAN SHIELD · APRIL 2014', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.82), text='30 dives · 860 km² · nothing', at='p91', color='red', size=36, mono=True)])
scene([92, 93], 'map', view=[(0, 102.0, -24.0, 14.0)], mood='sad', chip='THE PINGS · APRIL 2014',
      markers=[dict(lon=PINGS[0], lat=PINGS[1], label='Ocean Shield detections', at=0.4, color='amber'),
               dict(lon=HAIXUN[0], lat=HAIXUN[1], label='Haixun 01 detections', at='@Chinese', color='amber', side='l')],
      routes=[dict(pts=SOUTH7, color='red', at=0.3, until=2.5, alpha=0.6)],
      places=[(104.6, -22.6, 'NOT FROM MH370', '@unlikely', 26, True)], credit=MAPCREDIT)
scene([94, 95], 'stat', items=[dict(value=5, fmt='1 pixel = {:.0f} km', label='Seafloor charts before 2014', at='@pixel', color='white', size=96)], mood='tension')
scene([96], 'photo', img=302, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.55, 0.5)), chip='BATHYMETRY · FUGRO EQUATOR · 2014', mood='hope',
      ann=[dict(type='label', xy=(0.06, 0.82), text='208,000 km² of seafloor, mapped for the first time', at=1.2, color='cyan', size=32)])
scene([97, 98, 99], 'sonar', head='The underwater search · 2014–2017', title='Mowing the lawn, 4 km down', mood='tension', ship='FUGRO EQUATOR',
      readouts=[dict(text='DEPTH ~4,000 M', at=0.5, color='cyan'), dict(text='DETECTS AN OBJECT THE SIZE OF A 777 ENGINE', at='p99', color='amber')],
      amb='ocean')
scene([100, 101], 'sonar', head='Contact', title='Not what we\'re looking for', mood='sad', ship='SEARCH VESSEL', seed=8, contact_at=2.0,
      contact='SHIPWRECK', readouts=[dict(text='WEST RIDGE · LOST 1883', at='@West', color='amber')], sfx=[(2.0, 'tick', 0.6)])
scene([102, 103], 'map', view=[(0, 99.0, -33.5, 30.0)], mood='tension', chip='SEARCHED 2014–2017',
      areas=[dict(pts=AREA_1417, color='amber', at=0.5, label='120,000 KM²', lx=-60, anchor='r')],
      routes=[dict(pts=SOUTH7, color='red', at=0.2, until=2.0, alpha=0.5)],
      markers=[dict(lon=PERTH[0], lat=PERTH[1], label='Perth', at=0.4, color='white')],
      clock=[('p103', 'US$135–160 MILLION')], credit=MAPCREDIT)
scene([104], 'photo', img=300, kb=dict(z0=1.05, z1=1.2, c0=(0.5, 0.5), c1=(0.6, 0.5)), chip='FUGRO EQUATOR · SOUTHERN INDIAN OCEAN', mood='sad',
      ann=[dict(type='label', xy=(0.06, 0.82), text='17 January 2017 · "suspended"', at='@suspended', color='red', size=36)])
scene([105, 106, 107], 'board', head='The evidence · chapter four', title='What the sea floor told us', question=Q, mood='sad',
      items=[dict(tag='Searched', text='120,000 km² along the 7th arc. Nothing.', at=0.5, color='white'),
             dict(tag='Not searched', text='25,000 km² to the north. Never funded.', at='@twenty', color='red'),
             dict(tag='Meanwhile', text='The sea was giving something back', at='p107', color='amber')],
      cols=3, sfx=[('p106', 'hit', 0.5)])

# ======================================================================================
chapter('Chapter five', 'What The Sea Gave Back', sub='Debris on the far side of an ocean', mood='sad', stakes=7)
scene([109, 110], 'map', view=[(0, 56.0, -21.0, 6.0), ('end', 55.6, -21.0, 3.0)], mood='sad', chip='SAINT-ANDRÉ · RÉUNION · 29 JULY 2015',
      markers=[dict(lon=REUNION[0], lat=REUNION[1], label='Saint-André', at=0.5, color='red')], credit=MAPCREDIT)
scene([111, 112], 'map', view=[(0, 74.0, -26.0, 48.0)], mood='sad', chip='RÉUNION ↔ SEARCH AREA',
      markers=[dict(lon=REUNION[0], lat=REUNION[1], label='Réunion', at=0.3, color='red', side='l')],
      areas=[dict(pts=AREA_1417, color='amber', at=0.3, label='SEARCH AREA', lx=-150)],
      measures=[dict(a=REUNION, b=(91.0, -35.0), label='~4,000 KM', at=1.0)],
      places=[(62.0, -15.5, 'FLAPERON · CONFIRMED SEPT 2015', 'p112+6', 22, True)], credit=MAPCREDIT)
scene([113, 114], 'photo', img=4, kb=dict(z0=1.0, z1=1.12, c0=(0.5, 0.4), c1=(0.5, 0.35)), chip='PRAY FOR MH370 · 2014', mood='sad')
scene([115, 116, 117], 'photo', img=441, kb=dict(z0=1.0, z1=1.18, c0=(0.5, 0.5), c1=(0.6, 0.5)), chip='VILANCULOS · MOZAMBIQUE · ' + FILE, mood='hope',
      ann=[dict(type='label', xy=(0.06, 0.82), text='"NO STEP"', at='@No', color='amber', size=52, mono=True)])
scene([118, 119], 'photo', img=58, kb=dict(z0=1.05, z1=1.2, c0=(0.5, 0.5), c1=(0.5, 0.45)), chip='DEBRIS · MOZAMBIQUE · 2016', mood='sad',
      ann=[dict(type='label', xy=(0.06, 0.82), text='676EB · flap track fairing', at='@six', color='amber', size=34, mono=True)])
scene([120, 121, 122], 'map', view=[(0, 53.0, -20.0, 66.0)], mood='sad', chip='DEBRIS FINDS · 2015–2017',
      markers=[dict(lon=REUNION[0], lat=REUNION[1], label='Flaperon', at=0.3, color='red', side='l'),
               dict(lon=VILANCULOS[0], lat=VILANCULOS[1], label='Stabiliser panel', at=0.8, color='amber'),
               dict(lon=MOSSEL[0], lat=MOSSEL[1], label='Engine cowling', at='@Mossel', color='amber'),
               dict(lon=RODRIGUES[0], lat=RODRIGUES[1], label='Interior panel', at='@Rodrigues', color='amber'),
               dict(lon=PEMBA[0], lat=PEMBA[1], label='Wing flap', at='@Pemba', color='red')],
      areas=[dict(pts=AREA_1417, color='dim', at=0.2, fill=0.15)],
      routes=[dict(pts=[(90.0, -34.0), (75.0, -30.0), (62.0, -24.0), (52.0, -20.0)], color='cyan', at='p122', until='end-1', dash=(12, 10),
                   label='DRIFT', label_at=1)],
      credit=MAPCREDIT)
scene([123, 124], 'map', view=[(0, 96.0, -33.0, 26.0)], mood='hope', chip='CSIRO DRIFT STUDY · 2017',
      areas=[dict(pts=AREA_1417, color='dim', at=0.2, fill=0.15, label='SEARCHED', lx=-150)],
      markers=[dict(lon=CSIRO[0], lat=CSIRO[1], label='35.6°S 92.8°E', at='p124', color='red', mono=True, side='l')],
      routes=[dict(pts=SOUTH7, color='red', at=0.2, until=2.0, alpha=0.6)], credit=MAPCREDIT)
scene([125, 126, 127], 'board', head='The flap', title='How did it hit the water?', mood='tension',
      items=[dict(tag='Finding', text='Wing flap most likely retracted', at=0.5, color='white'),
             dict(tag='Many investigators', text='Uncontrolled high-speed dive after fuel ran out', at='p126', color='amber'),
             dict(tag='Larry Vance', text='Flown into the water under control', at='p127', color='red')],
      cols=3, glow_newest=True)
scene([128, 129, 130], 'map', view=[(0, 96.0, -31.0, 30.0)], mood='hope', chip='OCEAN INFINITY · SEABED CONSTRUCTOR · 2018',
      areas=[dict(pts=AREA_1417, color='dim', at=0.2, fill=0.15),
             dict(pts=AREA_2018, color='cyan', at='p130', label='2018 · >80,000 KM²', lx=140, anchor='l')],
      markers=[dict(lon=CSIRO[0], lat=CSIRO[1], at=0.4, color='red')], credit=MAPCREDIT)
scene([131, 132, 133], 'board', head='The evidence · chapter five', title='What the debris told us', question='WHO?', mood='dread',
      items=[dict(tag='Debris', text='27 significant pieces · 3 confirmed · 7 almost certain', at=0.4, color='white'),
             dict(tag='Searches', text='2014–17 and 2018. No aircraft.', at='p132', color='red'),
             dict(tag='Open', text='Not where. Who?', at='p133', color='amber', size=44)],
      cols=3, sfx=[('p133', 'hit', 0.6)])

# ======================================================================================
chapter('Chapter six', 'Who Turned The Plane?', sub='The evidence, exhibit by exhibit', mood='dread', stakes=8)
scene([135, 136, 137], 'quote', mood='tension',
      lines=[dict(text='SAFETY INVESTIGATION REPORT · 30 JULY 2018', at=0.3, size=34, color='dim'),
             dict(text='Diverted manually.', at='p136', size=72, weight='Bold', color='white'),
             dict(text='By whom, and why: not determined.', at='p137', size=56, weight='Bold', color='red')])
scene([138, 139, 140], 'board', head='Exhibit one', title='Three systems went quiet', question='WHO?', mood='dread',
      items=[dict(tag='01:07', text='ACARS data link: last message', at='@ACARS', color='white'),
             dict(tag='01:21', text='Transponder: off', at='@transponder', color='red'),
             dict(tag='02:25', text='Satellite unit: power back on', at='@satellite', color='amber')],
      cols=3, note='Final report: "likely… turned off manually or power interrupted"')
scene([141, 142], 'map', view=[(0, 104.2, 7.6, 6.0)], mood='dread', chip='EXHIBIT TWO · THE HANDOVER',
      markers=[dict(lon=IGARI[0], lat=IGARI[1], label='IGARI', at=0.3, color='red', mono=True),
               dict(lon=102.6, lat=8.8, label='Kuala Lumpur: "Good night"', at='@goodbye', color='white', side='l', pulse=False),
               dict(lon=105.6, lat=8.8, label='Ho Chi Minh: no contact', at='@hello', color='cyan', pulse=False)],
      routes=[dict(pts=[OUTBOUND[1], IGARI, (103.75, 7.08), (103.45, 7.12), (102.9, 6.7)], color='red', at=0.5, until='p142', plane=True)],
      places=[(104.3, 6.45, 'BELONGED TO NO ONE', '@belonged', 30, True)], credit=MAPCREDIT)
scene([143, 144], 'quote', mood='dread',
      lines=[dict(text='THE QUESTION CHANGES', at=0.3, size=36, color='dim'),
             dict(text='Not a simple failure.', at='@simple', size=64, weight='Bold', color='white'),
             dict(text='Made quiet, one system at a time.', at='@quiet', size=64, weight='Bold', color='amber'),
             dict(text='Not only where. Who.', at='p144', size=76, weight='Bold', color='red')],
      sfx=[('p144', 'boom', 0.7)])
scene([145], 'map', view=[(0, 95.0, -14.0, 80.0)], mood='dread', chip='EXHIBIT THREE · THE ROUTE',
      routes=[dict(pts=RADAR, color='red', at=0.3, until=4.0), dict(pts=SOUTH, color='amber', at=4.0, until='end-1', dash=(12, 10), plane=True)],
      places=[(78.0, -24.0, 'ONE OF THE EMPTIEST PLACES ON EARTH', 9.0, 22)], credit=MAPCREDIT)
scene([146, 147, 148, 149], 'board', head='Exhibit four · the people', title='What the police found', question='WHO?', mood='tension',
      items=[dict(tag='Passengers', text='All cleared, including the two stolen passports', at='p147', color='green', stamp='CLEARED', stamp_at='p147+3', stamp_color='green'),
             dict(tag='Cargo', text='Mangosteens and batteries examined', at='@cargo', color='green', stamp='CLEARED', stamp_at='@cargo+1', stamp_color='green'),
             dict(tag='Crew finances', text='No significant transactions (2015 report)', at='p148', color='white'),
             dict(tag='CCTV', text='No significant change in the pilots\' behaviour', at='p149', color='white')],
      cols=2)
scene([150, 151, 152], 'photo', img=212, kb=dict(z0=1.05, z1=1.25, c0=(0.5, 0.5), c1=(0.5, 0.45)), chip='BOEING 777 FLIGHT DECK · ' + FILE, mood='dread',
      ann=[dict(type='label', xy=(0.06, 0.78), text='2016 report: deleted simulator route into the southern Indian Ocean', at='p151', color='amber', size=30),
           dict(type='label', xy=(0.06, 0.86), text='Final report: no conclusion drawn', at='p152+4', color='white', size=30)])
scene([153, 154], 'quote', mood='sad',
      lines=[dict(text='TONY ABBOTT · 2020', at=0.3, size=34, color='dim'),
             dict(text='Top levels of the Malaysian government believed it was murder-suicide.', at=0.8, size=44, weight='Bold', color='white'),
             dict(text='The captain\'s family has always rejected that. No investigation has concluded it.', at='p154', size=38, color='amber')])
scene([155, 156, 157], 'board', head='Other explanations', title='What else fits?', mood='tension',
      items=[dict(tag='Fire / electrical', text='Forced a turn back, then overcame the crew', at='@fire', color='amber'),
             dict(tag='Hypoxia', text='Unconscious crew, autopilot flying on', at='@loss', color='cyan'),
             dict(tag='ATSB', text='Southern leg: unresponsive crew "best fit"', at='p156', color='white'),
             dict(tag='But', text='Who flew the first hour by hand?', at='p157+4', color='red')],
      cols=2)
scene([158, 159, 160, 161], 'stat', items=[dict(value='2 h', label='Voice recorder', at='@cockpit', color='white', size=110),
                                           dict(value='Every input', label='Data recorder', at='@data', color='amber', size=110)],
      mood='dread', sfx=[('p161', 'hit', 0.5)])

# ======================================================================================
chapter('Epilogue', 'The Last Patch Of Sea', sub='December 2026', mood='sad', stakes=9)
scene([163], 'photo', img=487, kb=dict(z0=1.0, z1=1.12, c0=(0.5, 0.35), c1=(0.5, 0.3)), chip='ANTHONY LOKE · TRANSPORT MINISTER · ' + FILE, mood='calm',
      ann=[dict(type='label', xy=(0.06, 0.82), text='"No find, no fee" · US$70 million', at='@Seventy', color='white', size=34)])
scene([164, 165, 166], 'map', view=[(0, 96.0, -33.0, 22.0)], mood='tension', chip='OCEAN INFINITY · 2025–2026',
      areas=[dict(pts=AREA_1417, color='dim', at=0.2, fill=0.12), dict(pts=AREA_2018, color='dim', at=0.2, fill=0.12),
             dict(pts=AREA_2025, color='amber', at=0.8, label='15,000 KM² CONTRACT AREA', lx=150, anchor='l')],
      clock=[(0.5, 'MAR 2025'), ('@thirty', 'DEC 2025'), ('@twenty', '23 JAN 2026 · 7,571 KM²')],
      credit=MAPCREDIT, sfx=[('p166', 'hit', 0.6)])
scene([167], 'quote', mood='sad',
      lines=[dict(text='OCEAN INFINITY · MARCH 2026', at=0.2, size=34, color='dim'),
             dict(text='"It isn\'t where we looked."', at=0.8, size=76, weight='Bold', color='white')])
scene([168, 169], 'sonar', head='Now · December 2026', title='Armada 86 05: the last 7,428 km²', mood='tension', ship='ARMADA 86 05', seed=21,
      readouts=[dict(text='CONTRACT TO 30 JUNE 2027', at=0.6, color='white'), dict(text='UP TO 60 DAYS AT SEA', at='p169', color='amber')],
      note='Schematic · not to scale', amb='ocean')
scene([170, 171], 'photo', img=1, kb=dict(z0=1.0, z1=1.12, c0=(0.5, 0.45), c1=(0.5, 0.4)), chip='PRAY FOR MH370 · SABAH · 2014', mood='sad')
scene([172], 'title', title='GOOD NIGHT, MALAYSIAN THREE SEVEN ZERO', sub='239 PEOPLE · STILL MISSING', img=161, mood='sad', tail=3.0,
      foot='Sources and image credits are in the description.', sfx=[('end-3', 'boom', 0.6)])
