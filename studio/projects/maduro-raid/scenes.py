"""Scene plan for THE NIGHT THEY TOOK MADURO. Paragraph indices refer to build/tts/index.json (chapter headings count).
Image ids refer to assets/images.json (Wikimedia Commons: public domain, CC0, CC BY, CC BY-SA).
Time specs: seconds, 'pN' (+/-), '@word', 'f0.5', 'end-2'.
Strike locations are as publicly reported; positions on the maps are approximate.
"""

# ---- geography (WGS84 lon, lat) --------------------------------------------------------------
CARACAS = (-66.90, 10.49)
TIUNA = (-66.917, 10.445)
CARLOTA = (-66.882, 10.486)
LAGUAIRA = (-66.94, 10.60)
HIGUEROTE = (-66.10, 10.46)
CATIA = (-67.03, 10.59)
CHARALLAVE = (-66.86, 10.24)
HATILLO = (-66.825, 10.425)
BARUTA = (-66.875, 10.43)
MAMO = (-67.02, 10.55)
SHIP = (-66.95, 11.35)            # USS Iwo Jima: schematic position, at sea north of Caracas
TRINIDAD = (-61.25, 10.55)
PANAMA = (-79.52, 8.98)
STEWART = (-74.10, 41.50)
MANHATTAN = (-74.00, 40.71)
BROOKLYN = (-74.01, 40.66)
DORAL = (-80.36, 25.82)
PALMBEACH = (-80.04, 26.68)
HAVANA = (-82.38, 23.13)
CUCUTA = (-72.50, 7.89)
IN_ROUTE = [SHIP, (-66.93, 10.95), (-66.92, 10.62), TIUNA]
OUT_ROUTE = [TIUNA, (-66.96, 10.63), (-67.0, 10.98), SHIP]

CARIB = (-70.0, 14.0, 26.0)
VENEZ = (-66.5, 8.0, 14.0)
VALLEY = (-66.92, 10.50, 1.3)
REGION = (-66.6, 10.55, 2.4)
NY = (-74.05, 41.1, 1.6)

S = []


def scene(paras, vis, **kw):
    d = dict(paras=list(paras), vis=vis); d.update(kw); S.append(d)


def chapter(num, title, sub=None, mood=None, stakes=None):
    S.append(dict(paras=[], vis='chapter', num=num, title=title, sub=sub, dur=4.2, stakes=stakes,
                  sfx=[(0.0, 'whoosh', 0.5), (0.7, 'hit', 0.55)], mood=mood))


FILE = 'FILE PHOTO'
MAPCREDIT = 'Map: Natural Earth · positions approximate'

# ======================================================================================
# COLD OPEN
# ======================================================================================
scene([1], 'clock', time='21:58', label='Friday 2 January 2026 · New York', mood='dread', show_sec=False,
      sfx=[(0.2, 'tick', 0.5)])
scene([2, 3], 'quote', mood='tension',
      lines=[dict(text='PREDICTION MARKET', at=0.3, size=40, color='dim'),
             dict(text='Elections · Interest rates · Wars', at='p2+2.5', size=44, color='white'),
             dict(text='"Maduro out of power by January 31?"', at='p3', size=64, weight='Bold', color='amber')])
scene([4, 5], 'odds', head='The market', title='"Yes" at seven cents', mood='dread', draw_at=0.3, draw_dur=5.0,
      bets=13, bets_at='p5+1', bet_step=0.22, sfx=[('p5+1', 'tick', 0.4)])
scene([6], 'photo', img=42, kb=dict(z0=1.2, z1=1.35, c0=(0.4, 0.5), c1=(0.5, 0.5)), chip='FORT TIUNA · CARACAS', mood='dread', dark=0.55,
      ann=[dict(type='label', xy=(0.06, 0.82), text='About three hours later, the lights go out.', at=0.6, color='red', size=38)],
      sfx=[('end-1.2', 'boom', 0.8)])
scene([7], 'photo', img=164, kb=dict(z0=1.05, z1=1.2, c0=(0.5, 0.5), c1=(0.55, 0.45)), chip='USS IWO JIMA · ' + FILE, mood='dread',
      ann=[dict(type='label', xy=(0.06, 0.82), text='Blindfolded. Grey tracksuit. A bottle of water.', at='@blindfolded', color='white', size=32)])
scene([8, 9], 'quote', mood='dread',
      lines=[dict(text='BY SPRING · UNDER ARREST', at=0.4, size=40, color='dim'),
             dict(text='Not a hacker.', at='@hacker', size=60, weight='Bold', color='white'),
             dict(text='Not a journalist.', at='@journalist', size=60, weight='Bold', color='white'),
             dict(text='A Special Forces soldier.', at='p9', size=72, weight='Bold', color='red'),
             dict(text='Prosecutors say he helped plan the raid.', at='@helped', size=36, color='dim')],
      sfx=[('p9', 'hit', 0.6)])
scene([10], 'title', title='THE NIGHT THEY TOOK MADURO', sub='CARACAS · 3 JANUARY 2026', img=42, mood='dread',
      sfx=[(0.0, 'riser', 0.4), ('end-3.2', 'boom', 0.9)], tail=3.0)

# ======================================================================================
chapter('Chapter one', 'The Bus Driver', mood='calm', stakes=1)
scene([12, 13], 'photo', img=37, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.4), c1=(0.5, 0.35)), chip='NICOLÁS MADURO · B. 1962, CARACAS', mood='calm',
      ann=[dict(type='label', xy=(0.06, 0.84), text='Bus driver → union organiser → Chávez loyalist', at='p13+3', color='amber', size=30)])
