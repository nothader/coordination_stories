"""The 4:13 A.M. Search (Mamta Kafle Bhatt). Hand-written scene plan.

Visual rule for this film: the case's own record on screen (search log, court papers, the prosecution timeline,
cell-site records, exhibits, the verdict form) and the real places (Manassas Park, Manassas, Falls Church,
Chantilly, Luray). Very little generic b-roll: four short pauses, all on case locations.
Every document card is a reconstruction of what was said in court, with the source on screen.
"""
S = []
PGAP, TAIL = 0.72, 1.05      # a little more air than the default: the cards need reading time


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


SRC_BOND = 'Bond hearing, 20 Sept 2024 · as reported by NBC4 Washington, WJLA, InsideNoVa'
SRC_TRIAL = 'Testimony at trial, Oct-Nov 2026 · as reported by NBC4, WJLA, WTOP, Fox 5 DC'
RECON = 'RECONSTRUCTION FROM COURT TESTIMONY'
# lon, lat (approximate)
MP = (-77.469, 38.784); MAN = (-77.475, 38.751); FC = (-77.171, 38.882); CH = (-77.431, 38.894)
LUR = (-78.459, 38.665)

# ================================= COLD OPEN =================================
scene([1], 'clock', time='04:13', label='Tuesday 30 July 2024 · Manassas Park, Virginia', mood='dread',
      show_sec=False, img=189, sfx=[(0.2, 'tick', 0.5)], amb='night')
scene([2, 3], 'document', mood='dread', doc='Commonwealth v. Naresh Bhatt · as presented by prosecutors',
      doc_title='Search history · 30 July 2024',
      text=['04:13   {{"diagram of brain"}}', '04:30   {{"chicken farm near me"}}'],
      highlight_at=['@Diagram', '@Chicken'], type_dur=1.2, source=SRC_BOND, sfx=[(0.3, 'type', 0.35)])
scene([4], 'quote', mood='dread',
      lines=[dict(text='No call to 911.', at=0.4, size=72, weight='Bold', color='red')], sfx=[(0.4, 'hit', 0.4)])
scene([5, 6], 'title', title='MAMTA KAFLE BHATT', sub='28 · REGISTERED NURSE · MISSING SINCE JULY 2024', img=195,
      mood='sad', sfx=[(0.0, 'riser', 0.3)])
scene([7], 'title', title='THE 4:13 A.M. SEARCH', sub='MANASSAS PARK, VIRGINIA · JULY 2024', img=23, mood='dread',
      sfx=[(0.0, 'riser', 0.4), ('end-2.6', 'boom', 0.85)], tail=2.6)

# ================================= CHAPTER ONE =================================
chapter('Chapter one', 'The Nurse From Nepal', mood='calm', stakes=1)
scene([9], 'photo', img=219, kb=dict(z0=1.04, z1=1.14), chip='NEPAL', mood='calm', amb='wind')
scene([10], 'photo', img=17, kb=dict(z0=1.05, z1=1.15, c0=(0.5, 0.5), c1=(0.6, 0.45)), chip='DOWNTOWN MANASSAS · FILE PHOTO',
      mood='calm', ann=[dict(type='label', xy=(0.06, 0.82), text='She worked at UVA Health Prince William Medical Center', at='@UVA',
                             color='white', size=32)])
scene([11], 'photo', img=189, kb=dict(z0=1.03, z1=1.12), chip='MANASSAS PARK, VIRGINIA', mood='calm')
scene([12, 13], 'board', head='Mamta Kafle Bhatt', title='Summer 2024', mood='hope',
      items=[dict(tag='AGE', text='28'), dict(tag='WORK', text='Registered nurse, Manassas'),
             dict(tag='FAMILY', text='A daughter, turning one on 20 August', at='@daughter'),
             dict(tag='NEXT', text='Final U.S. citizenship appointment', at='@citizen', stamp='ON THE CALENDAR',
                  stamp_at='@citizen+1.5', stamp_color='green')])
scene([14, 15], 'board', head='Naresh Bhatt', title='Her husband', mood='calm',
      items=[dict(tag='FROM', text='Nepal'), dict(tag='SERVICE', text='Seven years, U.S. Army (per his lawyer)', at='@Army'),
             dict(tag='HOME', text='Manassas Park, with Mamta and their daughter', at='p15')])
scene([16, 17], 'quote', mood='calm',
      lines=[dict(text='"perfectly normal,', at='@perfectly', size=64, weight='Bold', color='white'),
             dict(text='fine and happy"', at='@perfectly+0.8', size=64, weight='Bold', color='white')],
      attrib='A realtor who dined with them in mid-July 2024, testifying at trial', attrib_at='@perfectly+1.5', img=17)
