"""Scene plan for OVERSPEED. Paragraph indices refer to build/tts/index.json (chapter headings count).
Image ids refer to assets/images.json (Wikimedia Commons: public domain, CC0, CC BY, CC BY-SA).
Time specs: seconds, 'pN' (+/-), '@word', 'f0.5', 'end-2'.
"""

# ---- geography (WGS84 lon, lat) --------------------------------------------------------------
AUS = (-97.6699, 30.1945)      # Austin-Bergstrom International
MYEH = (-76.6835, 25.4749)     # North Eleuthera
CRASH = (-80.1131, 26.6329)    # NTSB map point, Greenacres
PBI = (-80.0956, 26.6832)
NAPLES = (-81.795, 26.142)
DIRECT = [AUS, (-92.0, 28.95), (-86.0, 27.65), (-80.11, 26.24), MYEH]
FLOWN = [AUS, (-92.0, 28.95), (-86.0, 27.65), (-82.2, 26.9), CRASH]   # schematic: actual track not released

GULF = (-87.5, 27.6, 26.0)
FLORIDA = (-81.0, 26.8, 7.0)
PALM = (-80.12, 26.64, 0.55)

S = []


def scene(paras, vis, **kw):
    d = dict(paras=list(paras), vis=vis); d.update(kw); S.append(d)


def chapter(num, title, sub=None, mood=None, stakes=None):
    S.append(dict(paras=[], vis='chapter', num=num, title=title, sub=sub, dur=4.2, stakes=stakes,
                  sfx=[(0.0, 'whoosh', 0.5), (0.7, 'hit', 0.55)], mood=mood))


FILE = 'FILE PHOTO · NOT THIS ACCIDENT'

# ======================================================================================
# COLD OPEN
# ======================================================================================
scene([1], 'clock', time='12:47:00', tick=True, label='Sunday 1 November 2026 · 35,000 ft over South Florida', mood='dread',
      sfx=[(0.2, 'static', 0.5), ('p1+1', 'tick', 0)], amb='jet')
scene([2, 3], 'storm', head='35,000 feet', mood='dread', amb='jet', zero_at=0.5, forty_at=1.0, updraft_at=0.8, jet_at=1.2,
      sfx=[(1.0, 'thunder', 0.5)])
scene([4, 5, 6], 'quote', radio='red', who='N722BD → AIR TRAFFIC CONTROL · ≈12:48', mood='dread',
      lines=[dict(text='"In an overspeed condition…"', at='p5-0.2', size=76, weight='Bold', color='red'),
             dict(text='"…descending."', at='p5+1.2', size=60, weight='Bold', color='white'),
             dict(text='MAYDAY', at='p6', size=44, color='red')],
      sfx=[(0.0, 'static', 0.6), ('p5-0.3', 'clacker', 0.6), ('p6', 'hit', 0.7)])
scene([7, 8], 'everest', fall_at='p7+0.5', fall_dur=5.0, mood='dread', sfx=[('p7+0.4', 'wind', 0.8), ('p8', 'hit', 0.5)])
scene([9], 'photo', img=82, kb=dict(z0=1.05, z1=1.18, c0=(0.5, 0.55), c1=(0.5, 0.5)), chip='MILITARY TRAIL · GREENACRES, FLORIDA',
      mood='sad', amb='rain', sfx=[(0.0, 'boom', 0.7)])
scene([10, 11], 'people', total=9, per=1, cols=9, grid=170, dot=62, x0=280, y0=470, head='On board', title='Nine people. Two pilots. Seven passengers.', mood='sad',
      groups=[(2, 'amber', 0.6, '2 PILOTS'), (7, 'white', 1.6, '7 PASSENGERS · 2 OF THEM SMALL CHILDREN')])
scene([12], 'photo', img=88, kb=dict(z0=1.0, z1=1.12, c0=(0.55, 0.5), c1=(0.6, 0.48)), chip='N722BD · LEARJET 60', mood='dread',
      ann=[dict(type='label', xy=(0.06, 0.82), text='The most important piece was found miles away.', at='p12', color='red', size=34)])
