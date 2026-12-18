"""Reference: every scene type the engine draws, with true-crime example values.

Copy what you need into projects/<slug>/scenes.py (make.py plan writes the skeleton with S, scene() and chapter()).
Paragraph indices refer to build/tts/index.json (chapter headings count as paragraphs).
Time cues: seconds, 'pN' (paragraph N starts, +/- offset), '@word' (prefix match), 'f0.5' (fraction), 'end-2'.
Named colours only (red, amber, cyan, green, white, dim): the film's look remaps them.
SFX: boom, clang, creak, door, footsteps, gavel, gunfire, heartbeat, hit, phone, riser, shutter, siren, static,
     thunder, tick, type, whoosh, wind.     AMB (amb='name'): buzz, city, heli, night, ocean, rain, room, storm, wind.
Images: img=<id from assets/images.json>, free licences only. Everything here is illustrative, not a real case.
"""
S = []


def scene(paras, vis, **kw):
    d = dict(paras=list(paras), vis=vis); d.update(kw); S.append(d)


def chapter(num, title, sub=None, mood=None, stakes=None):
    S.append(dict(paras=[], vis='chapter', num=num, title=title, sub=sub, dur=4.2, stakes=stakes,
                  sfx=[(0.0, 'whoosh', 0.5), (0.7, 'hit', 0.55)], mood=mood))


FILE = 'FILE PHOTO'
TOWN = (-87.65, 41.88)  # lon, lat

# ---- cards -----------------------------------------------------------------------------------------------------
scene([1], 'clock', time='21:14', label='Friday 3 March 2017 · the last call', mood='dread', show_sec=False,
      sfx=[(0.2, 'tick', 0.5)], amb='night')
scene([2, 3], 'quote', mood='tension',
      lines=[dict(text='911 CALL · 23:52', at=0.3, size=40, color='dim'),
             dict(text='"He\'s not breathing. Please hurry."', at='p3', size=64, weight='Bold', color='amber')],
      attrib='Caller, per the trial transcript', attrib_at='p3+2')
scene([4], 'title', title='THE LAST CALL', sub='<TOWN, STATE> · 3 MARCH 2017', img=12, mood='dread',
      sfx=[(0.0, 'riser', 0.4), ('end-3.2', 'boom', 0.9)], tail=3.0)
chapter('Chapter one', 'The Quiet Street', mood='calm', stakes=1)      # or chapter(1, ...)
scene([6, 7], 'stat', mood='calm',
      items=[dict(value=11, fmt='{:.0f}', label='Years married', at='@married', color='white', size=100),
             dict(value=250000, fmt='${:,.0f}', label='Life insurance', at='@insurance', color='amber', size=100)])

# ---- photos with annotations ----------------------------------------------------------------------------------
scene([8], 'photo', img=7, kb=dict(z0=1.05, z1=1.2, c0=(0.5, 0.5), c1=(0.55, 0.45)), chip='THE HOUSE · ' + FILE, mood='tension',
      ann=[dict(type='label', xy=(0.06, 0.82), text='The back door was unlocked.', at='@unlocked', color='red', size=36),
           dict(type='circle', xy=(0.62, 0.48), r=0.07, at='@door', color='red', label='Back door', side='r'),
           dict(type='arrow', **{'from': (0.3, 0.3), 'to': (0.55, 0.45)}, at=2.0, color='amber', label='Path to the garage'),
           dict(type='box', box=(0.1, 0.2, 0.3, 0.5), at=3.0, color='amber', label='Window'),
           dict(type='line', pts=[(0.2, 0.9), (0.6, 0.9)], at=4.0, color='white', label='14 m')],
      # annotation coords are 0..1 of the image; 'label' and 'text' types are 0..1 of the frame
      sfx=[('@door', 'door', 0.6)])