scene([18, 19], 'document', mood='tension', doc='Testimony at trial · October 2026', doc_title='Inside the marriage',
      text=['A close friend: he talked about {{divorcing her}} seven or eight months earlier.',
            'A neighbour: he said the marriage {{"was not working"}}.'],
      highlight_at=['@divorcing', '@working'], source=SRC_TRIAL)
scene([20, 21], 'document', mood='dread', doc='Testimony of Mahesh Kafle · trial, October 2026',
      doc_title='February 2024',
      text=['She sent her brother a photograph of her own face. {{One eye swollen and dark.}}',
            'She asked him to keep it. She would {{delete her copy}}.'],
      highlight_at=['@swollen', '@delete'], source=SRC_TRIAL)
scene([22], 'board', head='Legal status', title='The February photograph', mood='tension',
      items=[dict(tag='NARESH BHATT', text='Has always denied assaulting his wife', stamp='NEVER CHARGED', stamp_at='@never+0.6',
                  stamp_color='amber'),
             dict(tag='THE JUDGE', text='Let the jury hear what Mamta had said about it', at='@judge')])
scene([23], 'document', mood='tension', doc='Bank records · as presented at trial', doc_title='14 February 2024',
      text=['Account holder: Mamta Kafle Bhatt', 'Opened: {{checking account}} · {{savings account}}'],
      highlight_at=['@checking', '@savings'], source=SRC_TRIAL)
scene([24, 25], 'photo', img=207, kb=dict(z0=1.02, z1=1.12, c0=(0.5, 0.5), c1=(0.4, 0.5)), chip='KATHMANDU VALLEY',
      mood='sad', ann=[dict(type='label', xy=(0.06, 0.8), text='Not a case number.', at='@case', color='white', size=44)])
pause(5.0, dict(img=222), dict(img=219), mood='sad')
scene([26], 'title', title='29 JULY 2024', sub='THE LAST VIDEO CALL WITH HER MOTHER', mood='sad', img=207,
      sfx=[(0.3, 'phone', 0.25)])

# ================================= CHAPTER TWO =================================
chapter('Chapter two', 'The Missing Person', mood='tension', stakes=3)
scene([28, 29], 'timeline', head='The shifts', title='A nurse who did not miss shifts', mood='tension', range=(0, 3),
      events=[('THU 1 AUG', 0.5, 'Misses her shift', '@show', 'red'),
              ('FRI 2 AUG', 1.5, 'Misses another', '@another', 'red'),
              ('', 2.5, 'Hospital asks police to check', '@police', 'amber')])
scene([30, 31], 'document', mood='tension', doc='Manassas Park Police Department', doc_title='Welfare check · 2 August 2024',
      text=['Requested by: her employer', 'Answered the door: {{Naresh Bhatt}}', 'Recording: {{body-worn camera, 14 minutes}}',
            'Later played at the bond hearing and at trial'],
      highlight_at=['@answered', '@camera'], source=SRC_TRIAL, sfx=[('@knocked', 'door', 0.6)])
scene([32, 33], 'document', mood='dread', doc='Testimony at trial · a tenant in the house', doc_title='Before the officers arrived',
      text=['Moved out of the main bedroom:', '{{the bed}}', '{{a nightstand}}', '{{a dresser}}'],
      highlight_at=['@bed', '@nightstand', '@dresser'], source=SRC_TRIAL)
scene([34, 35], 'quote', mood='tension',
      lines=[dict(text='"about to separate"', at='@separate', size=64, weight='Bold', color='white'),
             dict(text='No missing-person report that day.', at='@report', size=36, color='dim')],
      attrib='Bhatt to officers, 2 August 2024, as described in court', attrib_at='@separate+1')
scene([36, 37], 'timeline', head='The report', title='Three days later', mood='tension', range=(0, 6),
      events=[('2 AUG', 0.5, 'Police check · body camera', 0.4, 'white'),
              ('5 AUG', 3.5, 'He reports her missing', '@August', 'amber'),
              ('', 5.2, 'Last seen: "the dinner table"', '@dinner', 'white')])
scene([38, 39], 'document', mood='tension', doc='Manassas Park Police Department', doc_title='Recorded interview',
      text=['Interviewer: Det. Claudia Ventura', 'Length: {{about 1 hr 30 min}}', 'Subject: [[name]], husband'],
      highlight_at=['@hour'], redact_at=[1.0], source=SRC_TRIAL, sfx=[(0.5, 'type', 0.3)])
scene([40, 41], 'board', head='Case status', title='Mamta Kafle Bhatt', mood='dread',
      items=[dict(tag='5 AUG', text='Reported missing by her husband'),
             dict(tag='8 AUG', text='Reclassified by police', at='@reclassified', stamp='INVOLUNTARY · CRITICAL',
                  stamp_at='@involuntary', stamp_color='red')],
      sfx=[('@involuntary', 'hit', 0.4)])