scene([], 'title', title='OVERSPEED', sub='THE LAST TWO MINUTES OF A LEARJET OVER FLORIDA', img=86, mood='dread',
      sfx=[(0.0, 'riser', 0.4), ('end-3.2', 'boom', 0.9)], dur=6.5, tail=3.5)

# ======================================================================================
chapter('Chapter one', 'Sunday Morning', mood='calm', stakes=1)
scene([14, 15], 'photo', img=29, kb=dict(z0=1.15, z1=1.0, c0=(0.5, 0.35), c1=(0.5, 0.4)), chip='AUSTIN-BERGSTROM INTERNATIONAL · TEXAS', mood='calm')
scene([16], 'map', view=[(0, *GULF), ('end', -84.0, 27.2, 22.0)], mood='calm', chip='PLANNED: AUSTIN → NORTH ELEUTHERA',
      routes=[dict(pts=DIRECT, color='cyan', at=0.6, until='end-1', label='≈1,300 MILES', label_at=2, plane=True, dash=(14, 10))],
      markers=[dict(lon=AUS[0], lat=AUS[1], label='Austin', at=0.3, color='cyan'),
               dict(lon=MYEH[0], lat=MYEH[1], label='North Eleuthera', at='@Eleuthera', color='cyan', side='l')],
      places=[(-89.5, 26.0, 'GULF OF MEXICO', 0.5, 26), (-76.5, 29.0, 'ATLANTIC', 0.5, 26), (-81.6, 28.3, 'FLORIDA', 1.0, 24)])
scene([17], 'people', total=7, per=1, cols=7, grid=200, dot=70, x0=360, y0=470, head='The passengers', title='Seven passengers.', mood='calm',
      groups=[(4, 'white', '@family', 'A FAMILY OF FOUR · CHILDREN AGED 4 AND 2'), (1, 'amber', '@caretaker', 'THE CHILDREN’S CARETAKER'),
              (2, 'cyan', '@more', 'TWO MORE PASSENGERS')])
scene([18, 19, 20], 'photo', img=85, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.45, 0.5)), chip='N722BD · SINT MAARTEN, BEFORE THE ACCIDENT',
      mood='calm', ann=[dict(type='label', xy=(0.06, 0.82), text='Aurora Aviation, dba Upper Jets · Part 135 charter', at='p18', color='amber', size=30)])
scene([21, 22, 23], 'points', head='NTSB Most Wanted List · 2019–2020', title='"Improve the safety of Part 135 aircraft flight operations"',
      items=[('Flight data monitoring programmes', 'p22'), ('Safety management systems for small operators', 'p22+2'),
             ('!Some adopted. Some not.', 'p22+5')], mood='calm')
scene([24, 25, 26, 27], 'crew', head='The flight deck', title='Two pilots. Two different jobs.', mood='calm',
      seats=[dict(role='PILOT FLYING', name='Jeffrey Gregory · 55', at='p25', color='amber', duties=['Hands on the controls', 'Flies the aircraft']),
             dict(role='PILOT MONITORING', name='Nathalia Filgueiras · 20', at='p26', color='cyan', duties=['Radios · checklists', 'Watches the instruments'])],
      note='Roles as stated by the Palm Beach County Sheriff’s Office')
scene([28, 29, 30, 31], 'map', view=[(0, *GULF), ('end', -84.5, 27.4, 18.0)], mood='calm', amb='jet', chip='SUNDAY 1 NOVEMBER 2026 · MORNING',
      routes=[dict(pts=DIRECT, color='dim', at=0.3, until=1.5, dash=(14, 10), alpha=0.6),
              dict(pts=FLOWN[:4], color='cyan', at='p29', until='end-1', plane=True, label='ROUTE SCHEMATIC', label_at=1)],
      markers=[dict(lon=AUS[0], lat=AUS[1], label='Austin', at=0.2, color='cyan')],
      places=[(-89.5, 26.0, 'GULF OF MEXICO', 0.5, 26), (-81.6, 28.3, 'FLORIDA', 1.0, 24)],
      credit='Map: Natural Earth. Route schematic: the flown track has not been released.')

