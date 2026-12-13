"""Operation / market illustrations (vector, generated per frame).

Scene types (vis=...):
  odds     prediction-market price chart: a flat line near the market price, bet dots, an event marker and a spike
  circles  need-to-know rings: who knew, ring by ring, with one red dot leaking out of the outermost ring
Everything drawn here is illustrative; scenes say so on screen where it matters.
"""
import math, random
from PIL import ImageDraw
from gfx import *
from aviation import _base, _fade, _heading, _note

COL = {'red': RED, 'amber': AMBER, 'cyan': CYAN, 'green': GREEN, 'white': INK, 'dim': DIM}


# =========================================================================================
# ODDS CHART
# =========================================================================================
def _price_path(days, base, spike_day, seed=7):
    """Daily-ish price samples (every 2 h) from 0..days: wobble near base, then spike after spike_day."""
    rnd = random.Random(seed)
    pts = []; p = base
    n = int(days * 12)
    for i in range(n + 1):
        d = i / 12
        if d < spike_day:
            p += (base - p) * 0.25 + rnd.uniform(-0.6, 0.6)
            # a slight drift up through the betting week
            drift = 0.3 * clamp((d - (spike_day - 8)) / 8)
            pts.append((d, max(2.0, p + drift)))
        else:
            k = clamp((d - spike_day) / 0.35)
            pts.append((d, lerp(pts[-1][1] if k < 0.05 else base + 1.5, 98.5, ease_out(k)) + rnd.uniform(-0.3, 0.3) * (1 - k)))
    return pts


