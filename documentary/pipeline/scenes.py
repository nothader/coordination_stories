"""Scene plan for HARMONY. Each scene covers a range of narration paragraphs (indices into build/tts/index.json).

Image ids refer to entries in assets/images.json (Wikimedia Commons, CC-licensed). Time specs:
  number = seconds from scene start, 'pN' = start of paragraph N (+/- offset, e.g. 'p42+1.5'),
  '@word' = first spoken occurrence of word in the scene, 'f0.5' = fraction of scene duration, 'end-2'.
"""

# ---- geography (approximate, WGS84) -------------------------------------------------
CIVITAVECCHIA = (11.786, 42.093)
SAVONA = (8.480, 44.307)
GIGLIO_PORTO = (10.9218, 42.3601)
LE_SCOLE = (10.9257, 42.3553)
GABBIANARA = (10.9216, 42.3658)
LIVORNO = (10.310, 43.548)
GENOA = (8.93, 44.41)
ROME = (12.496, 41.903)

PLANNED = [CIVITAVECCHIA, (11.55, 42.17), (11.25, 42.27), (11.03, 42.37), (10.80, 42.55), (10.55, 42.80),
           (10.30, 43.10), (9.80, 43.60), (9.20, 44.05), SAVONA]
DEVIATION = [(11.25, 42.27), (11.10, 42.30), (10.99, 42.33), (10.955, 42.345), LE_SCOLE]
DRIFT = [LE_SCOLE, (10.9275, 42.3585), (10.9262, 42.3625), (10.9252, 42.3675), (10.9268, 42.3715),
         (10.9290, 42.3728), (10.9285, 42.3705), (10.9250, 42.3685), GABBIANARA]
APPROACH = [(10.975, 42.336), (10.955, 42.343), (10.938, 42.349), (10.930, 42.3525), LE_SCOLE]
TOW = [GIGLIO_PORTO, (10.80, 42.55), (10.30, 43.10), (9.80, 43.60), (9.20, 44.05), GENOA]

WIDE = (10.4, 43.0, 7.0)
TUSCANY = (11.0, 42.45, 1.9)
GIGLIO = (10.905, 42.355, 0.17)
CLOSE = (10.926, 42.362, 0.05)

S = []


def scene(paras, vis, **kw):
    d = dict(paras=list(paras), vis=vis); d.update(kw); S.append(d)


def chapter(num, title, sub=None, mood=None, stakes=None):
    S.append(dict(paras=[], vis='chapter', num=num, title=title, sub=sub, dur=4.2, stakes=stakes,
                  sfx=[(0.0, 'whoosh', 0.5), (0.7, 'hit', 0.55)], mood=mood))


# ======================================================================================
# COLD OPEN
# ======================================================================================
scene([1], 'clock', time='01:46:00', tick=True, label='14 January 2012 · Livorno coast guard', mood='dread',
      sfx=[(0.2, 'static', 0.5), ('p1+1', 'tick', 0)], amb='room')
scene([2, 3, 4], 'photo', img=26, kb=dict(z0=1.25, z1=1.05, c0=(0.55, 0.55), c1=(0.5, 0.5)),
      chip='ISOLA DEL GIGLIO · TUSCANY', mood='dread', amb='ocean',
      ann=[dict(type='label', xy=(0.06, 0.82), text='The captain is not on his ship.', at='p3', color='red', size=34)])
scene([5], 'photo', img=19, kb=dict(z0=1.05, z1=1.3, c0=(0.5, 0.5), c1=(0.55, 0.4)), chip='01:46 · STILL ON BOARD: 100+',
      mood='dread', amb='ocean', sfx=[(1.0, 'creak', 0.5)])
scene([6, 7, 8], 'quote', radio='red', who='LIVORNO COAST GUARD → CAPTAIN · 01:46', mood='dread',
      lines=[dict(text='"Vada a bordo, cazzo!"', at='p7-0.3', size=84, weight='Bold', color='red'),
             dict(text='"Get back on board. Damn it."', at='p7+0.6', size=44, color='white')],
      sfx=[(0.0, 'static', 0.6), ('p7-0.4', 'hit', 0.7)])
