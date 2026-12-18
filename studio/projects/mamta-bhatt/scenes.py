"""The 4:13 A.M. Search (Mamta Kafle Bhatt). Hand-written scene plan.

Media first: every scene runs on a photo or footage (the real places, and file photos of the same kind of
object or place, chipped FILE PHOTO), with the facts as labels, circles and arrows on the picture.
Documents, timelines and cell-site cards sit over a darkened photo (img= under a card = backdrop).
The plain page only where a card reads better on its own: the search log, the indictment, the evidence board,
two courtroom lines and the verdict.
"""
S = []
PGAP, TAIL = 0.72, 1.05      # a little more air than the default


def scene(paras, vis, **kw):
    d = dict(paras=list(paras), vis=vis, pgap=PGAP, tail=TAIL)
    if vis == 'document':
        d['size'] = 35
    d.update(kw); S.append(d)


def chapter(num, title, sub=None, mood=None, stakes=None):
    S.append(dict(paras=[], vis='chapter', num=num, title=title, sub=sub, dur=4.6, stakes=stakes,
                  sfx=[(0.0, 'whoosh', 0.5), (0.7, 'hit', 0.55)], mood=mood))


def pause(dur, *shots, slate=None, mood='dread'):
    S.append(dict(paras=[], vis='breath', dur=dur, mood=mood, swell=0.5, slate=slate, shots=list(shots)))


def lab(text, at, row, color='white', size=34, until=None):
    """Caption stacked bottom-left on a photo (row 0 is the top of the stack)."""
    d = dict(type='label', xy=(0.06, 0.52 + row * 0.08), text=text, at=at, color=color, size=size)
    if until is not None:
        d['until'] = until
    return d


SRC_BOND = 'Bond hearing, 20 Sept 2024 · as reported by NBC4 Washington, WJLA, InsideNoVa'
SRC_TRIAL = 'Testimony at trial, Oct-Nov 2026 · as reported by NBC4, WJLA, WTOP, Fox 5 DC'
FILE = 'FILE PHOTO'
MP = (-77.469, 38.784); MAN = (-77.475, 38.751); FC = (-77.171, 38.882); CH = (-77.431, 38.894)
LUR = (-78.459, 38.665)
KB_IN = dict(z0=1.04, z1=1.16)

# ================================= COLD OPEN =================================
scene([1], 'photo', img=456, kb=dict(z0=1.9, z1=2.2, c0=(0.38, 0.6), c1=(0.42, 0.62)), chip=FILE + ' · A LAPTOP SEARCH',
      mood='dread', amb='night', dark=0.7,
      ann=[dict(type='text', xy=(0.5, 0.36), text='04:13', size=200, color='white', anchor='mm', at=0.3),
           dict(type='text', xy=(0.5, 0.52), text='TUESDAY 30 JULY 2024 · MANASSAS PARK, VIRGINIA', size=30, color='dim',
                anchor='mm', at=0.8)],
      sfx=[(0.2, 'tick', 0.5)])
scene([2, 3], 'document', mood='dread', doc='Commonwealth v. Naresh Bhatt · as presented by prosecutors',
      doc_title='Search history · 30 July 2024',
      text=['04:13   {{"diagram of brain"}}', '04:30   {{"chicken farm near me"}}'],
      highlight_at=['@Diagram', '@Chicken'], type_dur=1.2, source=SRC_BOND, sfx=[(0.3, 'type', 0.35)])
scene([4], 'clip', clip=0, start=4, speed=0.8, mood='dread', kb=dict(z0=1.0, z1=1.08),
      ann=[dict(type='text', xy=(0.5, 0.5), text='No call to 911.', size=86, color='red', anchor='mm', at=0.4)],
      sfx=[(0.4, 'hit', 0.4)])
scene([5, 6], 'title', title='MAMTA KAFLE BHATT', sub='28 · REGISTERED NURSE · MISSING SINCE JULY 2024', img=195,
      mood='sad', sfx=[(0.0, 'riser', 0.3)])
scene([7], 'title', title='THE 4:13 A.M. SEARCH', sub='MANASSAS PARK, VIRGINIA · JULY 2024', img=23, mood='dread',
      sfx=[(0.0, 'riser', 0.4), ('end-2.6', 'boom', 0.85)], tail=2.6)

# ================================= CHAPTER ONE =================================
chapter('Chapter one', 'The Nurse From Nepal', mood='calm', stakes=1)
scene([9], 'photo', img=219, kb=KB_IN, chip='NEPAL', mood='calm', amb='wind',
      ann=[lab('Mamta Kafle · from Nepal', '@Nepal', 3)])
scene([10], 'photo', img=17, kb=dict(z0=1.05, z1=1.15, c0=(0.5, 0.5), c1=(0.6, 0.45)), chip='DOWNTOWN MANASSAS · ' + FILE,
      mood='calm', ann=[lab('Registered nurse', '@registered', 2),
                        lab('UVA Health Prince William Medical Center', '@UVA', 3, 'amber', 30)])
scene([11], 'photo', img=189, kb=dict(z0=1.03, z1=1.12), chip='MANASSAS PARK, VIRGINIA', mood='calm',
      ann=[lab('Home: Manassas Park', '@Manassas', 3)])
scene([12, 13], 'photo', img=4, kb=dict(z0=1.05, z1=1.18, c0=(0.4, 0.5), c1=(0.5, 0.45)), chip='MANASSAS, VIRGINIA · ' + FILE,
      mood='hope', ann=[lab('A daughter, turning one on 20 August', '@daughter', 2),
                        lab('"mini-Mamta"', '@mini', 3, 'amber'),
                        lab('U.S. citizenship: final appointment on the calendar', 'p13+2', 4, 'cyan', 30)])