scene([42], 'quote', mood='sad',
      lines=[dict(text='"No mom would leave', at='@No', size=70, weight='Bold', color='white'),
             dict(text='their child."', at='@leave', size=70, weight='Bold', color='white')],
      attrib='The detective who changed her status, to the jury', attrib_at='end-2.5')
scene([43, 44], 'document', mood='dread', doc='Testimony at trial · Manassas Park detective', doc_title='The Tesla recording drive',
      text=['Vehicle: blue Tesla', 'Drive provided by: the husband', 'Data 30 July - 1 August: {{NONE}}'],
      highlight_at=['@no'], source=SRC_TRIAL, sfx=[('@no', 'hit', 0.4)])
scene([45, 46], 'quote', mood='tension',
      lines=[dict(text='"No, she didn\'t broke her phone.', at='@No', size=52, weight='Bold', color='white'),
             dict(text='Another phone she broke, way before."', at='@Another', size=52, weight='Bold', color='white')],
      attrib='Naresh Bhatt, 15 August 2024, as read to the jury', attrib_at='@Another+1', radio=True)
scene([47, 48, 49], 'board', head='After she vanished', title='What he did next', mood='dread',
      items=[dict(tag='16 AUG', text='Sold the Tesla at CarMax', at='@August'),
             dict(tag='AUGUST', text='Seen packing suitcases', at='@suitcases'),
             dict(tag='AUGUST', text='Asked about selling the house "off market"', at='@selling'),
             dict(tag='AUGUST', text='Gave a friend her jewellery, and his wedding band', at='@jewellery',
                  stamp='PER TESTIMONY', stamp_at='@band', stamp_color='amber')])
scene([50, 51], 'title', title='20 AUGUST 2024', sub='THEIR DAUGHTER TURNS ONE · HER MOTHER IS NOT THERE', mood='sad', img=219)
scene([52, 53], 'document', mood='dread', doc='Manassas Park Police Department', doc_title='Arrest · 22 August 2024',
      text=['21 Aug: search warrant executed at the home', 'Police chief Mario Lugo: a {{"point of interest"}}',
            'Charge: {{concealing a dead body}}', 'Murder charge: [[not filed]]'],
      highlight_at=['@point', '@concealing'], redact_at=['@murder'], source='Police statements, Aug 2024 · WJLA, NBC4',
      sfx=[('@arrested', 'gavel', 0.4)])
scene([54, 55], 'timeline', head='August 2024', title='The house, searched twice', mood='tension', range=(20, 28),
      events=[('21 AUG', 21, 'Search warrant', 0.4, 'white'), ('22 AUG', 22, 'Arrest', 0.8, 'red'),
              ('26 AUG', 26, 'Bond refused', '@refused', 'amber'), ('27 AUG', 27, 'Second search · ~3 hours', '@second', 'white')])
scene([56, 57], 'quote', mood='dread',
      lines=[dict(text='Concealing a dead body.', at=0.3, size=60, weight='Bold', color='white'),
             dict(text='No body had been found.', at='@unusual', size=60, weight='Bold', color='red')])
scene([58], 'board', head='What detectives had', title='Not a confession. Not a witness.', mood='dread',
      items=[dict(tag='01', text='Receipts', at='@Receipts'), dict(tag='02', text='Cameras', at='@cameras'),
             dict(tag='03', text='Phone data', at='@phone'), dict(tag='04', text='Water meters', at='@water')])

# ================================= CHAPTER THREE =================================
chapter('Chapter three', "The People's Case", mood='tension', stakes=5)
scene([60, 61, 62], 'document', mood='tension', doc='Prince William County General District Court', doc_title='Bond hearing · 20 September 2024',
      text=['For the Commonwealth: Sr. Asst. Commonwealth\'s Attorney {{Sarah Sami}}', 'Presentation: about 45 minutes',
            'Search warrants executed: {{more than 25}}'],
      highlight_at=['@Sami', '@twenty-five'], source=SRC_BOND, sfx=[(0.4, 'gavel', 0.35)])
scene([63, 64, 65, 66], 'timeline', head='Prosecution timeline', title='Tuesday 30 July 2024', mood='dread', range=(4, 7.2),
      events=[('04:13', 4.22, '"diagram of brain"', '@4:13', 'red'), ('04:30', 4.5, '"chicken farm near me"', '@4:30', 'red'),
              ('05:40', 5.67, 'Texts the babysitter', '@5:40', 'white'), ('06:30', 6.5, 'Drops the baby, Manassas', '@6:30', 'white'),
              ('06:40', 6.67, 'Bags into the dumpster', '@6:40', 'amber')], sfx=[('@6:40', 'clang', 0.4)])