scene([9], 'title', title='HARMONY', sub='THE NIGHT THE COSTA CONCORDIA WENT DOWN', img=33,
      mood='dread', sfx=[('p9', 'riser', 0.4), ('end-3.2', 'boom', 0.9)], tail=3.5)

# ======================================================================================
chapter('Chapter one', 'A Ship Called Harmony', mood='calm', stakes=1)
scene([11], 'photo', img=82, kb=dict(z0=1.0, z1=1.14, c0=(0.45, 0.5), c1=(0.55, 0.5)), chip='COSTA CONCORDIA · 2008',
      mood='calm', amb='ocean', credit=True)
scene([12], 'scale', at0='@built', at1='@Titanic-1', at2='@Titanic', mood='calm')
scene([13], 'stat', items=[dict(value=450, fmt='€{:,.0f}M', label='Cost to build', at=0.4, color='white'),
                           dict(value=3780, label='Passenger capacity', at='@three', color='white'),
                           dict(value=1100, fmt='{:,.0f}', label='Crew capacity', at='@crew', color='white')],
      img=66, mood='calm')
scene([14], 'quote', img=117, mood='calm',
      lines=[dict(text='CONCORDIA', at=0.5, size=110, weight='Black', color='white', type=1.2),
             dict(text='(Latin) — harmony · agreement · "hearts together"', at='@Agreement', size=36, color='dim'),
             dict(text='"…continuing harmony, unity, and peace between European nations."', at='@continuing', size=44, color='amber')],
      attrib='Costa Cruises, on the choice of name', attrib_at='@continuing+3')
scene([15, 16], 'photo', img=116, kb=dict(z0=1.1, z1=1.25, c0=(0.5, 0.35), c1=(0.5, 0.45)), chip='LAUNCH · GENOA · 2005',
      mood='calm', sfx=[('@break', 'hit', 0.35)])
scene([17], 'photo', img=62, kb=dict(z0=1.0, z1=1.12), chip='2006 – 2012 · MEDITERRANEAN', mood='calm', amb='ocean',
      seq=[(0, 62), ('f0.33', 193), ('f0.66', 205)])
scene([18], 'map', view=[(0, *WIDE), ('end', 11.0, 42.6, 3.0)], mood='calm',
      chip='FRIDAY 13 JANUARY 2012 · 19:18', places=[(12.6, 41.95, 'ROME', 0.5, 24), (9.1, 42.2, 'CORSICA', 0.5, 26), (11.3, 43.3, 'TUSCANY', 0.5, 26)],
      markers=[dict(lon=CIVITAVECCHIA[0], lat=CIVITAVECCHIA[1], label='Civitavecchia', at='@Civitavecchia', color='cyan')],
      sfx=[(0.5, 'horn', 0.35)], amb='ocean')
scene([19], 'people', total=4229, per=5, head='On board', title='4,229 people. More than 60 nationalities.',
      groups=[(3206, 'white', '@passengers', '3,206 PASSENGERS'), (1023, 'amber', '@crew', '1,023 CREW')], mood='calm')
scene([20], 'people', total=3206, per=5, head='The safety drill', title='Scheduled for the next day.',
      groups=[(600, 'red', '@six', '~600 PASSENGERS · NO DRILL YET')], mood='tension')

# ======================================================================================
chapter('Chapter two', 'The Salute', mood='calm', stakes=2)
scene([22, 23, 24], 'map', view=[(0, *WIDE), ('p23', 10.9, 42.6, 2.2)], mood='calm', amb='ocean',
      routes=[dict(pts=PLANNED, color='cyan', at=0.6, until='p23', label='PLANNED ROUTE', label_at=6, ship=True)],
      markers=[dict(lon=SAVONA[0], lat=SAVONA[1], label='Savona', at='@Savona', color='cyan'),
               dict(lon=CIVITAVECCHIA[0], lat=CIVITAVECCHIA[1], label='Civitavecchia', at=0.3, color='cyan'),
               dict(lon=GIGLIO_PORTO[0], lat=GIGLIO_PORTO[1], label='Isola del Giglio', at='@Giglio', color='amber', side='l')],
      measures=[dict(a=(10.93, 42.36), b=(11.03, 42.37), label='~8 km', at='p23+1.2')])