scene([14, 15], 'photo', img=207, kb=dict(z0=1.03, z1=1.14, c0=(0.6, 0.5), c1=(0.45, 0.5)), chip='KATHMANDU VALLEY',
      mood='calm', ann=[lab('Naresh Bhatt · also from Nepal', '@Naresh', 2),
                        lab('7 years, U.S. Army (per his lawyer)', '@Army', 3, 'amber', 30),
                        lab('A nurse and a veteran', 'p15', 4, 'dim', 30)])
scene([16, 17], 'quote', mood='calm', img=17,
      lines=[dict(text='"perfectly normal,', at='@perfectly', size=64, weight='Bold', color='white'),
             dict(text='fine and happy"', at='@perfectly+0.8', size=64, weight='Bold', color='white')],
      attrib='A realtor who dined with them in mid-July 2024, testifying at trial', attrib_at='@perfectly+1.5')
scene([18, 19], 'photo', img=189, kb=dict(z0=1.12, z1=1.24, c0=(0.4, 0.5), c1=(0.55, 0.5)), chip='MANASSAS PARK',
      mood='tension', dark=0.75,
      ann=[lab('Inside the marriage · testimony at trial', '@Inside', 1, 'dim', 28),
           lab('A friend: he talked about divorcing her', '@divorcing', 2),
           lab('A neighbour: the marriage "was not working"', '@neighbour', 3, 'amber')])
scene([20, 21], 'document', mood='dread', img=219, doc='Testimony of Mahesh Kafle · trial, October 2026',
      doc_title='February 2024',
      text=['She sent her brother a photograph of her own face. {{One eye swollen and dark.}}',
            'She asked him to keep it. She would {{delete her copy}}.'],
      highlight_at=['@swollen', '@delete'], source=SRC_TRIAL)
scene([22], 'photo', img=263, kb=KB_IN, chip=FILE + ' · A COURTROOM (NOT THIS COURT)', mood='tension', dark=0.75,
      ann=[lab('Naresh Bhatt has always denied assaulting his wife', 0.5, 2),
           lab('NEVER CHARGED', '@never', 3, 'red', 40),
           lab('The jury heard she had said she felt unsafe', '@judge', 4, 'amber', 30)])
scene([23], 'photo', img=17, kb=dict(z0=1.1, z1=1.2, c0=(0.6, 0.5), c1=(0.5, 0.55)), chip='14 FEBRUARY 2024', mood='tension',
      ann=[lab('Bank records:', '@bank', 2, 'dim', 28),
           lab('Her own checking account', '@checking', 3),
           lab('Her own savings account', '@savings', 4)])
scene([24, 25], 'photo', img=207, kb=dict(z0=1.02, z1=1.12, c0=(0.5, 0.5), c1=(0.4, 0.5)), chip='KATHMANDU VALLEY',
      mood='sad', ann=[lab('Not a case number.', '@case', 3, 'white', 44)])
pause(5.0, dict(img=222), dict(img=219), mood='sad')
scene([26], 'title', title='29 JULY 2024', sub='THE LAST VIDEO CALL WITH HER MOTHER', mood='sad', img=207,
      sfx=[(0.3, 'phone', 0.25)])

# ================================= CHAPTER TWO =================================
chapter('Chapter two', 'The Missing Person', mood='tension', stakes=3)
scene([28, 29], 'photo', img=17, kb=dict(z0=1.06, z1=1.18, c0=(0.4, 0.5), c1=(0.55, 0.5)), chip='MANASSAS · ' + FILE,
      mood='tension', ann=[lab('THU 1 AUG · misses her shift', '@Thursday', 2, 'red'),
                           lab('FRI 2 AUG · misses another', '@another', 3, 'red'),
                           lab('The hospital asks police to check on her', '@police', 4, 'amber', 30)])
scene([30, 31], 'photo', img=79, kb=dict(z0=1.1, z1=1.25, c0=(0.45, 0.6), c1=(0.4, 0.62)),
      chip=FILE + ' · A NORTHERN VIRGINIA POLICE CAR', mood='tension',
      ann=[lab('2 August 2024 · welfare check', '@August', 2),
           lab('Naresh Bhatt answers the door', '@answered', 3, 'amber'),
           lab('Body-worn camera · 14 minutes', '@camera', 4, 'red')],
      sfx=[('@knocked', 'door', 0.6)])
scene([32, 33], 'photo', img=189, kb=dict(z0=1.15, z1=1.3, c0=(0.5, 0.55), c1=(0.6, 0.55)), chip='MANASSAS PARK',
      mood='dread', dark=0.75,
      ann=[lab('Before officers arrived, per a tenant at trial:', '@Before', 1, 'dim', 28),
           lab('The bed', '@bed', 2), lab('A nightstand', '@nightstand', 3), lab('A dresser', '@dresser', 4),
           lab('moved out of the main bedroom', '@dresser+0.6', 5, 'red', 30)])
scene([34, 35], 'quote', mood='tension', img=189,
      lines=[dict(text='"about to separate"', at='@separate', size=64, weight='Bold', color='white'),
             dict(text='No missing-person report that day.', at='@report', size=36, color='dim')],
      attrib='Bhatt to officers, 2 August 2024, as described in court', attrib_at='@separate+1')
scene([36, 37], 'photo', img=79, kb=dict(z0=1.05, z1=1.15), chip=FILE + ' · A NORTHERN VIRGINIA POLICE CAR', mood='tension',
      ann=[lab('5 AUG · he reports her missing', '@August', 2, 'amber'),
           lab('Three days after the police check', '@later', 3, 'dim', 30),
           lab('Last seen, he said: at the dinner table', '@dinner', 4),
           lab('New York? Texas?', '@York', 5, 'dim', 30)])