scene([14], 'photo', img=91, kb=dict(z0=1.1, z1=1.0, c0=(0.5, 0.4), c1=(0.5, 0.4)), chip='HUGO CHÁVEZ · PRESIDENT 1999–2013', mood='sad')
scene([15, 16], 'stat', items=[dict(value=1.5, fmt='{:.1f} pts', label='2013 margin', at='@election', color='white', size=100),
                               dict(value=300, fmt='{:.0f} bn', label='Barrels of proven oil', at='p16', color='amber', size=100),
                               dict(value=17, fmt='≈{:.0f}%', label='Of known world oil', at='@seventeen', color='amber', size=100)], mood='calm')
scene([17, 18], 'photo', img=664, kb=dict(z0=1.0, z1=1.18, c0=(0.4, 0.5), c1=(0.55, 0.5)), chip='PETARE · CARACAS', mood='sad',
      ann=[dict(type='label', xy=(0.06, 0.78), text='Inflation: > 100,000% a year', at='@Inflation', color='red', size=34),
           dict(type='label', xy=(0.06, 0.86), text='≈ 8 million people left', at='@eight', color='white', size=34)],
      sfx=[('p17', 'hit', 0.5)])
scene([], 'photo', img=104, kb=dict(z0=1.05, z1=1.15), chip='CÚCUTA · COLOMBIA–VENEZUELA BORDER · 2018', mood='sad', dur=4.0)
scene([19], 'photo', img=27, kb=dict(z0=1.0, z1=1.12, c0=(0.5, 0.45), c1=(0.45, 0.45)), chip='MADURO WITH VLADIMIR PUTIN', mood='tension')
scene([20, 21], 'timeline', head='Venezuela', title='Holding on', mood='tension', range=(2013, 2025),
      events=[('2013', 2013, 'Maduro elected', 0.3, 'white'), ('2014', 2014, 'Street protests', 'p20+0.5', 'red'),
              ('2017', 2017, 'Street protests', '@2017', 'red'), ('2019', 2019, 'Rival president recognised abroad', 1.0, 'amber')])
scene([], 'photo', img=28, kb=dict(z0=1.0, z1=1.12), chip='CARACAS · 2024 ELECTION CAMPAIGN', mood='tension', dur=3.5)
scene([22, 23], 'bars', head='Presidential election · 28 July 2024', title='Two results. One country.', mood='tension',
      rows=[('Official result (CNE) · Maduro', 51.2, 'declared winner', 'p22', 'red'),
            ('Opposition tally sheets · González', 67, '≈ two-thirds', 'p23', 'amber')],
      note='CNE never published the full tally · opposition sheets published online', note_at='p23+3')
scene([24], 'photo', img=34, kb=dict(z0=1.12, z1=1.0, c0=(0.5, 0.4), c1=(0.5, 0.4)), chip='MADURO ON STATE TELEVISION', mood='sad')

# ======================================================================================
chapter('Chapter two', 'The Indictment', mood='tension', stakes=2)
scene([26, 27], 'photo', img=307, kb=dict(z0=1.0, z1=1.12, c0=(0.5, 0.5), c1=(0.5, 0.4)), chip='US DISTRICT COURT · SOUTHERN DISTRICT OF NEW YORK', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.84), text='March 2020 · narco-terrorism, cocaine trafficking', at='p27', color='amber', size=30)])
scene([28, 29], 'quote', mood='tension',
      lines=[dict(text='"CARTEL OF THE SUNS"', at=0.3, size=72, weight='Bold', color='amber'),
             dict(text='A cartel — or a web of corrupt officers?', at='p28', size=40, color='dim'),
             dict(text='Not a president. A fugitive.', at='@fugitive-1', size=60, weight='Bold', color='red')],
      sfx=[('@fugitive-1', 'hit', 0.6)])
scene([30], 'photo', img=53, kb=dict(z0=1.0, z1=1.25, c0=(0.5, 0.5), c1=(0.5, 0.4)), chip='US STATE DEPARTMENT · REWARD', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.84), text='$50,000,000', at='@fifty', color='red', size=56)])
scene([31], 'map', view=[(0, *CARIB), ('end', -67.5, 13.0, 20.0)], mood='tension', chip='AUGUST 2025',
      markers=[dict(lon=CARACAS[0], lat=CARACAS[1], label='Caracas', at=0.3, color='white')],
      places=[(-73.0, 15.5, 'CARIBBEAN SEA', 0.5, 26), (-66.0, 6.5, 'VENEZUELA', 0.8, 26), (-80.5, 22.0, 'CUBA', 0.8, 20)],
      routes=[dict(pts=[(-74.5, 18.0), (-69.0, 13.6)], color='cyan', at=0.8, until='end-0.5', plane=False, label='US WARSHIPS', label_at=1.2, dash=(12, 8))],
      credit=MAPCREDIT)

# ======================================================================================
chapter('Chapter three', 'The Buildup', mood='tension', stakes=3)
scene([33, 34], 'photo', img=164, kb=dict(z0=1.15, z1=1.0, c0=(0.5, 0.5), c1=(0.5, 0.5)), chip='USS IWO JIMA · AMPHIBIOUS ASSAULT SHIP', mood='tension',
      amb='ocean')
scene([35], 'quote', mood='tension',
      lines=[dict(text='FROM SEPTEMBER 2025', at=0.3, size=40, color='dim'),
             dict(text='US strikes on small boats', at='@striking', size=70, weight='Bold', color='red'),
             dict(text='"carrying drugs" — Washington', at='@drugs', size=40, color='white')])