scene([67, 68, 69], 'board', head='Receipts', title='30 July 2024', mood='dread',
      items=[dict(tag='HOME DEPOT', text='Morning visit', at='@Home'),
             dict(tag='WALMART', text='Set of 3 kitchen knives', at='@knives', stamp='2 OF 3 MISSING', stamp_at='@missing',
                  stamp_color='red'),
             dict(tag='EVENING', text='40-pack, extra strong black trash bags', at='@forty')],
      sfx=[('@missing', 'hit', 0.4)])
scene([70, 71], 'map', view=[(0, -77.32, 38.83, 0.9), ('end', -77.31, 38.84, 0.75)], mood='dread',
      chip='31 JULY · 01:30 · LOCATIONS APPROXIMATE',
      markers=[dict(lon=MP[0], lat=MP[1], label='The house · Manassas Park', at=0.4, color='white'),
               dict(lon=FC[0], lat=FC[1], label='Apartment compactor · Falls Church', at='@Falls', color='red', side='l')],
      routes=[dict(pts=[MP, (-77.33, 38.85), FC], color='red', at='@Tesla', until='end-1.5', car=True,
                   label='~20 miles (schematic)', dash=(12, 8))],
      sfx=[('@compactor', 'clang', 0.4)], amb='night')
scene([72, 73], 'quote', mood='dread', img=47,
      lines=[dict(text='"He is cradling the bag', at=0.3, size=60, weight='Bold', color='white'),
             dict(text='with one arm."', at=1.0, size=60, weight='Bold', color='white'),
             dict(text='The second time: white gloves.', at='@second', size=38, color='red'),
             dict(text='His phone was not with him.', at='@phone', size=38, color='amber')],
      attrib='Former manager of the complex, testifying at trial', attrib_at=1.6)
scene([74], 'stat', mood='dread',
      items=[dict(value=150, fmt='{:.0f}+ gal', label='11:00 to noon, 31 July', at='@hundred', color='red', size=120),
             dict(value=4, fmt='3-{:.0f} gal', label='A typical hour', at='@typical', color='white', size=80)],
      sfx=[('@hundred', 'hit', 0.4)])
scene([75, 76, 77, 78], 'timeline', head='Prosecution timeline', title='Wednesday 31 July 2024', mood='dread', range=(0, 20),
      events=[('01:30', 1.5, 'Compactor, Falls Church', 0.4, 'red'), ('11:00', 11, '150+ gallons of water', 0.9, 'amber'),
              ('17:30', 17.5, 'Back at the babysitter\'s dumpster', '@5:30', 'red'),
              ('19:00', 19, 'Picks up his daughter · "nervous"', '@seven', 'white')], sfx=[('@gloves', 'clang', 0.35)])
scene([79], 'map', view=[(0, -77.40, 38.82, 0.9), ('end', -77.82, 38.79, 2.1)], mood='dread',
      chip='30 JULY - 1 AUGUST 2024 · LOCATIONS APPROXIMATE',
      markers=[dict(lon=MP[0], lat=MP[1], label='The house', at='@house', color='white'),
               dict(lon=MAN[0], lat=MAN[1], label="Babysitter's complex", at='@babysitter', color='amber', side='l'),
               dict(lon=FC[0], lat=FC[1], label='Compactor', at='@compactor', color='red'),
               dict(lon=CH[0], lat=CH[1], label='Chantilly', at='@Chantilly', color='cyan', side='l'),
               dict(lon=LUR[0], lat=LUR[1], label='Luray landfill (per prosecutors)', at='@landfill', color='red', side='r')],
      places=[(-77.9, 38.95, 'VIRGINIA', 0.6, 24)], amb='night')
scene([80, 81, 82], 'phone', mood='dread', head='Cell-site records · schematic', title='1 August 2024',
      phone="MAMTA'S PHONE",
      towers=[dict(x=420, y=640, label='MANASSAS PARK'), dict(x=900, y=480, label='CENTREVILLE'), dict(x=1320, y=330, label='CHANTILLY')],
      path=[(360, 720), (700, 600), (1050, 450), (1330, 360)],
      places=[dict(x=380, y=760, label='THE HOUSE', at=0.4)],
      pings=[dict(at=0.8, tower=0, time='1 AUG', text='phone on'), dict(at='@Chantilly', tower=2, time='1 AUG', text='last signal')],
      note='"You can\'t pinpoint an exact location." · FBI SA Timothy Pent, at trial')
scene([83, 84], 'phone', mood='dread', head='Cell-site records · schematic', title="The husband's phone", phone='HIS PHONE',
      towers=[dict(x=420, y=620, label='MANASSAS PARK'), dict(x=1250, y=700, label='FALLS CHURCH')],
      path=[(380, 700), (420, 660)],
      places=[dict(x=380, y=740, label='THE HOUSE', at=0.4), dict(x=1330, y=830, label='THE COMPACTOR', at='@compactor')],
      pings=[dict(at=0.6, tower=0, time='30 JUL', text='with the Tesla'), dict(at='@Except', tower=0, time='31 JUL 01:30',
                                                                                    text='stayed at home')],
      note='Testimony of FBI Special Agent Timothy Pent')
