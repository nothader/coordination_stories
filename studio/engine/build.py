"""Build a documentary project: timing -> retention check -> frames -> audio mix -> mp4 + srt + credits.

Run through studio/make.py (it sets DOC_PROJECT):  python3 studio/make.py render <slug>
"""
import json, os, sys, re, math, hashlib, subprocess, shutil, argparse
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx import *
import project
import visuals, diagrams, beats

ROOT = project.P
B = project.B
OUT = project.OUT
BRIEF, STYLE = project.BRIEF, project.STYLE
_imgs = os.path.join(ROOT, 'assets', 'images.json')
IMGS = json.load(open(_imgs)) if os.path.exists(_imgs) else {}  # id -> {file, group, title, artist, lic, page, short}
_clips = os.path.join(ROOT, 'assets', 'clips.json')
CLIPS = json.load(open(_clips)) if os.path.exists(_clips) else {}  # id -> {file, group, title, artist, lic, page, short, dur}
TTS = json.load(open(os.path.join(B, 'tts', 'index.json')))


def _load_scenes():
    sp = os.path.join(ROOT, 'scenes.py')
    if os.path.exists(sp):
        import importlib.util
        spec = importlib.util.spec_from_file_location('project_scenes', sp)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        return m.S
    import autoplan
    return autoplan.plan(TTS, IMGS, STYLE, BRIEF, CLIPS)


SCENES = _load_scenes()

LEAD, GAP, TAIL = 0.45, 0.5, 0.7


# ---------------------------------------------------------------------------------------------
def chapter_of(idx):
    c = None
    for i, it in enumerate(TTS):
        if 'chapter' in it:
            c = it['chapter']
        if i == idx:
            return c
    return c


def layout():
    """Assign start/end times to scenes and paragraphs."""
    t = 0.0; out = []; cur_ch = ['COLD OPEN', None]
    for k, sc in enumerate(SCENES):
        d = dict(sc); d['k'] = k; d['start'] = t
        d['src_start'] = sc.get('start', 0)   # a clip scene's start= is the offset into the source, not the timeline
        paras = []; cur = sc.get('lead', LEAD)
        for i in sc['paras']:
            it = TTS[i]
            paras.append((i, t + cur, t + cur + it['dur']))
            cur += it['dur'] + sc.get('pgap', GAP) + (0.35 if it['text'].rstrip().endswith(('.', '?', '!', '"')) and len(it['text']) < 40 else 0)
        if paras:
            cur = paras[-1][2] - t + sc.get('tail', TAIL)
        else:
            cur = sc.get('dur', 3.0)
        d['dur'] = cur; d['end'] = t + cur; d['paras'] = paras
        if sc['vis'] == 'chapter':
            cur_ch = [sc['title'], sc.get('stakes')]
        d['chapter'], d['stakes'] = cur_ch
        out.append(d); t += cur
    return out, t


# ---------------------------------------------------------------------------------------------
class Ctx:
    def __init__(self, sc):
        self.sc = sc; self.dur = sc['dur']; self.spec = sc
        self.words = []
        for i, s, e in sc['paras']:
            for w0, w1, w in TTS[i]['words']:
                self.words.append((s - sc['start'] + w0, re.sub(r'[^\w:\-]', '', w)))

    def T(self, x):
        if isinstance(x, (int, float)):
            return float(x)
        x = str(x)
        m = re.match(r'^(.*?)([+-]\d+(?:\.\d+)?)?$', x)
        base, off = m.group(1), float(m.group(2) or 0)
        if base.startswith('p') and base[1:].isdigit():
            n = int(base[1:])
            for i, s, e in self.sc['paras']:
                if i == n:
                    return s - self.sc['start'] + off
            return off
        if base.startswith('@'):
            w = base[1:].lower()
            for tt, ww in self.words:
                if ww.lower().startswith(w):
                    return tt + off
            print(f'  ! word "{w}" not found in scene {self.sc["k"]}', file=sys.stderr)
            return self.dur * 0.5 + off
        if base.startswith('f'):
            return float(base[1:]) * self.dur + off
        if base == 'end':
            return self.dur + off
        return float(base) + off