def r_odds(ctx, t):
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'The market'), s.get('title'), a)
    days = s.get('days', 16)                       # x axis length in days
    labels = s.get('xlabels', [(0, 'DEC 20'), (6, 'DEC 26'), (12, 'JAN 1'), (14, 'JAN 3'), (16, 'JAN 5')])
    base = s.get('base', 7.0)
    spike_day = s.get('spike_day', 13.1)           # ~02:00 3 Jan
    x0, x1, y0, y1 = 220, 1560, 900, 300           # plot box (y0 bottom = 0c, y1 top = 100c)
    X = lambda dd: x0 + (x1 - x0) * dd / days
    Y = lambda c: y0 + (y1 - y0) * c / 100
    ga = ease(prog(t, 0.2, 0.6)) * a
    for c in (0, 25, 50, 75, 100):
        d.line([(x0, Y(c)), (x1, Y(c))], fill=rgba(DIM, (0.5 if c == 0 else 0.18) * ga), width=2 if c == 0 else 1)
        draw_text(L, (x0 - 20, Y(c)), f'{c}¢', size=22, color=DIM, alpha=ga, anchor='rm', mono=True)
    for dd, lab in labels:
        d.line([(X(dd), y0), (X(dd), y0 + 10)], fill=rgba(DIM, ga), width=2)
        draw_text(L, (X(dd), y0 + 36), lab, size=22, color=DIM, alpha=ga, anchor='mm', mono=True)
    draw_text(L, (x0, y1 - 40), s.get('market', '"MADURO OUT BY JAN 31?" · PRICE OF "YES"'), size=24, weight='SemiBold', color=INK, alpha=ga, anchor='ls', mono=True)

    path = _price_path(days, base, spike_day)
    end_day = s.get('end_day', days)
    t_draw = ctx.T(s.get('draw_at', 0.6)); dur_draw = s.get('draw_dur', 4.0)
    t_spike = ctx.T(s.get('spike_at', 9e9))
    # progress in days: draw up to the spike, hold, then run the spike when spike_at arrives
    pre = ease(prog(t, t_draw, dur_draw)) * spike_day
    post = ease_out(prog(t, t_spike, 1.2)) * (end_day - spike_day)
    upto = pre + post if pre >= spike_day - 1e-3 else pre
    pts = [(X(dd), Y(c)) for dd, c in path if dd <= upto]
    cur = path[0][1]
    for dd, c in path:
        if dd <= upto: cur = c
    if len(pts) >= 2:
        hot = upto > spike_day
        glow_line(L, pts, RED if hot else AMBER, width=4, alpha=a)
        ex, ey = pts[-1]
        d.ellipse([ex - 8, ey - 8, ex + 8, ey + 8], fill=rgba(RED if hot else AMBER, a))

    # event markers (vertical lines): [(day, label, at, color)]
    for m in s.get('events', []):
        dd, lab, at = m[0], m[1], m[2]; col = COL.get(m[3] if len(m) > 3 else 'red', RED)
        ea = ease(prog(t, ctx.T(at), 0.5)) * a
        if ea <= 0: continue
        left = len(m) > 4 and m[4] == 'l'
        row = m[5] if len(m) > 5 else 0
        d.line([(X(dd), y1 - 10), (X(dd), y0)], fill=rgba(col, 0.8 * ea), width=2)
        draw_text(L, (X(dd) + (-12 if left else 12), y1 + 10 + 34 * row), lab,
                  size=22, weight='Bold', color=col, alpha=ea, anchor='ra' if left else 'la', mono=True)

    # bets: dots on the line between bet_from..bet_to days
    bets = s.get('bets', 0)
    if bets:
        bt = ctx.T(s.get('bets_at', 2.0)); step = s.get('bet_step', 0.25)
        b0, b1 = s.get('bet_from', 6.4), s.get('bet_to', 12.9)
        rnd = random.Random(3)
        days_b = sorted(rnd.uniform(b0, b1) for _ in range(bets - 1)) + [b1]
        shown = 0
        for i, bd in enumerate(days_b):
            ba = ease(prog(t, bt + i * step, 0.3)) * a
            if ba <= 0: continue
            shown += 1
            c = min(path, key=lambda p: abs(p[0] - bd))[1]
            bx, by = X(bd), Y(c)
            r = 11 + 10 * (1 - ease(prog(t, bt + i * step, 0.4)))
            d.ellipse([bx - r, by - r, bx + r, by + r], outline=rgba(AMBER, ba), width=3)
            d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=rgba(AMBER, ba))
        if shown:
            ta = ease(prog(t, bt, 0.4)) * a
            label_box(L, (X(b0) - 20, Y(base) - 120), s.get('bets_label', f'{shown} BETS · ≈ $33,000'), size=26, accent=AMBER, alpha=ta, mono=True)

    # readout
    ra = ease(prog(t, t_draw, 0.6)) * a
    hot = upto > spike_day
    draw_text(L, (1790, 470), f'{cur:0.0f}¢', size=120, weight='Bold', color=RED if hot else INK, alpha=ra, anchor='mm', mono=True)
    draw_text(L, (1790, 560), 'PRICE OF "YES"', size=20, color=DIM, alpha=ra, anchor='mm', mono=True)
    draw_text(L, (1790, 600), f'≈ {cur:0.0f}% CHANCE', size=22, color=DIM, alpha=ra, anchor='mm', mono=True)
    if s.get('payout_at') is not None:
        pa = ease(prog(t, ctx.T(s['payout_at']), 0.6)) * a
        if pa > 0:
            n = 33000 + (404000 - 33000) * ease_out(prog(t, ctx.T(s['payout_at']), 2.0))
            draw_text(L, (1790, 720), f'${n:,.0f}', size=48, weight='Bold', color=GREEN, alpha=pa, anchor='mm', mono=True)
            draw_text(L, (1790, 770), s.get('payout_label', 'ALLEGED PROFIT'), size=20, color=DIM, alpha=pa, anchor='mm', mono=True)
    _note(L, s.get('note', 'Illustrative price path · bet count and totals per the indictment'), a)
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
                label_box(L, (x + 30, y - 70), s.get('leak', 'THE MARKET'), size=30, accent=RED, alpha=la * ease(prog(t, lt + 1.4, 0.4)), mono=True)
    _note(L, s.get('note', 'Schematic · numbers in each ring are illustrative'), a)
    im.alpha_composite(L)
    return im


RENDERERS = dict(odds=r_odds, circles=r_circles)