scene([85, 86, 87], 'board', head='Exhibit', title='Liberty gas station · 1 August', mood='dread',
      items=[dict(tag='CAMERA', text='Walks back to his car with "a visible limp"', at='@limp'),
             dict(tag='DONATION BIN', text='Bags from the car; police recovered one', at='@donation'),
             dict(tag='INSIDE', text='White bath mat, light pink and reddish-brown stains', at='@white',
                  stamp='POSITIVE FOR BLOOD', stamp_at='@blood', stamp_color='red')],
      sfx=[('@blood', 'hit', 0.45)])
scene([88, 89, 90, 91], 'board', head='Exhibit', title='The saw', mood='dread',
      items=[dict(tag='1 AUG', text='Paid to his landscaper instead of cash', at='@landscaper'),
             dict(tag='ITEM', text='Green and black Ryobi battery saw, 2 batteries, charger', at='@green'),
             dict(tag='9 SEPT', text='Turned in to police by the landscaper', at='@September', stamp='EVIDENCE',
                  stamp_at='@September+1', stamp_color='amber')],
      sfx=[('@September+1', 'shutter', 0.5)])
scene([92, 93, 94], 'document', mood='tension', doc='Prince William County · Bond hearing, 20 Sept 2024', doc_title='Ruling',
      text=['Body camera video of 2 August played in court.', '{{"Frankly, the evidence as proffered by the commonwealth is overwhelming."}}',
            '{{"Certainly at a probable cause level."}}', 'Bond: DENIED'],
      highlight_at=['@Frankly', '@Certainly'], source='Judge Kimberly Irving · reported by NBC4 Washington, WJLA',
      sfx=[('@denied', 'gavel', 0.6)])
scene([95], 'photo', img=158, kb=dict(z0=1.04, z1=1.16, c0=(0.6, 0.45), c1=(0.7, 0.4)),
      chip='FILE PHOTO · DNA ANALYSIS (NOT THIS CASE)', mood='dread',
      ann=[dict(type='label', xy=(0.06, 0.8), text='The saw: blood, and DNA linked to Mamta', at='@DNA', color='red', size=40)])
scene([96, 97], 'document', mood='dread', doc='Circuit Court of Prince William County', doc_title='Indictment · 2 December 2024',
      text=['Commonwealth of Virginia v. Naresh Bhatt', 'Count 1: {{Concealing a dead body}}', 'Count 2: {{Defiling a dead body}}',
            'Count 3: {{First-degree murder}}', 'Plea: not guilty'],
      highlight_at=['@Concealing', '@Defiling', '@first-degree', '@plead'], source='Court record · reported by WTOP, NBC4',
      sfx=[('@first-degree', 'hit', 0.45)])
pause(5.0, dict(img=95), dict(img=121), mood='dread')
scene([98], 'quote', mood='tension',
      lines=[dict(text='Nearly two years', at=0.3, size=70, weight='Bold', color='white'),
             dict(text='before a jury heard any of it.', at=1.2, size=44, color='dim')])

# ================================= CHAPTER FOUR =================================
chapter('Chapter four', 'The Defence', mood='tension', stakes=6)
scene([100, 101], 'board', head='The defence', title='No body means', mood='tension',
      items=[dict(tag='—', text='No autopsy', at='@autopsy', stamp='NONE', stamp_at='@autopsy+0.3', stamp_color='amber'),
             dict(tag='—', text='No cause of death', at='@cause', stamp='NONE', stamp_at='@cause+0.3', stamp_color='amber'),
             dict(tag='—', text='No time of death', at='@time', stamp='NONE', stamp_at='@time+0.3', stamp_color='amber')])
scene([102, 103], 'document', mood='tension', doc='Defence motions and argument · 2024', doc_title='Defence position',
      text=['Sept 2024: sought {{video of Mamta leaving work}}', 'Bond hearing: a detective {{"lied to a magistrate"}}',
            'Counsel: Shalev Ben-Avraham'],
      highlight_at=['@video', '@lied'], source='Court filings and hearing · reported by WJLA, InsideNoVa')
scene([104, 105], 'photo', img=177, kb=dict(z0=1.05, z1=1.15), chip='FILE PHOTO · A JURY BOX (NOT THIS COURT)',
      mood='tension')
scene([106, 107], 'timeline', head='The trial', title='Prince William County Circuit Court · 2026', mood='tension', range=(0, 40),
      events=[('1 OCT', 1, 'Judge rules: DV evidence may be heard', '@October', 'amber'),
              ('5 OCT', 5, 'Jury selection · pool of 300', '@pool', 'white'),
              ('2 NOV', 33, 'Prosecution rests', 1.6, 'white'), ('10 NOV', 41, 'Closings', 2.2, 'white')])