def img_path(i):
    if isinstance(i, str) and os.path.exists(i):
        return i
    e = IMGS.get(str(i))
    if e and os.path.exists(os.path.join(ROOT, e['file'])):
        return os.path.join(ROOT, e['file'])
    # fallback: nearest available id in the same group
    grp = e['group'] if e else None
    pool = sorted(int(k) for k, v in IMGS.items() if v['group'] == grp and os.path.exists(os.path.join(ROOT, v['file'])))
    if not pool:
        pool = sorted(int(k) for k, v in IMGS.items() if os.path.exists(os.path.join(ROOT, v['file'])))
    if not pool:
        raise FileNotFoundError(f'image {i}: no images downloaded for this project (run make.py images)')
    j = min(pool, key=lambda p: abs(p - int(i)))
    return os.path.join(ROOT, IMGS[str(j)]['file'])


def clip_path(i):
    if isinstance(i, str) and os.path.exists(i):
        return i
    e = CLIPS.get(str(i))
    if not e or not os.path.exists(os.path.join(ROOT, e['file'])):
        raise FileNotFoundError(f'clip {i}: not downloaded (run make.py clips <slug> fetch --ids {i})')
    return os.path.join(ROOT, e['file'])


def img_credit(i):
    p = img_path(i)
    for k, v in IMGS.items():
        if os.path.join(ROOT, v['file']) == p:
            return v['short']
    return ''


# ---------------------------------------------------------------------------------------------
class _Sub:
    """A shot inside a breath scene: its own clock, duration and spec."""
    def __init__(self, spec, dur):
        self.spec = spec; self.dur = dur; self.sc = dict(k=-1, paras=[], start=0); self.words = []

    def T(self, x):
        return Ctx.T(self, x)


def breath_shots(sc):
    """-> [(t0, t1, spec)] for a breath scene; shots without dur share what is left evenly."""
    shots = sc.get('shots') or []
    fixed = sum(x.get('dur', 0) for x in shots); free = [x for x in shots if not x.get('dur')]
    each = max(0.8, (sc['dur'] - fixed) / len(free)) if free else 0
    out, t0 = [], 0.0
    for x in shots:
        d = x.get('dur') or each
        out.append((t0, t0 + d, x)); t0 += d
    return out


def _shot_frame(x, t, dur, sc):
    spec = dict(x); spec['credit'] = None
    spec.setdefault('sat', sc.get('sat', STYLE['photo']['sat'] * 0.85))
    spec.setdefault('dark', sc.get('dark', STYLE['photo']['dark'] * 0.92))
    if x.get('clip') is not None:
        spec['clip_file'] = clip_path(x['clip'])
        return visuals.r_clip(_Sub(spec, dur), t)
    spec['img'] = img_path(x['img'])
    spec.setdefault('kb', dict(z0=1.02, z1=1.12, c0=(0.5, 0.5), c1=(0.5 + 0.04 * (sum(map(ord, str(x['img']))) % 3 - 1), 0.48)))
    return visuals.r_photo(_Sub(spec, dur), t)


def r_breath(ctx, t):
    """Dramatic pause: no narration, no labels, no credit on screen. Pure b-roll (clips and/or photos) in
    2.39:1 letterbox with slow dissolves; music swells because nothing ducks it. Spec: paras=[], dur,
    shots=[dict(clip=ID, start=, speed=, audio=) | dict(img=ID, kb=...), ...] (each may set dur),
    xfade (s, default 0.8), bars (True), dip (fade from/to black, s, default 0.35), slate ('small mono line').
    Footage and images are credited in CREDITS.txt and the description instead of on screen."""
    sc = ctx.spec; xf = sc.get('xfade', 0.8)
    shots = breath_shots(dict(sc, dur=ctx.dur))
    if not shots:
        raise ValueError(f"breath scene {sc.get('k')}: give shots=[dict(clip=...)|dict(img=...)]")
    cur = max([j for j, (a, b, x) in enumerate(shots) if t >= a] or [0])
    a, b, x = shots[cur]
    f = _shot_frame(x, t - a, b - a + xf, sc).convert('RGB')
    if cur and t - a < xf:
        pa, pb, px = shots[cur - 1]
        f0 = _shot_frame(px, t - pa, pb - pa + xf, sc).convert('RGB')
        f = Image.blend(f0, f, ease((t - a) / xf))
    f = f.convert('RGBA')
    L = new_layer(); d = ImageDraw.Draw(L)
    if sc.get('bars', True):
        bh = int((H - W / 2.39) / 2 * ease(prog(t, 0, 0.7)))
        if bh > 0:
            d.rectangle([0, 0, W, bh], fill=(0, 0, 0, 255)); d.rectangle([0, H - bh, W, H], fill=(0, 0, 0, 255))
    if sc.get('slate'):
        sa = 0.8 * ease(prog(t, 0.8, 0.8)) * (1 - ease(prog(t, ctx.dur - 1.2, 0.8)))
        draw_text(L, (W / 2, H - (H - W / 2.39) / 4), sc['slate'], size=24, color=DIM, alpha=sa, anchor='mm', mono=True, tracking=6)
    f.alpha_composite(L)
    dip = sc.get('dip', 0.35)
    if dip:
        k = ease(prog(t, 0, dip)) * (1 - ease(prog(t, ctx.dur - dip, dip)))
        if k < 1:
            f = Image.eval(f.convert('RGB'), lambda px: int(px * k))
    return f