# ---- found media: pixel annotations (also work on clips) -------------------------------------------------------
scene([], 'photo', img=901, dur=6.0, mood='tension',   # 901 = a frame added with `make.py clips <slug> add ... --frame 12`
      ann=[dict(type='blur', box=(0.70, 0.55, 0.82, 0.62), radius=20),          # privacy: a plate, a bystander's face
           dict(type='redact', box=(0.10, 0.88, 0.45, 0.94), at=0.5),           # black bar over an address
           dict(type='spotlight', xy=(0.45, 0.4), r=0.15, at=1.0, amount=0.7),
           dict(type='zoom', box=(0.40, 0.32, 0.52, 0.46), to=(0.64, 0.08, 0.30), at=2.0, label='THE WINDOW',
                color='red'),
           dict(type='marker', xy=(0.30, 0.75), num=1, label='CASING', at=3.0)])

# ---- footage --------------------------------------------------------------------------------------------------
# a free-licence clip under narration: start = seconds into the source, audio = its own sound under the voice;
# keys = [(at, box), ...] tracks a moving box (here: blur a face that walks left to right)
scene([], 'clip', clip=3, dur=6.0,   # or paragraphs, like any scene
      start=4.0, speed=0.85, audio=0.25, mood='tension', kb=dict(z0=1.0, z1=1.08),
      ann=[dict(type='blur', keys=[(0, (0.10, 0.20, 0.22, 0.45)), ('end', (0.60, 0.22, 0.72, 0.47))], pixelate=True)])
# the dramatic pause: no voice, no text, letterboxed b-roll, dissolves, the score swells (narration.md: <!-- pause=6 -->)
scene([], 'breath', dur=6.0, mood='dread', swell=0.6, slate='3 MARCH 2017 · 21:14',   # slate optional; usually leave it out
      shots=[dict(clip=5, start=2.0, speed=0.8, audio=0.4), dict(clip=6, start=10.0), dict(img=12)])

# ---- the case on paper ----------------------------------------------------------------------------------------
scene([9, 10], 'document', mood='tension', doc='Superior Court of <State> · County of <County> · Case No. <number>',
      doc_title='Affidavit in support of arrest warrant',
      text=['On [[date]] detectives interviewed [[a witness]] who stated the defendant {{left the house at 21:00}}.',
            'Phone records show {{the device connected to Site 309 at 21:14}}.'],
      redact_at=[1.0, 1.4], highlight_at=['@left', '@records'], source='Court filing (public record)', type_dur=2.0,
      sfx=[(0.5, 'type', 0.3)])
scene([11, 12], 'board', head='The file', title='Who had a reason?', question='WHERE WAS HE AT 21:14?', mood='tension',
      items=[dict(tag='WITNESS 1', text='Saw the car leave at 21:00', note='Interview, 4 March'),
             dict(tag='THE HUSBAND', text='Said he was home all night', stamp='CHARGED', stamp_at='p12+1', stamp_color='red'),
             dict(tag='THE NEIGHBOUR', text='Alibi confirmed by CCTV', stamp='CLEARED', stamp_at='@CCTV', stamp_color='green')],
      sfx=[('p12+1', 'gavel', 0.5)])
scene([13], 'timeline', head='The night', title='Forty minutes', mood='dread', range=(20.5, 24),
      events=[('20:41', 20.68, 'Last call', 0.3, 'white'), ('21:14', 21.23, 'Phone moves north', '@north', 'red'),
              ('23:52', 23.87, '911 call', '@call', 'amber')])

# ---- evidence graphics ----------------------------------------------------------------------------------------
scene([14, 15], 'phone', mood='dread', head='Cell-site records', title='Where the phone went', phone='HIS PHONE',
      towers=[dict(x=330, y=420, label='SITE 114'), dict(x=760, y=760, label='SITE 207'), dict(x=1080, y=380, label='SITE 309')],
      path=[(260, 560), (520, 640), (820, 610), (1010, 470)], places=[dict(x=520, y=700, label='THE HOUSE', at=0.5)],
      pings=[dict(at=0.8, tower=0, time='20:41', text='outgoing call · 2 min'), dict(at='@text', tower=1, time='21:02', text='text received'),
             dict(at='@north', tower=2, time='21:14', text='data session')],
      sfx=[(0.8, 'phone', 0.4)])