scene([38, 39], 'photo', img=263, kb=dict(z0=1.2, z1=1.32, c0=(0.5, 0.6), c1=(0.6, 0.6)), chip=FILE, mood='tension',
      dark=0.75, ann=[lab('Recorded interview · Det. Claudia Ventura', '@Detective', 2),
                      lab('about 1 hr 30 min', '@hour', 3, 'amber'),
                      lab('Played for the jury', '@Jurors', 4, 'dim', 30)])
scene([40, 41], 'photo', img=195, kb=dict(z0=1.05, z1=1.2, c0=(0.5, 0.5), c1=(0.7, 0.55)), chip='MANASSAS PARK', mood='dread',
      ann=[lab('8 August 2024', '@August', 2, 'dim', 30),
           lab('INVOLUNTARY · CRITICALLY MISSING', '@involuntary', 3, 'red', 40)],
      sfx=[('@involuntary', 'hit', 0.4)])
scene([42], 'quote', mood='sad', img=195,
      lines=[dict(text='"No mom would leave', at='@No', size=70, weight='Bold', color='white'),
             dict(text='their child."', at='@leave', size=70, weight='Bold', color='white')],
      attrib='The detective who changed her status, to the jury', attrib_at='end-2.5')
scene([43, 44], 'photo', img=335, kb=dict(z0=1.05, z1=1.2, c0=(0.4, 0.55), c1=(0.35, 0.6)),
      chip=FILE + ' · A BLUE TESLA MODEL 3 (NOT HIS CAR)', mood='dread',
      ann=[dict(type='circle', xy=(0.5, 0.52), r=0.15, at='@Tesla', color='amber', label='Blue Tesla', side='r'),
           lab('15 AUG · detective checks its recording drive', '@August', 3),
           lab('30 JULY - 1 AUGUST: NO DATA', '@data', 4, 'red', 40)],
      sfx=[('@missing', 'hit', 0.4)])
scene([45, 46], 'quote', mood='tension', radio=True, img=336,
      lines=[dict(text='"No, she didn\'t broke her phone.', at='@No', size=52, weight='Bold', color='white'),
             dict(text='Another phone she broke, way before."', at='@Another', size=52, weight='Bold', color='white')],
      attrib='Naresh Bhatt, 15 August 2024, as read to the jury', attrib_at='@Another+1')
scene([47, 48, 49], 'photo', img=336, kb=dict(z0=1.05, z1=1.25, c0=(0.5, 0.5), c1=(0.42, 0.58)),
      chip=FILE + ' · A BLUE TESLA MODEL 3 (NOT HIS CAR)', mood='dread',
      ann=[lab('16 AUG · the Tesla sold at CarMax', '@August', 1, 'red'),
           lab('Seen packing suitcases', '@suitcases', 2),
           lab('Asks about selling the house "off market"', '@selling', 3),
           lab('Her jewellery to a friend', '@jewellery', 4, 'amber'),
           lab('And his own wedding band', '@wedding', 5, 'amber')])
scene([50, 51], 'title', title='20 AUGUST 2024', sub='THEIR DAUGHTER TURNS ONE · HER MOTHER IS NOT THERE', mood='sad', img=219)
scene([52, 53], 'document', mood='dread', img=79, doc='Manassas Park Police Department', doc_title='Arrest · 22 August 2024',
      text=['21 Aug: search warrant executed at the home', 'Police chief Mario Lugo: a {{"point of interest"}}',
            'Charge: {{concealing a dead body}}', 'Murder charge: [[not filed]]'],
      highlight_at=['@point', '@concealing'], redact_at=['@murder'], source='Police statements, Aug 2024 · WJLA, NBC4',
      sfx=[('@arrested', 'gavel', 0.4)])
scene([54, 55], 'photo', img=189, kb=dict(z0=1.05, z1=1.18, c0=(0.6, 0.5), c1=(0.45, 0.5)), chip='MANASSAS PARK', mood='tension',
      ann=[lab('Their daughter: now raised by Mamta\'s family', '@raised', 2, 'cyan', 30),
           lab('26 AUG · bond refused', '@refused', 3, 'amber'),
           lab('27 AUG · second search · about 3 hours', '@second', 4)])
scene([56, 57], 'quote', mood='dread', img=23,
      lines=[dict(text='Concealing a dead body.', at=0.3, size=60, weight='Bold', color='white'),
             dict(text='No body had been found.', at='@unusual', size=60, weight='Bold', color='red')])
scene([58], 'photo', img=328, seq=[(0, 328), ('@cameras', 446), ('@phone', 85), ('@water', 453)], kb=KB_IN,
      chip='WHAT DETECTIVES HAD · ' + FILE + 'S', mood='dread',
      ann=[lab('Not a confession. Not a witness.', 0.4, 0, 'dim', 30),
           lab('Receipts', '@Receipts', 1), lab('Cameras', '@cameras', 2), lab('Phone data', '@phone', 3),
           lab('Water meters', '@water', 4, 'amber')])

# ================================= CHAPTER THREE =================================
chapter('Chapter three', "The People's Case", mood='tension', stakes=5)
scene([60, 61, 62], 'document', mood='tension', img=264, doc='Prince William County General District Court',
      doc_title='Bond hearing · 20 September 2024',
      text=["For the Commonwealth: Sr. Asst. Commonwealth's Attorney {{Sarah Sami}}", 'Presentation: about 45 minutes',
            'Search warrants executed: {{more than 25}}'],
      highlight_at=['@Sami', '@twenty-five'], source=SRC_BOND, sfx=[(0.4, 'gavel', 0.35)])