def r_chapterlet(ctx, t):
    s = ctx.spec
    im = visuals.dark_bg('plain'); L = new_layer()
    a = ease(prog(t, 0.1, 0.4)) * (1 - ease(prog(t, ctx.dur - 0.4, 0.4)))
    draw_text(L, (W / 2, H / 2 - 30), s['text'], size=120, weight='Black', color=RED, alpha=a, anchor='mm', mono=True)
    draw_text(L, (W / 2, H / 2 + 70), s.get('sub', ''), size=32, weight='Medium', color=DIM, alpha=a, anchor='mm', tracking=8)
    im.alpha_composite(L); return im


def frame_for(ctx, t):
    sc = ctx.spec; v = sc['vis']
    if v in ('photo', 'title', 'stat', 'quote', 'clock'):
        spec = dict(sc)
        if spec.get('img') is not None:
            spec['img'] = img_path(spec['img'])
        if v == 'photo' and spec.get('credit') is True:
            spec['credit'] = 'Photo: ' + img_credit(sc['img'])
        elif v == 'photo' and not spec.get('credit'):
            spec['credit'] = 'Photo: ' + img_credit(sc['img'])
        if sc.get('seq') and v == 'photo':
            seq = [(ctx.T(a), b) for a, b in sc['seq']]
            cur = [b for a, b in seq if t >= a][-1] if any(t >= a for a, b in seq) else seq[0][1]
            prev = None; tstart = 0
            for idx, (a, b) in enumerate(seq):
                if t >= a:
                    tstart = a; prev = seq[idx - 1][1] if idx else None
            spec['img'] = img_path(cur); spec['credit'] = 'Photo: ' + img_credit(cur)
            ctx.spec = spec
            f = visuals.r_photo(ctx, t)
            if prev is not None and t - tstart < 0.6:
                spec2 = dict(spec); spec2['img'] = img_path(prev); ctx.spec = spec2
                f0 = visuals.r_photo(ctx, t)
                f = Image.blend(f0, f, ease((t - tstart) / 0.6))
            ctx.spec = sc
        else:
            ctx.spec = spec
            f = {'photo': visuals.r_photo, 'title': visuals.r_title, 'stat': visuals.r_stat, 'quote': visuals.r_quote,
                 'clock': visuals.r_clock}[v](ctx, t)
            ctx.spec = sc
        if v == 'title' and sc.get('foot'):
            L = new_layer()
            draw_text(L, (W / 2, H - 70), sc['foot'], size=20, color=DIM,
                      alpha=ease(prog(t, ctx.dur - 4.5, 0.8)), anchor='mm')
            f = f.convert('RGBA'); f.alpha_composite(L)
    elif v == 'clip':
        spec = dict(sc, start=sc.get('src_start', 0)); spec['clip_file'] = clip_path(sc['clip'])
        if not spec.get('credit') or spec.get('credit') is True:
            spec['credit'] = 'Footage: ' + CLIPS.get(str(sc['clip']), {}).get('short', '')
        ctx.spec = spec
        f = visuals.r_clip(ctx, t)
        ctx.spec = sc
    elif v == 'breath':
        f = r_breath(ctx, t)
    elif v == 'chapter':
        f = visuals.r_chapter(ctx, t)
    elif v == 'chapterlet':
        f = r_chapterlet(ctx, t)
    elif v == 'map':
        f = visuals.r_map(ctx, t)
    elif v == 'network' and sc.get('variant') == 'bridge':
        f = r_bridge(ctx, t)
    elif v in diagrams.RENDERERS:
        if sc.get('img') is not None or sc.get('clip') is not None:
            visuals.BACKDROP = backdrop(ctx, t)
        try:
            f = diagrams.RENDERERS[v](ctx, t)
        finally:
            visuals.BACKDROP = None
    else:
        raise ValueError(v)
    if sc.get('blackout') is not None:
        tb = ctx.T(sc['blackout'])
        if t >= tb:
            k = 1 - 0.93 * ease(prog(t, tb, 0.25))
            flick = 1.0 if t - tb > 0.5 else (0.6 if int((t - tb) * 20) % 3 == 0 else 1.0)
            f = Image.eval(f.convert('RGB'), lambda px: int(px * k * flick))
    # global fade in/out at scene edges (very short, avoids pops)
    return f