scene([36, 37], 'photo', img=637, kb=dict(z0=1.2, z1=1.4, c0=(0.5, 0.55), c1=(0.45, 0.6)), chip='CARACAS', mood='dread',
      ann=[dict(type='label', xy=(0.06, 0.84), text='"He rarely slept in the same place two nights running."', at='p37', color='white', size=30)])
scene([38, 39], 'map', view=[(0, *REGION), ('p38', *VALLEY), ('end', TIUNA[0], TIUNA[1] + 0.05, 0.9)], mood='tension', chip='FORT TIUNA · CARACAS',
      markers=[dict(lon=CARACAS[0], lat=CARACAS[1] + 0.03, label='Caracas', at=0.3, color='white', side='l'),
               dict(lon=TIUNA[0], lat=TIUNA[1], label='Fort Tiuna', at='p38', color='red')],
      places=[(-66.9, 10.75, 'CARIBBEAN SEA', 0.5, 22)], credit=MAPCREDIT)
scene([], 'quote', mood='tension', dur=4.5, tail=0,
      lines=[dict(text='"a very highly guarded fortress"', at=0.2, size=68, weight='Bold', color='amber')],
      attrib='The President, after the raid', attrib_at=1.0)
scene([40, 41], 'photo', img=680, kb=dict(z0=1.0, z1=1.18, c0=(0.5, 0.5), c1=(0.5, 0.45)), chip='US ARMY SPECIAL FORCES TRAINING · ' + FILE, mood='dread',
      ann=[dict(type='label', xy=(0.06, 0.84), text='A full-scale mock-up of the compound', at='@mock', color='amber', size=32)])
scene([42], 'map', view=[(0, *VENEZ)], mood='tension', chip='TRINIDAD AND TOBAGO · ACCESS AGREEMENT',
      markers=[dict(lon=TRINIDAD[0], lat=TRINIDAD[1], label='Trinidad and Tobago', at='@Trinidad', color='cyan', side='l'),
               dict(lon=CARACAS[0], lat=CARACAS[1], label='Caracas', at=0.3, color='white', side='l')],
      places=[(-66.0, 7.0, 'VENEZUELA', 0.5, 26), (-68.0, 13.0, 'CARIBBEAN SEA', 0.5, 22)], credit=MAPCREDIT)
scene([43], 'photo', img=235, kb=dict(z0=1.0, z1=1.15), chip='VENEZUELA’S NORTH COAST · FROM THE ISS', mood='tension', credit=True,
      ann=[dict(type='label', xy=(0.06, 0.84), text='Late December 2025 · first US strike on land', at=0.5, color='red', size=32)])
scene([44], 'photo', img=173, kb=dict(z0=1.0, z1=1.12, c0=(0.5, 0.45), c1=(0.55, 0.45)), chip='HEGSETH AND CAINE · US SOUTHERN COMMAND', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.84), text='OPERATION ABSOLUTE RESOLVE', at='@Absolute', color='red', size=40)],
      sfx=[('@Absolute', 'hit', 0.5)])
scene([45], 'photo', img=241, kb=dict(z0=1.0, z1=1.15), chip='LA GUAIRA PORT', mood='tension', amb='ocean',
      ann=[dict(type='label', xy=(0.06, 0.84), text='December 2025 · sanctioned tankers seized', at=0.5, color='amber', size=32)])
scene([46, 47, 48], 'quote', mood='tension',
      lines=[dict(text='Exile in Turkey?', at=0.4, size=56, color='white'),
             dict(text='NO.', at='@no', size=90, weight='Bold', color='red'),
             dict(text='"No crazy war."', at='p48', size=96, weight='Bold', color='amber')],
      attrib='Nicolás Maduro, in English', attrib_at='p48+0.6', sfx=[('p48', 'hit', 0.6)])

# ======================================================================================
chapter('Chapter four', 'Waiting for the Weather', mood='tension', stakes=4)
scene([50, 51], 'photo', img=637, kb=dict(z0=1.0, z1=1.2, c0=(0.3, 0.45), c1=(0.6, 0.4)), chip='CARACAS VALLEY · EL ÁVILA', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.84), text='Low cloud. Mountains. Night.', at='p51', color='amber', size=34)], amb='wind')
scene([52], 'quote', img=165, mood='tension',
      lines=[dict(text='The weather "broke just enough".', at='@weather', size=60, weight='Bold', color='white')],
      attrib='Gen. Dan Caine, Chairman of the Joint Chiefs', attrib_at='@weather+1')
scene([53], 'clock', time='22:46', label='Friday 2 January 2026 · Eastern Time · the order', red=True, show_sec=False, mood='dread',
      sfx=[('@10:46', 'hit', 0.7)])
scene([54], 'stat', items=[dict(value=150, fmt='{:.0f}+', label='Aircraft', at='@hundred', color='red'),
                           dict(value=20, fmt='{:.0f}', label='Bases', at='@twenty', color='white')], mood='dread')
scene([55], 'photo', img=498, kb=dict(z0=1.0, z1=1.18, c0=(0.5, 0.5), c1=(0.55, 0.5)), chip='F-22 RAPTOR · ' + FILE, mood='dread', amb='jet',
      ann=[dict(type='label', xy=(0.06, 0.80), text='F-22 · F-35 · Super Hornets · Growlers', at=0.5, color='white', size=30),
           dict(type='label', xy=(0.06, 0.87), text='B-1 · Hawkeyes · tankers · drones', at='p55+7', color='white', size=30)])