# ======================================================================================
chapter('Chapter two', 'The Lear', mood='hope', stakes=2)
scene([33, 34], 'photo', img=23, kb=dict(z0=1.0, z1=1.18, c0=(0.5, 0.5), c1=(0.55, 0.45)), chip='LEARJET 23 · THE FIRST LEARJETS, 1963', mood='hope')
scene([35, 36], 'photo', img=22, kb=dict(z0=1.12, z1=1.0, c0=(0.5, 0.4), c1=(0.5, 0.5)), chip='GATES LEARJET 23 · MUSEUM DISPLAY', mood='hope',
      ann=[dict(type='label', xy=(0.06, 0.82), text='First flight: 7 October 1963 · Wichita, Kansas', at='p35+1', color='amber', size=30)])
scene([37], 'photo', img=7, kb=dict(z0=1.0, z1=1.15, c0=(0.45, 0.5), c1=(0.5, 0.45)), chip='LEARJET 60 · FAA CERTIFIED JANUARY 1993', mood='hope')
scene([38], 'stat', items=[dict(value=300, fmt='{:,.0f}+', label='Learjet 60s built', at=0.4, color='white'),
                           dict(value=1993, fmt='{:.0f}', label='FAA type certificate', at=1.6, color='amber')], mood='hope')
scene([39, 40], 'jet', head='The machine', title='Learjet 60, side view', mood='hope',
      callouts=[('cockpit', '@slender'), ('wing', '@Swept'), ('engine', '@engines'), ('fin', '@tall'), ('stab', '@T-tail'),
                ('elevator', 'p40+1')], highlight_at='p40+1')
scene([41, 42, 43], 'jet', head='Pitch control', title='Pull back: elevator up, tail down, nose up.', mood='hope',
      pitch=[(0.5, 0, 0), ('p41+1', 0, 0), ('p41+3', 9, -14), ('p41+6', 9, -14), ('p41+8', -7, 11), ('p42+1', 0, 0)],
      highlight_at='p43', note='Illustration · deflections exaggerated')

# ======================================================================================
chapter('Chapter three', 'High and Fast', mood='tension', stakes=3)
scene([45, 46, 47], 'photo', img=11, kb=dict(z0=1.0, z1=1.2, c0=(0.5, 0.5), c1=(0.55, 0.45)), chip='LEARJET 60 IN FLIGHT', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.82), text='35,000 ft: outside air around −50 °C', at='p46+3', color='cyan', size=30)])
scene([48, 49, 50, 51], 'envelope', mood='tension', corner_at='@coffin', dot_at='p51')
scene([52], 'photo', img=58, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.5, 0.55)), chip='LEARJET 60 FLIGHT DECK', mood='tension')
scene([53, 54, 55], 'envelope', head='Overspeed', title='Past the edge of the band.', mood='tension', corner_at=0.3, dot_at=0.5,
      over_at='p54', sfx=[('@clacker', 'clacker', 0.5), ('p55', 'hit', 0.5)])
scene([56, 57, 58], 'envelope', head='The climb', title='Higher means a narrower band.', mood='tension', corner_at=0.3, dot_at=0.5,
      climb_at='p57', note='Illustrative curves · not Learjet 60 data · not a finding')

# ======================================================================================
chapter('Chapter four', 'The Weather', mood='tension', stakes=4)
scene([60, 61], 'photo', img=113, kb=dict(z0=1.0, z1=1.12, c0=(0.6, 0.5), c1=(0.62, 0.55)), chip='SATELLITE · FLORIDA THUNDERSTORMS (FILE)', mood='tension',
      amb='storm')
scene([62], 'photo', img=101, kb=dict(z0=1.0, z1=1.2, c0=(0.5, 0.6), c1=(0.5, 0.4)), chip='CUMULONIMBUS', mood='tension', amb='storm')
scene([63, 64, 65, 66], 'storm', mood='tension', zero_at='p64', forty_at='p66', updraft_at='p63', jet_at='p66+2', amb='storm')
scene([67, 68], 'photo', img=99, kb=dict(z0=1.0, z1=1.18, c0=(0.5, 0.5), c1=(0.5, 0.35)), chip='STORM TOPS FROM ABOVE', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.82), text='160+ engine power-loss events traced to ice-crystal clouds', at='p68+2', color='amber', size=30)])
scene([69, 70], 'stat', items=[dict(value='AF447', label='2009 · speed sensors iced', at=0.5, color='white'),
                               dict(value=228, fmt='{:.0f}', label='killed', at='@No', color='red')], mood='dread')