def backdrop(ctx, t):
    """Media under a card (board, document, timeline, phone, people, bars...): the scene's img= or clip= with its
    Ken Burns move, darkened (bg_dark, default 0.42) and softened (bg_blur, default 1.5) so the card stays readable."""
    from PIL import ImageEnhance, ImageFilter
    sc = ctx.spec
    spec = {k: v for k, v in sc.items() if k not in ('ann', 'chip', 'title')}
    spec['credit'] = ''
    if sc.get('clip') is not None:
        spec['start'] = sc.get('src_start', 0); spec['clip_file'] = clip_path(sc['clip'])
        cred = 'Footage: ' + CLIPS.get(str(sc['clip']), {}).get('short', '')
        ctx.spec = spec; f = visuals.r_clip(ctx, t)
    else:
        spec['img'] = img_path(sc['img']); cred = 'Photo: ' + img_credit(sc['img'])
        ctx.spec = spec; f = visuals.r_photo(ctx, t)
    ctx.spec = sc
    f = ImageEnhance.Brightness(f.convert('RGB')).enhance(sc.get('bg_dark', 0.42))
    if sc.get('bg_blur', 1.5):
        f = f.filter(ImageFilter.GaussianBlur(sc.get('bg_blur', 1.5)))
    f = f.convert('RGBA'); L = new_layer()
    visuals.credit(L, t, cred, ctx); f.alpha_composite(L)
    return f


def r_bridge(ctx, t):
    """Bridge Resource Management: team members who should challenge the captain."""
    im = visuals.dark_bg('grid'); L = new_layer(); d = ImageDraw.Draw(L)
    a = (1 - ease(prog(t, ctx.dur - 0.5, 0.5))) * ease(prog(t, 0, 0.4))
    draw_text(L, (110, 110), 'BRIDGE RESOURCE MANAGEMENT', size=30, weight='SemiBold', color=RED, alpha=a, tracking=6, mono=True)
    draw_text(L, (110, 160), 'A bridge is a team — on paper.', size=44, weight='Bold', alpha=a)
    cx, cy = W / 2, 560
    roles = [('OFFICER OF THE WATCH', -560, -110), ('HELMSMAN', -330, 230), ('NAVIGATION OFFICER', 330, 230), ('LOOKOUT', 560, -110)]
    t_challenge = ctx.T('@check')
    t_silent = ctx.T('@nobody')
    for k, (name, dx, dy) in enumerate(roles):
        x, y = cx + dx, cy + dy
        na = ease(prog(t, 0.8 + k * 0.4, 0.5)) * a
        if t >= t_challenge:
            silent = t >= t_silent
            col = RED if silent else GREEN
            p = prog(t, t_challenge + k * 0.3, 0.8)
            glow_line(L, polyline_partial([(x, y), (cx, cy)], ease_out(p)), col, 4, na, dash=(16, 12) if silent else None)
    d.ellipse([cx - 85, cy - 85, cx + 85, cy + 85], fill=rgba(PANEL, a), outline=rgba(AMBER, a), width=5)
    draw_text(L, (cx, cy), 'CAPTAIN', size=26, weight='Bold', color=AMBER, alpha=a, anchor='mm', mono=True)
    for k, (name, dx, dy) in enumerate(roles):
        x, y = cx + dx, cy + dy
        na = ease(prog(t, 0.8 + k * 0.4, 0.5)) * a
        d.ellipse([x - 55, y - 55, x + 55, y + 55], fill=rgba(PANEL, na), outline=rgba(INK, na), width=3)
        draw_text(L, (x, y + 85), name, size=20, color=INK, alpha=na, anchor='mm', mono=True)
    if t >= t_challenge:
        label_box(L, (cx, 960), 'CHECK · CALL OUT · CHALLENGE', size=28, accent=GREEN, alpha=a * ease(prog(t, t_challenge, 0.5)) * (1 - ease(prog(t, t_silent, 0.4))), anchor='m', mono=True)
    if t >= t_silent:
        label_box(L, (cx, 960), '…AND NOBODY SAID A WORD', size=28, accent=RED, alpha=a * ease(prog(t, t_silent, 0.5)), anchor='m', mono=True)
    im.alpha_composite(L); return im


