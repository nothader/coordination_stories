"""Scene visual renderers. Each renderer: fn(ctx, t) -> PIL RGB image (W x H).

ctx has: dur, spec (dict), T(x) time resolver, frame index, etc.
"""
import math, json, os, re, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from gfx import *
import project

# =====================================================================================
# Backgrounds
# =====================================================================================
_bg_cache = {}


BACKDROP = None   # set by build.frame_for while a card is drawn over a photo/clip (spec img= / clip=)


def dark_bg(style='plain'):
    """Background for graphics. The look sets the pattern (grid / dots / lines / none) and the glow colour.
    While BACKDROP is set (a card with img= or clip=), the card is drawn over that media frame instead."""
    if BACKDROP is not None:
        return BACKDROP.copy()
    if style in _bg_cache:
        return _bg_cache[style].copy()
    bgs = STYLE.get('bg', {})
    im = Image.new('RGBA', (W, H), BG + (255,))
    d = ImageDraw.Draw(im)
    if style in ('grid', 'diagram'):
        pat, step, a1, a2 = bgs.get('pattern', 'grid'), bgs.get('step', 60), bgs.get('alpha', 9), bgs.get('alpha_major', 16)
        if pat == 'grid':
            for x in range(0, W, step):
                d.line([(x, 0), (x, H)], fill=(255, 255, 255, a1 if x % (step * 4) else a2), width=1)
            for y in range(0, H, step):
                d.line([(0, y), (W, y)], fill=(255, 255, 255, a1 if y % (step * 4) else a2), width=1)
        elif pat == 'dots':
            for x in range(step // 2, W, step):
                for y in range(step // 2, H, step):
                    d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(255, 255, 255, a2 + 10))
        elif pat == 'lines':
            for y in range(0, H, step):
                d.line([(0, y), (W, y)], fill=(255, 255, 255, a1), width=1)
    # soft radial light
    glow = Image.new('L', (W, H), 0)
    ImageDraw.Draw(glow).ellipse([W * 0.15, -H * 0.4, W * 0.85, H * 0.9], fill=bgs.get('glow_alpha', 40))
    glow = glow.filter(ImageFilter.GaussianBlur(220))
    light = Image.new('RGBA', (W, H), tuple(bgs.get('glow', (60, 90, 120))) + (0,)); light.putalpha(glow)
    im.alpha_composite(light)
    _bg_cache[style] = im
    return im.copy()


def caption_chip(layer, t, spec, ctx):
    """Top-left location/time chip."""
    cap = spec.get('chip')
    if not cap:
        return
    a = ease(prog(t, 0.3, 0.6)) * (1 - ease(prog(t, ctx.dur - 0.5, 0.5)))
    label_box(layer, (70, 64), cap, size=26, accent=spec.get('chip_color') or RED, alpha=a, mono=True, weight='Medium')


def credit(layer, t, s, ctx):
    if not s:
        return
    a = 0.85 * ease(prog(t, 0.4, 0.8)) * (1 - ease(prog(t, ctx.dur - 0.6, 0.5)))
    draw_text(layer, (W - 40, H - 34), s, size=17, color=DIM, alpha=a, anchor='rs', shadow=True)


# =====================================================================================
# PHOTO with Ken Burns and annotations
# =====================================================================================
def r_photo(ctx, t):
    s = ctx.spec
    return _still_or_clip(ctx, t, load_image(s['img']))


def _clip_frames(ctx):
    """Decode the clip segment this scene needs once, into build/clipcache (24 fps, height 1296 for zoom room)."""
    s = ctx.spec
    st, sp = float(s.get('start', 0)), float(s.get('speed', 1.0))
    key = f"{os.path.basename(s['clip_file'])}_{st:.2f}_{sp:.3f}_{ctx.dur:.2f}"
    d = os.path.join(project.B, 'clipcache', key)
    if not os.path.isdir(d):
        tmp = d + f'.tmp{os.getpid()}'
        os.makedirs(tmp, exist_ok=True)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(st), '-i', s['clip_file'], '-t', str(ctx.dur * sp + 0.5),
                        '-vf', f'setpts=PTS/{sp},fps={FPS},scale=-2:1296', '-q:v', '3', os.path.join(tmp, '%05d.jpg')], check=True)
        try:
            os.rename(tmp, d)
        except OSError:  # another worker finished first
            shutil.rmtree(tmp, ignore_errors=True)
    return d, sorted(os.listdir(d))


def r_clip(ctx, t):
    """Free-licence video: spec clip=<id>, start (s into the source), speed, loop, kb (slow push like a photo),
    ann (same annotations as photos, 'keys' to track a moving box), audio=<gain> for the clip's own sound."""
    s = ctx.spec
    d, frames = _clip_frames(ctx)
    if not frames:
        raise RuntimeError(f"clip {s.get('clip')}: no frames decoded at start={s.get('start', 0)}")
    i = int(t * FPS)
    i = i % len(frames) if s.get('loop') else min(i, len(frames) - 1)
    return _still_or_clip(ctx, t, Image.open(os.path.join(d, frames[i])).convert('RGB'), default_kb=(1.0, 1.06))