scene([71, 72], 'quote', attrib='NTSB Board Member Tom Chapman · briefing', attrib_at='p72+4', mood='tension',
      lines=[dict(text='−47 °C. Yet "light clear ice".', at=0.4, size=56, weight='Bold', color='white'),
             dict(text='"We have to determine what the weather', at='p72+2', size=44, color='white'),
             dict(text='conditions were like at altitude."', at='p72+2.4', size=44, color='white')])
scene([73, 74], 'photo', img=93, kb=dict(z0=1.1, z1=1.0, c0=(0.5, 0.5), c1=(0.5, 0.5)), chip='THUNDERSTORM (FILE PHOTO)', mood='tension', amb='storm',
      ann=[dict(type='label', xy=(0.06, 0.82), text='Storm cell before the descent: reported, not confirmed by NTSB', at='p73+1', color='red', size=30)])

# ======================================================================================
chapter('Chapter five', 'Seventy Seconds', mood='dread', stakes=6)
ALT = dict(pts=[(0, 35000), (60, 35000), (112, 35000), (116, 35250), (186, 8750), (240, 0)], range=(0, 250), wobble=350, unknown_after=186,
           ticks=[(0, '12:46'), (60, '12:47'), (120, '12:48'), (180, '12:49'), (240, '12:50')])
scene([76, 77], 'map', view=[(0, *FLORIDA), ('end', -80.4, 26.7, 3.2)], mood='dread', amb='jet', chip='≈12:46 · 35,000 FT',
      routes=[dict(pts=FLOWN[2:], color='cyan', at=0.3, until='end-1', plane=True)],
      markers=[dict(lon=PBI[0], lat=PBI[1], label='Palm Beach Intl', at='p77', color='white', side='r')],
      places=[(-81.0, 27.0, 'LAKE OKEECHOBEE', 0.5, 20), (-79.4, 26.2, 'ATLANTIC', 0.5, 24)],
      credit='Map: Natural Earth. Track schematic.')
scene([78, 79, 80, 81], 'altitude', head='The last minutes', title='What the NTSB has described', mood='dread', amb='jet',
      draw_at=0.3, draw_dur='p81+3', **{**ALT, 'pts': [(0, 35000), (60, 35000), (112, 35000), (116, 35250), (126, 31500)], 'range': (0, 130),
                                         'ticks': [(0, '12:46'), (60, '12:47'), (120, '12:48')]},
      events=[(60, 'ICE · TURBULENCE · ±700 FT', '@clear', 'amber'), (100, 'REQUEST 37,000 · APPROVED', '@approves', 'cyan'),
              (116, '< 30 S LATER: DESCENT · MAYDAY', 'p81+2', 'red')])
scene([82, 83, 84], 'quote', mood='dread', attrib='The international distress call', attrib_at='p82+2',
      lines=[dict(text='MAYDAY', at=0.3, size=120, weight='Bold', color='red'), dict(text='m’aidez · help me', at='@French', size=40, color='white'),
             dict(text='AVIATE · NAVIGATE · COMMUNICATE', at='p83+2', size=36, color='amber')])
scene([85], 'quote', radio='red', who='N722BD · ≈12:48 · AS QUOTED BY THE NTSB', mood='dread',
      lines=[dict(text='"in an overspeed condition descending"', at='p85+2', size=58, weight='Bold', color='red')],
      sfx=[(0.0, 'static', 0.5), ('p85+1.8', 'clacker', 0.6)])