# ---------------------------------------------------------------------------------------------
def spec_hash(sc):
    blob = json.dumps({k: v for k, v in sc.items() if k not in ('start', 'end')}, sort_keys=True, default=str)
    src = ''.join(open(os.path.join(project.ENGINE, f)).read() for f in sorted(os.listdir(project.ENGINE)) if f.endswith('.py'))
    src += json.dumps(STYLE, sort_keys=True)
    files = [img_path(sc['img'])] if sc.get('img') is not None else []
    files += [img_path(b) for _, b in sc.get('seq', []) or []]
    files += [clip_path(sc['clip'])] if sc.get('clip') is not None else []
    for x in sc.get('shots', []) or []:
        files.append(clip_path(x['clip']) if x.get('clip') is not None else img_path(x['img']))
    stamp = [(f, os.path.getsize(f), int(os.path.getmtime(f))) for f in files]  # re-render when an image file changes
    return hashlib.md5((blob + src + str(stamp)).encode()).hexdigest()[:12]


def render_scene(sc):
    k = sc['k']
    out = os.path.join(B, 'seg', f'{k:03d}.mp4')
    hfile = out + '.hash'
    h = spec_hash(sc)
    if os.path.exists(out) and os.path.exists(hfile) and open(hfile).read() == h:
        return k, 'cached'
    ctx = Ctx(sc)
    n = int(round(sc['dur'] * FPS))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', str(FPS), out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    base_idx = int(sc['start'] * FPS)
    for fi in range(n):
        t = fi / FPS
        f = frame_for(ctx, t)
        p.stdin.write(finish(f, base_idx + fi).tobytes())
    p.stdin.close(); p.wait()
    open(hfile, 'w').write(h)
    return k, f'{n} frames'


def still(sc, fracs=(0.15, 0.5, 0.9)):
    ctx = Ctx(sc)
    os.makedirs(os.path.join(B, 'stills'), exist_ok=True)
    for fr in fracs:
        f = frame_for(ctx, sc['dur'] * fr)
        Image.fromarray(finish(f, 0)).resize((960, 540)).save(os.path.join(B, 'stills', f'{sc["k"]:03d}_{int(fr*100):02d}.jpg'), quality=85)
    return sc['k']