scene([25], 'photo', img=292, kb=dict(z0=1.0, z1=1.15, c0=(0.4, 0.5), c1=(0.6, 0.5)), chip='THE "INCHINO" · SAIL-BY SALUTE',
      mood='calm', sfx=[('@horn', 'horn', 0.4)], amb='ocean')
scene([26], 'photo', img=312, kb=dict(z0=1.05, z1=1.18), chip='GIGLIO PORTO', mood='calm',
      ann=[dict(type='label', xy=(0.05, 0.75), text='14 AUG 2011 · DAYLIGHT · APPROVED', at='@August', mono=True, color='amber')])
scene([27], 'photo', img=301, kb=dict(z0=1.0, z1=1.2, c0=(0.5, 0.5), c1=(0.45, 0.55)), chip='13 JAN 2012 · NIGHT · WINTER',
      mood='tension', ann=[dict(type='label', xy=(0.05, 0.78), text='"Not a programmed route for passing the island" — Costa', at='@programmed', color='red', size=28)])
scene([28], 'map', view=[(0, *TUSCANY), ('end', 11.0, 42.33, 0.7)], mood='tension', clock=[(0, '21:10')],
      routes=[dict(pts=PLANNED[:5], color='cyan', at=0, until=0.01, dash=(14, 10), alpha=0.6),
              dict(pts=DEVIATION, color='red', at=0.8, until='end-0.5', ship=True, label='DEVIATION', label_at=2)],
      markers=[dict(lon=GIGLIO_PORTO[0], lat=GIGLIO_PORTO[1], label='Giglio Porto', at=0.2, color='amber', side='l')])
scene([29, 30], 'photo', img=115, kb=dict(z0=1.05, z1=1.25, c0=(0.5, 0.45), c1=(0.5, 0.4)), chip='THE BRIDGE',
      mood='tension', ann=[dict(type='label', xy=(0.05, 0.70), text='Captain Francesco Schettino · 11 years with Costa', at='@Schettino', size=28),
                           dict(type='label', xy=(0.05, 0.78), text='Speed raised to ~16 knots (prosecutors)', at='@sixteen', color='red', size=28, mono=True)])
scene([31], 'chapterlet', text='CRACK #1', sub='THE BRIDGE TEAM', mood='tension', sfx=[(0.0, 'hit', 0.45)])
scene([32], 'network', title='A bridge is a team — on paper.', mood='tension',
      edges=[], node_at={}, truth_at=1e9, variant='bridge')
scene([33], 'quote', img=115, mood='tension',
      lines=[dict(text='"I was navigating by sight, because I knew those seabeds well."', at='@navigating', size=50)],
      attrib='Francesco Schettino, to investigators', attrib_at='@seabeds',
      sfx=[('@alarm', 'tick', 0.5)], chip='NAVIGATION ALARM: OFF', chip_color=None)
scene([34, 35], 'photo', img=116, kb=dict(z0=1.2, z1=1.45, c0=(0.5, 0.4), c1=(0.5, 0.35)), chip='READING GLASSES: IN CABIN',
      mood='tension', dark=0.7, ann=[dict(type='label', xy=(0.05, 0.78), text='"Check the radar for me" — per First Officer Ambrosio', at='@radar', size=28)])