scene([63, 64, 65, 66], 'timeline', img=446, head='Prosecution timeline', title='Tuesday 30 July 2024', mood='dread',
      range=(4, 7.2),
      events=[('04:13', 4.22, '"diagram of brain"', '@4:13', 'red'), ('04:30', 4.5, '"chicken farm near me"', '@4:30', 'red'),
              ('05:40', 5.67, 'Texts the babysitter', '@5:40', 'white'), ('06:30', 6.5, 'Drops the baby, Manassas', '@6:30', 'white'),
              ('06:40', 6.67, 'Bags into the dumpster', '@6:40', 'amber')], sfx=[('@6:40', 'clang', 0.4)])
scene([67, 68, 69], 'photo', img=300, seq=[(0, 300), ('@Walmart', 384), ('@knives', 452), ('@evening', 372)], kb=KB_IN,
      chip='30 JULY 2024 · ' + FILE + 'S', mood='dread',
      ann=[lab('Home Depot', '@Home', 1), lab('Walmart: a set of 3 kitchen knives', '@knives', 2),
           lab('2 OF 3 MISSING from the house', '@missing', 3, 'red'),
           lab('Evening: 40-pack, extra strong black trash bags', '@forty', 4, 'amber', 30)],
      sfx=[('@missing', 'hit', 0.4)])
scene([70], 'map', view=[(0, -77.32, 38.83, 0.9), ('end', -77.31, 38.84, 0.75)], mood='dread',
      chip='31 JULY · 01:30 · LOCATIONS APPROXIMATE',
      markers=[dict(lon=MP[0], lat=MP[1], label='The house · Manassas Park', at=0.4, color='white'),
               dict(lon=FC[0], lat=FC[1], label='Apartment compactor · Falls Church', at='@Falls', color='red', side='l')],
      routes=[dict(pts=[MP, (-77.33, 38.85), FC], color='red', at='@Tesla', until='end-1', car=True,
                   label='~20 miles (schematic)', dash=(12, 8))], amb='night')
scene([71], 'quote', mood='dread', img=455,
      lines=[dict(text='"He is cradling the bag', at='@cradling', size=64, weight='Bold', color='white'),
             dict(text='with one arm."', at='@cradling+0.8', size=64, weight='Bold', color='white')],
      attrib='Former manager of the Falls Church complex, testifying at trial', attrib_at='@cradling+1.6',
      sfx=[('@compactor', 'clang', 0.4)])
scene([72, 73], 'photo', img=455, kb=dict(z0=1.08, z1=1.22, c0=(0.5, 0.6), c1=(0.45, 0.65)),
      chip='FALLS CHURCH AT NIGHT · ' + FILE, mood='dread',
      ann=[lab('She watched him do it twice', '@twice', 2),
           lab('The second time: white gloves', '@gloves', 3, 'amber'),
           lab('His phone was not with him', '@phone', 4, 'red')])
scene([74], 'stat', img=453, mood='dread',
      items=[dict(value=150, fmt='{:.0f}+ gal', label='11:00 to noon, 31 July', at='@hundred', color='red', size=120),
             dict(value=4, fmt='3-{:.0f} gal', label='A typical hour', at='@typical', color='white', size=80)],
      sfx=[('@hundred', 'hit', 0.4)])
scene([75, 76, 77, 78], 'photo', img=446, kb=dict(z0=1.05, z1=1.2, c0=(0.4, 0.6), c1=(0.5, 0.62)),
      chip=FILE + ' · APARTMENT DUMPSTERS', mood='dread',
      ann=[dict(type='circle', xy=(0.36, 0.4), r=0.07, at='@dumpster', color='red'),
           lab('17:30 · back at the dumpster · more bags', '@5:30', 2, 'red'),
           lab('Gloves on. One black bag left beside it', '@gloves', 3),
           lab('19:00 · picks up his daughter · "nervous"', '@seven', 4, 'amber')],
      sfx=[('@gloves', 'clang', 0.35)])
scene([79], 'map', view=[(0, -77.40, 38.82, 0.9), ('end', -77.82, 38.79, 2.1)], mood='dread',
      chip='30 JULY - 1 AUGUST 2024 · LOCATIONS APPROXIMATE',
      markers=[dict(lon=MP[0], lat=MP[1], label='The house', at='@house', color='white'),
               dict(lon=MAN[0], lat=MAN[1], label="Babysitter's complex", at='@babysitter', color='amber', side='l'),
               dict(lon=FC[0], lat=FC[1], label='Compactor', at='@compactor', color='red'),
               dict(lon=CH[0], lat=CH[1], label='Chantilly', at='@Chantilly', color='cyan', side='l'),
               dict(lon=LUR[0], lat=LUR[1], label='Luray landfill (per prosecutors)', at='end-2', color='red', side='r')],
      places=[(-77.9, 38.95, 'VIRGINIA', 0.6, 24)], amb='night')
scene([80, 81, 82], 'phone', img=85, mood='dread', head='Cell-site records · schematic', title='1 August 2024',
      phone="MAMTA'S PHONE",
      towers=[dict(x=420, y=640, label='MANASSAS PARK'), dict(x=900, y=480, label='CENTREVILLE'), dict(x=1320, y=330, label='CHANTILLY')],
      path=[(360, 720), (700, 600), (1050, 450), (1330, 360)],
      places=[dict(x=380, y=760, label='THE HOUSE', at=0.4)],
      pings=[dict(at=0.8, tower=0, time='1 AUG', text='phone on'), dict(at='@Chantilly', tower=2, time='1 AUG', text='last signal')],
      note='"You can\'t pinpoint an exact location." · FBI SA Timothy Pent, at trial')