# ---------------------------------------------------------------------------------------------
def _clip_audio(A, bus, x, dur, at, tag):
    """Place a clip's own sound (gain x['audio']) on the bus at time `at`, faded at both ends."""
    SR = A.SR
    seg = os.path.join(B, f"clipaudio_{tag}.wav")
    sp = x.get('speed', 1.0)
    has = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0',
                          clip_path(x['clip'])], capture_output=True, text=True).stdout.strip()
    if not has:
        print(f"  clip {x['clip']} has no sound track: audio= ignored", file=sys.stderr); return
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(x.get('start', 0)), '-i', clip_path(x['clip']),
                    '-t', str(dur * sp), '-vn', '-ac', '2', '-ar', str(SR)] +
                   (['-af', f'atempo={sp}'] if sp != 1.0 and 0.5 <= sp <= 2.0 else []) + [seg], check=False)
    if os.path.exists(seg) and os.path.getsize(seg) > 1000:
        import wave
        with wave.open(seg) as wf:
            raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).reshape(-1, 2) / 32768.0
        f = min(int(0.4 * SR), len(raw) // 3)
        if f:
            raw = raw.copy(); raw[:f] *= np.linspace(0, 1, f)[:, None]; raw[-f:] *= np.linspace(1, 0, f)[:, None]
        A.place(bus, raw, at, float(x['audio']))


def build_audio(tl, total):
    import audio as A
    SR = A.SR
    n = int((total + 1) * SR)
    # float32 buses (a 60-min film at 48 kHz is ~1.4 GB per stereo bus in float32, double that in float64)
    voice = np.zeros(n, np.float32); music = np.zeros((n, 2), np.float32)
    sfx = np.zeros((n, 2), np.float32); amb = np.zeros((n, 2), np.float32)
    vmask = np.zeros(n, np.float32)
    for sc in tl:
        for i, s, e in sc['paras']:
            wav = os.path.join(B, 'tts', os.path.basename(TTS[i]['audio']).replace('.mp3', '.wav'))
            if not os.path.exists(wav):
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(B, 'tts', os.path.basename(TTS[i]['audio'])), '-ar', str(SR), '-ac', '1', wav], check=True)
            import wave
            with wave.open(wav) as w:
                x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
            i0 = int(s * SR)
            j = min(n, i0 + len(x))
            voice[i0:j] += x[:j - i0]
            vmask[i0:j] = 1
    # music: group consecutive scenes by mood
    groups = []
    for sc in tl:
        m = sc.get('mood') or (groups[-1][0] if groups else 'calm')
        if groups and groups[-1][0] == m:
            groups[-1][2] = sc['end']
        else:
            groups.append([m, sc['start'], sc['end']])
    for gi, (m, s, e) in enumerate(groups):
        s0 = max(0, s - 1.5); e0 = e + 1.5
        mu = STYLE.get('music', {})
        bed = A.music_bed(e0 - s0, m, bar=mu.get('bar', 8.0), pulse=(m in ('tension', 'dread')) and mu.get('pulse', True),
                          seed=gi * 13 + mu.get('seed', 0), level=1.0, transpose=mu.get('transpose', 0), bright_mul=mu.get('bright', 1.0))
        A.place(music, bed, s0, STYLE['audio']['music_gain'])
    # sfx + ambience
    cache = {}
    for sc in tl:
        ctx = Ctx(sc)
        for cue in sc.get('sfx', []):
            tt, name, gain = cue
            if name == 'tick':
                # ticking clock through the scene
                clip = A.sfx_tick()
                for q in np.arange(ctx.T(tt), sc['dur'] - 0.3, 1.0):
                    A.place(sfx, clip, sc['start'] + q, 0.35)
                continue
            if name not in cache:
                cache[name] = A.SFX[name]()
            A.place(sfx, cache[name], sc['start'] + ctx.T(tt), gain)
        if sc['vis'] in ('map', 'chapter', 'chapterlet') or sc['vis'] in diagrams.RENDERERS:
            if 'whoosh' not in cache:
                cache['whoosh'] = A.sfx_whoosh()
            A.place(sfx, cache['whoosh'], max(0, sc['start'] - 0.5), 0.18)
        if sc['vis'] == 'clip' and sc.get('audio'):
            # the clip's own sound under the narration (gain = audio=...), faded at both ends
            _clip_audio(A, amb, dict(sc, start=sc.get('src_start', 0)), sc['dur'], sc['start'], f"{sc['k']:03d}")
        if sc['vis'] == 'breath':
            for j, (a0, b0, x) in enumerate(breath_shots(sc)):
                if x.get('clip') is not None and x.get('audio'):
                    _clip_audio(A, amb, x, b0 - a0 + sc.get('xfade', 0.8), sc['start'] + a0, f"{sc['k']:03d}_{j}")
            # the score comes up into the silence
            sw = float(sc.get('swell', 0.5))
            if sw:
                i0, i1 = int(sc['start'] * SR), min(n, int(sc['end'] * SR))
                ramp = min(int(1.2 * SR), (i1 - i0) // 3)
                env = np.ones(i1 - i0) * (1 + sw)
                if ramp:
                    env[:ramp] = np.linspace(1, 1 + sw, ramp); env[-ramp:] = np.linspace(1 + sw, 1, ramp)
                music[i0:i1] *= env[:, None].astype(np.float32)
        if sc.get('amb'):
            clip = A.AMB.get(sc['amb'], A.amb_room)(sc['dur'] + 1)
            f = int(0.8 * SR); clip[:f] *= np.linspace(0, 1, f)[:, None]; clip[-f:] *= np.linspace(1, 0, f)[:, None]
            A.place(amb, clip, sc['start'], STYLE['audio']['amb_gain'])
        if sc['vis'] == 'quote':
            # typewriter clicks
            clip = A.sfx_type()
            for ln in sc.get('lines', []):
                t0 = ctx.T(ln.get('at', 0.3)); dur = ln.get('type', max(0.6, len(ln['text']) * 0.045))
                for q in np.arange(t0, t0 + dur, 0.06):
                    A.place(sfx, clip, sc['start'] + q, 0.25)
    duck = A.duck_env(vmask, depth=STYLE['audio']['duck_depth']).astype(np.float32)
    del vmask
    sg = STYLE['audio']['sfx_gain']
    CH = SR * 60  # mix and write in one-minute chunks (two passes: peak, then write)

    def chunk(a, b):
        d = duck[a:b, None]
        m = voice[a:b, None] + music[a:b] * d + sfx[a:b] * sg * (0.55 + 0.45 * d) + amb[a:b] * d
        return np.tanh(m * 1.1) / np.tanh(1.1)  # soft limiter
    peak = max(float(np.abs(chunk(a, min(n, a + CH))).max()) for a in range(0, n, CH))
    k = 0.89 / max(1e-9, peak)
    import wave
    with wave.open(os.path.join(B, 'mix.wav'), 'w') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        for a in range(0, n, CH):
            w.writeframes((chunk(a, min(n, a + CH)) * k * 32767).astype(np.int16).tobytes())


def write_srt(tl):
    def ts(x):
        h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
        return f'{h:02d}:{m:02d}:{int(s):02d},{int((s % 1) * 1000):03d}'
    out, n = [], 1
    for sc in tl:
        for i, s, e in sc['paras']:
            words = TTS[i]['words']; chunk = []
            for w in words:
                chunk.append(w)
                if len(chunk) >= 8 or w[2].endswith(('.', ',', '?', '!')) and len(chunk) >= 4 or w is words[-1]:
                    out.append(f'{n}\n{ts(s + chunk[0][0])} --> {ts(s + chunk[-1][1] + 0.15)}\n{" ".join(c[2] for c in chunk)}\n')
                    n += 1; chunk = []
    open(os.path.join(OUT, f'{project.SLUG}.srt'), 'w').write('\n'.join(out))


def write_credits(tl):
    used = set(); used_clips = set()
    for sc in tl:
        if sc.get('img') is not None:
            used.add(img_path(sc['img']))
        for _, b in sc.get('seq', []) or []:
            used.add(img_path(b))
        if sc.get('clip') is not None:
            used_clips.add(str(sc['clip']))
        for x in sc.get('shots', []) or []:
            if x.get('clip') is not None:
                used_clips.add(str(x['clip']))
            elif x.get('img') is not None:
                used.add(img_path(x['img']))
    lines = [BRIEF.get('title', project.SLUG), '',
             ('Narration: the creator\'s own voice, AI-cloned (Chatterbox, open source).' if any('clarity' in t for t in TTS)
              else 'Narration: synthetic voice (Microsoft Edge neural TTS).') + ' Music & sound design: procedurally generated for this film.']
    if any(sc['vis'] == 'map' for sc in tl):
        lines.append('Map data: (c) OpenStreetMap contributors (ODbL); Natural Earth (public domain). Routes are approximate reconstructions.')
    lines += list(BRIEF.get('credits', []))
    if BRIEF.get('sources'):
        lines.append('Sources: ' + '; '.join(BRIEF['sources']))
    lines += ['', 'IMAGES (Wikimedia Commons):']
    for k, v in sorted(IMGS.items(), key=lambda kv: int(kv[0])):
        if os.path.join(ROOT, v['file']) in used:
            lines.append(f'- "{v["title"]}" by {v["artist"] or "unknown"}, {v["lic"]}, {v["page"]}')
    if used_clips:
        lines += ['', 'FOOTAGE:']
        for k, v in sorted(CLIPS.items(), key=lambda kv: int(kv[0])):
            if k in used_clips:
                lines.append(f'- "{v["title"]}" by {v["artist"] or "unknown"}, {v["lic"]}, {v["page"]}')
    open(os.path.join(OUT, 'CREDITS.txt'), 'w').write('\n'.join(lines) + '\n')
    # YouTube description: hook + chapter timestamps (from the actual cut) + credits
    def mmss(x):
        return f'{int(x // 60)}:{int(x % 60):02d}'
    chaps = ['0:00 Cold open']
    for sc in tl:
        if sc['vis'] == 'chapter':
            chaps.append(f"{mmss(sc['start'])} {sc['title'].strip(chr(34))}")
    desc = [beats.BEATS.get('break', ''), '', BRIEF.get('description', ''), '',
            *([f"HELP: {BRIEF['help_lines']}", ''] if BRIEF.get('help_lines') else []),
            'CHAPTERS'] + chaps + ['', *lines]
    open(os.path.join(OUT, 'youtube_description.txt'), 'w').write('\n'.join(desc) + '\n')
    # script as cut (order follows the edit, not narration.md)
    sc_lines = []
    for sc in tl:
        if sc['vis'] == 'chapter':
            sc_lines.append(f"\n## {sc['title']}  [{mmss(sc['start'])}]\n")
        for i, st, e in sc['paras']:
            sc_lines.append(TTS[i]['text'] + '\n')
    open(os.path.join(OUT, 'script_as_cut.md'), 'w').write(f"# {BRIEF.get('title', project.SLUG)} (as cut)\n" + '\n'.join(sc_lines))


def deliver(master, final, total):
    """Delivery encode sized for the Downloads page (1 GiB per page by default; brief 'delivery_max_mib').
    H.264 up to 12 Mbps when that fits (YouTube's 1080p range); otherwise HEVC, about twice as efficient,
    with its peak rate capped so the whole file stays inside the budget."""
    budget = BRIEF.get('delivery_max_mib', 990) * 1048576 * 8
    vbits = budget / max(total, 1) - 300_000          # leave room for 256 kb/s audio + container
    vk = int(min(12_000_000, vbits) / 1000)
    common = ['-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', final]
    if vk >= 11_000:
        print(f'delivery encode: H.264, up to {vk} kb/s', flush=True)
        cmd = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', f'{vk}k', '-bufsize', f'{2 * vk}k']
    else:
        print(f'delivery encode: HEVC, capped at {vk} kb/s to fit {budget / 8 / 1048576:.0f} MiB', flush=True)
        cmd = ['-c:v', 'libx265', '-preset', 'medium', '-crf', '20', '-tag:v', 'hvc1',
               '-x265-params', f'vbv-maxrate={vk}:vbv-bufsize={vk}:log-level=error']
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', master, *cmd, *common], check=True)
    size = os.path.getsize(final)
    print(f'delivered {size / 1048576:.0f} MiB ({size * 8 / total / 1e6:.1f} Mb/s)', flush=True)


# ---------------------------------------------------------------------------------------------
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--stills', action='store_true')
    ap.add_argument('--only', default='')
    ap.add_argument('--force-beats', action='store_true', help='render even if the retention check fails')
    ap.add_argument('--no-audio', action='store_true')
    ap.add_argument('--check', action='store_true', help='only run the retention beat check')
    ap.add_argument('--preview', type=int, default=0, help='render only the first N scenes with audio -> output/preview.mp4')
    a = ap.parse_args()
    os.makedirs(os.path.join(B, 'seg'), exist_ok=True); os.makedirs(OUT, exist_ok=True)
    tl, total = layout()
    print(f'{len(tl)} scenes, {total/60:.1f} min')
    import audio as _A  # fail fast on sound names the mixer does not have (before hours of frames)
    _bad = sorted({f"sfx '{x[1]}'" for sc in tl for x in (sc.get('sfx') or []) if x[1] not in _A.SFX} |
                  {f"amb '{sc['amb']}'" for sc in tl if sc.get('amb') and sc['amb'] not in _A.AMB})
    if _bad:
        sys.exit('unknown sounds in scenes.py: ' + ', '.join(_bad) + f'\n  sfx: {sorted(_A.SFX)}\n  amb: {sorted(_A.AMB)}')
    ok, rep = beats.check(tl, total)
    open(os.path.join(OUT, 'retention_report.txt'), 'w').write('\n'.join(rep) + '\n')
    if a.check:
        sys.exit(0 if ok else 1)
    if not ok and not a.force_beats:
        sys.exit('Retention check failed: fix the beat sheet (or pass --force-beats).')
    if a.preview:
        tl = tl[:a.preview]; total = tl[-1]['end']
    sel = tl if not a.only else [tl[int(i)] for i in a.only.split(',')]
    with Pool(4) as pool:
        if a.stills:
            for k in pool.imap_unordered(still, sel):
                print('still', k, flush=True)
            sys.exit(0)
        for k, msg in pool.imap_unordered(render_scene, sel):
            print(f'scene {k:3d} {msg}', flush=True)
    if a.only:
        sys.exit(0)
    if not a.no_audio:
        print('mixing audio...'); build_audio(tl, total)
    with open(os.path.join(B, 'concat.txt'), 'w') as f:
        for sc in tl:
            f.write(f"file 'seg/{sc['k']:03d}.mp4'\n")
    final = os.path.join(OUT, 'preview.mp4' if a.preview else f'{project.SLUG}.mp4')
    master = os.path.join(B, 'master.mp4')  # edit master: segments copied, near-lossless (large)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(B, 'concat.txt'),
                    '-i', os.path.join(B, 'mix.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest',
                    '-movflags', '+faststart', master], check=True)
    deliver(master, final, total)
    os.remove(master)
    write_srt(tl); write_credits(tl)
    print('done:', final)
