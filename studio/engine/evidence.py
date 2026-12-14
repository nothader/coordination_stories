"""Investigation illustrations (vector, generated per frame).

Scene types (vis=...):
  board      evidence board: cards that appear one by one under a running question; the newest card glows
  handshake  satellite link schematic: ground station, satellite, aircraft; pulses travel the loop and a
             log panel fills with timed entries (time, text, colour)
  sonar      deep-sea search cross-section: ship, a tow cable kilometres long, a towfish flying over a rugged
             seabed, a sonar fan and a scrolling side-scan strip
Everything here is schematic, not to scale; scenes say so on screen where it matters.
"""
import math, random
from PIL import ImageDraw, ImageFilter
from gfx import *
from aviation import _base, _fade, _heading, _note

COL = {'red': RED, 'amber': AMBER, 'cyan': CYAN, 'green': GREEN, 'white': INK, 'dim': DIM}


# =========================================================================================
# EVIDENCE BOARD
# =========================================================================================
def r_board(ctx, t):
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'The evidence'), s.get('title'), a)
    q = s.get('question')
    if q:
        label_box(L, (W - 110, 118), q, size=30, accent=RED, alpha=a, anchor='r', mono=True, weight='Bold')
    items = s['items']
    cols = s.get('cols', 2 if len(items) > 3 else len(items))
    rows = math.ceil(len(items) / cols)
    x0, y0, gap = 110, 270, 36
    cw = (W - 2 * x0 - gap * (cols - 1)) / cols
    ch = min(250, (H - y0 - 110 - gap * (rows - 1)) / rows)
    shown = [ctx.T(it.get('at', 0.3 + i * 0.8)) for i, it in enumerate(items)]
    newest = max([i for i, t0 in enumerate(shown) if t >= t0], default=-1)
    for i, it in enumerate(items):
        t0 = shown[i]; ca = ease(prog(t, t0, 0.5)) * a
        if ca <= 0:
            continue
        cx = x0 + (i % cols) * (cw + gap); cy = y0 + (i // cols) * (ch + gap) + 24 * (1 - ease_out(prog(t, t0, 0.6)))
        col = COL[it.get('color', 'amber')]
        hot = i == newest and s.get('glow_newest', True)
        dim = 0.55 if (s.get('focus') is not None and i != s['focus']) else 1.0
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=rgba(PANEL, 0.92 * ca), outline=rgba(col if hot else FAINT, ca * dim), width=3 if hot else 2)
        d.rectangle([cx, cy, cx + 8, cy + ch], fill=rgba(col, ca * dim))
        draw_text(L, (cx + 34, cy + 30), it.get('tag', f'EXHIBIT {i + 1}').upper(), size=24, weight='Bold', color=col,
                  alpha=ca * dim, mono=True, tracking=4)
        f = font(it.get('size', 34), 'SemiBold')
        for j, row in enumerate(wrap(d, it['text'], f, cw - 70)[:3]):
            draw_text(L, (cx + 34, cy + 78 + j * (it.get('size', 34) + 10)), row, size=it.get('size', 34), weight='SemiBold',
                      alpha=ca * dim)
        if it.get('note'):
            draw_text(L, (cx + 34, cy + ch - 26), it['note'], size=20, color=DIM, alpha=ca * dim, mono=True, anchor='ls')
        if it.get('stamp') and t >= ctx.T(it['stamp_at']):
            sa = ease(prog(t, ctx.T(it['stamp_at']), 0.3)) * ca
            sz = 34
            sx, sy = cx + cw - 40, cy + 40
            tw = font(sz, 'Bold', True).getlength(it['stamp']) + 30
            d.rectangle([sx - tw, sy - 26, sx, sy + 26], outline=rgba(COL[it.get('stamp_color', 'red')], sa), width=4)
            draw_text(L, (sx - tw / 2, sy), it['stamp'], size=sz, weight='Bold', color=COL[it.get('stamp_color', 'red')],
                      alpha=sa, anchor='mm', mono=True)
    _note(L, s.get('note'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# SATELLITE HANDSHAKE
# =========================================================================================
def _sat_icon(d, x, y, a, col):
    d.rectangle([x - 26, y - 20, x + 26, y + 20], fill=rgba(INK, a), outline=rgba(col, a), width=2)
    for sgn in (-1, 1):
        x1 = x + sgn * 34; x2 = x + sgn * 150
        d.rectangle([min(x1, x2), y - 16, max(x1, x2), y + 16], fill=rgba(CYAN, 0.35 * a), outline=rgba(CYAN, 0.9 * a), width=2)
        for k in range(1, 5):
            xx = x1 + (x2 - x1) * k / 5
            d.line([(xx, y - 16), (xx, y + 16)], fill=rgba(CYAN, 0.6 * a), width=1)
    d.line([(x, y + 20), (x, y + 44)], fill=rgba(INK, a), width=3)
    d.ellipse([x - 14, y + 38, x + 14, y + 52], outline=rgba(INK, a), width=3)


def _dish(d, x, y, a):
    d.polygon([(x - 50, y), (x + 50, y), (x + 20, y + 30), (x - 20, y + 30)], fill=rgba(PANEL, a), outline=rgba(INK, a))
    d.pieslice([x - 60, y - 70, x + 60, y + 20], 200, 340, fill=rgba(INK, 0.9 * a))
    d.line([(x, y - 30), (x + 30, y - 80)], fill=rgba(INK, a), width=3)


def _jet_side(d, x, y, a, col, k=1.0):
    P = [(-80, 0), (70, -6), (92, 0), (70, 8), (-70, 10), (-90, -2)]
    d.polygon([(x + px * k, y + py * k) for px, py in P], fill=rgba(INK, a), outline=rgba(col, a))
    d.polygon([(x - 10 * k, y + 2 * k), (x + 30 * k, y + 2 * k), (x - 30 * k, y + 34 * k)], fill=rgba(DIM, a))
    d.polygon([(x - 66 * k, y - 2 * k), (x - 82 * k, y - 34 * k), (x - 92 * k, y - 34 * k), (x - 84 * k, y)], fill=rgba(DIM, a))


def r_handshake(ctx, t):
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'The handshake'), s.get('title'), a)
    G = (330, 900); S = (900, 330); P = (1150, 760)
    # earth curve
    d.arc([-600, 820, W + 600, 2600], 200, 340, fill=rgba(CYAN, 0.4 * a), width=3)
    _dish(d, G[0], G[1] - 10, a)
    draw_text(L, (G[0], G[1] + 60), s.get('ground', 'GROUND STATION · PERTH'), size=22, color=DIM, alpha=a, anchor='mm', mono=True)
    _sat_icon(d, S[0], S[1], a, CYAN)
    draw_text(L, (S[0], S[1] - 60), s.get('sat', 'INMARSAT-3 F1 · 35,800 KM UP'), size=22, color=DIM, alpha=a, anchor='mm', mono=True)
    pa = a * ease(prog(t, ctx.T(s.get('plane_at', 0.3)), 0.6))
    _jet_side(d, P[0], P[1], pa, CYAN)
    draw_text(L, (P[0], P[1] + 70), s.get('plane', 'MH370 · SATELLITE DATA UNIT'), size=22, color=DIM, alpha=pa, anchor='mm', mono=True)
    # link lines
    for A, B in ((G, S), (S, P)):
        glow_line(L, [A, B], FAINT, 2, a, glow=False, dash=(10, 10))
    # pulses: list of (at, kind) kind in ping / logon / call
    for pz in s.get('pulses', []):
        t0 = ctx.T(pz[0]); kind = pz[1] if len(pz) > 1 else 'ping'
        dur = 2.4
        p = prog(t, t0, dur)
        if p <= 0 or p >= 1:
            continue
        col = {'ping': CYAN, 'logon': AMBER, 'call': RED}[kind]
        if kind == 'logon':
            path = [P, S, G]
        else:
            path = [G, S, P, S, G] if kind == 'ping' else [G, S, P]
        (x, y), _ = point_along(path, p)
        for k in range(4):
            r = 10 + k * 7
            d.ellipse([x - r, y - r, x + r, y + r], outline=rgba(col, a * (1 - k / 4)), width=3)
    # readouts
    for i, ro in enumerate(s.get('readouts', [])):
        ra = a * ease(prog(t, ctx.T(ro['at']), 0.5))
        label_box(L, (1260, 380 + i * 90), ro['text'], size=26, accent=COL[ro.get('color', 'cyan')], alpha=ra, mono=True)
    # log panel
    log = s.get('log', [])
    if log:
        lx, ly = 110, 250
        shown = [e for e in log if t >= ctx.T(e[2])]
        if shown:
            d.rectangle([lx - 20, ly - 20, lx + 560, ly + 30 + 46 * len(log)], fill=rgba((0, 0, 0), 0.55 * a))
            draw_text(L, (lx, ly), s.get('log_head', 'SATELLITE LOG · MYT'), size=20, color=DIM, alpha=a, mono=True, tracking=3)
        for i, e in enumerate(log):
            ea = a * ease(prog(t, ctx.T(e[2]), 0.4))
            if ea <= 0:
                continue
            col = COL[e[3] if len(e) > 3 else 'white']
            draw_text(L, (lx, ly + 44 + 46 * i), e[0], size=28, weight='Bold', color=col, alpha=ea, mono=True)
            draw_text(L, (lx + 150, ly + 44 + 46 * i), e[1], size=26, color=INK, alpha=ea)
    _note(L, s.get('note', 'Schematic · not to scale'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# SONAR SEARCH CROSS-SECTION
# =========================================================================================
def _seabed(seed, n=200):
    rnd = random.Random(seed)
    ys = []; y = 0.0; v = 0.0
    for i in range(n):
        v = v * 0.86 + rnd.uniform(-1, 1) * 0.6
        y += v
        y *= 0.97
        ys.append(y)
    peaks = [(rnd.uniform(0.1, 0.9), rnd.uniform(25, 80), rnd.uniform(0.03, 0.07)) for _ in range(5)]
    return ys, peaks


def r_sonar(ctx, t):
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'The underwater search'), s.get('title'), a)
    surf = 330; bed = 900
    # water column gradient
    for y in range(surf, H):
        k = (y - surf) / (H - surf)
        d.line([(0, y), (W, y)], fill=(int(SEA[0] * (1 - 0.5 * k)), int(SEA[1] * (1 - 0.5 * k)), int(SEA[2] * (1 - 0.4 * k)), int(235 * a)))
    d.line([(0, surf), (W, surf)], fill=rgba(CYAN, 0.7 * a), width=2)
    # depth ticks
    for km in range(0, 5):
        y = surf + (bed - surf) * km / 4.2
        d.line([(60, y), (80, y)], fill=rgba(DIM, a), width=2)
        draw_text(L, (90, y), f'{km} km', size=20, color=DIM, alpha=a, anchor='lm', mono=True)
    # scrolling seabed
    ys, peaks = _seabed(s.get('seed', 3))
    off = t * s.get('speed', 40)
    pts = []
    for x in range(0, W + 20, 12):
        u = (x + off) / 12
        i0 = int(u) % len(ys); i1 = (i0 + 1) % len(ys); f = u - int(u)
        y = bed - 10 + (ys[i0] * (1 - f) + ys[i1] * f) * 5
        for px, ph, pw in peaks:
            cxp = (px * len(ys) * 12 - off) % (len(ys) * 12)
            y -= ph * math.exp(-((x - cxp) / (pw * W)) ** 2)
        pts.append((x, y))
    d.polygon(pts + [(W, H), (0, H)], fill=rgba(LAND, a), outline=None)
    d.line(pts, fill=rgba(LAND_EDGE, a), width=3)
    # ship
    sx = 1450
    d.polygon([(sx - 120, surf - 4), (sx + 110, surf - 4), (sx + 140, surf - 34), (sx - 130, surf - 34)], fill=rgba(INK, a))
    d.rectangle([sx - 60, surf - 70, sx + 40, surf - 34], fill=rgba(INK, a))
    draw_text(L, (sx, surf - 100), s.get('ship', 'SEARCH VESSEL'), size=22, color=DIM, alpha=a, anchor='mm', mono=True)
    # towfish: 100-150 m above local seabed
    fx = 520
    ground = min(p[1] for p in pts if abs(p[0] - fx) < 60)
    fy = ground - 60 + 8 * math.sin(t * 1.3)
    cab = [(sx - 120, surf - 6), (sx - 500, surf + 120), (fx + 300, fy - 160), (fx + 30, fy - 4)]
    glow_line(L, cab, DIM, 2, a, glow=False)
    d.polygon([(fx - 60, fy), (fx + 40, fy - 14), (fx + 60, fy), (fx + 40, fy + 14)], fill=rgba(AMBER, a))
    draw_text(L, (fx, fy - 50), s.get('fish', 'TOWFISH · 100–150 M ABOVE SEABED'), size=22, color=AMBER, alpha=a, anchor='mm', mono=True)
    label_box(L, (sx - 520, surf + 60), s.get('cable', 'TOW CABLE · UP TO 10 KM'), size=22, accent=DIM, alpha=a, mono=True)
    # sonar fan
    ph = (t * 1.2) % 1
    for k in range(3):
        r = 80 + ((ph + k / 3) % 1) * 420
        fa = a * (1 - ((ph + k / 3) % 1)) * 0.7
        d.arc([fx - r, fy - r, fx + r, fy + r], 30, 150, fill=rgba(CYAN, fa), width=3)
    # side-scan strip (bottom right)
    if s.get('strip', True):
        sw, shh = 560, 170; x0, y0 = W - sw - 90, H - shh - 80
        rnd = random.Random(int(off / 6))
        strip = Image.new('L', (sw // 4, shh // 4))
        sp = strip.load()
        for yy in range(shh // 4):
            for xx in range(sw // 4):
                base = 70 + 25 * math.sin((xx + off / 6) * 0.07) * math.sin(yy * 0.5) + rnd.uniform(-55, 55) + (60 if abs(yy - shh // 8) < 1 else 0)
                sp[xx, yy] = int(clamp(base / 255) * 255)
        strip = strip.resize((sw, shh)).filter(ImageFilter.GaussianBlur(1.2))
        tint = Image.new('RGBA', (sw, shh), AMBER + (0,)); tint.putalpha(strip.point(lambda v: int(v * 0.85 * a)))
        d.rectangle([x0 - 4, y0 - 4, x0 + sw + 4, y0 + shh + 4], fill=rgba((0, 0, 0), 0.8 * a), outline=rgba(FAINT, a))
        L.alpha_composite(tint, (x0, y0))
        draw_text(L, (x0, y0 - 18), 'SIDE-SCAN SONAR · LIVE', size=18, color=DIM, alpha=a, mono=True, anchor='ls')
        if s.get('contact_at') is not None and t >= ctx.T(s['contact_at']):
            ca = ease(prog(t, ctx.T(s['contact_at']), 0.4)) * a
            cx, cy = x0 + sw * 0.62, y0 + shh * 0.5
            d.rectangle([cx - 40, cy - 26, cx + 40, cy + 26], outline=rgba(RED, ca), width=3)
            draw_text(L, (cx, cy - 46), s.get('contact', 'CONTACT'), size=20, weight='Bold', color=RED, alpha=ca, anchor='mm', mono=True)
    for i, ro in enumerate(s.get('readouts', [])):
        ra = a * ease(prog(t, ctx.T(ro['at']), 0.5))
        label_box(L, (110, 260 + i * 70), ro['text'], size=26, accent=COL[ro.get('color', 'amber')], alpha=ra, mono=True)
    _note(L, s.get('note', 'Schematic · not to scale'), a)
    im.alpha_composite(L)
    return im


RENDERERS = dict(board=r_board, handshake=r_handshake, sonar=r_sonar)