scene([83, 84], 'phone', img=455, mood='dread', head='Cell-site records · schematic', title="The husband's phone", phone='HIS PHONE',
      towers=[dict(x=420, y=620, label='MANASSAS PARK'), dict(x=1250, y=700, label='FALLS CHURCH')],
      path=[(380, 700), (420, 660)],
      places=[dict(x=380, y=740, label='THE HOUSE', at=0.4), dict(x=1330, y=830, label='THE COMPACTOR', at='@compactor')],
      pings=[dict(at=0.6, tower=0, time='30 JUL', text='with the Tesla'),
             dict(at='@Except', tower=0, time='31 JUL 01:30', text='stayed at home')],
      note='Testimony of FBI Special Agent Timothy Pent')
scene([85, 86, 87], 'photo', img=451, kb=dict(z0=1.04, z1=1.18, c0=(0.5, 0.55), c1=(0.6, 0.55)),
      chip=FILE + ' · A VIRGINIA GAS STATION (NOT THE LIBERTY STATION)', mood='dread',
      ann=[lab('1 AUG · camera: walking with "a visible limp"', '@limp', 2),
           lab('Bags into a clothing donation bin', '@donation', 3),
           lab('Inside one: a white bath mat', '@white', 4, 'amber'),
           lab('POSITIVE FOR BLOOD', '@blood', 5, 'red', 42)],
      sfx=[('@blood', 'hit', 0.45)])
scene([88, 89, 90, 91], 'photo', img=433, kb=dict(z0=1.04, z1=1.2, c0=(0.5, 0.45), c1=(0.45, 0.35)),
      chip=FILE + ' · RYOBI BATTERY SAWS (NOT THE EXHIBIT)', mood='dread', dark=0.85,
      ann=[dict(type='circle', xy=(0.42, 0.33), r=0.13, at='@green', color='red', label='Green and black · battery', side='r'),
           lab('1 AUG · paid to his landscaper instead of cash', '@landscaper', 3),
           lab('2 batteries and a charger', '@batteries', 4, 'dim', 30),
           lab('9 SEPT · turned in to police', '@September', 5, 'amber')],
      sfx=[('@September', 'shutter', 0.5)])
scene([92, 93, 94], 'document', mood='tension', img=263, doc='Prince William County · Bond hearing, 20 Sept 2024', doc_title='Ruling',
      text=['Body camera video of 2 August played in court.', '{{"Frankly, the evidence as proffered by the commonwealth is overwhelming."}}',
            '{{"Certainly at a probable cause level."}}', 'Bond: DENIED'],
      highlight_at=['@Frankly', '@Certainly'], source='Judge Kimberly Irving · reported by NBC4 Washington, WJLA',
      sfx=[('@denied', 'gavel', 0.6)])
scene([95], 'photo', img=158, kb=dict(z0=1.04, z1=1.16, c0=(0.6, 0.45), c1=(0.7, 0.4)),
      chip=FILE + ' · DNA ANALYSIS (NOT THIS CASE)', mood='dread',
      ann=[lab('On the saw: blood, and DNA linked to Mamta', '@DNA', 3, 'red', 40)])
scene([96, 97], 'document', mood='dread', doc='Circuit Court of Prince William County', doc_title='Indictment · 2 December 2024',
      text=['Commonwealth of Virginia v. Naresh Bhatt', 'Count 1: {{Concealing a dead body}}', 'Count 2: {{Defiling a dead body}}',
            'Count 3: {{First-degree murder}}', 'Plea: not guilty'],
      highlight_at=['@Concealing', '@Defiling', '@first-degree', '@plead'], source='Court record · reported by WTOP, NBC4',
      sfx=[('@first-degree', 'hit', 0.45)])
pause(5.0, dict(img=95), dict(img=121), mood='dread')
scene([98], 'quote', mood='tension', img=264,
      lines=[dict(text='Nearly two years', at=0.3, size=70, weight='Bold', color='white'),
             dict(text='before a jury heard any of it.', at=1.2, size=44, color='dim')])

# ================================= CHAPTER FOUR =================================
chapter('Chapter four', 'The Defence', mood='tension', stakes=6)
scene([100, 101], 'photo', img=264, kb=dict(z0=1.04, z1=1.18, c0=(0.5, 0.5), c1=(0.5, 0.4)),
      chip=FILE + ' · A COURTROOM (NOT THIS COURT)', mood='tension',
      ann=[lab('There was no body.', '@body', 1, 'white', 40), lab('No autopsy', '@autopsy', 2, 'amber'),
           lab('No cause of death', '@cause', 3, 'amber'), lab('No time of death', '@time', 4, 'amber')])
scene([102, 103], 'photo', img=260, kb=KB_IN, chip=FILE + ' · A COURTROOM (NOT THIS COURT)', mood='tension',
      ann=[lab('Sept 2024: defence seeks video of Mamta leaving work', '@video', 2),
           lab('Argued it could show she was alive', '@alive', 3, 'amber'),
           lab('Shalev Ben-Avraham: a detective "lied to a magistrate"', '@lied', 4, 'red', 30)])
scene([104, 105], 'photo', img=177, kb=dict(z0=1.05, z1=1.15), chip=FILE + ' · A JURY BOX (NOT THIS COURT)',
      mood='tension', ann=[lab('October 2026: the trial opens', '@October', 3),
                           lab('Covered day by day', '@covered', 4, 'dim', 30)])