# ======================================================================================
chapter('Chapter three', '21:45', mood='tension', stakes=4)
scene([37], 'map', view=[(0, *GIGLIO), ('end', 10.927, 42.358, 0.08)], mood='tension', amb='ocean',
      markers=[dict(lon=LE_SCOLE[0], lat=LE_SCOLE[1], label='LE SCOLE', at='@Scole', color='red', mono=True),
               dict(lon=GIGLIO_PORTO[0], lat=GIGLIO_PORTO[1], label='Giglio Porto', at=0.5, color='amber', side='l')],
      scale_km=1)
scene([38, 39], 'map', view=[(0, 10.94, 42.352, 0.09), ('end', 10.932, 42.355, 0.045)], mood='tension', clock=[(0, '21:44')],
      routes=[dict(pts=APPROACH, color='red', at=0.3, until='p39+3', ship=True, ship_size=14)],
      markers=[dict(lon=LE_SCOLE[0], lat=LE_SCOLE[1], label='LE SCOLE', at=0.3, color='red', mono=True)],
      sfx=[('p38', 'heartbeat', 0.5)], scale_km=0.5)
scene([40], 'pivot', at_turn='@pivots-0.5', mood='tension')
scene([41], 'photo', img=116, kb=dict(z0=1.3, z1=1.45, c0=(0.5, 0.5), c1=(0.5, 0.45)), dark=0.6, chip='THE HELMSMAN',
      mood='tension', ann=[dict(type='label', xy=(0.05, 0.72), text='Delay of a few seconds turning — disputed at trial', at='@seconds', size=28),
                           dict(type='label', xy=(0.05, 0.80), text='Expert: "made little difference"', at='@expert', color='amber', size=28)])
scene([42], 'clock', time='21:45:07', red=True, label='Port side strikes Le Scole', mood='dread',
      sfx=[('@struck', 'boom', 1.0), ('@struck+0.2', 'creak', 0.6)], tail=1.5)
scene([43], 'photo', img=45, kb=dict(z0=1.0, z1=1.2), chip='THE GASH · ~50 m', mood='dread', credit=True,
      ann=[dict(type='circle', xy=(0.5, 0.55), r=0.12, at='@chunk', label='Rock wedged in hull', color='red')])
scene([44, 45, 46, 47], 'compartments', at_design='p45+4', at_hit='p46', at_flood='p47', mood='dread',
      sfx=[('p46', 'boom', 0.5)])
scene([48, 49], 'photo', img=1, kb=dict(z0=1.1, z1=1.3), dark=0.55, chip='ENGINE ROOM → BRIDGE', mood='dread',
      blackout='p49+0.9', sfx=[('p49+0.9', 'boom', 0.4)], amb='room')

# ======================================================================================
chapter('Chapter four', '"An Electrical Failure"', mood='tension', stakes=5)
scene([51, 52], 'photo', img=200, kb=dict(z0=1.05, z1=1.25), chip='DINING ROOM · 21:45', mood='tension', dark=0.75,
      ann=[dict(type='label', xy=(0.05, 0.8), text='♪ "My Heart Will Go On" — passengers\' recollection', at='@Heart', color='amber', size=28)])
scene([53, 54], 'quote', mood='tension',
      lines=[dict(text='"Everything is under control."', at='@Everything', size=64, weight='Bold'),
             dict(text='"It\'s an electrical failure."', at='@electrical', size=64, weight='Bold', color='red')],
      attrib='Intercom announcement, as recalled by passengers', attrib_at='p54', sfx=[(0.1, 'static', 0.35)])