scene([108, 109, 110], 'board', head='A no-body murder case', title='What prosecutors must prove', mood='tension',
      items=[dict(tag='1', text='That Mamta is dead', at='@dead', stamp='SILENCE', stamp_at='@silence', stamp_color='amber'),
             dict(tag='2', text='That the defendant killed her', at='@killed', stamp='72 HOURS', stamp_at='@seventy-two',
                  stamp_color='red')])
scene([111, 112, 113, 114], 'board', head='Exhibit by exhibit', title='The other reading', mood='tension',
      items=[dict(tag='DUMPSTER VIDEO', text='What was in the bags? The cameras could not say.', at='@dumpster'),
             dict(tag='SEARCHES', text='Some had no timestamps at all', at='@internet'),
             dict(tag='MESSAGES', text='Written in Nepali: translation disputed', at='@messages')])
scene([115, 116], 'stat', mood='dread',
      items=[dict(value=1, fmt='"beyond likely"', label='Most carpet blood was Mamta\'s (state forensic scientist)', at='@beyond',
                  color='red', size=90)],
      sfx=[('@beyond', 'hit', 0.4)])
scene([117, 118], 'board', head='Exhibit', title='The saw, under the microscope', mood='dread',
      items=[dict(tag='BLOOD + DNA', text='"Very likely" Mamta\'s', at='@likely', stamp='STATE LAB', stamp_at='@likely+1', stamp_color='red'),
             dict(tag='HAIR', text='3 full hairs, 13 fragments', at='@Three'),
             dict(tag='UNKNOWN', text='Whose, and when', at='@whose', stamp='CAN\'T SAY', stamp_at='@whose+0.5', stamp_color='amber')])
scene([119, 120], 'stat', mood='tension',
      items=[dict(value=99.9999, fmt='{:.4f}%', label='Hairbrush profile: the mother of the couple\'s daughter', at='@99',
                  color='white', size=110)])
scene([121, 122], 'timeline', head='The people\'s case', title='October to 2 November 2026', mood='sad', range=(0, 10),
      events=[('OCT', 2, 'Her mother, Gita, testifies', '@Gita', 'white'), ('OCT', 5, 'Her brother, Mahesh', '@Mahesh', 'white'),
              ('2 NOV', 9, 'Prosecution rests', 'p122+1', 'amber')])
scene([123], 'quote', mood='dread', lines=[dict(text='No one could say', at=0.3, size=64, weight='Bold', color='white'),
                                            dict(text='exactly how she died.', at='@exactly', size=64, weight='Bold', color='red')])
scene([124, 125], 'board', head='The evidence board', title='What it showed · what it did not', mood='dread', cols=2,
      items=[dict(tag='SHOWED', text='A search at 4:13', at='@search'),
             dict(tag='SHOWED', text='Knives, and a 40-pack of bags', at='@Knives'),
             dict(tag='SHOWED', text='Bags in dumpsters, with gloves', at='@dumpsters'),
             dict(tag='SHOWED', text='A saw with her DNA', at='@saw'),
             dict(tag='DID NOT', text='A body', at='p125+0.8', stamp='MISSING', stamp_at='p125+1.0', stamp_color='red'),
             dict(tag='DID NOT', text='A cause of death', at='@cause', stamp='MISSING', stamp_at='@cause+0.3', stamp_color='red')])
scene([126], 'quote', mood='tension', lines=[dict(text='Reasonable doubt', at=0.4, size=70, weight='Bold', color='white'),
                                              dict(text='is enough.', at='@enough', size=70, weight='Bold', color='amber')])
scene([127], 'title', title='THE DEFENDANT', sub='CALLED BY THE DEFENCE', mood='dread', img=177,
      sfx=[('@defendant', 'boom', 0.8)], tail=1.6)

# ================================= CHAPTER FIVE =================================
chapter('Chapter five', 'The Defendant Takes The Stand', mood='dread', stakes=8)
scene([129, 130], 'document', mood='tension', doc='Testimony of Naresh Bhatt · day one', doc_title='Wednesday 4 November 2026',
      text=['Childhood in Nepal', 'The marriage had {{"taken a turn"}}', 'They {{"weren\'t being kind to each other"}}'],
      highlight_at=['@turn', '@kind'], source=SRC_TRIAL, sfx=[(0.3, 'gavel', 0.3)])
scene([131, 132, 133, 134], 'document', mood='dread', doc='Testimony of Naresh Bhatt · day two', doc_title='His account of 30 July 2024',
      text=['Night of 29 July: he slept with the baby', 'About 04:00: found Mamta on the bedroom floor',
            'Open packets of pesticide nearby', 'Tried to revive her, 45 min to an hour', '{{His claim: suicide}}'],
      highlight_at=['p134'], source=SRC_TRIAL, type_dur=1.5)