scene([106, 107], 'timeline', img=264, head='The trial', title='Prince William County Circuit Court · 2026', mood='tension',
      range=(0, 40),
      events=[('1 OCT', 1, 'Judge rules: DV evidence may be heard', '@October', 'amber'),
              ('5 OCT', 5, 'Jury selection · pool of 300', '@pool', 'white'),
              ('2 NOV', 33, 'Prosecution rests', 1.6, 'white'), ('10 NOV', 41, 'Closings', 2.2, 'white')])
scene([108, 109, 110], 'photo', img=263, kb=dict(z0=1.04, z1=1.2, c0=(0.5, 0.5), c1=(0.4, 0.45)),
      chip='A NO-BODY MURDER CASE', mood='tension', dark=0.75,
      ann=[lab('Prosecutors must prove:', '@prove', 1, 'dim', 30),
           lab('1 · That Mamta is dead', '@dead', 2), lab('built from silence', '@silence', 3, 'amber', 30),
           lab('2 · That the defendant killed her', '@killed', 4), lab('the 72 hours after 29 July', '@seventy-two', 5, 'red', 30)])
scene([111, 112, 113, 114], 'photo', img=446, seq=[(0, 446), ('@internet', 456), ('@messages', 207)], kb=KB_IN,
      chip='EXHIBIT BY EXHIBIT · ' + FILE + 'S', mood='tension',
      ann=[lab('Dumpster videos: what was in the bags?', '@dumpster', 2, 'white', 32, until='@internet'),
           lab('Searches: some had no timestamps', '@timestamps', 2, 'white', 32, until='@messages'),
           lab('Messages in Nepali: translation disputed', '@messages', 2, 'white', 32)])
scene([115, 116], 'stat', img=153, mood='dread',
      items=[dict(value=1, fmt='"beyond likely"', label='Most carpet blood was Mamta\'s · state scientist', at='@beyond',
                  color='red', size=90)],
      sfx=[('@beyond', 'hit', 0.4)])
scene([117, 118], 'photo', img=442, kb=dict(z0=1.04, z1=1.2, c0=(0.5, 0.4), c1=(0.5, 0.3)),
      chip=FILE + ' · RYOBI BATTERY SAWS (NOT THE EXHIBIT)', mood='dread', dark=0.85,
      ann=[lab('Inside the saw: blood and DNA, "very likely" Mamta\'s', '@likely', 3, 'red', 32),
           lab('Hair: 3 full hairs, 13 fragments', '@Three', 4),
           lab('Whose, and when: could not say', '@whose', 5, 'amber', 30)])
scene([119, 120], 'stat', img=158, mood='tension',
      items=[dict(value=99.9999, fmt='{:.4f}%', label='Hairbrush: the mother of the couple\'s daughter', at='@99',
                  color='white', size=110)])
scene([121, 122], 'photo', img=207, kb=dict(z0=1.03, z1=1.14), chip='KATHMANDU VALLEY', mood='sad',
      ann=[lab('Her mother, Gita, testifies', '@Gita', 2), lab('Her brother, Mahesh, through an interpreter', '@Mahesh', 3),
           lab('2 NOV · the prosecution rests', 'p122+1', 4, 'amber')])
scene([123], 'quote', mood='dread', img=264,
      lines=[dict(text='No one could say', at=0.3, size=64, weight='Bold', color='white'),
             dict(text='exactly how she died.', at='@exactly', size=64, weight='Bold', color='red')])
scene([124, 125], 'board', head='The evidence board', title='What it showed · what it did not', mood='dread', cols=2,
      items=[dict(tag='SHOWED', text='A search at 4:13', at='@search'),
             dict(tag='SHOWED', text='Knives, and a 40-pack of bags', at='@Knives'),
             dict(tag='SHOWED', text='Bags in dumpsters, with gloves', at='@dumpsters'),
             dict(tag='SHOWED', text='A saw with her DNA', at='@saw'),
             dict(tag='DID NOT', text='A body', at='p125+0.8', stamp='MISSING', stamp_at='p125+1.0', stamp_color='red'),
             dict(tag='DID NOT', text='A cause of death', at='@cause', stamp='MISSING', stamp_at='@cause+0.3', stamp_color='red')])
scene([126], 'quote', mood='tension', img=260, lines=[dict(text='Reasonable doubt', at=0.4, size=70, weight='Bold', color='white'),
                                                       dict(text='is enough.', at='@enough', size=70, weight='Bold', color='amber')])
scene([127], 'title', title='THE DEFENDANT', sub='CALLED BY THE DEFENCE', mood='dread', img=177,
      sfx=[('@defendant', 'boom', 0.8)], tail=1.6)

# ================================= CHAPTER FIVE =================================
chapter('Chapter five', 'The Defendant Takes The Stand', mood='dread', stakes=8)
scene([129, 130], 'photo', img=263, kb=dict(z0=1.06, z1=1.2, c0=(0.6, 0.6), c1=(0.7, 0.6)),
      chip=FILE + ' · A WITNESS STAND (NOT THIS COURT)', mood='tension',
      ann=[lab('Wed 4 Nov 2026 · Naresh Bhatt sworn in', 0.4, 2),
           lab('The marriage had "taken a turn"', '@turn', 3, 'amber'),
           lab('He denied that he had ever hit his wife', '@denied', 4, 'dim', 30)],
      sfx=[(0.3, 'gavel', 0.3)])
scene([131, 132, 133, 134], 'document', mood='dread', img=189, doc='Testimony of Naresh Bhatt · day two',
      doc_title='His account of 30 July 2024',
      text=['Night of 29 July: he slept with the baby', 'About 04:00: found Mamta on the bedroom floor',
            'Open packets of pesticide nearby', 'Tried to revive her, 45 min to an hour', '{{His claim: suicide}}'],
      highlight_at=['p134'], source=SRC_TRIAL, type_dur=1.5)