scene([86, 87, 88], 'altitude', head='According to the FAA', title='35,250 ft → 8,750 ft', mood='dread', draw_at=0.0, draw_dur='p86+6',
      **{**ALT, 'range': (90, 250), 'ticks': [(120, '12:48'), (180, '12:49'), (240, '12:50')]},
      events=[(116, 'DESCENT BEGINS', 0.3, 'red'), (186, 'NO PUBLIC DATA BELOW 8,750 FT', 'p87', 'dim')],
      sfx=[('p86', 'wind', 0.7)])
scene([89, 90], 'bars', head='Descent rates', title='Ten times an airliner. Three times an emergency descent.', mood='dread',
      rows=[('Normal airliner descent', 2000, '≈2,000 ft/min', '@normal', 'dim'), ('Steep emergency descent', 6000, '≈6,000 ft/min', '@emergency', 'amber'),
            ('N722BD (FAA figures)', 22700, '>20,000 ft/min', 'p90', 'red')])
scene([91, 92], 'jet', head='The fall', title='Forces it was never meant to see.', mood='dread', pitch=[(0, -14, 0), ('end', -32, 0)], cx=900, cy=640, length=980,
      sfx=[(0.0, 'wind', 0.8), ('p92+1', 'boom', 0.9)], note='Illustration · attitude not known')

# ======================================================================================
chapter('Chapter six', 'Military Trail', mood='sad', stakes=7)
scene([94, 95], 'map', view=[(0, *FLORIDA), ('p94+3', -80.2, 26.62, 1.5)], places=[(-79.75, 26.45, 'ATLANTIC', 0.5, 24), (-80.42, 26.75, 'PALM BEACH COUNTY', 1.0, 22)], mood='sad', amb='rain', chip='≈12:50 EST · GREENACRES, PALM BEACH COUNTY',
      markers=[dict(lon=CRASH[0], lat=CRASH[1], label='Impact · South Military Trail', at='p94+3', color='red'),
               dict(lon=PBI[0], lat=PBI[1], label='Palm Beach Intl', at='p94+5', color='white', side='r', pulse=False)],
      credit='Map: Natural Earth. Impact point from the NTSB case page.')
scene([96], 'photo', img=40, kb=dict(z0=1.0, z1=1.0, c0=(0.15, 0.5), c1=(0.85, 0.5)), chip='JOHN I. LEONARD HIGH SCHOOL', mood='sad')
scene([97, 98], 'photo', img=83, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.45), c1=(0.5, 0.4)), chip='SOUTHBOUND MILITARY TRAIL · AFTER THE CRASH', mood='sad', amb='rain')
scene([99], 'stat', items=[dict(value=600, fmt='≈{:,.0f}', label='residents moved out (county count)', at=0.4, color='white'),
                           dict(value=77, fmt='{:.0f}', label='mobile homes', at=1.8, color='amber')], mood='sad')
scene([100, 101], 'people', total=9, per=1, cols=9, grid=170, dot=62, x0=280, y0=470, head='1 November 2026', title='All nine on board were killed.', mood='sad',
      groups=[(9, 'red', 0.5, 'IDENTIFIED 4 NOVEMBER · SHERIFF, MEDICAL EXAMINER, FBI')])
scene([102, 103], 'photo', img=76, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.45, 0.45)), chip=FILE + ' · NTSB INVESTIGATOR', mood='sad',
      ann=[dict(type='label', xy=(0.06, 0.82), text='Go-team of ≈20 · investigator-in-charge Timothy Monville', at='p102+1', color='amber', size=30)])
scene([104], 'photo', img=84, kb=dict(z0=1.05, z1=1.2, c0=(0.5, 0.5), c1=(0.5, 0.45)), chip='MILITARY TRAIL & CRESTHAVEN · ROAD CLOSED', mood='sad', amb='rain')

# ======================================================================================
chapter('Chapter seven', 'The Piece Miles Away', mood='dread', stakes=8)
scene([106, 107, 108, 109], 'rings', head='The debris', title='Something that is not in the wreckage field.', mood='dread',
      ring_at='p109', pieces_at='p108')
scene([110, 111], 'jet', head='Breakup before impact', title='The only way there is through the air.', mood='dread',
      detach_at='p110+2', sfx=[('p110+2', 'hit', 0.6)])