scene([55], 'chapterlet', text='CRACK #2', sub='THE TRUTH', mood='tension', sfx=[(0.0, 'hit', 0.45)])
scene([56, 57, 58, 59, 60, 61, 62], 'network', title='The truth stayed on the bridge.', mood='tension',
      node_at={'engine': 'p57', 'bridge': 'p57', 'crew': 'p56+3', 'pax': 'p56', 'cg': 'p58', 'costa': 'p60'}, truth_at='p57+1',
      edges=[dict(a='engine', b='bridge', msg='HULL BREACHED · FLOODING', at='@engine'),
             dict(a='bridge', b='cg', msg='22:12 "BLACKOUT"', at='p58+4', lie=True, lx=-120, ly=-40),
             dict(a='bridge', b='crew', msg='"UNDER CONTROL"', at='p59', lie=True),
             dict(a='crew', b='pax', msg='"RETURN TO CABINS"', at='p59+4', lie=True, ly=10),
             dict(a='bridge', b='costa', msg='3 CALLS', at='p60+2', lx=-30),
             dict(a='bridge', b='cg', msg='22:26 "TAKING ON WATER"', at='p62', ly=50, lx=160)],
      sfx=[('p58', 'static', 0.3), ('p62', 'static', 0.3)])
scene([63, 64], 'timeline', head='The lost hour', title='Each had a piece of the truth. Each waited.', mood='dread',
      range=(0, 70), events=[('21:45', 0, 'Impact', 0.3, 'red'), ('22:12', 27, 'Coast guard told "blackout"', 0.8, 'amber'),
                              ('22:26', 41, 'Captain admits water ingress', 1.3, 'amber'), ('22:50', 65, 'Abandon ship ordered', 1.8, 'red')],
      gap=dict(a=0, b=65, at='p64', label='65 MINUTES'), sfx=[('p64', 'hit', 0.6)])

# ======================================================================================
chapter('Chapter five', 'The Drift', mood='dread', stakes=6)
scene([66, 67, 68, 69], 'map', view=[(0, 10.93, 42.362, 0.06), ('p68', 10.927, 42.364, 0.045), ('end', 10.924, 42.365, 0.04)],
      mood='dread', amb='ocean', clock=[(0, '21:45'), ('p67+5', '22:00'), ('p68', '22:10'), ('p69+3', '22:30')],
      routes=[dict(pts=APPROACH, color='red', at=0, until=0.01, alpha=0.5),
              dict(pts=DRIFT, color='amber', at='p67', until='p69+5', ship=True, ship_size=14, label='DRIFT · NO PROPULSION', label_at=3, lx=30)],
      markers=[dict(lon=LE_SCOLE[0], lat=LE_SCOLE[1], label='IMPACT', at=0, color='red', mono=True, pulse=False),
               dict(lon=GIGLIO_PORTO[0], lat=GIGLIO_PORTO[1], label='Giglio Porto', at='@Porto', color='white', side='l', pulse=False),
               dict(lon=GABBIANARA[0], lat=GABBIANARA[1], label='Punta Gabbianara', at='@Gabbianara', color='amber', side='l')],
      scale_km=0.5)
scene([70, 71, 72, 73], 'list', angles=[(0, -3), ('@starboard', 0), ('@Ten', 10), ('@Fifteen', 15), ('@Twenty', 20), ('p72+6', 24), ('p73', 30)],
      warn_at='p72+6', mood='dread', sfx=[('p71', 'hit', 0.5), ('p72+6', 'creak', 0.5)])
scene([74], 'photo', img=53, kb=dict(z0=1.0, z1=1.22, c0=(0.5, 0.5), c1=(0.52, 0.48)), chip='22:44 · PUNTA GABBIANARA', mood='dread',
      credit=True, ann=[dict(type='label', xy=(0.05, 0.8), text='~20 m of water', at='@twenty', mono=True, color='amber')])

# ======================================================================================
chapter('Chapter six', 'Abandon Ship', mood='tension', stakes=7)
scene([76, 77], 'photo', img=16, kb=dict(z0=1.05, z1=1.2), chip='THE DECKS', mood='tension', credit=True,
      ann=[dict(type='label', xy=(0.05, 0.8), text='Staff Captain Roberto Bosio begins organising', at='@Bosio', size=28)])
scene([78, 79], 'clock', time='22:50:00', red=True, label='Abandon ship · 65 minutes after impact', mood='tension',
      sfx=[(0.2, 'hit', 0.6), (0.3, 'horn', 0.6)])