scene([], 'photo', img=547, kb=dict(z0=1.1, z1=1.0), chip='EA-18G GROWLER · ' + FILE, mood='dread', amb='jet', dur=3.5)
scene([], 'photo', img=182, kb=dict(z0=1.0, z1=1.1), chip='B-1B LANCER · ' + FILE, mood='dread', amb='jet', dur=3.5)
scene([56], 'photo', img=476, kb=dict(z0=1.0, z1=1.18, c0=(0.5, 0.5), c1=(0.45, 0.5)), chip='160TH SOAR "NIGHT STALKERS" · ' + FILE, mood='dread',
      ann=[dict(type='label', xy=(0.06, 0.84), text='MH-47 Chinooks · armed Black Hawks', at='@Chinooks', color='amber', size=32)], amb='heli')
scene([57], 'photo', img=443, kb=dict(z0=1.0, z1=1.12), chip='FOLEY SQUARE · NEW YORK', mood='dread',
      ann=[dict(type='label', xy=(0.06, 0.84), text='Someone had to read Maduro his rights.', at='@rights-1', color='white', size=32)])
scene([58], 'odds', head='Meanwhile', title='The last bet', mood='dread', draw_at=0, draw_dur=0.8, bets=13, bets_at=0.2, bet_step=0.05,
      events=[(12.92, 'LAST BET · ≈ 9:58 PM', '@last', 'amber', 'l'), (12.95, 'ORDER · 10:46 PM', '@order', 'red', 'r', 1)],
      sfx=[('@last', 'tick', 0.5)])

# ======================================================================================
chapter('Chapter five', 'The Last Time', mood='tension', stakes=5)
scene([60, 61], 'photo', img=221, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.4), c1=(0.5, 0.35)), chip='UNITED STATES V. NORIEGA', mood='tension', credit=True)
scene([62], 'map', view=[(0, -79.5, 9.0, 4.0)], mood='tension', chip='OPERATION JUST CAUSE · DECEMBER 1989',
      markers=[dict(lon=PANAMA[0], lat=PANAMA[1], label='Panama City', at=0.3, color='red')],
      places=[(-80.5, 10.8, 'CARIBBEAN SEA', 0.5, 22), (-79.5, 7.4, 'PACIFIC', 0.5, 22)], credit='Map: Natural Earth')
scene([], 'stat', items=[dict(value=27000, fmt='≈{:,.0f}', label='US troops · Panama 1989', at=0.3, color='white')], mood='tension', dur=3.2)
scene([63], 'photo', img=216, kb=dict(z0=1.0, z1=1.15), chip='CAPTURE OF NORIEGA · 82ND AIRBORNE MUSEUM', mood='tension', credit=True,
      ann=[dict(type='label', xy=(0.06, 0.84), text='Rock music. Day and night. Ten days.', at='@rock', color='amber', size=32)])
scene([64, 65], 'quote', mood='dread',
      lines=[dict(text='3 JANUARY 1990', at=0.3, size=84, weight='Bold', color='white'),
             dict(text='3 JANUARY 2026', at='p65', size=84, weight='Bold', color='red'),
             dict(text='Thirty-six years. To the day.', at='p65+1.5', size=40, color='dim')],
      sfx=[('p65', 'hit', 0.7)])
scene([66], 'bars', head='Panama 1989 vs Caracas 2026', title='Not an army. A team.', mood='dread',
      rows=[('Operation Just Cause · troops', 27000, '≈27,000', 0.4, 'white'),
            ('Absolute Resolve · on the ground', 200, 'a small force', '@small', 'red')],
      note='Ground force size not officially released', note_at='@small+1')

# ======================================================================================
chapter('Chapter six', 'Lights Out', mood='dread', stakes=6)
scene([68], 'clock', time='02:00', label='Saturday 3 January 2026 · Caracas', show_sec=False, mood='dread', sfx=[(0.3, 'hit', 0.5)])
scene([69, 70, 71, 72, 73], 'map', view=[(0, *VALLEY), ('p72', *REGION), ('p73', -66.9, 10.42, 1.3)], mood='dread', amb='wind',
      chip='3 JANUARY 2026 · REPORTED STRIKES', clock=[(0, '02:00'), ('p72', '02:10'), ('p73+5', '02:25')],
      markers=[dict(lon=TIUNA[0], lat=TIUNA[1], label='Fort Tiuna', at=0.5, color='white', side='l'),
               dict(lon=CARLOTA[0], lat=CARLOTA[1], label='La Carlota air base', at='@Carlota', color='red'),
               dict(lon=HIGUEROTE[0], lat=HIGUEROTE[1], label='Higuerote · Buk system', at='@Higuerote', color='red', side='l'),
               dict(lon=LAGUAIRA[0], lat=LAGUAIRA[1], label='La Guaira port', at='@port', color='red'),
               dict(lon=CHARALLAVE[0], lat=CHARALLAVE[1], label='Charallave', at='@Charallave', color='amber'),
               dict(lon=MAMO[0], lat=MAMO[1], label='Meseta de Mamo', at='@Mamo', color='amber', side='l'),
               dict(lon=BARUTA[0], lat=BARUTA[1], label='Baruta', at='@Baruta', color='amber', side='l'),
               dict(lon=HATILLO[0], lat=HATILLO[1], label='El Hatillo', at='@Hatillo', color='amber')],
      places=[(-66.6, 10.9, 'CARIBBEAN SEA', 0.5, 22)], credit=MAPCREDIT,
      sfx=[('p69+1.5', 'boom', 0.8), ('p70', 'boom', 0.6), ('@Carlota', 'boom', 0.5), ('@Higuerote', 'boom', 0.5)])