scene([112], 'quote', attrib='NTSB Board Member Tom Chapman', attrib_at=2.0, mood='dread',
      lines=[dict(text='"a very important piece of evidence"', at=0.6, size=58, weight='Bold', color='white')])
scene([113, 114], 'jet', head='The left elevator', title='The control that points the nose.', mood='dread',
      highlight_at=0.3, cx=720, callouts=[('elevator', 0.6, 'LEFT ELEVATOR · 3 PIECES')])
scene([115, 116, 117], 'quote', attrib='NTSB Board Member Tom Chapman, on the left elevator', attrib_at='p116+3', mood='dread',
      lines=[dict(text='"I don’t know that it would’ve been effective', at='p116', size=50, weight='Bold', color='white'),
             dict(text='even if it had still been attached."', at='p116+1.2', size=50, weight='Bold', color='red')])

# ======================================================================================
chapter('Chapter eight', 'The Noise', mood='tension', stakes=8)
scene([119, 120, 121, 122, 123], 'points', head='What the internet decided', title='…and what is actually known.', mood='tension',
      items=[('Blamed: the 20-year-old co-pilot', '@twenty'), ('NASA Administrator Isaacman defended her publicly', 'p121'),
             ('Licence at 17, 1,300+ hours: her mother, not yet official', 'p122'),
             ('Sheriff: captain = pilot flying · co-pilot = pilot monitoring', 'p123'), ('!NTSB: no finding on who did what', 'p123+4')])
scene([124, 125, 126, 127], 'points', head='Theories', title='Every one begins with the answer.', mood='tension',
      items=[('Linked to a presidential visit: NTSB found no evidence', 'p124'), ('The weather alone', 'p125'), ('The ice', '@ice'),
             ('The jet', 'p125+2.5'), ('!Probable cause: NOT DETERMINED', 'p127')])
scene([128, 129, 130], 'cheese', title='An accident is almost never one thing.', mood='sad',
      slices=[('Weather', 0.4), ('Machine', 0.8), ('People', 1.2), ('Procedures', 1.6), ('Rules', 2.0)], align_at='p129', shoot_at='p129+2.5')

# ======================================================================================
chapter('Chapter nine', 'Separation, Not Sequence', mood='tension', stakes=9)
scene([132, 133], 'photo', img=65, kb=dict(z0=1.0, z1=1.18, c0=(0.5, 0.5), c1=(0.55, 0.5)), chip=FILE + ' · NTSB', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.82), text='It proves separation. Not sequence.', at='p132+3', color='red', size=38)])
scene([134, 135, 136], 'sequence', head='Same wreckage. Two crashes.', mood='tension',
      a=['Elevator problem first', 'Nose drops', '!Overspeed', 'The fall'], b=['Dive starts first', '!Overspeed', 'Elevator torn off', 'The fall'],
      a_title='STORY A', b_title='STORY B', a_at='p134', b_at='p135', step=1.4, join_at='p136')
scene([137, 138, 139, 140, 141], 'timeline', head='What broke first?', title='A few seconds of sequence, 35,000 feet up.', mood='tension',
      events=[('12:47', 0, 'Ice · turbulence reported', 'p137', 'amber'), ('+?', 1, 'Climb approved', 'p137+2', 'cyan'),
              ('<30 s', 2, 'Descent · mayday · overspeed', 'p138', 'red'), ('?', 3, 'Elevator separates', 'p139', 'red'),
              ('≈1 min', 4, 'Impact', 'p140', 'white')], range=(0, 4))

# ======================================================================================
chapter('Chapter ten', 'Reading the Metal', mood='tension', stakes=9)
scene([143, 144, 145], 'fracture', mood='tension', a_at='p144', b_at='p145')
scene([146], 'photo', img=54, kb=dict(z0=1.0, z1=1.3, c0=(0.5, 0.5), c1=(0.5, 0.5)), chip='FRACTURE SURFACE · ELECTRON MICROSCOPE (FILE)', mood='tension')
scene([147, 148, 149, 150, 151], 'jet', head='Flutter', title='A vibration that feeds itself.', mood='tension', flutter_at='p148+2',
      note='Illustration · not a finding')