scene([135, 136], 'quote', mood='dread', radio=True,
      lines=[dict(text='Why didn\'t he call 911?', at=0.4, size=40, color='dim'),
             dict(text='"I don\'t know.', at='@know', size=66, weight='Bold', color='white'),
             dict(text='I was really, really panic."', at='@really', size=66, weight='Bold', color='white')],
      attrib='Naresh Bhatt, on the stand, 5 November 2026', attrib_at='end-2')
scene([137, 138, 139], 'stat', img=263, mood='tension',
      items=[dict(value=3500, fmt='{:,.0f}+ hrs', label='Of meditation, he told the jury', at='@thousand', color='white', size=110)],
      sfx=[('@dead', 'heartbeat', 0.4)])
scene([140, 141, 142, 143, 144], 'photo', img=328, seq=[(0, 328), ('@saw', 433), ('p143', 446), ('@compactor', 455)], kb=KB_IN,
      chip='IN HIS OWN WORDS · ' + FILE + 'S', mood='dread', dark=0.8,
      ann=[lab('Home Depot: to find something to hide her body · gloves', '@Home', 1, 'white', 30),
           lab('The saw: over a day, or a day and a half, at the house', '@saw', 2, 'white', 30),
           lab('ADMITTED: he cut up his wife\'s body', '@cut', 3, 'red', 36),
           lab('Remains in bags, thrown away', 'p143', 4, 'white', 30),
           lab('Some in the compactor · the rest, he said, only her belongings', '@compactor', 5, 'amber', 28)],
      sfx=[('@cut', 'hit', 0.5)])
scene([145], 'quote', mood='dread', img=264, lines=[dict(text='Two years: was she alive?', at=0.4, size=52, color='dim'),
                                                     dict(text='He answered it himself.', at='@single', size=66, weight='Bold', color='red')])
scene([146], 'title', title='CROSS-EXAMINATION', sub='PROSECUTOR MATTHEW SWEET', mood='dread', img=167, tail=0.6)
pause(4.0, dict(img=167), mood='dread')
scene([147, 148], 'quote', mood='dread', pgap=1.4, tail=2.2,
      lines=[dict(text='"You\'re a liar."', at=0.3, size=80, weight='Bold', color='white'),
             dict(text='"Yes."', at='p148', size=100, weight='Bold', color='red')],
      attrib='Cross-examination, as reported from the courtroom', attrib_at='p148+1', sfx=[('p148', 'hit', 0.6)])
scene([149, 150], 'photo', img=177, kb=dict(z0=1.05, z1=1.2, c0=(0.4, 0.5), c1=(0.55, 0.55)),
      chip=FILE + ' · A JURY BOX (NOT THIS COURT)', mood='dread', dark=0.75,
      ann=[lab('He admitted he had lied to:', 0.4, 0, 'dim', 30), lab('her mother', '@mother', 1), lab('her brother', '@brother', 2),
           lab('her friends', '@friends', 3), lab('the police', '@police', 4), lab('the neighbours', '@neighbours', 5)])
scene([151], 'quote', mood='sad', img=195, lines=[dict(text='"He has no emotions.', at='@He', size=64, weight='Bold', color='white'),
                                                   dict(text='It\'s all made up."', at='@all', size=64, weight='Bold', color='white')],
      attrib="One of Mamta's friends, to reporters", attrib_at='end-2')
scene([152], 'photo', img=153, kb=KB_IN, chip=FILE, mood='tension', dark=0.75,
      ann=[lab('9 NOV · defence witness Dr. Barry Rosenfeld', '@November', 3),
           lab('Post-traumatic stress disorder', '@post', 4, 'amber')])
scene([153, 154], 'photo', img=433, seq=[(0, 433), ('p154', 264)], kb=KB_IN, chip='SAME EXHIBITS, TWO READINGS', mood='dread',
      dark=0.75, ann=[lab('DEFENCE: panic, a terrified man', '@Panic', 3, 'amber'),
                      lab('PROSECUTION: his word he cut her up, and that his word can\'t be trusted', 'p154+1', 4, 'red', 28)])
scene([155, 156], 'quote', mood='dread', img=263,
      lines=[dict(text='Not whether he hid her body.', at=0.5, size=48, color='dim'),
             dict(text='What happened before.', at='@question+0.8', size=64, weight='Bold', color='white'),
             dict(text='The only witness had just called himself a liar.', at='p156', size=40, color='red')])

# ================================= CHAPTER SIX =================================
chapter('Chapter six', 'Deliberation', mood='dread', stakes=9)
scene([158, 159], 'quote', mood='dread', img=264, tail=2.6,
      lines=[dict(text='"The defendant murdered Mamta Kafle.', at='@defendant', size=50, weight='Bold', color='white'),
             dict(text='The defendant dismembered Mamta Kafle,', at='@dismembered', size=50, weight='Bold', color='white'),
             dict(text='and the defendant got rid of her', at='@got', size=50, weight='Bold', color='red'),
             dict(text='like garbage."', at='@garbage', size=50, weight='Bold', color='red')],
      attrib='Sarah Sami, closing argument, 10 November 2026', attrib_at='end-2.5')
scene([160, 161, 162], 'quote', mood='dread', img=260,
      lines=[dict(text='"He had to admit what he could not deny,', at='p161', size=56, weight='Bold', color='white'),
             dict(text='and deny what he could not admit."', at='p161+2', size=56, weight='Bold', color='amber')],
      attrib='Sarah Sami, closing argument', attrib_at='p161+3')