scene([80, 81], 'stat', items=[dict(value='30 min', label='Required: launch all survival craft', at=0.5, color='white'),
                               dict(value='>20°', label='List reached during evacuation', at='p81', color='red')], img=20, mood='tension')
scene([82], 'bars', head='Crew · ~40 nationalities', title='Who was on deck', mood='tension',
      rows=[('Filipino', 296, '296', '@Filipino', 'amber'), ('Indian', 202, '202', '@Indian', 'amber'),
            ('Indonesian', 170, '170', '@Most', 'amber'), ('Italian (incl. all officers) & others', 355, '~355', '@Italian', 'white')],
      note='Most spoke English. Very few spoke Italian. Officers gave orders in Italian.', note_at='@officers')
scene([83, 84], 'photo', img=17, kb=dict(z0=1.0, z1=1.25, c0=(0.4, 0.5), c1=(0.6, 0.5)), chip='LIFEBOATS · GIGLIO PORTO', mood='dread',
      credit=True, sfx=[('p84', 'creak', 0.4)], amb='ocean')
scene([85, 86], 'photo', img=9, kb=dict(z0=1.05, z1=1.2), chip='SURVIVORS · GIGLIO PORTO', mood='hope', credit=True)
scene([87, 88], 'photo', img=27, kb=dict(z0=1.0, z1=1.18, c0=(0.6, 0.5), c1=(0.45, 0.5)), chip='LIFEBOATS MOORED IN THE HARBOUR', mood='sad',
      credit=True, amb='ocean')

# ======================================================================================
# CLIMB re-cut: island rescue (night) -> captain leaves + 01:46 call (peak) -> dawn count -> 32 dead
chapter('Chapter seven', 'The Island', mood='tension', stakes=7)
scene([103, 104], 'photo', img=21, kb=dict(z0=1.0, z1=1.2, c0=(0.5, 0.45), c1=(0.5, 0.55)), chip='GIGLIO · POP. ~1,400', mood='tension', credit=True)
scene([105], 'photo', img=28, kb=dict(z0=1.05, z1=1.2), chip='GIGLIO PORTO · NIGHT OF 13–14 JAN', mood='tension', credit=True)
scene([106], 'photo', img=5, kb=dict(z0=1.05, z1=1.25), chip='DEPUTY MAYOR MARIO PELLEGRINI', mood='tension', credit=True,
      ann=[dict(type='label', xy=(0.05, 0.8), text='On board with Officer Simone Canessa until 05:30', at='@shoulder', size=28)])
scene([107], 'photo', img=14, kb=dict(z0=1.05, z1=1.25), chip='FIREFIGHTERS · 5 HELICOPTERS', mood='tension', credit=True)

# ======================================================================================
chapter('Chapter eight', '"Vada a bordo"', mood='dread', stakes=8)
scene([90, 91], 'clock', time='23:30:00', label='Captain off the ship (investigators)', mood='dread', sfx=[(0.2, 'hit', 0.4)])
scene([92, 93], 'people', total=4229, per=5, head='Still on board', title='At least 300 people.', mood='dread',
      groups=[(300, 'red', 'p93', '~300 STILL ON BOARD')])
scene([94, 95, 96, 97, 98], 'photo', img=19, kb=dict(z0=1.1, z1=1.35, c0=(0.45, 0.5), c1=(0.55, 0.45)), chip='ROPE LADDER · THE BOW', mood='dread',
      credit=True, dark=0.7, sfx=[('p94', 'static', 0.4)],
      ann=[dict(type='label', xy=(0.05, 0.72), text='Capt. Gregorio De Falco · Livorno', at='@Falco', size=28)])
scene([99, 100, 101], 'quote', radio='red', who='DE FALCO → SCHETTINO · RECORDED CALL · 01:46', mood='dread',
      lines=[dict(text='"You go on board. It is an order."', at='p99', size=48),
             dict(text='"Now I\'m in charge."', at='@charge-0.3', size=48),
             dict(text='"Vada a bordo, cazzo!"', at='@Vada-0.2', size=90, weight='Bold', color='red')],
      sfx=[(0.0, 'static', 0.5), ('@Vada-0.3', 'hit', 0.8)])