scene([16], 'floorplan', mood='tension', head='The scene', title='Six markers before midnight',
      rooms=[dict(box=(300, 300, 900, 760), label='Living room'), dict(box=(900, 300, 1300, 560), label='Kitchen'),
             dict(box=(900, 560, 1300, 900), label='Bedroom')],
      doors=[dict(x=900, y=600, w=70, side='v'), dict(x=500, y=760, w=80, side='h')],
      items=[dict(x=420, y=420, num=1, label='Phone'), dict(x=640, y=560, num=2, label='Glass', at='@glass'),
             dict(x=760, y=700, num=3, label='Shoe print', at='@print')],
      paths=[dict(pts=[(540, 840), (540, 700), (760, 640), (940, 640), (1100, 760)], at=1.0, until=4.0, label='Route in (reconstructed)')],
      sfx=[(0.5, 'shutter', 0.6)], amb='buzz')
scene([17], 'network', head='Who told whom', title='Two people knew', mood='dread',
      nodes={'him': (520, 520, 'THE HUSBAND'), 'friend': (1000, 380, 'THE FRIEND'), 'police': (1460, 620, 'POLICE')},
      edges=[dict(a='him', b='friend', msg='"Help me move the car"', at='@move'),
             dict(a='friend', b='police', msg='Tip line, 9 days later', at='@tip')],
      hot=['him', 'friend'], truth_at='@knew', big='him')
scene([18], 'circles', head='Need to know', title='Who knew where she was', mood='dread',
      rings=[('The killer', '1 person', 0.4, 1), ('The helper', '1 friend', '@friend', 1), ('Everyone else', 'family · police · press', '@everyone', 20)],
      leak_at='@tip', leak='THE TIP LINE')
scene([19], 'people', total=12, per=1, cols=6, grid=90, dot=30, x0=600, y0=440, head='The jury', title='Eleven to one, then twelve',
      groups=[(11, 'red', 0.4, 'GUILTY · FIRST VOTE'), (1, 'white', '@holdout', 'THE HOLDOUT')], mood='tension')
scene([20], 'bars', head='The sentence', title='What each was given', mood='sad',
      rows=[('The husband · murder', 40, '40 years', 0.4, 'red'), ('The friend · tampering', 3, '3 years', '@friend', 'amber')],
      note='Sentencing order, 2019', note_at=2.0)

# ---- maps -------------------------------------------------------------------------------------------------------
scene([21, 22], 'map', view=[(0, TOWN[0], TOWN[1], 0.6), ('end', TOWN[0] + 0.05, TOWN[1] + 0.03, 0.3)], mood='dread',
      chip='THE DRIVE · ROUTE APPROXIMATE',
      markers=[dict(lon=-87.80, lat=41.80, label='The house', at=0.3, color='white'),
               dict(lon=-87.62, lat=41.92, label='Where the car was found', at='@found', color='red', side='l')],
      places=[(-87.72, 41.95, 'NORTH SIDE', 0.5, 22)],
      routes=[dict(pts=[(-87.80, 41.80), (-87.70, 41.85), (-87.62, 41.92)], color='red', at='@drove', until='end-1', car=True,
                   label='His car (cell-site estimate)', dash=(12, 8))],
      areas=[dict(pts=[(-87.66, 41.90), (-87.60, 41.90), (-87.60, 41.94), (-87.66, 41.94)], color='amber', at='@searched',
                  label='SEARCH AREA')],
      sfx=[('@found', 'siren', 0.4)], amb='city')
# routes also take walk=True (a dot on foot), plane=True and ship=True.

# ---- media first ---------------------------------------------------------------------------------------------
# any card over a photo or clip (darkened, softened): img=<id> or clip=<id>, bg_dark (0.42), bg_blur (1.5)
scene([23, 24], 'timeline', img=12, head='Prosecution timeline', title='The night', range=(20.5, 24),
      events=[('21:14', 21.23, 'Phone moves north', 0.4, 'red')])
# the picture changes as the narration names each thing; labels stay on screen (frame coords)
scene([25], 'photo', img=7, seq=[(0, 7), ('@store', 8), ('@knives', 9)], chip='FILE PHOTOS',
      ann=[dict(type='label', xy=(0.06, 0.72), text='The hardware store', at='@store', color='white'),
           dict(type='label', xy=(0.06, 0.80), text='A set of knives', at='@knives', color='red')])
