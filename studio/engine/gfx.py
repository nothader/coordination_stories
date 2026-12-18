"""Drawing primitives for the documentary renderer (PIL based, 1920x1080)."""
import math, json, os, random, re
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 24
SS = 2  # supersampling for vector layers is too slow per frame; we use 1 and rely on blur for AA

from project import P as ROOT, STYLE, STUDIO

# ---- palette (dark investigative look) -------------------------------------------------
_PAL = STYLE.get('palette', {})
BG, PANEL, INK, DIM, FAINT = (tuple(_PAL[k]) for k in ('BG', 'PANEL', 'INK', 'DIM', 'FAINT'))
RED, AMBER, CYAN, GREEN = (tuple(_PAL[k]) for k in ('RED', 'AMBER', 'CYAN', 'GREEN'))
SEA, LAND, LAND_EDGE = (tuple(_PAL[k]) for k in ('SEA', 'LAND', 'LAND_EDGE'))

FONT_ROOTS = [os.path.join(STUDIO, 'fonts'), '/usr/share/fonts', os.path.expanduser('~/Library/Fonts'), '/Library/Fonts']


def _find(prefix):
    for r in FONT_ROOTS:
        for root, _, files in os.walk(r):
            for f in files:
                if f.startswith(prefix) and f.endswith(('.ttf', '.otf')):
                    yield os.path.join(root, f)


_FONTS = STYLE.get('fonts', {})
_HEAVY = {'Black': ['Black', 'ExtraBold', 'Bold'], 'ExtraBold': ['ExtraBold', 'Bold'], 'SemiBold': ['SemiBold', 'Bold'],
          'Medium': ['Medium', 'Regular'], 'Light': ['Light', 'Regular']}


def _pick(cands, weight):
    """Exact weight, then the nearest heavier/lighter one the family has, then Regular (files like DejaVuSerif.ttf)."""
    for w in _HEAVY.get(weight, [weight]) + ['Regular']:
        hit = [c for c in cands if re.search(rf'[-_]{w}\.(ttf|otf)$', os.path.basename(c))]
        if hit:
            return hit[0]
    plain = [c for c in cands if not re.search(r'(Bold|Italic|Oblique|Light|Medium|Black|Thin)', os.path.basename(c))]
    return (plain or cands)[0]


def _family(prefix, exclude=('Italic', 'Oblique')):
    return sorted(c for c in _find(prefix) if not any(x in os.path.basename(c) for x in exclude))


def _find_mono():
    return _find(_FONTS.get('mono', 'JetBrainsMono'))


@lru_cache(None)
def font(size, weight='Regular', mono=False, display=False):
    """Sans (body/labels), mono (chips, data) and display (titles) families come from the style's 'fonts'.
    A family missing on this machine falls back to Inter / JetBrains Mono."""
    if mono:
        cands = _family(_FONTS.get('mono', 'JetBrainsMono')) or _family('JetBrainsMono')
    elif display and _FONTS.get('display') and _family(_FONTS['display']):
        cands = _family(_FONTS['display'])
    else:
        pre = _FONTS.get('sans', 'Inter-')
        cands = _family(pre, ('Italic', 'Oblique') + (('Display',) if pre == 'Inter-' else ()))
        if not cands:
            cands = _family('Inter-', ('Italic', 'Oblique', 'Display'))
    return ImageFont.truetype(_pick(cands, weight), size)


# ---- easing --------------------------------------------------------------------------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):  # smoothstep-ish cubic in-out
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out_sine(x):
    x = clamp(x)
    return -(math.cos(math.pi * x) - 1) / 2


def lerp(a, b, t):
    return a + (b - a) * t


def prog(t, start, dur):
    """0..1 progress of an animation that starts at `start` and lasts `dur` seconds."""
    if dur <= 0:
        return 1.0 if t >= start else 0.0
    return clamp((t - start) / dur)


def rgba(c, a):
    return (c[0], c[1], c[2], int(clamp(a) * 255))


# ---- post effects --------------------------------------------------------------------
_rng = np.random.default_rng(7)
_GRAIN = [(_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)) for _ in range(12)]


@lru_cache(None)
def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    v = 1 - STYLE.get('vignette', 0.42) * np.clip(d - 0.45, 0, 1) ** 1.6
    return v[..., None]


def finish(img, frame_idx, grain=STYLE.get('grain', 5.0)):
    """Vignette + film grain. Returns RGB uint8 numpy array."""
    a = np.asarray(img.convert('RGB'), dtype=np.float32)
    a *= vignette()
    g = _GRAIN[frame_idx % len(_GRAIN)]
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]
    a += g * grain
    return np.clip(a, 0, 255).astype(np.uint8)