scene([74], 'photo', img=0, kb=dict(z0=1.0, z1=1.1), chip='MAP OF THE 3 JANUARY STRIKES', mood='sad', credit=True,
      ann=[dict(type='label', xy=(0.06, 0.84), text='Not every bomb found only soldiers.', at=0.5, color='red', size=34)])
scene([75, 76], 'quote', mood='dread',
      lines=[dict(text='A secret weapon?', at=0.5, size=48, color='dim'),
             dict(text='"They pressed buttons and nothing worked."', at='p76', size=62, weight='Bold', color='white')],
      attrib='The President, on a secret weapon · unconfirmed', attrib_at='p76+1', sfx=[('p75', 'static', 0.4)])
scene([77, 78], 'photo', img=222, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.6, 0.45)), chip='LA GUAIRA', mood='dread', credit=True,
      ann=[dict(type='label', xy=(0.06, 0.80), text='Air defences: did not stop a single aircraft.', at='@stop', color='amber', size=30),
           dict(type='label', xy=(0.06, 0.87), text='They were the door.', at='@door-0.6', color='red', size=44)],
      sfx=[('@door', 'hit', 0.6)])

# ======================================================================================
chapter('Chapter seven', 'Fort Tiuna', mood='dread', stakes=7)
scene([80], 'map', view=[(0, -66.93, 10.85, 1.8), ('end', TIUNA[0], TIUNA[1] + 0.12, 1.0)], mood='dread', amb='heli',
      chip='AIR ASSAULT · ROUTE SCHEMATIC',
      routes=[dict(pts=IN_ROUTE, color='cyan', at=0.3, until='end-0.5', plane=True, dash=(14, 10))],
      markers=[dict(lon=TIUNA[0], lat=TIUNA[1], label='Fort Tiuna', at=0.4, color='red')], credit=MAPCREDIT)
scene([81, 82], 'photo', img=662, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.4), c1=(0.5, 0.35)), chip='CW5 ERIC SLOVER', mood='dread',
      sfx=[('p82', 'gunfire', 0.5)])
scene([83, 84], 'photo', img=630, kb=dict(z0=1.0, z1=1.2, c0=(0.5, 0.5), c1=(0.5, 0.4)), chip='FAST-ROPE INSERTION · ' + FILE, mood='dread', amb='heli',
      ann=[dict(type='label', xy=(0.06, 0.80), text='Hit four times · leg and hip', at='p83', color='red', size=34),
           dict(type='label', xy=(0.06, 0.87), text='He held the hover.', at='p84', color='white', size=40)])
scene([85], 'photo', img=662, kb=dict(z0=1.2, z1=1.05, c0=(0.5, 0.35), c1=(0.5, 0.4)), chip='MEDAL OF HONOR · STATE OF THE UNION', mood='hope')
scene([86, 87], 'quote', mood='dread',
      lines=[dict(text='"overwhelming force"', at='@overwhelming', size=76, weight='Bold', color='red')],
      attrib='Gen. Dan Caine', attrib_at='@overwhelming+1', sfx=[('p86', 'gunfire', 0.5)])
scene([88, 89], 'people', total=79, per=1, cols=20, grid=72, dot=26, x0=300, y0=420, head='Killed that night', title='Guards and soldiers', mood='sad',
      groups=[(32, 'red', 'p88', '32 CUBAN SOLDIERS AND OFFICERS · NAMED BY CUBA'),
              (47, 'white', 'p89', '≈47 VENEZUELAN SOLDIERS · PER VENEZUELA')],
      note='Plus at least two civilians, per independent counts')
scene([90], 'photo', img=38, kb=dict(z0=1.0, z1=1.18), chip='FORT TIUNA', mood='dread', credit=True,
      ann=[dict(type='label', xy=(0.06, 0.84), text='Maduro and Cilia Flores', at='@Maduro', color='amber', size=36)])

# ======================================================================================
chapter('Chapter eight', 'Out Over the Water', mood='tension', stakes=8)
scene([92, 93, 94], 'map', view=[(0, TIUNA[0], TIUNA[1] + 0.15, 1.0), ('end', -66.95, 10.9, 1.8)], mood='tension', amb='heli',
      chip='EXTRACTION · ROUTE SCHEMATIC',
      routes=[dict(pts=OUT_ROUTE, color='amber', at='p92+1', until='p94+3', plane=True, dash=(14, 10))],
      markers=[dict(lon=TIUNA[0], lat=TIUNA[1], label='Fort Tiuna', at=0.2, color='red'),
               dict(lon=SHIP[0], lat=SHIP[1], label='USS Iwo Jima', at='p94', color='cyan')],
      places=[(-66.6, 11.1, 'CARIBBEAN SEA', 0.5, 22)], credit=MAPCREDIT, sfx=[('p93', 'gunfire', 0.4)])
scene([95], 'map', view=[(0, -74.0, 18.5, 30.0)], mood='tension', chip='WATCHING IN REAL TIME',
      routes=[dict(pts=[PALMBEACH, (-72.0, 18.0), CARACAS], color='dim', at=0.3, until='end-0.5', dash=(8, 8))],
      markers=[dict(lon=PALMBEACH[0], lat=PALMBEACH[1], label='Palm Beach, Florida', at=0.3, color='white', side='l'),
               dict(lon=CARACAS[0], lat=CARACAS[1], label='Caracas', at=0.6, color='red')], credit='Map: Natural Earth')