scene([135, 136], 'quote', mood='dread', radio=True,
      lines=[dict(text='Why didn\'t he call 911?', at=0.4, size=40, color='dim'),
             dict(text='"I don\'t know.', at='@know', size=66, weight='Bold', color='white'),
             dict(text='I was really, really panic."', at='@really', size=66, weight='Bold', color='white')],
      attrib='Naresh Bhatt, on the stand, 5 November 2026', attrib_at='end-2')
scene([137, 138, 139], 'stat', mood='tension',
      items=[dict(value=3500, fmt='{:,.0f}+ hrs', label='Of meditation, he told the jury', at='@thousand', color='white', size=110)],
      sfx=[('@dead', 'heartbeat', 0.4)])
scene([140, 141, 142, 143, 144], 'board', head='In his own words', title='Testimony, 5 November 2026', mood='dread',
      items=[dict(tag='HOME DEPOT', text='"to find something to hide her body" · bought gloves', at='@Home'),
             dict(tag='THE SAW', text='Over a day or a day and a half, at the house', at='@saw',
                  stamp='ADMITTED', stamp_at='@cut', stamp_color='red'),
             dict(tag='THE BAGS', text='Remains in bags, thrown away', at='p143'),
             dict(tag='COMPACTOR', text='Some bags, yes. The other videos held other things, he said', at='@compactor')],
      sfx=[('@cut', 'hit', 0.5)])
scene([145], 'quote', mood='dread', lines=[dict(text='Two years: was she alive?', at=0.4, size=52, color='dim'),
                                            dict(text='He answered it himself.', at='@single', size=66, weight='Bold', color='red')])
scene([146], 'title', title='CROSS-EXAMINATION', sub='PROSECUTOR MATTHEW SWEET', mood='dread', img=167, tail=0.6)
pause(4.0, dict(img=167), mood='dread')
scene([147, 148], 'quote', mood='dread', pgap=1.4, tail=2.2,
      lines=[dict(text='"You\'re a liar."', at=0.3, size=80, weight='Bold', color='white'),
             dict(text='"Yes."', at='p148', size=100, weight='Bold', color='red')],
      attrib='Cross-examination, as reported from the courtroom', attrib_at='p148+1', sfx=[('p148', 'hit', 0.6)])
scene([149, 150], 'board', head='Under cross-examination', title='He admitted he lied to', mood='dread', cols=3,
      items=[dict(tag='1', text='Her mother', at='@mother'), dict(tag='2', text='Her brother', at='@brother'),
             dict(tag='3', text='Her friends', at='@friends'), dict(tag='4', text='The police', at='@police'),
             dict(tag='5', text='The neighbours', at='@neighbours')])
scene([151], 'quote', mood='sad', lines=[dict(text='"He has no emotions.', at='@He', size=64, weight='Bold', color='white'),
                                          dict(text='It\'s all made up."', at='@all', size=64, weight='Bold', color='white')],
      attrib="One of Mamta's friends, to reporters", attrib_at='end-2')
scene([152], 'document', mood='tension', doc='Defence witness · 9 November 2026', doc_title='Dr. Barry Rosenfeld, psychologist',
      text=['Testified Bhatt suffered from {{post-traumatic stress disorder}}'], highlight_at=['@post'], source=SRC_TRIAL)
scene([153, 154], 'board', head='Same exhibits', title='Two readings', mood='dread', cols=2,
      items=[dict(tag='DEFENCE', text='Panic. The behaviour of a frightened man.', at='@Panic', color='amber'),
             dict(tag='PROSECUTION', text='His word that he cut her up, and that she is dead', at='p154', color='red')])
scene([155, 156], 'quote', mood='dread',
      lines=[dict(text='Not whether he hid her body.', at=0.5, size=48, color='dim'),
             dict(text='What happened before.', at='@question+0.8', size=64, weight='Bold', color='white'),
             dict(text='The only witness had just called himself a liar.', at='p156', size=40, color='red')])

# ================================= CHAPTER SIX =================================
chapter('Chapter six', 'Deliberation', mood='dread', stakes=9)
scene([158, 159], 'quote', mood='dread',
      lines=[dict(text='"The defendant murdered Mamta Kafle.', at='@defendant', size=50, weight='Bold', color='white'),
             dict(text='The defendant dismembered Mamta Kafle,', at='@dismembered', size=50, weight='Bold', color='white'),
             dict(text='and the defendant got rid of her', at='@got', size=50, weight='Bold', color='red'),
             dict(text='like garbage."', at='@garbage', size=50, weight='Bold', color='red')],
      attrib='Sarah Sami, closing argument, 10 November 2026', attrib_at='end-2.5', tail=2.6)
