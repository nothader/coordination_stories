#!/usr/bin/env python3
"""YouTube thumbnail (1280x720 JPEG, < 2 MB) in the true-crime outlier look:
one strong picture, a hard grade and vignette, 2-4 huge words with one word on a red block,
an optional red ring or arrow pointing at the subject, and a small mono chip.

  thumbnail.py spec.json out.jpg

spec = {
  "source": "path/to/video.mp4" or an image, "time": 846.0 (seconds, for a video),
  "crop": [x0, y0, x1, y1]          (source pixels; widened to 16:9 around its centre),
  "lines": ["HE LEFT", "*FIRST*"],  (*word* = red block behind it)
  "align": "left" | "right",  "valign": "top" | "bottom",
  "chip": "13 JAN 2012 · 21:45",
  "ring": [x, y, r]  and/or  "arrow": [x0, y0, x1, y1]   (output 1280x720 pixels),
  "dim": 0.55  (how dark the side with the text gets),
  "text_color": "white" | "yellow" | "cyan",  "glow": true   (soft coloured glow behind the words),
  "panels": [{"source": ..., "time": ..., "crop": [...]}, ...]   (2-3 faces side by side, split by thin bars;
            the main source becomes the first panel),
  "rec": true                         (bodycam / camcorder viewfinder: corner brackets, REC dot, battery),
  "photos": [{"source": ..., "crop": [...], "xy": [x, y], "w": 360, "angle": -6, "pin": true}]
            (evidence-photo insets: white border, drop shadow, red pin),
  "shade": false                      (skip the dark text-side gradient, e.g. for split faces with no words)
}
What wins in doc channels (research/trends_*.md): one or two big clear faces, a red arrow or ring on the one
detail, 0-5 words, REC frames for bodycam/interrogation cases, pinned photos for cold cases.
"""
import json, os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1280, 720
RED, INK = (235, 36, 28), (255, 255, 255)
FONT_DIRS = ['/usr/share/fonts', os.path.expanduser('~/Library/Fonts'), '/Library/Fonts',
             os.path.join(os.path.dirname(__file__), '..', 'fonts')]


def find_font(names):
    for d in FONT_DIRS:
        for root, _, files in os.walk(d):
            for n in names:
                if n in files:
                    return os.path.join(root, n)
    return None


BLACK = find_font(['Inter-Black.otf', 'Inter-Black.ttf', 'Inter-ExtraBold.otf', 'Inter-Bold.otf'])
MONO = find_font(['JetBrainsMono-Bold.ttf', 'JetBrainsMono-Regular.ttf'])


def load_source(spec):
    src = spec['source']
    if src.lower().endswith(('.mp4', '.mov', '.mkv', '.webm')):
        tmp = tempfile.mktemp(suffix='.png')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(spec.get('time', 0)), '-i', src,
                        '-frames:v', '1', tmp], check=True)
        im = Image.open(tmp).convert('RGB'); os.remove(tmp); return im
    return Image.open(src).convert('RGB')


def crop169(im, box):
    x0, y0, x1, y1 = box or (0, 0, im.width, im.height)
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    if w / h > 16 / 9: h = w * 9 / 16
    else: w = h * 16 / 9
    w, h = min(w, im.width), min(h, im.height)
    x0 = min(max(cx - w / 2, 0), im.width - w); y0 = min(max(cy - h / 2, 0), im.height - h)
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.LANCZOS)


def panels(spec):
    """Main picture, or 2-3 sources side by side (faces), each cropped to its own tall slot."""
    ps = spec.get('panels')
    if not ps:
        return crop169(load_source(spec), spec.get('crop'))
    srcs = [dict(source=spec['source'], time=spec.get('time', 0), crop=spec.get('crop'))] + ps
    n = len(srcs); pw = W // n; out = Image.new('RGB', (W, H), (0, 0, 0))
    for i, p in enumerate(srcs):
        im = load_source(p); x0, y0, x1, y1 = p.get('crop') or (0, 0, im.width, im.height)
        cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        ar = pw / H
        if w / h > ar: w = h * ar
        else: h = w / ar
        w, h = min(w, im.width), min(h, im.height)
        bx = min(max(cx - w / 2, 0), im.width - w); by = min(max(cy - h / 2, 0), im.height - h)
        out.paste(im.crop((int(bx), int(by), int(bx + w), int(by + h))).resize((pw, H), Image.LANCZOS), (i * pw, 0))
    d = ImageDraw.Draw(out)
    for i in range(1, n):
        d.rectangle((i * pw - 4, 0, i * pw + 4, H), fill=(10, 10, 12))
    return out


