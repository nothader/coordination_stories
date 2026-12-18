"""Animated explanatory diagrams: network (who told whom), timeline, bars, people."""
import math
from PIL import ImageDraw
from gfx import *
from visuals import dark_bg, caption_chip, credit


def _base(ctx):
    return dark_bg('grid'), new_layer()


def _fade(ctx, t):
    return (1 - ease(prog(t, ctx.dur - 0.5, 0.5))) * ease(prog(t, 0, 0.4))


def _heading(L, s, a, sub=None):
    draw_text(L, (110, 110), s.upper(), size=30, weight='SemiBold', color=RED, alpha=a, tracking=6, mono=True)
    if sub:
        draw_text(L, (110, 160), sub, size=44, weight='Bold', alpha=a)


# ---------------------------------------------------------------------------------------
def r_network(ctx, t):
    """Who told whom: nodes (people, rooms, agencies) and timed messages between them.
    spec: nodes={key: (x, y, LABEL)}, edges=[dict(a, b, msg, at, lie=False, lx, ly)], hot=[keys that know the truth],
          truth_at (when the hot nodes light up 'KNOWS'), node_at={key: at}, head, title."""
    s = ctx.spec
    im, L = _base(ctx); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'Who knew what'), a, s.get('title'))
    nodes = s['nodes']
    hot_keys = set(s.get('hot', []))
    big = s.get('big')
    for e in s.get('edges', []):
        t0 = ctx.T(e['at']); p = prog(t, t0, 0.9)
        if p <= 0: continue
        A, B = nodes[e['a']], nodes[e['b']]
        col = RED if e.get('lie') else GREEN
        glow_line(L, polyline_partial([(A[0], A[1]), (B[0], B[1])], ease_out(p)), col, 4, a * 0.9, glow=True,
                  dash=None if not e.get('lie') else (18, 12))
        if p >= 1:
            mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
            label_box(L, (mx + e.get('lx', 0), my + e.get('ly', -24)), e['msg'], size=22, accent=col, alpha=a * ease(prog(t, t0 + 0.9, 0.4)), anchor='m', mono=True)
    for k, (x, y, name) in nodes.items():
        t0 = ctx.T(s.get('node_at', {}).get(k, 0.3))
        na = ease(prog(t, t0, 0.5)) * a
        hot = k in hot_keys
        r = 64 if k == big else 52
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(PANEL, na), outline=rgba(AMBER if hot else INK, na), width=4)
        draw_text(L, (x, y + r + 26), name, size=22, weight='SemiBold', color=INK, alpha=na, anchor='mm', mono=True)
        if hot and s.get('truth_at') is not None and t >= ctx.T(s['truth_at']):
            draw_text(L, (x, y), 'KNOWS', size=20, weight='Bold', color=AMBER, alpha=na, anchor='mm', mono=True)
    im.alpha_composite(L)
    return im


def r_timeline(ctx, t):
    s = ctx.spec
    im, L = _base(ctx); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'Timeline'), a, s.get('title'))
    ev = s['events']  # (time_label, minutes_from_start, text, at, color)
    m0, m1 = s.get('range', (0, ev[-1][1]))
    x0, x1, y = 170, 1750, 600
    p = ease_out(prog(t, 0.2, 1.2))
    d.line([(x0, y), (x0 + (x1 - x0) * p, y)], fill=rgba(DIM, a), width=3)
    for i, e in enumerate(ev):
        lab, mins, txt, at = e[0], e[1], e[2], e[3]
        col = {'red': RED, 'amber': AMBER, 'cyan': CYAN, 'green': GREEN, 'white': INK}[e[4] if len(e) > 4 else 'white']
        t0 = ctx.T(at)
        ea = ease(prog(t, t0, 0.5)) * a
        if ea <= 0: continue
        x = x0 + (x1 - x0) * (mins - m0) / (m1 - m0)
        up = i % 2 == 0
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=rgba(col, ea))
        yy = y - 70 if up else y + 70
        d.line([(x, y), (x, yy)], fill=rgba(col, ea * 0.7), width=2)
        draw_text(L, (x, yy - (34 if up else -6)), lab, size=30, weight='Bold', color=col, alpha=ea, anchor='mm' if up else 'ma', mono=True)
        for j, row in enumerate(wrap(d, txt, font(22, 'Regular'), 260)):
            draw_text(L, (x, (yy - 70 - 26 * (len(wrap(d, txt, font(22), 260)) - 1 - j)) if up else (yy + 46 + 26 * j)), row, size=22, color=INK, alpha=ea, anchor='mm' if up else 'ma')
    if s.get('gap'):
        g = s['gap']; t0 = ctx.T(g['at']); ga = ease(prog(t, t0, 0.6)) * a
        if ga > 0:
            xa = x0 + (x1 - x0) * (g['a'] - m0) / (m1 - m0); xb = x0 + (x1 - x0) * (g['b'] - m0) / (m1 - m0)
            d.rectangle([xa, y - 6, xa + (xb - xa) * ease_out(prog(t, t0, 1.0)), y + 6], fill=rgba(RED, ga * 0.8))
            label_box(L, ((xa + xb) / 2, y + 220), g['label'], size=30, accent=RED, alpha=ga, anchor='m', mono=True)
    im.alpha_composite(L)
    return im