def _still_or_clip(ctx, t, im, default_kb=(1.04, 1.16)):
    s = ctx.spec
    p = t / max(ctx.dur, 0.01)
    kb = s.get('kb', {})
    sc = max(W / im.width, H / im.height)
    if sc > 1:
        im = im.resize((int(im.width * sc + 0.5), int(im.height * sc + 0.5)), Image.LANCZOS)
    frame, box = ken_burns(im, p, kb.get('z0', default_kb[0]), kb.get('z1', default_kb[1]), tuple(kb.get('c0', (0.5, 0.5))),
                           tuple(kb.get('c1', (0.5, 0.5))))
    frame = grade(frame, sat=s.get('sat', STYLE['photo']['sat']), dark=s.get('dark', STYLE['photo']['dark']))
    base = frame.convert('RGBA')
    P = lambda nx, ny: img_to_frame(box, nx, ny, im)
    anns = s.get('ann', [])
    for a in anns:   # pixel edits first: privacy blur / redaction, then spotlight, then zoom insets
        if a['type'] in ('blur', 'redact'):
            base = pixel_annotation(base, a, t, ctx, P, im)
    for a in anns:
        if a['type'] == 'spotlight':
            base = pixel_annotation(base, a, t, ctx, P, im)
    for a in anns:
        if a['type'] == 'zoom':
            base = pixel_annotation(base, a, t, ctx, P, im)
    L = new_layer()
    for a in anns:
        if a['type'] not in PIXEL_ANN:
            draw_annotation(L, a, t, ctx, P)
    caption_chip(L, t, s, ctx)
    credit(L, t, s.get('credit'), ctx)
    if s.get('title'):
        tp = ease(prog(t, 0.4, 0.8))
        draw_text(L, (W / 2, H - 150), s['title'], size=64, weight='Bold', alpha=tp, anchor='mm')
    base.alpha_composite(L)
    return base


# ---- annotations that change pixels ------------------------------------------------------------------------------
PIXEL_ANN = ('blur', 'redact', 'spotlight', 'zoom')


def _ann_box(a, t, ctx):
    """Normalised image box (x0, y0, x1, y1), corners in any order, at time t."""
    x0, y0, x1, y1 = _ann_box_raw(a, t, ctx)
    return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def _ann_box_raw(a, t, ctx):
    """a['box'], or a['keys'] = [(at, box), ...] interpolated (track a moving face or plate through a clip)."""
    if 'keys' in a:
        ks = [(ctx.T(k), b) for k, b in a['keys']]
        if t <= ks[0][0]: return ks[0][1]
        for (t0, b0), (t1, b1) in zip(ks, ks[1:]):
            if t <= t1:
                e = (t - t0) / max(t1 - t0, 1e-6)
                return tuple(lerp(u, v, e) for u, v in zip(b0, b1))
        return ks[-1][1]
    if 'box' in a:
        return a['box']
    (x, y), r = a['xy'], a.get('r', 0.08)
    return (x - r, y - r * W / H, x + r, y + r * W / H)


def _fbox(b, P):
    (x0, y0), (x1, y1) = P(b[0], b[1]), P(b[2], b[3])
    return (int(max(0, min(x0, x1))), int(max(0, min(y0, y1))), int(min(W, max(x0, x1))), int(min(H, max(y0, y1))))