def rec_frame(im):
    d = ImageDraw.Draw(im); m, L, wd = 34, 90, 7
    for (x, y, sx, sy) in ((m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)):
        d.line((x, y, x + sx * L, y), fill=INK, width=wd); d.line((x, y, x, y + sy * L), fill=INK, width=wd)
    f = ImageFont.truetype(MONO, 40)
    d.ellipse((m + 40, m + 34, m + 72, m + 66), fill=(230, 30, 30)); d.text((m + 86, m + 26), 'REC', font=f, fill=INK)
    bx, by = W - m - 150, m + 32
    d.rectangle((bx, by, bx + 100, by + 40), outline=INK, width=5); d.rectangle((bx + 100, by + 11, bx + 110, by + 29), fill=INK)
    for k in range(3):
        d.rectangle((bx + 10 + k * 29, by + 9, bx + 32 + k * 29, by + 31), fill=INK)


def evidence_photos(im, spec):
    import math
    for p in spec.get('photos', []):
        src = load_source(p); x0, y0, x1, y1 = p.get('crop') or (0, 0, src.width, src.height)
        ph = src.crop((int(x0), int(y0), int(x1), int(y1)))
        w = int(p.get('w', 360)); h = int(w * ph.height / ph.width)
        ph = ImageEnhance.Contrast(ph.resize((w, h), Image.LANCZOS)).enhance(1.15)
        b = 14; card = Image.new('RGBA', (w + 2 * b, h + 2 * b + 26), (245, 242, 235, 255)); card.paste(ph, (b, b))
        card = card.rotate(p.get('angle', -5), expand=True, resample=Image.BICUBIC)
        sh = Image.new('RGBA', card.size, (0, 0, 0, 0)); sh.putalpha(card.split()[3].point(lambda a: int(a * 0.6)))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        x, y = p.get('xy', (W - card.width - 50, 70))
        im.paste(sh, (int(x) + 10, int(y) + 14), sh); im.paste(card, (int(x), int(y)), card)
        if p.get('pin', True):
            d = ImageDraw.Draw(im); px, py = int(x + card.width / 2), int(y + 18)
            d.ellipse((px - 15, py - 15, px + 15, py + 15), fill=(200, 25, 25), outline=(90, 0, 0), width=3)
            d.ellipse((px - 6, py - 9, px + 1, py - 2), fill=(255, 150, 150))


def grade(im, spec):
    im = ImageEnhance.Contrast(im).enhance(1.25)
    im = ImageEnhance.Color(im).enhance(1.15)
    im = im.filter(ImageFilter.UnsharpMask(2, 80, 2))
    # vignette + darken the text side so white type reads at phone size
    mask = Image.new('L', (W, H), 0); d = ImageDraw.Draw(mask)
    for i in range(60):
        d.rectangle((i * 6, i * 4, W - i * 6, H - i * 4), fill=int(255 * min(1, i / 40)))
    mask = mask.filter(ImageFilter.GaussianBlur(60))
    dark = ImageEnhance.Brightness(im).enhance(0.35)
    im = Image.composite(im, dark, mask)
    grad = Image.new('L', (W, H)); g = ImageDraw.Draw(grad)
    left = spec.get('align', 'left') == 'left'; top = spec.get('valign', 'top') == 'top'
    dim = spec.get('dim', 0.55)
    for x in range(W):
        t = (1 - x / W) if left else x / W
        for_y = 1.0
        g.line((x, 0, x, H), fill=int(255 * dim * max(0, t - 0.25) / 0.75 * for_y))
    vg = Image.new('L', (W, H)); v = ImageDraw.Draw(vg)
    for y in range(H):
        t = (1 - y / H) if top else y / H
        v.line((0, y, W, y), fill=int(255 * dim * max(0, t - 0.35) / 0.65))
    from PIL import ImageChops
    shade = ImageChops.lighter(grad, vg)
    if spec.get('shade') is False:
        return im
    return Image.composite(Image.new('RGB', (W, H), (6, 8, 11)), im, shade)


