"""Investigation illustrations (vector, generated per frame).

Scene types (vis=...):
  board      evidence board: cards that appear one by one under a running question; the newest card glows;
             cards can be stamped (CLEARED, CHARGED, CONVICTED...)
  circles    who-knew rings: who knew, ring by ring, with one red dot leaking out of the outermost ring
Everything here is schematic; scenes say so on screen where it matters.
"""
import math, random
from PIL import ImageDraw, ImageFilter
from gfx import *
from kit import COL, _base, _fade, _heading, _note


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
            tagw = font(24, 'Bold', True).getlength(it.get('tag', '').upper()) + 4 * len(it.get('tag', ''))
            if 34 + tagw + 20 > cw - 40 - tw:  # stamp would cover the tag: drop it to the bottom-right corner
                sy = cy + ch - 44
            d.rectangle([sx - tw, sy - 26, sx, sy + 26], outline=rgba(COL[it.get('stamp_color', 'red')], sa), width=4)
            draw_text(L, (sx - tw / 2, sy), it['stamp'], size=sz, weight='Bold', color=COL[it.get('stamp_color', 'red')],
                      alpha=sa, anchor='mm', mono=True)
    _note(L, s.get('note'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# NEED-TO-KNOW CIRCLES
# =========================================================================================
def r_circles(ctx, t):
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'Need to know'), s.get('title'), a)
    cx, cy = s.get('cx', 760), s.get('cy', 600)
    rings = s.get('rings', [])    # [(label, people_text, at)] inner -> outer
    n = len(rings); rmin, rmax = 90, 400
    order = sorted(range(n), reverse=True)   # outer first: a ring's fill must not cover the inner outlines
    for i in order:
        rg = rings[i]
        lab, ppl, at = rg[0], rg[1], rg[2]
        r = rmin if n == 1 else rmin + (rmax - rmin) * i / (n - 1)
        ra = ease(prog(t, ctx.T(at), 0.7)) * a
        if ra <= 0: continue
        rr = r * (0.85 + 0.15 * ease_out(prog(t, ctx.T(at), 0.7)))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgba(CYAN, 0.05 * ra), outline=rgba(CYAN if i else INK, ra), width=3)
        ly = 330 + i * 120
        lx = 1260
        d.line([(cx + rr * 0.72, cy - rr * 0.69), (lx - 20, ly + 18)], fill=rgba(DIM, 0.6 * ra), width=2)
        draw_text(L, (lx, ly), lab.upper(), size=28, weight='Bold', color=CYAN if i else INK, alpha=ra, mono=True)
        if ppl:
            draw_text(L, (lx, ly + 40), ppl, size=24, color=DIM, alpha=ra)
    # dots of people inside the rings
    rnd = random.Random(11)
    for i, rg in enumerate(rings):
        at = rg[2]; cnt = rg[3] if len(rg) > 3 else 6 + i * 8
        ra = ease(prog(t, ctx.T(at) + 0.3, 0.6)) * a
        if ra <= 0: continue
        r_in = 0 if i == 0 else rmin + (rmax - rmin) * (i - 1) / max(1, n - 1)
        r_out = rmin if i == 0 else rmin + (rmax - rmin) * i / max(1, n - 1)
        for k in range(cnt):
            ang = rnd.uniform(0, 2 * math.pi); rad = rnd.uniform(r_in + 14, r_out - 14) if r_out - r_in > 30 else 0
            x, y = cx + math.cos(ang) * rad, cy + math.sin(ang) * rad
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=rgba(INK, 0.85 * ra))
    # the leak
    if s.get('leak_at') is not None:
        lt = ctx.T(s['leak_at'])
        p = ease_out(prog(t, lt, 1.6)); la = ease(prog(t, lt, 0.3)) * a
        if la > 0:
            ang = -0.45
            r0 = rmin + (rmax - rmin) * (n - 2) / max(1, n - 1) + 20 if n > 1 else 20
            r1 = rmax + 230
            rr = lerp(r0, r1, p)
            x, y = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr
            trail = [(cx + math.cos(ang) * q, cy + math.sin(ang) * q) for q in (r0, rr)]
            glow_line(L, trail, RED, width=3, alpha=0.7 * la, dash=(14, 10))
            pulse = 1 + 0.25 * math.sin((t - lt) * 6)
            R = 13 * pulse
            d.ellipse([x - R, y - R, x + R, y + R], fill=rgba(RED, la))
            if p > 0.9:
                label_box(L, (x + 30, y - 70), s.get('leak', 'THE LEAK'), size=30, accent=RED, alpha=la * ease(prog(t, lt + 1.4, 0.4)), mono=True)
    _note(L, s.get('note', 'Schematic · numbers in each ring are illustrative'), a)
    im.alpha_composite(L)
    return im


RENDERERS = dict(board=r_board, circles=r_circles)