scene([163, 164], 'photo', img=189, kb=dict(z0=1.08, z1=1.2), chip='MANASSAS PARK', mood='sad', dark=0.75,
      ann=[lab('A normal person finds his wife on the floor', '@wakes', 2),
           lab('He calls 911', '@calls', 3, 'red', 40),
           lab('Ahead of her: a daughter turning one, citizenship', 'p164+1', 4, 'cyan', 30)])
scene([165], 'quote', mood='dread', img=237,
      lines=[dict(text='"She\'s in pieces,', at='@She', size=60, weight='Bold', color='white'),
             dict(text='crushed in some landfill somewhere."', at='@crushed', size=60, weight='Bold', color='white')],
      attrib='Sarah Sami, closing argument · photo: a landfill compactor, file', attrib_at='end-2')
scene([166, 167, 168], 'photo', img=260, kb=KB_IN, chip='DEFENCE CLOSING · TRACEY LENOX', mood='tension', dark=0.7,
      ann=[dict(type='text', xy=(0.06, 0.3), text='"If a doubt about what happened lives in your mind,', size=44, color='white', at='@doubt'),
           dict(type='text', xy=(0.06, 0.37), text='based on reason, you must render a not guilty verdict."', size=44, color='white', at='@doubt+1.2'),
           lab('A woman with a job, her own money, her own choices', 'p167', 3, 'dim', 30),
           lab('No body. No cause of death. Only his account.', 'p168', 4, 'amber')])
scene([169, 170], 'people', img=177, total=12, per=1, cols=6, grid=110, dot=36, x0=650, y0=470, head='The jury', title='Twelve people',
      groups=[(8, 'white', '@Eight', '8 WOMEN'), (4, 'cyan', '@four', '4 MEN')], mood='tension')
pause(5.0, dict(img=177), dict(img=167), slate='10 NOVEMBER 2026 · 13:00', mood='dread')
scene([171], 'clock', time='13:00', label='10 November 2026 · the jury goes out', mood='dread', show_sec=True, tick=True, speed=40,
      img=177, sfx=[(0.2, 'tick', 0.5)], tail=1.8)
scene([172, 173, 174, 175], 'board', head='Commonwealth v. Naresh Bhatt', title='The verdict', mood='dread', pgap=1.1, tail=2.0,
      items=[dict(tag='COUNT', text='First-degree murder', at='p173', stamp='GUILTY', stamp_at='@guilty', stamp_color='red'),
             dict(tag='COUNT', text='Concealing a dead body', at='p174', stamp='GUILTY', stamp_at='p174+1.5', stamp_color='red'),
             dict(tag='COUNT', text='Defiling a dead body', at='p175', stamp='GUILTY', stamp_at='p175+1.5', stamp_color='red')],
      sfx=[('p173+1.3', 'gavel', 0.6), ('p174+1.5', 'hit', 0.45), ('p175+1.5', 'hit', 0.45)])
scene([176], 'photo', img=264, kb=dict(z0=1.1, z1=1.22, c0=(0.5, 0.5), c1=(0.5, 0.4)), chip=FILE + ' · A COURTROOM (NOT THIS COURT)', mood='dread', dark=0.75,
      ann=[lab('Bond revoked', '@revoked', 3, 'red', 40), lab('Naresh Bhatt, 39, leaves in custody', '@thirty-nine', 4)],
      sfx=[(0.4, 'gavel', 0.5)])
scene([177], 'stat', img=195, mood='sad',
      items=[dict(value=832, fmt='{:.0f} days', label='"After 832 days, finally he has been convicted." · a supporter', at='@832',
                  color='white', size=130)], tail=1.8)

# ================================= EPILOGUE =================================
chapter('Epilogue', 'Luray', mood='sad', stakes=10)
scene([179, 180, 181], 'quote', mood='sad', img=195,
      lines=[dict(text='"an important measure of justice', at='@important', size=52, weight='Bold', color='white'),
             dict(text='for Mamta Kafle Bhatt"', at='@measure+1', size=52, weight='Bold', color='white'),
             dict(text='Amy Ashworth, Commonwealth\'s Attorney', at='@measure+2', size=28, color='dim'),
             dict(text='"She\'s just really innocent, right now."', at='@innocent', size=44, color='cyan'),
             dict(text='Holly Wirth, Mamta\'s friend', at='@innocent+2', size=28, color='dim')])
scene([182, 183], 'bars', img=264, head='Sentencing · 12 March 2027', title='What the law allows', mood='sad',
      rows=[('First-degree murder', 100, '20 years to life', 0.6, 'red'),
            ('Concealing a dead body', 5, 'up to 5 years', '@other', 'amber'),
            ('Defiling a dead body', 5, 'up to 5 years', '@other+0.6', 'amber')],
      note='He maintains he did not kill her', note_at='@still')
scene([184], 'photo', img=454, seq=[(0, 454), ('@Shenandoah', 138)], kb=dict(z0=1.02, z1=1.12, c0=(0.5, 0.55), c1=(0.45, 0.6)),
      chip='LURAY · SHENANDOAH VALLEY, VIRGINIA', mood='sad',
      ann=[lab('Mamta\'s body has never been found.', '@never', 3, 'white', 44)], amb='wind')
scene([185], 'quote', mood='sad', img=138, tail=5.5,
      lines=[dict(text='"Mamta\'s life mattered.', at='@Mamta', size=64, weight='Bold', color='white'),
             dict(text='Her story was heard."', at='@story', size=64, weight='Bold', color='white'),
             dict(text='No grave.', at='@grave', size=44, color='dim')],
      attrib='Amy Ashworth, Commonwealth\'s Attorney', attrib_at='@story+1.5')