def draw_text(im, spec):
    d = ImageDraw.Draw(im)
    lines = spec.get('lines') or []
    if not lines and not spec.get('chip'):
        return
    left = spec.get('align', 'left') == 'left'; top = spec.get('valign', 'top') == 'top'
    margin = 56; maxw = W * spec.get('text_width', 0.46)
    size = spec.get('max_size', 150)
    def width(line, f):
        return d.textlength(line.replace('*', ''), font=f) + (36 if '*' in line else 0)
    while size > 60:
        f = ImageFont.truetype(BLACK, size)
        if all(width(l, f) <= maxw for l in lines): break
        size -= 4
    f = ImageFont.truetype(BLACK, size); lh = int(size * 1.02)
    block_h = lh * len(lines)
    y = margin + 40 if top else H - margin - block_h
    for line in lines:
        w = width(line, f); x = margin if left else W - margin - w
        for part in re.split(r'(\*[^*]+\*)', line):
            if not part: continue
            hl = part.startswith('*'); txt = part.strip('*')
            tw = d.textlength(txt, font=f)
            asc, desc = f.getmetrics()
            if hl:
                d.rectangle((x, y + size * 0.12, x + tw + 36, y + size * 1.0), fill=RED); x += 18
            # glow (optional), hard drop shadow, then the type
            col = dict(white=INK, yellow=(255, 214, 10), cyan=(80, 235, 255))[spec.get('text_color', 'white')] if not hl else INK
            if spec.get('glow') and not hl:
                gl = Image.new('L', (W, H), 0); ImageDraw.Draw(gl).text((x, y), txt, font=f, fill=255)
                gl = gl.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14))
                im.paste(Image.new('RGB', (W, H), tuple(int(c * 0.55) for c in col)), (0, 0), gl.point(lambda a: int(a * 0.9)))
                d = ImageDraw.Draw(im)
            for k in range(1, 4):
                d.text((x + 2 + k, y + 3 + k), txt, font=f, fill=(0, 0, 0))
            d.text((x, y), txt, font=f, fill=col)
            x += tw + (18 if hl else 0)
        y += lh
    if spec.get('chip'):
        cf = ImageFont.truetype(MONO, 30); t = spec['chip']; tw = d.textlength(t, font=cf)
        cx = margin if left else W - margin - tw - 28
        cy = (y + 14) if top else (H - margin - block_h - 62)
        d.rectangle((cx, cy, cx + tw + 28, cy + 46), fill=(8, 10, 13)); d.rectangle((cx, cy, cx + 6, cy + 46), fill=RED)
        d.text((cx + 18, cy + 6), t, font=cf, fill=INK)


def draw_marks(im, spec):
    d = ImageDraw.Draw(im)
    if spec.get('ring'):
        x, y, r = spec['ring']
        for k in range(10): d.ellipse((x - r - k, y - r - k, x + r + k, y + r + k), outline=RED)
    if spec.get('arrow'):
        x0, y0, x1, y1 = spec['arrow']
        d.line((x0, y0, x1, y1), fill=RED, width=16)
        import math
        a = math.atan2(y1 - y0, x1 - x0); L = 54
        pts = [(x1 + 10 * math.cos(a), y1 + 10 * math.sin(a)),
               (x1 - L * math.cos(a - 0.5), y1 - L * math.sin(a - 0.5)),
               (x1 - L * math.cos(a + 0.5), y1 - L * math.sin(a + 0.5))]
        d.polygon(pts, fill=RED)


def make(spec, out):
    im = panels(spec)
    im = grade(im, spec)
    evidence_photos(im, spec)
    if spec.get('rec'):
        rec_frame(im)
    draw_marks(im, spec)
    draw_text(im, spec)
    q = 92
    while True:
        im.save(out, 'JPEG', quality=q, optimize=True, progressive=True)
        if os.path.getsize(out) < 1_900_000 or q < 60: break
        q -= 6
    return out


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    print(make(spec, sys.argv[2]))