# ======================================================================================
chapter('Chapter nine', 'Thirty-Two', mood='sad', stakes=9)
scene([108, 109, 110], 'timeline', head='The rescue', title='Seven hours.', mood='dread', range=(0, 420),
      events=[('21:45', 0, 'Impact', 0.3, 'red'), ('22:50', 65, 'Abandon ship', 0.6, 'red'), ('01:04', 199, '~100 still on board', '@1:04', 'amber'),
              ('03:44', 359, '40–50 still on board', '@3:44', 'amber'), ('04:46', 421, 'Logged "complete"', '@4:46', 'green')],
      sfx=[('p110', 'hit', 0.4)])
scene([111], 'photo', img=13, kb=dict(z0=1.05, z1=1.2), chip='+24 HOURS · STILL FINDING SURVIVORS', mood='sad', credit=True)
scene([115, 116], 'people', total=32, per=1, head='The dead', title='27 passengers. 5 crew.', mood='sad',
      groups=[(27, 'white', 0.5, '27 PASSENGERS'), (5, 'amber', '@five', '5 CREW')])
scene([117, 118], 'photo', img=52, kb=dict(z0=1.0, z1=1.25), chip='JANUARY – MARCH 2012 · THE SEARCH', mood='sad', credit=True, amb='ocean')
scene([119], 'photo', img=54, kb=dict(z0=1.05, z1=1.2), chip='3 NOVEMBER 2014', mood='sad', credit=True,
      ann=[dict(type='label', xy=(0.05, 0.8), text='Russel Rebello · waiter · last of the 32 found', at='@Rebello', size=28)])

# ======================================================================================
chapter('Chapter ten', 'Raising a Giant', mood='tension', stakes=8)
scene([121], 'photo', img=164, kb=dict(z0=1.0, z1=1.18), chip='PELAGOS SANCTUARY · 2,380 t OF FUEL', mood='tension', credit=True, amb='ocean')
scene([123], 'photo', img=183, kb=dict(z0=1.0, z1=1.2, c0=(0.4, 0.5), c1=(0.6, 0.5)), chip='THE HULL IS COLLAPSING UNDER ITS OWN WEIGHT', mood='tension', credit=True)
scene([124, 125, 126, 127, 128], 'parbuckle', mood='tension',
      steps=[('p125', 'Anchor the hull to the island.'), ('p126', 'Build an underwater platform.'), ('p127', 'Weld sponsons to the port side.'),
             ('p128', 'Pull. Then let the water finish the roll.')], sfx=[('p128+3', 'creak', 0.5)])
scene([129, 130], 'photo', img=126, kb=dict(z0=1.0, z1=1.15), chip='16 SEPTEMBER 2013 · LIVE', mood='tension', credit=True,
      seq=[(0, 126), ('p130', 131), ('@upright-1', 132)], sfx=[('@upright', 'hit', 0.4)])
scene([132, 133], 'map', view=[(0, *TUSCANY), ('p133+2', 9.9, 43.4, 3.2)], mood='calm', chip='JULY 2014 · FINAL VOYAGE',
      routes=[dict(pts=TOW, color='amber', at='p133', until='end-1', ship=True, label='TOW TO GENOA · ~170 nmi', label_at=3)],
      markers=[dict(lon=GENOA[0], lat=GENOA[1], label='Genoa', at='@Genoa', color='amber')],
      seq_after=None)
scene([134], 'bars', head='The bill', title='Built for €450M. Lost for ~$2B.', mood='calm',
      rows=[('Construction (2006)', 0.57, '€450M (~$0.57B)', 0.4, 'white'), ('Salvage', 1.2, '$1.2B', '@salvage', 'amber'),
            ('Total cost of the disaster', 2.0, '~$2B', '@total', 'red')])