# ---- text helpers --------------------------------------------------------------------
def text_size(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0], b[3] - b[1]


def wrap(d, s, f, maxw):
    words, lines, cur = s.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if text_size(d, t, f)[0] > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def draw_text(layer, xy, s, size=40, weight='Regular', color=INK, alpha=1.0, anchor='la', mono=False,
              tracking=0, shadow=True, display=False):
    d = ImageDraw.Draw(layer)
    f = font(size, weight, mono, display)
    if tracking:
        # manual letter spacing
        x, y = xy
        tw = sum(text_size(d, ch, f)[0] + tracking for ch in s) - tracking
        if anchor[0] == 'm':
            x -= tw / 2
        elif anchor[0] == 'r':
            x -= tw
        va = anchor[1]
        if va in 'tb':  # glyph-level anchors: place the whole string once, then draw each char on one baseline
            bb = d.textbbox((0, 0), s, font=f, anchor='la')
            y -= bb[1] if va == 't' else bb[3]
            va = 'a'
        for ch in s:
            if shadow:
                d.text((x + 2, y + 2), ch, font=f, fill=(0, 0, 0, int(160 * alpha)), anchor='l' + va)
            d.text((x, y), ch, font=f, fill=rgba(color, alpha), anchor='l' + va)
            x += text_size(d, ch, f)[0] + tracking
        return
    if shadow:
        d.text((xy[0] + 2, xy[1] + 2), s, font=f, fill=(0, 0, 0, int(170 * alpha)), anchor=anchor)
    d.text(xy, s, font=f, fill=rgba(color, alpha), anchor=anchor)


def typewriter(s, p):
    n = int(round(len(s) * clamp(p)))
    return s[:n]


# ---- vector helpers ------------------------------------------------------------------
def polyline_partial(pts, p):
    """Return the leading fraction p (by length) of a polyline."""
    if p <= 0 or len(pts) < 2:
        return pts[:1]
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum(seg) or 1
    target, acc, out = total * clamp(p), 0, [pts[0]]
    for i, L in enumerate(seg):
        if acc + L >= target:
            r = (target - acc) / (L or 1)
            out.append((lerp(pts[i][0], pts[i + 1][0], r), lerp(pts[i][1], pts[i + 1][1], r)))
            return out
        acc += L
        out.append(pts[i + 1])
    return out


def point_along(pts, p):
    part = polyline_partial(pts, p)
    a = part[-2] if len(part) > 1 else pts[0]
    b = part[-1]
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    return b, ang


def glow_line(layer, pts, color, width=4, alpha=1.0, glow=True, dash=None):
    if len(pts) < 2:
        return
    d = ImageDraw.Draw(layer)
    if dash:
        # dashed polyline
        on, off = dash
        segs, acc, draw_on = [], 0, True
        cur = [pts[0]]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            L = math.dist(a, b)
            pos = 0
            while pos < L:
                rem = (on if draw_on else off) - acc
                step = min(rem, L - pos)
                pos += step; acc += step
                pt = (lerp(a[0], b[0], pos / L), lerp(a[1], b[1], pos / L)) if L else b
                if draw_on:
                    cur.append(pt)
                if acc >= (on if draw_on else off) - 1e-6:
                    if draw_on and len(cur) > 1:
                        segs.append(cur)
                    draw_on = not draw_on; acc = 0; cur = [pt]
        if draw_on and len(cur) > 1:
            segs.append(cur)
        for s in segs:
            d.line(s, fill=rgba(color, alpha), width=width)
        return
    if glow:
        d.line(pts, fill=rgba(color, 0.18 * alpha), width=width * 5, joint='curve')
        d.line(pts, fill=rgba(color, 0.35 * alpha), width=width * 2, joint='curve')
    d.line(pts, fill=rgba(color, alpha), width=width, joint='curve')


def circle_mark(layer, c, r, color=RED, p=1.0, width=5, alpha=1.0):
    """Hand-drawn style circle that draws on with progress p."""
    if p <= 0:
        return
    d = ImageDraw.Draw(layer)
    start = -100
    end = start + 380 * clamp(p)
    box = [c[0] - r, c[1] - r * 0.92, c[0] + r, c[1] + r * 0.92]
    d.arc([box[0] - 4, box[1] - 4, box[2] + 4, box[3] + 4], start, end, fill=rgba(color, 0.25 * alpha), width=width * 3)
    d.arc(box, start, end, fill=rgba(color, alpha), width=width)