scene([96, 97], 'quote', img=460, mood='tension',
      lines=[dict(text='$50 million reward. Who gets it?', at=0.4, size=48, color='dim'),
             dict(text='"Nobody deserves it but us."', at='p97', size=72, weight='Bold', color='white')],
      attrib='The President', attrib_at='p97+1')
scene([98], 'clock', time='05:21', label='Saturday 3 January 2026 · Caracas · the announcement', show_sec=False, mood='tension',
      sfx=[('@5:21', 'hit', 0.5)])
scene([99], 'photo', img=164, kb=dict(z0=1.2, z1=1.35, c0=(0.5, 0.45), c1=(0.5, 0.5)), chip='USS IWO JIMA · ' + FILE, mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.78), text='Blindfold · headphones · grey tracksuit · water', at='@Blindfolded', color='white', size=30),
           dict(type='label', xy=(0.06, 0.86), text='The photo itself is not free-licensed', at='p99+2', color='dim', size=24)])
scene([100], 'photo', img=343, kb=dict(z0=1.0, z1=1.12, c0=(0.5, 0.4), c1=(0.5, 0.35)), chip='DELCY RODRÍGUEZ · VICE PRESIDENT', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.84), text='"Proof of life"', at='@proof', color='amber', size=40)])
scene([101, 102], 'map', view=[(0, *NY), ('p102', -74.02, 40.75, 0.9)], mood='tension', chip='3 JANUARY 2026 · EVENING',
      routes=[dict(pts=[STEWART, (-73.97, 41.2), (-73.95, 40.95), MANHATTAN], color='cyan', at='p102', until='p102+5', plane=True, dash=(12, 8))],
      markers=[dict(lon=STEWART[0], lat=STEWART[1], label='Stewart ANGB', at='@Stewart', color='cyan'),
               dict(lon=MANHATTAN[0], lat=MANHATTAN[1], label='Manhattan · DEA', at='@Manhattan', color='white', side='l'),
               dict(lon=BROOKLYN[0], lat=BROOKLYN[1] - 0.03, label='MDC Brooklyn', at='@Metropolitan', color='red')],
      credit=MAPCREDIT)
scene([103, 104], 'photo', img=309, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.5, 0.4)), chip='SDNY COURTHOUSE · LOWER MANHATTAN', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.84), text='Judge Alvin Hellerstein · 92', at='@Hellerstein', color='amber', size=32)])
scene([105], 'quote', mood='tension',
      lines=[dict(text='CARTEL OF THE SUNS', at=0.4, size=60, weight='Bold', color='white'),
             dict(text='"an organised cartel" → "a corrupt system of patronage"', at='@patronage-2', size=40, color='amber')])
scene([106, 107], 'quote', img=309, mood='dread',
      lines=[dict(text='"I am the president of Venezuela."', at='p106', size=60, weight='Bold', color='white'),
             dict(text='"I consider myself a prisoner of war."', at='@prisoner-0.5', size=60, weight='Bold', color='red'),
             dict(text='NOT GUILTY', at='p107', size=44, color='dim')],
      attrib='Nicolás Maduro, in court', attrib_at='p106+1', sfx=[('p107', 'hit', 0.5)])

# ======================================================================================
chapter('Chapter nine', 'The Morning After', mood='hope', stakes=9)
scene([109, 110], 'photo', img=352, kb=dict(z0=1.0, z1=1.15), chip='DORAL, FLORIDA', mood='hope', credit=True)
scene([], 'photo', img=1, kb=dict(z0=1.05, z1=1.15), chip='CÚCUTA, COLOMBIA · 3 JANUARY 2026', mood='hope', credit=True, dur=3.5)
scene([111, 112], 'photo', img=665, kb=dict(z0=1.0, z1=1.12), chip='CARACAS', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.80), text='"There\'s no dancing in the streets here."', at='@dancing-1', color='white', size=32),
           dict(type='label', xy=(0.06, 0.87), text='Police ordered to arrest supporters of the attack', at='p112', color='red', size=28)])
scene([113, 114], 'bars', head='Opinion · January 2026', title='Glad he is gone. Split on how.', mood='tension',
      rows=[('Venezuelans: want a new government', 90, '≈ 9 in 10', '@Nine', 'amber'),
            ('Americans: approve of the raid', 33, '≈ 1 in 3', 'p114', 'white'),
            ('Americans: disapprove', 33, '≈ 1 in 3', '@third', 'white')],
      note='Economist-commissioned poll; US polls varied', note_at='p114+2')
scene([115, 116], 'quote', mood='tension',
      lines=[dict(text='"run the country"', at='@run', size=72, weight='Bold', color='white')],
      attrib='The President, 3 January', attrib_at='@run+1', sfx=[('p115', 'hit', 0.4)])
scene([117, 118, 119], 'photo', img=340, kb=dict(z0=1.0, z1=1.18, c0=(0.5, 0.4), c1=(0.5, 0.35)), chip='DELCY RODRÍGUEZ · ACTING PRESIDENT', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.84), text='"Maduro needs to go." · per US officials', at='p119', color='amber', size=32)])
scene([120, 121, 122], 'timeline', head='The plan', title='Maduro was gone. The system was not.', mood='tension', range=(0, 3),
      events=[('PHASE 1', 0.3, 'Stability', '@First', 'white'), ('PHASE 2', 1.5, 'Recovery', '@recovery', 'white'),
              ('PHASE 3', 2.8, 'Transition · no date', '@transition', 'red')],
      sfx=[('p122', 'hit', 0.6)])
scene([123], 'bars', head='US Senate · war powers', title='Congress was not asked', mood='tension',
      rows=[('Advance the resolution', 52, '52', '@fifty', 'white'), ('Against', 47, '47', '@fifty+1', 'red')])