# ======================================================================================
chapter('Chapter eleven', 'Blame', mood='tension', stakes=9)
scene([136, 137], 'bars', head='Plea bargains · July 2013', title='Five people. No prison time.', mood='tension',
      rows=[('Crisis coordinator (Costa)', 2.83, '2y 10m', '@Ferrarini', 'amber'), ('Hotel director', 2.5, '2y 6m', '@hotel', 'amber'),
            ('First officer / third officer / helmsman', 2.0, '1–2y', '@first', 'amber')],
      note='Sentences suspended — none served in prison.', note_at='@None')
scene([138, 139], 'bars', head='The company', title='Costa Cruises: a €1 million fine.', mood='tension',
      rows=[('Total cost of the disaster', 2000, '~$2,000M', 0.3, 'dim'), ('Costa Cruises fine', 1.1, '€1M', '@fine', 'red')],
      note='Less than 0.1% of the cost.', note_at='p139')
scene([140, 141, 142], 'stat', items=[dict(value=16, fmt='{:.0f} years', label='Schettino · sentence (2015, upheld 2017)', at='@sixteen', color='red')],
      img=33, mood='tension', sfx=[('@sixteen', 'hit', 0.5)])

# ======================================================================================
chapter('Chapter twelve', 'Anatomy of a Coordination Failure', mood='dread', stakes=10)
SL = [('Route', 'p149'), ('Bridge team', 'p150'), ('Technology', 'p151'), ('Design', 'p152'), ('Communication', 'p153'),
      ('Evacuation', 'p154'), ('Command', 'p155')]
scene([144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155], 'cheese', mood='dread',
      slices=[(n, 'p145+%.1f' % (1.5 + i * 1.6)) for i, (n, _) in enumerate(SL)],
      highlight=[a for _, a in SL], align_at='p148', shoot_at='p155+3', sfx=[('p147', 'riser', 0.3), ('p155+3', 'boom', 0.6)])
scene([156], 'timeline', head='What if', title='If the order had come at 22:10…', mood='sad', range=(0, 70),
      events=[('21:45', 0, 'Impact', 0.2, 'red'), ('22:10', 25, 'Hypothetical order', '@ten', 'green'), ('22:50', 65, 'Actual order', '@eleven', 'red')])
scene([157], 'photo', img=13, kb=dict(z0=1.0, z1=1.2), dark=0.6, chip='COORDINATION FAILURE', mood='sad', credit=True)
scene([158], 'photo', img=9, kb=dict(z0=1.15, z1=1.0), chip='COORDINATION FROM BELOW', mood='hope', credit=True)
scene([112, 113], 'photo', img=25, kb=dict(z0=1.0, z1=1.15), chip='GOLD MEDAL FOR CIVIL MERIT', mood='hope', credit=True,
      ann=[dict(type='label', xy=(0.05, 0.8), text='Lloyd\'s of London · Seafarers of the Year: the crew', at='@Lloyd', color='amber', size=28)])
scene([159, 160], 'stat', items=[dict(value='Muster before departure', label='Safety drill', at='@drill', size=56),
                                 dict(value='Route agreed', label='Bridge officers', at='@route', size=56),
                                 dict(value='Bridge access limited', label='During navigation', at='@Access', size=56)], mood='hope')

# ======================================================================================
chapter('Epilogue', 'Harmony', mood='sad', stakes=10)
scene([162, 163], 'photo', img=342, kb=dict(z0=1.0, z1=1.15), chip='GIGLIO PORTO · TODAY', mood='sad', credit=True, amb='ocean')
# LAND: end on the peak and cut the outro. Full image credits go in the video description (CREDITS.txt).
scene([164, 165, 166], 'title', title='CONCORDIA', sub='13 JANUARY 2012 · 32 LIVES', img=82, mood='sad', tail=4.0,
      foot='Sources & image credits (CC BY / BY-SA, Wikimedia Commons) in the description', sfx=[('p166', 'hit', 0.4)])