def arrow(layer, a, b, color=RED, p=1.0, width=6, alpha=1.0, head=26):
    if p <= 0:
        return
    bx, by = lerp(a[0], b[0], ease_out(p)), lerp(a[1], b[1], ease_out(p))
    d = ImageDraw.Draw(layer)
    d.line([a, (bx, by)], fill=rgba(color, alpha), width=width)
    ang = math.atan2(by - a[1], bx - a[0])
    pts = [(bx, by),
           (bx - head * math.cos(ang - 0.45), by - head * math.sin(ang - 0.45)),
           (bx - head * math.cos(ang + 0.45), by - head * math.sin(ang + 0.45))]
    d.polygon(pts, fill=rgba(color, alpha))


def label_box(layer, xy, s, size=30, color=INK, bg=(0, 0, 0), accent=RED, alpha=1.0, anchor='l', mono=False,
              weight='SemiBold', pad=14):
    """Annotation label: dark box with accent bar."""
    if alpha <= 0:
        return
    d = ImageDraw.Draw(layer)
    f = font(size, weight, mono)
    tw, th = text_size(d, s, f)
    x, y = xy
    if anchor == 'r':
        x -= tw + pad * 2 + 6
    elif anchor == 'm':
        x -= (tw + pad * 2 + 6) / 2
    h = size + pad * 1.4
    d.rectangle([x, y, x + tw + pad * 2 + 6, y + h], fill=rgba(bg, 0.78 * alpha))
    d.rectangle([x, y, x + 6, y + h], fill=rgba(accent, alpha))
    d.text((x + 6 + pad, y + h / 2), s, font=f, fill=rgba(color, alpha), anchor='lm')


def rect_mark(layer, box, color=AMBER, p=1.0, width=4, alpha=1.0):
    """Corner-bracket highlight box."""
    if p <= 0:
        return
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    L = min(x1 - x0, y1 - y0) * 0.25 * ease_out(p)
    c = rgba(color, alpha)
    for (cx, cy, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(cx, cy), (cx + sx * L, cy)], fill=c, width=width)
        d.line([(cx, cy), (cx, cy + sy * L)], fill=c, width=width)
    if p >= 1:
        d.rectangle(box, outline=rgba(color, 0.25 * alpha), width=1)


def blur_layer(layer, r):
    return layer.filter(ImageFilter.GaussianBlur(r))


def paste_alpha(base, layer):
    base.alpha_composite(layer)
    return base


def new_layer():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))


# ---- image loading & ken burns -------------------------------------------------------
@lru_cache(maxsize=6)
def load_image(path):
    im = Image.open(path).convert('RGB')
    # ensure enough resolution to cover a 1920x1080 frame at moderate zoom
    sc = max(W * 1.25 / im.width, H * 1.25 / im.height)
    if sc > 1:
        im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    return im


def cover_view(im, cx, cy, zoom):
    """Crop rectangle (in image px) for a view centred at normalized (cx,cy) at zoom>=1 (1 = cover)."""
    iw, ih = im.size
    base = min(iw / W, ih / H)  # image px per frame px at zoom 1 (cover)
    vw, vh = W * base / zoom, H * base / zoom
    x0 = clamp(cx * iw - vw / 2, 0, iw - vw)
    y0 = clamp(cy * ih - vh / 2, 0, ih - vh)
    return (x0, y0, x0 + vw, y0 + vh)


def ken_burns(im, p, z0=1.0, z1=1.12, c0=(0.5, 0.5), c1=(0.5, 0.5)):
    e = ease_in_out_sine(p)
    z = lerp(z0, z1, e)
    cx, cy = lerp(c0[0], c1[0], e), lerp(c0[1], c1[1], e)
    box = cover_view(im, cx, cy, z)
    frame = im.resize((W, H), Image.BILINEAR, box=box)
    return frame, box


def img_to_frame(box, nx, ny, im):
    """Map a normalized image coordinate to frame pixels given the crop box."""
    iw, ih = im.size
    x = (nx * iw - box[0]) / (box[2] - box[0]) * W
    y = (ny * ih - box[1]) / (box[3] - box[1]) * H
    return x, y


def grade(img, sat=0.85, contrast=None, tint=None, dark=0.92):
    contrast = STYLE.get('photo', {}).get('contrast', 1.06) if contrast is None else contrast
    tint = STYLE.get('photo', {}).get('tint', (0.98, 1.0, 1.04)) if tint is None else tint
    a = np.asarray(img, dtype=np.float32) / 255
    g = a.mean(axis=2, keepdims=True)
    a = g + (a - g) * sat
    a = (a - 0.5) * contrast + 0.5
    a *= np.array(tint, dtype=np.float32) * dark
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