scene([124], 'map', view=[(0, -76.0, 17.0, 30.0)], mood='tension', chip='"SOUNDS GOOD TO ME"',
      markers=[dict(lon=-74.1, lat=4.7, label='Colombia', at='@Colombia', color='red'),
               dict(lon=HAVANA[0], lat=HAVANA[1], label='Cuba', at='@Cuba', color='red'),
               dict(lon=-99.13, lat=19.43, label='Mexico', at='@Mexico', color='red', side='l'),
               dict(lon=CARACAS[0], lat=CARACAS[1], label='Venezuela', at=0.2, color='white')], credit='Map: Natural Earth')
scene([125], 'photo', img=22, kb=dict(z0=1.0, z1=1.1), chip='INTERNATIONAL REACTIONS · MAP', mood='sad', credit=True,
      ann=[dict(type='label', xy=(0.06, 0.84), text='32 coffins · state funeral', at='@coffins', color='red', size=34)])
scene([126], 'photo', img=462, kb=dict(z0=1.0, z1=1.15), chip='EL HELICOIDE · CARACAS', mood='hope', credit=True)
scene([127, 128], 'stat', items=[dict(value=50, fmt='{:.0f}M barrels', label='First oil shipments', at='@Fifty', color='white'),
                                 dict(value=13, fmt='>${:.0f} bn', label='Oil sales collected by autumn', at='p128', color='amber')], mood='tension')
scene([129], 'quote', mood='tension',
      lines=[dict(text='UN CHARTER', at=0.3, size=70, weight='Bold', color='red'),
             dict(text='Broke international law — UN and many experts', at='@broke', size=38, color='dim'),
             dict(text='"An arrest" — the administration', at='@arrest-1', size=44, color='white')])

# ======================================================================================
chapter('Chapter ten', 'Seven Cents', mood='dread', stakes=10)
scene([131, 132, 133, 134], 'circles', head='Need to know', title='One of the best-kept secrets in Washington', mood='dread',
      rings=[('The order', 'The President · a handful of officials', 0.4, 3),
             ('The planners', 'Hundreds of planners', '@Congress', 14),
             ('The force', 'A hundred and fifty aircrews · operators', 'p134', 40),
             ('Outside', 'Congress: not told · two newspapers held the story', 'p132', 0)],
      note='Schematic · ring sizes illustrative', sfx=[('p134+4', 'hit', 0.5)])
scene([135, 136], 'circles', head='Need to know', title='…except one place', mood='dread',
      rings=[('The order', '', 0, 3), ('The planners', '', 0, 14), ('The force', '', 0, 40)],
      leak_at='p136-0.3', leak='A PRICE', sfx=[('p136', 'hit', 0.8)])
scene([137, 138], 'odds', head='How a market works', title='Every bet moves the price', mood='tension', draw_at=0.3, draw_dur=12.0, base=7,
      note='Illustrative price path')
scene([139], 'quote', mood='tension',
      lines=[dict(text='Only as honest as its best-informed trader.', at='@honest-1', size=54, weight='Bold', color='amber'),
             dict(text='Crypto · from anywhere · often under a username', at='@cryptocurrency', size=36, color='dim')])
scene([140, 141], 'odds', head='The Maduro market', title='Seven or eight cents', mood='dread', draw_at=0.3, draw_dur=7.0,
      events=[(6.0, 'ONE ACCOUNT', 'p141', 'amber', 'r')])
scene([142, 143, 144, 145], 'odds', head='According to the indictment', title='Thirteen bets', mood='dread', draw_at=0, draw_dur=1.0,
      events=[(6.0, 'ACCOUNT OPENED · DEC 26', '@opened', 'amber', 'r')], bets=13, bets_at='@thirteen', bet_step=0.35,
      sfx=[('@thirteen', 'tick', 0.4), ('p145', 'hit', 0.7)])
scene([146], 'odds', head='3 January', title='The price of knowing', mood='dread', draw_at=0, draw_dur=0.5, spike_at=0.4,
      bets=13, bets_at=0, bet_step=0.0, payout_at='@four', sfx=[(0.4, 'riser', 0.5), ('@four', 'hit', 0.7)])
scene([147, 148], 'quote', mood='tension',
      lines=[dict(text='DELETE ACCOUNT?', at='@delete-1', size=80, weight='Bold', color='white'),
             dict(text='FLAGGED → REFERRED TO FEDERAL AUTHORITIES', at='p148+2', size=40, weight='Bold', color='red')],
      sfx=[('p148', 'hit', 0.6)])
scene([149, 150], 'quote', mood='tension',
      lines=[dict(text='"consistent with insider knowledge"', at='@consistent', size=52, color='amber'),
             dict(text='"The system worked."', at='p150+1', size=90, weight='Bold', color='white')],
      attrib='The platform', attrib_at='p150+2')
scene([151], 'points', head='The investigation', title='Following the money', mood='tension',
      items=[('Grand jury subpoenas', '@Grand'), ('Cryptocurrency exchange records', '@exchanges'), ('Search warrants', '@warrants'),
             ('Social media accounts', '@Social'), ('!And, the jury has been told, a photo on a ship’s deck', '@photo')])

# ======================================================================================
chapter('Chapter eleven', 'The Soldier', mood='dread', stakes=9)
scene([153, 154], 'quote', mood='dread',
      lines=[dict(text='ARRESTED · 23 APRIL 2026 · FORT BRAGG', at=0.4, size=36, color='dim'),
             dict(text='MSG Gannon Ken Van Dyke, 38', at='@Gannon', size=70, weight='Bold', color='white'),
             dict(text='Communications specialist · per prosecutors', at='p154', size=38, color='amber'),
             dict(text='Signed non-disclosure agreements · per prosecutors', at='@non', size=38, color='amber')],
      sfx=[('@Gannon', 'hit', 0.6)])