scene([152, 153], 'photo', img=79, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.5, 0.45)), chip=FILE + ' · NTSB', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.82), text='Parties: FAA · operator · Bombardier · engine maker', at='p153', color='amber', size=30)])

# ======================================================================================
chapter('Chapter eleven', 'The Box', mood='sad', stakes=9)
scene([155, 156, 157], 'photo', img=50, kb=dict(z0=1.0, z1=1.18, c0=(0.5, 0.5), c1=(0.5, 0.45)), chip='COCKPIT VOICE RECORDER OF N722BD · NTSB', mood='sad',
      ann=[dict(type='label', xy=(0.06, 0.82), text='Recovered at the initial impact site · announced 9 November', at='p157', color='amber', size=30)])
scene([158], 'photo', img=51, kb=dict(z0=1.0, z1=1.12, c0=(0.5, 0.3), c1=(0.5, 0.25)), chip='NTSB VEHICLE RECORDERS LAB · WASHINGTON, D.C.', mood='sad')
scene([159], 'stat', items=[dict(value=3400, fmt='{:,.0f} g', label='impact survival test', at=0.6, color='white'),
                            dict(value=1100, fmt='{:,.0f} °C', label='fire for an hour', at=2.4, color='red')], mood='sad')
scene([160, 161], 'photo', img=60, kb=dict(z0=1.0, z1=1.2, c0=(0.5, 0.5), c1=(0.5, 0.55)), chip='COCKPIT VOICE RECORDER OF N722BD · NTSB', mood='sad')
scene([162, 163, 164], 'photo', img=59, kb=dict(z0=1.1, z1=1.0, c0=(0.5, 0.45), c1=(0.5, 0.5)), chip='COCKPIT VOICE RECORDER OF N722BD · NTSB', mood='sad',
      ann=[dict(type='label', xy=(0.06, 0.82), text='Usable audio? Not yet stated · FDR? Not stated', at='p162', color='red', size=30)])
scene([165, 166, 167], 'points', head='What a voice recorder cannot tell', title='The pieces may be enough. They may not.', mood='sad',
      items=[('No instrument readings', 'p165+1'), ('No control positions', 'p165+3'), ('No airspeed', 'p165+6'),
             ('Radar · radio tapes · wreckage', 'p166')])

# ======================================================================================
chapter('Epilogue', 'What We Know', mood='sad', stakes=10)
scene([169, 170, 171], 'photo', img=37, kb=dict(z0=1.0, z1=1.12, c0=(0.4, 0.6), c1=(0.45, 0.55)), chip='PALM BEACH COUNTY', mood='sad')
scene([172, 173, 174], 'photo', img=87, kb=dict(z0=1.0, z1=1.1, c0=(0.5, 0.5), c1=(0.55, 0.5)), chip='N722BD', mood='sad')
scene([175, 176], 'altitude', head='12:47', title='Ice. Turbulence. A climb.', mood='sad', draw_at=0.2, draw_dur='end-0.5',
      **{**ALT, 'pts': [(0, 35000), (60, 35000), (112, 35000)], 'range': (0, 130), 'ticks': [(0, '12:46'), (60, '12:47'), (120, '12:48')]},
      events=[(60, '"LIGHT CLEAR ICE"', 'p175', 'amber'), (100, 'CLIMB APPROVED', 'p175+3', 'cyan')])
scene([177], 'quote', radio='red', who='LESS THAN THIRTY SECONDS LATER', mood='dread',
      lines=[dict(text='"In an overspeed condition.', at='@overspeed', size=66, weight='Bold', color='red'),
             dict(text='Descending."', at='@Descending', size=66, weight='Bold', color='white')],
      sfx=[(0.0, 'static', 0.5), ('@overspeed', 'clacker', 0.4)])
scene([178], 'photo', img=59, kb=dict(z0=1.0, z1=1.25, c0=(0.5, 0.5), c1=(0.5, 0.45)), chip='WASHINGTON, D.C.', mood='sad',
      sfx=[('end-1', 'boom', 0.7)], tail=3.0)