scene([160, 161, 162], 'quote', mood='dread',
      lines=[dict(text='"He had to admit what he could not deny,', at='p161', size=56, weight='Bold', color='white'),
             dict(text='and deny what he could not admit."', at='p161+2', size=56, weight='Bold', color='amber')],
      attrib='Sarah Sami, closing argument', attrib_at='p161+3')
scene([163, 164], 'board', head='The prosecution\'s close', title='A normal person', mood='sad',
      items=[dict(tag='WAKES UP', text='Finds his wife on the floor', at='@wakes'),
             dict(tag='DOES', text='Calls 911', at='@calls', stamp='HE DID NOT', stamp_at='@calls+0.8', stamp_color='red'),
             dict(tag='AHEAD OF HER', text='A daughter turning one. Citizenship.', at='p164')])
scene([165], 'quote', mood='dread', img=138,
      lines=[dict(text='"She\'s in pieces,', at='@She', size=60, weight='Bold', color='white'),
             dict(text='crushed in some landfill somewhere."', at='@crushed', size=60, weight='Bold', color='white')],
      attrib='Sarah Sami, closing argument', attrib_at='end-2')
scene([166, 167, 168], 'document', mood='tension', doc='Defence closing · Tracey Lenox', doc_title='10 November 2026',
      text=['{{"If a doubt about what happened lives in your mind, based on reason..."}}',
            'A woman with a job, her own money, her own choices', 'No body. No cause of death. Only his account.'],
      highlight_at=['@doubt'], source=SRC_TRIAL)
scene([169, 170], 'people', total=12, per=1, cols=6, grid=110, dot=36, x0=650, y0=470, head='The jury', title='Twelve people',
      groups=[(8, 'white', '@Eight', '8 WOMEN'), (4, 'cyan', '@four', '4 MEN')], mood='tension')
pause(5.0, dict(img=177), dict(img=167), slate='10 NOVEMBER 2026 · 13:00', mood='dread')
scene([171], 'clock', time='13:00', label='10 November 2026 · the jury goes out', mood='dread', show_sec=True, tick=True, speed=40, img=177,
      sfx=[(0.2, 'tick', 0.5)], tail=1.8)
scene([172, 173, 174, 175], 'board', head='Commonwealth v. Naresh Bhatt', title='The verdict', mood='dread', pgap=1.1, tail=2.0,
      items=[dict(tag='COUNT', text='First-degree murder', at='p173', stamp='GUILTY', stamp_at='@guilty', stamp_color='red'),
             dict(tag='COUNT', text='Concealing a dead body', at='p174', stamp='GUILTY', stamp_at='p174+1.5', stamp_color='red'),
             dict(tag='COUNT', text='Defiling a dead body', at='p175', stamp='GUILTY', stamp_at='p175+1.5', stamp_color='red')],
      sfx=[('p173+1.3', 'gavel', 0.6), ('p174+1.5', 'hit', 0.45), ('p175+1.5', 'hit', 0.45)])
scene([176], 'document', mood='dread', doc='Prince William County Circuit Court', doc_title='10 November 2026',
      text=['Defendant: Naresh Bhatt, 39', 'Bond: {{REVOKED}}', 'Remanded: {{in custody}}'],
      highlight_at=['@revoked', '@custody'], source='Reported by NBC4, WJLA, WTOP', sfx=[(0.4, 'gavel', 0.5)])
scene([177], 'stat', mood='sad',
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
scene([182, 183], 'bars', head='Sentencing · 12 March 2027', title='What the law allows', mood='sad',
      rows=[('First-degree murder', 100, '20 years to life', 0.6, 'red'),
            ('Concealing a dead body', 5, 'up to 5 years', '@other', 'amber'),
            ('Defiling a dead body', 5, 'up to 5 years', '@other+0.6', 'amber')],
      note='He maintains he did not kill her', note_at='@still')
scene([184], 'photo', img=138, kb=dict(z0=1.02, z1=1.12, c0=(0.5, 0.55), c1=(0.45, 0.6)),
      chip='LURAY · SHENANDOAH VALLEY, VIRGINIA', mood='sad',
      ann=[dict(type='label', xy=(0.06, 0.8), text='Mamta\'s body has never been found.', at='@never', color='white', size=44)],
      amb='wind')
scene([185], 'quote', mood='sad', img=138, tail=5.5,
      lines=[dict(text='"Mamta\'s life mattered.', at='@Mamta', size=64, weight='Bold', color='white'),
             dict(text='Her story was heard."', at='@story', size=64, weight='Bold', color='white'),
             dict(text='No grave.', at='@grave', size=44, color='dim')],
      attrib='Amy Ashworth, Commonwealth\'s Attorney', attrib_at='@story+1.5')