def pixel_annotation(base, a, t, ctx, P, im):
    """blur (privacy: faces, plates, minors; pixelate=True for blocks), redact (black bar), spotlight (dim all but
    a box / circle), zoom (magnified inset of a region: src box -> to=(x, y, w) in frame 0..1, with leader lines)."""
    kind = a['type']
    t0 = ctx.T(a.get('at', 0)); t1 = ctx.T(a['until']) if 'until' in a else ctx.dur + 1
    if not (t0 <= t < t1):
        return base
    k = ease(prog(t, t0, a.get('d', 0.5))) if kind in ('spotlight', 'zoom') else 1.0
    fb = _fbox(_ann_box(a, t, ctx), P)
    if fb[2] - fb[0] < 2 or fb[3] - fb[1] < 2:
        return base
    if kind == 'blur':
        reg = base.crop(fb)
        if a.get('pixelate'):
            n = max(4, a.get('blocks', 12))
            reg = reg.resize((n, max(2, int(n * reg.height / reg.width))), Image.BILINEAR).resize(reg.size, Image.NEAREST)
        else:
            reg = reg.filter(ImageFilter.GaussianBlur(a.get('radius', max(12, (fb[2] - fb[0]) // 8))))
        base.paste(reg, fb[:2])
        return base
    if kind == 'redact':
        d = ImageDraw.Draw(base); d.rectangle(fb, fill=(6, 6, 8, 255))
        return base
    if kind == 'spotlight':
        mask = Image.new('L', (W, H), 0); md = ImageDraw.Draw(mask)
        (md.ellipse if a.get('shape', 'circle' if 'xy' in a else 'box') == 'circle' else md.rectangle)(fb, fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(a.get('feather', 30)))
        dark = Image.eval(base.convert('RGB'), lambda v: int(v * (1 - a.get('amount', 0.7) * k))).convert('RGBA')
        return Image.composite(base, dark, mask)
    if kind == 'zoom':
        b = _ann_box(a, t, ctx)
        src = im.crop((int(b[0] * im.width), int(b[1] * im.height), int(b[2] * im.width), int(b[3] * im.height)))
        tx, ty, tw = a.get('to', (0.62, 0.12, 0.32))
        w = int(tw * W * (0.85 + 0.15 * k)); h = max(2, int(w * src.height / max(1, src.width)))
        ins = grade(src.resize((w, h), Image.LANCZOS), sat=STYLE['photo']['sat'], dark=1.0).convert('RGBA')
        x, y = int(tx * W), int(ty * H)
        col = {'red': RED, 'amber': AMBER, 'cyan': CYAN, 'white': INK, 'green': GREEN}[a.get('color', 'amber')]
        L = new_layer(); d = ImageDraw.Draw(L)
        for (sx, sy), (ex, ey) in (((fb[0], fb[1]), (x, y)), ((fb[2], fb[3]), (x + w, y + h))):
            d.line([(sx, sy), (ex, ey)], fill=rgba(col, 0.6 * k), width=2)
        d.rectangle(fb, outline=rgba(col, k), width=3)
        ins.putalpha(int(255 * k))
        base.alpha_composite(ins, (x, y))
        d.rectangle([x - 2, y - 2, x + w + 2, y + h + 2], outline=rgba(col, k), width=4)
        if a.get('label'):
            label_box(L, (x, y + h + 18), a['label'], size=a.get('size', 26), accent=col, alpha=k, mono=True)
        base.alpha_composite(L)
        return base
    return base


def draw_annotation(L, a, t, ctx, P):
    """Annotation in normalized image coords (P maps to frame px)."""
    kind = a['type']
    t0 = ctx.T(a.get('at', 0.5)); t1 = ctx.T(a['until']) if 'until' in a else ctx.dur
    if t < t0:
        return
    fade = 1 - ease(prog(t, t1 - 0.3, 0.3)) if t1 < ctx.dur else 1 - ease(prog(t, ctx.dur - 0.4, 0.4))
    if fade <= 0:
        return
    p = prog(t, t0, a.get('d', 0.7))
    col = {'red': RED, 'amber': AMBER, 'cyan': CYAN, 'white': INK, 'green': GREEN, 'dim': DIM}[a.get('color', 'red')]
    if kind == 'circle':
        c = P(*a['xy']); r = a.get('r', 0.08) * W
        circle_mark(L, c, r, col, ease_out(p), alpha=fade)
        if a.get('label'):
            lp = ease(prog(t, t0 + 0.4, 0.4))
            side = a.get('side', 'r')
            off = (r + 30) if side == 'r' else -(r + 30)
            label_box(L, (c[0] + off, c[1] - 26), a['label'], size=a.get('size', 30), accent=col,
                      alpha=lp * fade, anchor='l' if side == 'r' else 'r')
    elif kind == 'arrow':
        arrow(L, P(*a['from']), P(*a['to']), col, p, alpha=fade)
        if a.get('label'):
            lp = ease(prog(t, t0 + 0.4, 0.4)); fx, fy = P(*a['from'])
            label_box(L, (fx + a.get('lx', 0), fy + a.get('ly', -70)), a['label'], size=a.get('size', 30),
                      accent=col, alpha=lp * fade, anchor=a.get('anchor', 'm'))
    elif kind == 'box':
        x0, y0 = P(*a['box'][:2]); x1, y1 = P(*a['box'][2:])
        rect_mark(L, (x0, y0, x1, y1), col, p, alpha=fade)
        if a.get('label'):
            lp = ease(prog(t, t0 + 0.3, 0.4))
            label_box(L, (x0, y1 + 14), a['label'], size=a.get('size', 28), accent=col, alpha=lp * fade)
    elif kind == 'label':  # screen-anchored (normalized frame coords) so zooms never crop it
        x, y = a['xy'][0] * W, a['xy'][1] * H
        label_box(L, (x, y), a['text'], size=a.get('size', 32), accent=col, alpha=ease(p) * fade,
                  anchor=a.get('anchor', 'l'), mono=a.get('mono', False))
    elif kind == 'line':  # measurement / underline line
        pts = [P(*q) for q in a['pts']]
        glow_line(L, polyline_partial(pts, ease_out(p)), col, a.get('w', 5), fade)
        if a.get('label') and p > 0.6:
            x, y = pts[len(pts) // 2]
            label_box(L, (x, y + 18), a['label'], size=a.get('size', 28), accent=col, alpha=ease(prog(t, t0 + 0.5, 0.4)) * fade, anchor='m')
    elif kind == 'marker':  # numbered yellow evidence marker at an image point, optional label
        x, y = P(*a['xy']); dr = ImageDraw.Draw(L); k = ease_out(p); y -= 30 * (1 - k)
        dr.polygon([(x - 20, y + 16), (x + 20, y + 16), (x + 12, y - 22), (x - 12, y - 22)], fill=rgba((250, 204, 21), fade * k),
                   outline=rgba((40, 32, 0), fade * k))
        draw_text(L, (x, y - 2), str(a.get('num', 1)), size=22, weight='Bold', color=(20, 20, 20), alpha=fade * k, anchor='mm', mono=True)
        if a.get('label'):
            label_box(L, (x + 34, y - 4), a['label'], size=a.get('size', 26), accent=AMBER, alpha=ease(prog(t, t0 + 0.3, 0.4)) * fade, mono=True)
    elif kind == 'text':  # free text (frame coords 0..1)
        x, y = a['xy']
        draw_text(L, (x * W, y * H), a['text'], size=a.get('size', 48), weight=a.get('weight', 'Bold'),
                  color=col, alpha=ease(p) * fade, anchor=a.get('anchor', 'la'))


# =====================================================================================
# CHAPTER CARD
# =====================================================================================
def r_chapter(ctx, t):
    """Chapter card. The look picks the variant: rule (default), number (giant numeral), timecode, stamp."""
    s = ctx.spec
    variant = STYLE.get('chapter', 'rule')
    im = dark_bg('grid' if variant == 'timecode' else 'plain')
    L = new_layer(); d = ImageDraw.Draw(L)
    fade = 1 - ease(prog(t, ctx.dur - 0.6, 0.6))
    p1 = ease_out(prog(t, 0.2, 0.9)); p2 = ease_out(prog(t, 0.8, 1.0))
    num, title = s.get('num', ''), s['title']
    if isinstance(num, int):  # chapter(2, ...) -> 'CHAPTER TWO'
        num = 'CHAPTER ' + ['ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN'][num - 1]
    tsize = 96 if len(title) < 22 else 76
    words = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen']
    n = next((i + 1 for i, w in enumerate(words) if num.lower().endswith(' ' + w)), None)
    if n is None and re.search(r'(\d+)\s*$', num):
        n = int(re.search(r'(\d+)\s*$', num).group(1))
    if variant == 'number' and n:
        draw_text(L, (300, H / 2 + 40), f'{n:02d}', size=420, weight='Black', color=RED, alpha=0.9 * p1 * fade, anchor='lm', display=True)
        d.line([(300 + 560 * p1, H / 2 - 110), (300 + 560 * p1, H / 2 + 170)], fill=rgba(FAINT, fade), width=3)
        draw_text(L, (930, H / 2 + 10 + 20 * (1 - p2)), title, size=tsize - 10, weight='Bold', alpha=p2 * fade, anchor='lm', display=True)
        if s.get('sub'):
            draw_text(L, (930, H / 2 + 90), s['sub'], size=30, color=DIM, alpha=ease(prog(t, 1.4, 0.8)) * fade, anchor='lm')
    elif variant == 'timecode':
        tc = f"{(n or 0):02d}:00:00" if n else num.upper()
        draw_text(L, (140, 150), tc, size=40, weight='Bold', color=RED, alpha=p1 * fade, mono=True)
        draw_text(L, (140, 205), num.upper(), size=24, color=DIM, alpha=p1 * fade, mono=True, tracking=6)
        draw_text(L, (140, H / 2 + 60), title.upper(), size=tsize + 10, weight='Black', alpha=p2 * fade, anchor='lm', display=True)
        d.rectangle([140, H / 2 + 140, 140 + 900 * ease_out(prog(t, 0.6, 1.2)), H / 2 + 148], fill=rgba(RED, fade))
    elif variant == 'stamp':
        draw_text(L, (W / 2, H / 2 - 120), num.upper(), size=28, weight='Bold', color=INK, alpha=0.7 * p1 * fade, anchor='mm', mono=True, tracking=12)
        tw = font(tsize, 'Bold', False, True).getlength(title.upper()) + 80
        box = [W / 2 - tw / 2, H / 2 - 60, W / 2 + tw / 2, H / 2 + 80]
        d.rectangle(box, outline=rgba(RED, p2 * fade), width=5)
        draw_text(L, (W / 2, H / 2 + 10), title.upper(), size=tsize, weight='Bold', color=RED, alpha=p2 * fade, anchor='mm', display=True)
        if s.get('sub'):
            draw_text(L, (W / 2, H / 2 + 140), s['sub'], size=30, color=DIM, alpha=ease(prog(t, 1.4, 0.8)) * fade, anchor='mm')
    else:
        draw_text(L, (W / 2, H / 2 - 90), num.upper(), size=30, weight='Medium', color=RED, alpha=p1 * fade,
                  anchor='mm', tracking=10, mono=True)
        lw = 520 * ease_out(prog(t, 0.5, 1.0))
        d.line([(W / 2 - lw, H / 2 - 50), (W / 2 + lw, H / 2 - 50)], fill=rgba(FAINT, fade), width=2)
        draw_text(L, (W / 2, H / 2 + 30 + 20 * (1 - p2)), title, size=tsize, weight='Bold',
                  alpha=p2 * fade, anchor='mm', display=True)
        if s.get('sub'):
            draw_text(L, (W / 2, H / 2 + 130), s['sub'], size=30, color=DIM, alpha=ease(prog(t, 1.4, 0.8)) * fade,
                      anchor='mm')
    im.alpha_composite(L)
    return im


# =====================================================================================
# TITLE (main title)
# =====================================================================================
def fit_size(text, size, maxw, weight='Regular', tracking=0, floor=48, display=False):
    """Largest font size <= size at which text (with tracking) fits in maxw pixels."""
    while size > floor:
        f = font(size, weight, False, display)
        if f.getlength(text) + tracking * max(0, len(text) - 1) <= maxw:
            break
        size -= 6
    return size


def r_title(ctx, t):
    s = ctx.spec
    im = load_image(s['img']) if s.get('img') else None
    if im:
        fr, _ = ken_burns(im, t / ctx.dur, 1.08, 1.0)
        base = grade(fr, sat=0.4, dark=0.45).convert('RGBA')
    else:
        base = dark_bg()
    L = new_layer()
    fade = 1 - ease(prog(t, ctx.dur - 1.0, 1.0))
    p = ease_out(prog(t, 0.5, 1.6))
    trk = int(30 * (1 - p) + 18)
    draw_text(L, (W / 2, H / 2 - 20), s['title'], size=fit_size(s['title'], 190, W - 240, 'Black', 18, display=True), weight='Black', display=True,
              alpha=p * fade, anchor='mm', tracking=trk)
    draw_text(L, (W / 2, H / 2 + 110), s.get('sub', ''), size=34, weight='Medium', color=DIM,
              alpha=ease(prog(t, 1.6, 1.0)) * fade, anchor='mm', tracking=6)
    base.alpha_composite(L)
    credit(L, t, s.get('credit'), ctx)
    return base


# =====================================================================================
# STAT (big number)
# =====================================================================================
def r_stat(ctx, t):
    s = ctx.spec
    if s.get('img'):
        im = load_image(s['img'])
        fr, _ = ken_burns(im, t / ctx.dur, 1.1, 1.18)
        base = grade(fr, sat=0.45, dark=s.get('bg_dark', 0.4)).filter(ImageFilter.GaussianBlur(2.5)).convert('RGBA')  # keep the number readable
    else:
        base = dark_bg('grid')
    L = new_layer()
    fade = 1 - ease(prog(t, ctx.dur - 0.5, 0.5))
    items = s['items']
    n = len(items)
    for i, it in enumerate(items):
        t0 = ctx.T(it.get('at', 0.3 + i * 0.6))
        p = ease_out(prog(t, t0, it.get('count', 1.6)))
        x = W / 2 if n == 1 else W * (i + 1) / (n + 1)
        if s.get('layout') == 'rows':  # stacked checklist rows for long text values
            t0 = ctx.T(it.get('at', 0.3 + i * 0.6)); a = ease(prog(t, t0, 0.5)) * fade
            y = H / 2 - (n - 1) * 85 + i * 170
            label_box(L, (300, y - 50), '✓', size=48, accent=GREEN, alpha=a, weight='Bold')
            draw_text(L, (400, y - 30), it['value'], size=60, weight='Bold', alpha=a, anchor='lm')
            draw_text(L, (400, y + 30), it['label'].upper(), size=24, color=DIM, alpha=a, anchor='lm', tracking=4)
            continue
        val = it['value']
        if isinstance(val, (int, float)):
            v = val * p
            txt = it.get('fmt', '{:,.0f}').format(v)
        else:
            txt = val
        a = ease(prog(t, t0, 0.5)) * fade
        draw_text(L, (x, H / 2 - 30), txt, size=it.get('size', 150 if n == 1 else 120), weight='Bold',
                  color={'red': RED, 'amber': AMBER, 'white': INK, 'cyan': CYAN, 'green': GREEN, 'dim': DIM}[it.get('color', 'white')], alpha=a, anchor='mm', mono=it.get('mono', False))
        draw_text(L, (x, H / 2 + 80), it['label'].upper(), size=28, weight='Medium', color=DIM, alpha=a, anchor='mm', tracking=4)
    caption_chip(L, t, s, ctx)
    base.alpha_composite(L)
    credit(L, t, s.get('credit'), ctx)
    return base


# =====================================================================================
# QUOTE / RADIO CALL
# =====================================================================================
def r_quote(ctx, t):
    s = ctx.spec
    if s.get('img'):
        im = load_image(s['img'])
        fr, _ = ken_burns(im, t / ctx.dur, 1.15, 1.25)
        base = grade(fr, sat=0.45, dark=s.get('bg_dark', 0.4)).convert('RGBA')
    else:
        base = dark_bg()
    L = new_layer(); d = ImageDraw.Draw(L)
    fade = 1 - ease(prog(t, ctx.dur - 0.5, 0.5))
    lines = s['lines']
    y = H / 2 - len(lines) * 40 - (60 if s.get('radio') else 0)
    if s.get('radio'):
        # waveform
        n = 90; cx = W / 2
        amp_t = ctx.audio_env(t) if hasattr(ctx, 'audio_env') else 0.5
        for i in range(n):
            ph = i / n
            h = (math.sin(i * 0.7 + t * 9) * 0.5 + 0.5) * (math.sin(i * 0.13 + t * 3) * 0.5 + 0.6)
            h *= 90 * (0.25 + 0.75 * amp_t) * math.sin(math.pi * ph)
            x = cx - n * 9 + i * 18
            d.rectangle([x, 300 - h, x + 8, 300 + h], fill=rgba(RED if s.get('radio') == 'red' else CYAN, 0.8 * fade))
        draw_text(L, (W / 2, 190), s.get('who', ''), size=26, weight='Medium', color=DIM, alpha=fade, anchor='mm', mono=True, tracking=3)
        y = 470
    for i, ln in enumerate(lines):
        t0 = ctx.T(ln.get('at', 0.3 + i * 1.5))
        p = prog(t, t0, ln.get('type', max(0.6, len(ln['text']) * 0.045)))
        txt = typewriter(ln['text'], p)
        f = font(ln.get('size', 58), ln.get('weight', 'SemiBold'))
        for j, row in enumerate(wrap(d, ln['text'], f, 1500)):
            # reveal per row
            shown = txt[sum(len(r) + 1 for r in wrap(d, ln['text'], f, 1500)[:j]):][:len(row)]
            draw_text(L, (W / 2 - 750, y), shown, size=ln.get('size', 58), weight=ln.get('weight', 'SemiBold'),
                      color={'red': RED, 'white': INK, 'amber': AMBER, 'dim': DIM, 'cyan': CYAN, 'green': GREEN}[ln.get('color', 'white')], alpha=fade)
            y += ln.get('size', 58) * 1.3
        y += 24
    if s.get('attrib'):
        draw_text(L, (W / 2 - 750, y + 20), '— ' + s['attrib'], size=30, color=DIM,
                  alpha=ease(prog(t, ctx.T(s.get('attrib_at', 1.0)), 0.6)) * fade)
    caption_chip(L, t, s, ctx)
    base.alpha_composite(L)
    return base


# =====================================================================================
# CLOCK (big timestamp)
# =====================================================================================
def r_clock(ctx, t):
    s = ctx.spec
    if s.get('img'):
        im = load_image(s['img'])
        fr, _ = ken_burns(im, t / ctx.dur, 1.1, 1.2)
        base = grade(fr, sat=0.45, dark=s.get('bg_dark', 0.4)).convert('RGBA')
    else:
        base = dark_bg('grid')
    L = new_layer()
    fade = 1 - ease(prog(t, ctx.dur - 0.5, 0.5))
    a = ease(prog(t, 0.2, 0.6)) * fade
    # ticking seconds
    hh, mm, ss = s['time'].split(':') + ['00'] * (3 - len(s['time'].split(':')))
    sec = (int(ss) + int(t * s.get('speed', 1))) % 60 if s.get('tick') else int(ss)
    txt = f'{hh}:{mm}' + (f':{sec:02d}' if s.get('show_sec', True) else '')
    draw_text(L, (W / 2, H / 2 - 20), txt, size=230, weight='Bold', alpha=a, anchor='mm', mono=True,
              color=RED if s.get('red') else INK)
    draw_text(L, (W / 2, H / 2 + 130), s.get('label', '').upper(), size=30, weight='Medium', color=DIM, alpha=a,
              anchor='mm', tracking=6)
    base.alpha_composite(L)
    return base


# =====================================================================================
# MAP
# =====================================================================================
_land = None


def land():
    global _land
    if _land is None:
        d = json.load(open(project.asset('land.json')))
        _land = ([np.array(p, dtype=np.float64) for p in d['land']], [np.array(p, dtype=np.float64) for p in d['detail']],
                 [np.array(p, dtype=np.float64) for p in d.get('lakes', [])])
    return _land


class MapView:
    def __init__(self, lon, lat, span):
        self.lon, self.lat, self.span = lon, lat, span  # span = degrees of longitude across width
        self.kx = W / span
        self.ky = self.kx / math.cos(math.radians(lat))

    def __call__(self, lon, lat):
        return (W / 2 + (lon - self.lon) * self.kx, H / 2 - (lat - self.lat) * self.ky)

    def arr(self, a):
        x = W / 2 + (a[:, 0] - self.lon) * self.kx
        y = H / 2 - (a[:, 1] - self.lat) * self.ky
        return np.stack([x, y], 1)

    def bounds(self):
        hw = self.span / 2; hh = (H / self.ky) / 2
        return self.lon - hw, self.lon + hw, self.lat - hh, self.lat + hh


def interp_view(keys, t):
    """keys: list of (time, lon, lat, span). Interpolate in log-span for natural zooms."""
    if t <= keys[0][0]:
        return MapView(*keys[0][1:])
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t <= t1:
            e = ease_in_out_sine((t - t0) / max(t1 - t0, 1e-6))
            span = math.exp(lerp(math.log(a[2]), math.log(b[2]), e))
            return MapView(lerp(a[0], b[0], e), lerp(a[1], b[1], e), span)
    return MapView(*keys[-1][1:])


def draw_land(img, v, detail_level):
    polys, detail, lakes = land()
    lo0, lo1, la0, la1 = v.bounds()
    d = ImageDraw.Draw(img)
    use = list(polys)
    if v.span < 1.2:
        # replace coarse Natural Earth outlines of the detailed islands with the OSM ones
        boxes = [(p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()) for p in detail]
        def inside(p):
            return any(p[:, 0].min() >= b[0] - 0.02 and p[:, 0].max() <= b[1] + 0.02 and p[:, 1].min() >= b[2] - 0.02 and p[:, 1].max() <= b[3] + 0.02 for b in boxes)
        use = [p for p in use if not inside(p)] + detail
    shallow = new_layer(); ds = ImageDraw.Draw(shallow)
    drawn = []
    for p in use:
        if p[:, 0].max() < lo0 or p[:, 0].min() > lo1 or p[:, 1].max() < la0 or p[:, 1].min() > la1:
            continue
        q = v.arr(p)
        if len(q) > 4000:
            q = q[::max(1, len(q) // 4000)]
        pts = [tuple(x) for x in q]
        if len(pts) < 3:
            continue
        drawn.append(pts)
        ds.line(pts + [pts[0]], fill=(60, 110, 140, 60), width=26)
    shallow = shallow.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(shallow)
    for pts in drawn:
        d.polygon(pts, fill=LAND + (255,), outline=LAND_EDGE + (255,))
    for p in lakes:
        if p[:, 0].max() < lo0 or p[:, 0].min() > lo1 or p[:, 1].max() < la0 or p[:, 1].min() > la1:
            continue
        q = [tuple(x) for x in v.arr(p)]
        if len(q) >= 3:
            d.polygon(q, fill=SEA + (255,), outline=LAND_EDGE + (255,))


def r_map(ctx, t):
    s = ctx.spec
    keys = [(ctx.T(k[0]),) + tuple(k[1:]) for k in s['view']]
    v = interp_view(keys, t)
    img = Image.new('RGBA', (W, H), SEA + (255,))
    # faint graticule
    d = ImageDraw.Draw(img)
    lo0, lo1, la0, la1 = v.bounds()
    step = 1.0 if v.span > 4 else (0.1 if v.span > 0.6 else 0.01)
    pat = STYLE.get('bg', {}).get('map_grid', STYLE.get('bg', {}).get('pattern', 'grid'))  # grid | lines | none
    g = math.floor(lo0 / step) * step
    while g < lo1 and pat == 'grid':
        x, _ = v(g, 0); d.line([(x, 0), (x, H)], fill=(255, 255, 255, 10)); g += step
    g = math.floor(la0 / step) * step
    while g < la1 and pat in ('grid', 'lines'):
        _, y = v(0, g); d.line([(0, y), (W, y)], fill=(255, 255, 255, 10)); g += step
    draw_land(img, v, 0)
    L = new_layer()
    fadeall = 1 - ease(prog(t, ctx.dur - 0.4, 0.4))
    # zones (circles in km)
    for z in s.get('zones', []):
        t0 = ctx.T(z.get('at', 0)); a = ease(prog(t, t0, 0.8)) * fadeall
        if a <= 0: continue
        cx, cy = v(z['lon'], z['lat']); r = z['km'] / 111.0 * v.ky
        ImageDraw.Draw(L).ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgba(AMBER, 0.7 * a), width=2)
    # areas: filled polygons (search zones), dict(pts, color, at, until, label, fill=0.22)
    for ar in s.get('areas', []):
        t0 = ctx.T(ar.get('at', 0)); a = ease(prog(t, t0, 0.8)) * fadeall
        if 'until' in ar: a *= 1 - ease(prog(t, ctx.T(ar['until']), 0.5))
        if a <= 0: continue
        col = {'red': RED, 'cyan': CYAN, 'amber': AMBER, 'white': INK, 'dim': DIM, 'green': GREEN}[ar.get('color', 'amber')]
        P = [v(lo, la) for lo, la in ar['pts']]
        ImageDraw.Draw(L).polygon(P, fill=rgba(col, ar.get('fill', 0.22) * a), outline=rgba(col, 0.9 * a))
        if ar.get('label'):
            cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
            label_box(L, (cx + ar.get('lx', 0), cy + ar.get('ly', 0)), ar['label'], size=ar.get('size', 22), accent=col,
                      alpha=a, anchor=ar.get('anchor', 'm'), mono=True, weight='Medium')
    # routes
    for rt in s.get('routes', []):
        t0, t1 = ctx.T(rt.get('at', 0)), ctx.T(rt.get('until', ctx.dur * 0.8))
        p = ease_in_out_sine(prog(t, t0, max(t1 - t0, 0.01)))
        if p <= 0: continue
        pts = [v(lo, la) for lo, la in rt['pts']]
        col = {'red': RED, 'cyan': CYAN, 'amber': AMBER, 'white': INK, 'dim': DIM}[rt.get('color', 'cyan')]
        part = polyline_partial(pts, p)
        glow_line(L, part, col, rt.get('w', 4), fadeall * rt.get('alpha', 1), glow=not rt.get('dash'), dash=rt.get('dash'))
        if rt.get('ship') and p > 0:
            (x, y), ang = point_along(pts, p)
            ship_icon(L, x, y, ang, rt.get('ship_size', 16), col, fadeall)
        if rt.get('car') and p > 0:
            (x, y), ang = point_along(pts, p)
            car_icon(L, x, y, ang, rt.get('car_size', 18), col, fadeall)
        if rt.get('walk') and p > 0:
            (x, y), _ = point_along(pts, p)
            d0 = ImageDraw.Draw(L); r0 = rt.get('walk_size', 9)
            d0.ellipse([x - r0, y - r0, x + r0, y + r0], fill=rgba(INK, fadeall), outline=rgba(col, fadeall), width=3)
        if rt.get('plane') and p > 0:
            (x, y), ang = point_along(pts, p)
            plane_icon(L, x, y, ang, rt.get('plane_size', 22), col, fadeall)
        if rt.get('label') and p > 0.15:
            lx, ly = pts[min(len(pts) - 1, rt.get('label_at', len(pts) // 2))]
            label_box(L, (lx + rt.get('lx', 20), ly + rt.get('ly', -24)), rt['label'], size=24, accent=col,
                      alpha=ease(prog(t, t0 + 0.5, 0.5)) * fadeall, mono=True, weight='Medium')
    # markers
    for m in s.get('markers', []):
        t0 = ctx.T(m.get('at', 0)); a = ease(prog(t, t0, 0.5)) * fadeall
        if 'until' in m: a *= 1 - ease(prog(t, ctx.T(m['until']), 0.4))
        if a <= 0: continue
        x, y = v(m['lon'], m['lat'])
        col = {'red': RED, 'cyan': CYAN, 'amber': AMBER, 'white': INK}[m.get('color', 'red')]
        dd = ImageDraw.Draw(L)
        if m.get('pulse', True):
            ph = ((t - t0) % 1.6) / 1.6
            rr = 10 + 40 * ph
            dd.ellipse([x - rr, y - rr, x + rr, y + rr], outline=rgba(col, (1 - ph) * a), width=3)
        dd.ellipse([x - 8, y - 8, x + 8, y + 8], fill=rgba(col, a), outline=(0, 0, 0, int(200 * a)), width=2)
        if m.get('label'):
            side = m.get('side', 'r')
            label_box(L, (x + (22 if side == 'r' else -22), y - 22), m['label'], size=m.get('size', 26), accent=col,
                      alpha=a, anchor='l' if side == 'r' else 'r', mono=m.get('mono', False))
    # place labels
    for pl in s.get('places', []):
        t0 = ctx.T(pl[3] if len(pl) > 3 else 0); a = ease(prog(t, t0, 0.6)) * fadeall
        x, y = v(pl[0], pl[1])
        draw_text(L, (x, y), pl[2], size=pl[4] if len(pl) > 4 else 26, weight='Medium', color=DIM if not (len(pl) > 5) else INK,
                  alpha=a, anchor='mm', tracking=3 if len(pl[2]) < 20 and pl[2].isupper() else 0)
    # measurement lines
    for ms in s.get('measures', []):
        t0 = ctx.T(ms.get('at', 0)); p = ease_out(prog(t, t0, 0.8)); a = fadeall
        if p <= 0: continue
        a1, b1 = v(*ms['a']), v(*ms['b'])
        glow_line(L, polyline_partial([a1, b1], p), AMBER, 3, a, glow=False, dash=(14, 10))
        if p > 0.7:
            mx, my = (a1[0] + b1[0]) / 2, (a1[1] + b1[1]) / 2
            label_box(L, (mx + ms.get('lx', 16), my + ms.get('ly', -20)), ms['label'], size=24, accent=AMBER,
                      alpha=ease(prog(t, t0 + 0.6, 0.4)) * a, mono=True, weight='Medium')
    # clock readout (bottom-left)
    cl = s.get('clock')
    if cl:
        cur = None
        for k in cl:
            if t >= ctx.T(k[0]): cur = k[1]
        if cur:
            label_box(L, (70, H - 140), cur, size=44, accent=RED, alpha=fadeall * ease(prog(t, ctx.T(cl[0][0]), 0.4)), mono=True, weight='Bold')
    # scale bar + north
    km = s.get('scale_km')
    if km:
        x0, y0 = W - 340, H - 90
        px = km / 111.0 * v.ky
        dd = ImageDraw.Draw(L)
        dd.line([(x0, y0), (x0 + px, y0)], fill=rgba(INK, 0.8 * fadeall), width=3)
        dd.line([(x0, y0 - 8), (x0, y0 + 8)], fill=rgba(INK, 0.8 * fadeall), width=3)
        dd.line([(x0 + px, y0 - 8), (x0 + px, y0 + 8)], fill=rgba(INK, 0.8 * fadeall), width=3)
        draw_text(L, (x0 + px / 2, y0 - 26), f'{km:g} km' if km >= 1 else f'{int(km*1000)} m', size=20, color=INK, alpha=0.8 * fadeall, anchor='mm', mono=True)
    dd = ImageDraw.Draw(L)
    nx, ny = W - 80, 90
    dd.polygon([(nx, ny - 30), (nx - 12, ny + 10), (nx, ny), (nx + 12, ny + 10)], fill=rgba(INK, 0.7 * fadeall))
    draw_text(L, (nx, ny + 34), 'N', size=20, color=INK, alpha=0.7 * fadeall, anchor='mm', mono=True)
    caption_chip(L, t, s, ctx)
    credit(L, t, s.get('credit', 'Map data: © OpenStreetMap contributors, Natural Earth. Routes approximate.'), ctx)
    img.alpha_composite(L)
    return img


def car_icon(L, x, y, ang, size, col, a=1.0):
    """Top-view car pointing along ang: body, windscreen and rear window."""
    d = ImageDraw.Draw(L)
    k = size / 18
    def P(pts):
        ca, sa = math.cos(ang), math.sin(ang)
        return [(x + (px * ca - py * sa) * k, y + (px * sa + py * ca) * k) for px, py in pts]
    d.polygon(P([(20, -6), (22, 0), (20, 6), (16, 9), (-18, 9), (-21, 6), (-21, -6), (-18, -9), (16, -9)]),
              fill=rgba(INK, a), outline=rgba(col, a))
    d.polygon(P([(10, -7), (13, 0), (10, 7), (5, 6), (5, -6)]), fill=rgba(PANEL, a))
    d.polygon(P([(-12, -6), (-12, 6), (-16, 5), (-16, -5)]), fill=rgba(PANEL, a))


def ship_icon(L, x, y, ang, size, col, a=1.0):
    d = ImageDraw.Draw(L)
    pts = [(size * 1.6, 0), (size * 0.6, -size * 0.55), (-size, -size * 0.55), (-size, size * 0.55), (size * 0.6, size * 0.55)]
    ca, sa = math.cos(ang), math.sin(ang)
    P = [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]
    d.polygon(P, fill=rgba(INK, a), outline=rgba(col, a))


def plane_icon(L, x, y, ang, size, col, a=1.0):
    """Top-view jet silhouette pointing along ang."""
    d = ImageDraw.Draw(L)
    k = size / 22
    pts = [(24, 0), (14, -3), (2, -3), (-4, -20), (-9, -20), (-6, -3), (-16, -3), (-21, -9), (-24, -9), (-22, 0),
           (-24, 9), (-21, 9), (-16, 3), (-6, 3), (-9, 20), (-4, 20), (2, 3), (14, 3)]
    ca, sa = math.cos(ang), math.sin(ang)
    P = [(x + (px * ca - py * sa) * k, y + (px * sa + py * ca) * k) for px, py in pts]
    d.polygon(P, fill=rgba(INK, a), outline=rgba(col, a))