# ---------------------------------------------------------------------------------------
def r_bars(ctx, t):
    s = ctx.spec
    im, L = _base(ctx); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'The numbers'), a, s.get('title'))
    rows = s['rows']  # (label, value, display, at, color)
    vmax = max(r[1] for r in rows)
    y = 330
    for lab, val, disp, at, colname in rows:
        col = {'red': RED, 'amber': AMBER, 'cyan': CYAN, 'white': INK, 'dim': DIM}[colname]
        t0 = ctx.T(at); p = ease_out(prog(t, t0, 1.2)); ra = ease(prog(t, t0, 0.4)) * a
        if ra <= 0:
            y += 150; continue
        draw_text(L, (170, y), lab.upper(), size=24, weight='SemiBold', color=DIM, alpha=ra, mono=True)
        w = max(4, 1300 * val / vmax * p)
        d.rectangle([170, y + 44, 170 + w, y + 104], fill=rgba(col, ra))
        draw_text(L, (170 + w + 24, y + 74), disp, size=40, weight='Bold', color=col, alpha=ra, anchor='lm', mono=True)
        y += 150
    if s.get('note'):
        draw_text(L, (170, 960), s['note'], size=24, color=DIM, alpha=a * ease(prog(t, ctx.T(s.get('note_at', 3)), 0.5)))
    im.alpha_composite(L)
    return im


# ---------------------------------------------------------------------------------------
def r_people(ctx, t):
    """Dot grid of people (victims, jurors, witnesses...): highlight subsets with labelled colours."""
    s = ctx.spec
    im, L = _base(ctx); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'On board'), a, s.get('title'))
    total = s.get('total', 4229)
    per = s.get('per', 10)  # one dot per N people
    n = math.ceil(total / per)
    cols = s.get('cols', 66)
    x0, y0, g = s.get('x0', 180), s.get('y0', 260), s.get('grid', 23)
    groups = s.get('groups', [])  # (count, color, at, label)
    t_all = ctx.T(s.get('at', 0.3))
    for i in range(n):
        r_ = i // cols; c_ = i % cols
        x = x0 + c_ * g; y = y0 + r_ * g
        appear = ease(prog(t, t_all + i * 0.0025, 0.3))
        col = DIM; ca = 0.5
        acc = 0
        for cnt, colname, at, _ in groups:
            k = math.ceil(cnt / per)
            if acc <= i < acc + k and t >= ctx.T(at):
                col = {'red': RED, 'amber': AMBER, 'cyan': CYAN, 'white': INK}[colname]; ca = 1.0 * ease(prog(t, ctx.T(at) + (i - acc) * 0.01, 0.3)) + 0.5 * (1 - ease(prog(t, ctx.T(at) + (i - acc) * 0.01, 0.3)))
            acc += k
        if appear > 0:
            rr = s.get('dot', 7 if per > 1 else 9)
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=rgba(col, ca * appear * a))
    ly = y0 + math.ceil(n / cols) * g + 40
    for cnt, colname, at, lab in groups:
        if t >= ctx.T(at):
            col = {'red': RED, 'amber': AMBER, 'cyan': CYAN, 'white': INK}[colname]
            label_box(L, (x0, ly), lab, size=26, accent=col, alpha=a * ease(prog(t, ctx.T(at), 0.4)), mono=True)
            ly += 70
    draw_text(L, (W - 180, y0 - max(50, s.get('dot', 0) + 40)), f'1 dot = {per} people' if per > 1 else '1 dot = 1 person', size=20, color=DIM, alpha=a, anchor='ra', mono=True)
    im.alpha_composite(L)
    return im


RENDERERS = dict(network=r_network, timeline=r_timeline, bars=r_bars, people=r_people)

# investigation (board, circles) and true-crime illustrations (phone, document, floorplan)
from evidence import RENDERERS as _EV
RENDERERS.update(_EV)
from crime import RENDERERS as _CRIME
RENDERERS.update(_CRIME)