scene([155], 'photo', img=164, kb=dict(z0=1.1, z1=1.25, c0=(0.4, 0.5), c1=(0.55, 0.5)), chip='US NAVY SHIP · ' + FILE, mood='dread', amb='ocean',
      ann=[dict(type='label', xy=(0.06, 0.84), text='Bets placed at sea? · per one trial report', at=0.6, color='amber', size=30)])
scene([156, 157], 'points', head='United States v. Van Dyke', title='Five federal charges', mood='dread',
      items=[('Theft of government information', '@Theft'), ('Unlawful use of confidential information', '@Unlawful'),
             ('Commodities fraud', '@Commodities'), ('Wire fraud', '@Wire'), ('Unlawful money transaction', '@money'),
             ('!PLEA: NOT GUILTY', 'p157')])
scene([158, 159], 'photo', img=440, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.5, 0.4)), chip='FEDERAL COURTS · MANHATTAN', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.84), text='Witnesses in disguise · under false names', at='@disguise', color='amber', size=32)])
scene([160, 161], 'quote', mood='dread',
      lines=[dict(text='"The defendant knew things that the market didn\'t know."', at='p161', size=58, weight='Bold', color='red')],
      attrib='AUSA Juliana Murray, opening statement', attrib_at='p161+1', sfx=[('p161', 'hit', 0.7)])

# ======================================================================================
chapter('Chapter twelve', 'A Secret or a Guess', mood='tension', stakes=9)
scene([163, 164], 'photo', img=454, kb=dict(z0=1.0, z1=1.12), chip='FEDERAL COURTHOUSE · MANHATTAN', mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.80), text='Warships in plain sight · tankers seized', at='p164+2', color='white', size=30),
           dict(type='label', xy=(0.06, 0.87), text='"Anyone could have bet on it."', at='@Anyone', color='amber', size=34)])
scene([165], 'timeline', head='2 January 2026 · Eastern Time', title='Before the order', mood='tension', range=(0, 60),
      events=[('≈ 21:58', 12, 'Last bet', 0.4, 'amber'), ('22:46', 60, 'The order', '@10:46', 'red')],
      gap=dict(a=12, b=60, at='@10:46+0.5', label='≈ 48 MIN'))
scene([166], 'quote', mood='tension',
      lines=[dict(text='Prediction-market rules for troops:', at=0.4, size=44, color='dim'),
             dict(text='introduced AFTER the raid', at='@after', size=66, weight='Bold', color='amber')])
scene([167, 168], 'sequence', head='The legal question', a_title='A COMMODITY', b_title='A BET',
      a=['Like a futures contract', 'Insider trading law applies', '!The charges fit'], a_at='@commodity', step=0.9,
      b=['Like a wager', 'Gambling rules apply', 'Charges may not fit'], b_at='@Or', join_at='p168', join='FIRST CRIMINAL TRIAL TO TEST IT',
      note='Judge refused to dismiss · October 2026', mood='tension')
scene([169, 170], 'circles', head='If the jury agrees', title='Everyone who trades becomes a potential insider', mood='tension',
      rings=[('Soldiers', '', 0.3, 20), ('Officials', '', '@official', 30), ('Staffers', '', '@staffer', 40)],
      leak_at='p170', leak='EVERY MARKET')
scene([171, 172], 'quote', img=455, mood='dread',
      lines=[dict(text='A secret?', at='@secret', size=96, weight='Bold', color='red'),
             dict(text='Or just a very good guess?', at='@guess-1.2', size=72, weight='Bold', color='white')],
      sfx=[('@secret', 'hit', 0.6)])

# ======================================================================================
chapter('Epilogue', 'The Price', mood='sad', stakes=None)
scene([174, 175], 'photo', img=328, kb=dict(z0=1.0, z1=1.15), chip='METROPOLITAN DETENTION CENTER · BROOKLYN', mood='sad', credit=True,
      ann=[dict(type='label', xy=(0.06, 0.84), text='Trial set for June 2027', at='p175', color='amber', size=36)])
scene([176], 'photo', img=665, kb=dict(z0=1.0, z1=1.12), chip='CARACAS', mood='sad')
scene([177, 178], 'photo', img=383, kb=dict(z0=1.0, z1=1.15, c0=(0.5, 0.5), c1=(0.5, 0.4)), chip='NOBEL PRIZE MURAL · VENTE VENEZUELA', mood='sad', credit=True)
scene([179, 180], 'stat', items=[dict(value=600, fmt='{:.0f}+', label='Political prisoners released by March', at='p179', color='white')], img=466, mood='hope')
scene([181], 'photo', img=89, kb=dict(z0=1.0, z1=1.12), chip='HUGO CHÁVEZ · MILITARY ACADEMY', mood='sad')
scene([182], 'stat', items=[dict(value=150, fmt='{:.0f}', label='Aircraft', at='@hundred', color='white'),
                            dict(value='2 hrs', label='Order to extraction', at='@two', color='white'),
                            dict(value='1', label='Man', at='@one', color='red')], mood='sad')
scene([183, 184], 'odds', head='3 January 2026', title='Seven cents', mood='sad', draw_at=0.2, draw_dur=6.0,
      note='Illustrative price path', sfx=[('p184', 'hit', 0.5)], tail=3.0)
