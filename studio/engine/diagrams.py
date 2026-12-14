"""Animated explanatory diagrams."""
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
def hull_profile(cx, cy, length, height):
    """Simple cruise ship side profile polygons: hull + superstructure."""
    x0, x1 = cx - length / 2, cx + length / 2
    hull = [(x0 + length * 0.02, cy), (x1 - length * 0.06, cy), (x1, cy - height * 0.55), (x1 + length * 0.01, cy - height),
            (x0, cy - height), (x0 - length * 0.005, cy - height * 0.4)]
    sup = [(x0 + length * 0.05, cy - height), (x1 - length * 0.1, cy - height), (x1 - length * 0.16, cy - height * 2.3),
           (x0 + length * 0.08, cy - height * 2.3)]
    return hull, sup


def r_scale(ctx, t):
    """Concordia vs Titanic size comparison."""
    s = ctx.spec
    im, L = _base(ctx); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, 'Scale', a, s.get('title', 'Bigger than the Titanic. By a lot.'))
    rows = [('COSTA CONCORDIA  ·  2006', 290.2, 114137, INK, 'at0'), ('RMS TITANIC  ·  1912', 269.1, 46328, DIM, 'at1')]
    ppm = 1500 / 300
    for i, (name, length, gt, col, key) in enumerate(rows):
        t0 = ctx.T(s.get(key, 0.5 + i * 1.5))
        p = ease_out(prog(t, t0, 1.2))
        y = 520 + i * 300
        Lpx = length * ppm * p
        hull, sup = hull_profile(210 + Lpx / 2, y, Lpx, 50 if i == 0 else 40)
        if p > 0.01:
            d.polygon(hull, fill=rgba(col, 0.9 * a))
            if i == 0:
                d.polygon(sup, fill=rgba(col, 0.65 * a))
            else:
                for k in range(4):
                    fx = 210 + Lpx * (0.32 + k * 0.12)
                    d.rectangle([fx, y - 40 - 70 * p, fx + 22, y - 40], fill=rgba(AMBER, 0.8 * a))
        draw_text(L, (210, y + 30), name, size=26, weight='SemiBold', color=col, alpha=a * ease(prog(t, t0, 0.5)), mono=True)
        draw_text(L, (210 + 1500, y + 30), f'{length:.0f} m  ·  {gt:,} GT', size=26, color=col,
                  alpha=a * ease(prog(t, t0 + 0.8, 0.5)), anchor='ra', mono=True)
    t2 = ctx.T(s.get('at2', 4))
    if t >= t2:
        label_box(L, (W / 2, 930), '2.5× the gross tonnage', size=36, accent=RED, alpha=a * ease(prog(t, t2, 0.5)), anchor='m')
    im.alpha_composite(L)
    return im


# ---------------------------------------------------------------------------------------
def r_compartments(ctx, t):
    s = ctx.spec
    im, L = _base(ctx); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, 'Watertight compartments', a, s.get('title', 'Built to survive two. The rock opened five.'))
    x0, x1, ytop, ybot = 160, 1760, 420, 760
    n = 16
    # hull outline (side view)
    hull = [(x0 + 30, ybot), (x1 - 120, ybot), (x1, ytop + 40), (x1 + 20, ytop), (x0, ytop), (x0 - 10, ytop + 160)]
    d.polygon(hull, fill=rgba(PANEL, a), outline=rgba(INK, 0.9 * a))
    # waterline
    wl = ytop + 110
    d.line([(60, wl), (W - 60, wl)], fill=rgba(CYAN, 0.5 * a), width=2)
    draw_text(L, (70, wl - 34), 'WATERLINE', size=18, color=CYAN, alpha=0.7 * a, mono=True)
    cw = (x1 - x0 - 60) / n
    # flooding phases
    t_design = ctx.T(s.get('at_design', 2)); t_hit = ctx.T(s.get('at_hit', 5)); t_flood = ctx.T(s.get('at_flood', 6))
    flood = list(range(9, 14))  # 5 compartments aft-midship (engine rooms)
    design = [6, 7]
    for i in range(n):
        cx0 = x0 + 30 + i * cw
        d.line([(cx0, ytop + 6), (cx0, ybot - 4)], fill=rgba(FAINT, a), width=3)
        lvl = 0
        if i in design and t_design <= t < t_hit:
            pp = ease(prog(t, t_design, 1.0)) * (1 - ease(prog(t, t_hit - 0.6, 0.6)))
            d.rectangle([cx0 + 3, min(ybot - 3, ybot - (ybot - wl) * pp), cx0 + cw - 3, ybot - 3], fill=rgba(CYAN, 0.35 * a))
            if i == design[0]:
                label_box(L, (cx0 - 10, ybot + 30), 'DESIGN LIMIT: ANY 2 ADJACENT', size=24, accent=CYAN, alpha=a * pp, mono=True)
        if i in flood and t >= t_flood:
            k = flood.index(i)
            pp = ease(prog(t, t_flood + k * 0.35, 2.5))
            top = ybot - (ybot - (ytop + 20)) * pp
            d.rectangle([cx0 + 3, min(top, ybot - 3), cx0 + cw - 3, ybot - 3], fill=rgba(RED, 0.45 * a))
    # rock & gash
    if t >= t_hit:
        p = ease_out(prog(t, t_hit, 0.8))
        gx0 = x0 + 30 + flood[0] * cw; gx1 = x0 + 30 + (flood[-1] + 1) * cw
        gy = ybot - 70
        d.line([(gx0, gy), (gx0 + (gx1 - gx0) * p, gy + 12)], fill=rgba(RED, a), width=8)
        rock = [(gx0 - 80, ybot + 120), (gx0 - 20, ybot - 50), (gx0 + 30, ybot - 80), (gx0 + 90, ybot + 120)]
        d.polygon(rock, fill=rgba((70, 62, 56), a))
        if p > 0.5:
            label_box(L, (gx0, ybot + 150), '~50 m GASH · 5 COMPARTMENTS · ENGINES + GENERATORS', size=26, accent=RED, alpha=a * ease(prog(t, t_hit + 0.6, 0.5)), mono=True)
    # engine room icons
    for i in flood[1:4]:
        cx0 = x0 + 30 + i * cw
        d.rectangle([cx0 + 18, ybot - 90, cx0 + cw - 18, ybot - 30], outline=rgba(AMBER, 0.8 * a), width=2)
    draw_text(L, (x0 + 30 + flood[2] * cw + cw / 2, ybot - 110), 'ENGINES', size=18, color=AMBER, alpha=0.8 * a, anchor='mm', mono=True)
    draw_text(L, (x1, ytop - 30), 'BOW →', size=22, color=DIM, alpha=a, anchor='ra', mono=True)
    draw_text(L, (x0, ytop - 30), '← STERN', size=22, color=DIM, alpha=a, mono=True)
    im.alpha_composite(L)
    return im


# ---------------------------------------------------------------------------------------
def r_pivot(ctx, t):
    """Top-down: ship turning to starboard, stern swings toward the rock."""
    s = ctx.spec
    im, L = _base(ctx); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, 'Pivot point', a, 'Turn the bow away… and the stern swings in.')
    cx, cy = 900, 640
    rock = (cx - 120, cy + 230)
    t0 = ctx.T(s.get('at_turn', 1.5))
    ang = -math.radians(38) * ease_in_out_sine(prog(t, t0, 4.0))
    Ls, Bs = 760, 100
    piv = 0.3  # pivot point ~1/3 from bow
    # ship outline in local coords (bow at +x)
    pts = [(Ls * (1 - piv), 0), (Ls * (1 - piv) - 120, -Bs / 2), (-Ls * piv, -Bs / 2), (-Ls * piv, Bs / 2), (Ls * (1 - piv) - 120, Bs / 2)]
    # we draw bow pointing up-right; base heading -20deg
    base = math.radians(-12)
    th = base + ang

    def tr(p):
        return (cx + p[0] * math.cos(th) - p[1] * math.sin(th), cy + p[0] * math.sin(th) + p[1] * math.cos(th))
    # ghost of initial
    def tr0(p):
        return (cx + p[0] * math.cos(base) - p[1] * math.sin(base), cy + p[0] * math.sin(base) + p[1] * math.cos(base))
    d.polygon([tr0(p) for p in pts], outline=rgba(FAINT, a), width=2)
    d.polygon([tr(p) for p in pts], fill=rgba(INK, 0.9 * a))
    # pivot marker
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=rgba(AMBER, a))
    label_box(L, (cx - 20, cy - 120), 'PIVOT POINT', size=22, accent=AMBER, alpha=a * ease(prog(t, 0.6, 0.5)), anchor='r', mono=True)
    # rock
    d.ellipse([rock[0] - 50, rock[1] - 35, rock[0] + 50, rock[1] + 35], fill=rgba((90, 80, 70), a))
    draw_text(L, (rock[0], rock[1] + 70), 'LE SCOLE', size=22, color=DIM, alpha=a, anchor='mm', mono=True)
    # arrows showing swing
    if t > t0 + 0.5:
        bp = tr((Ls * (1 - piv), 0)); sp = tr((-Ls * piv, 0))
        arrow(L, (bp[0] - 40, bp[1] + 60), (bp[0] + 10, bp[1] - 40), CYAN, prog(t, t0 + 0.5, 0.8), width=5, alpha=a)
        arrow(L, (sp[0] + 10, sp[1] - 60), (sp[0] - 20, sp[1] + 50), RED, prog(t, t0 + 1.2, 0.8), width=5, alpha=a)
        label_box(L, (bp[0] + 30, bp[1] - 90), 'BOW SWINGS AWAY', size=22, accent=CYAN, alpha=a * ease(prog(t, t0 + 1, 0.5)), mono=True)
        label_box(L, (sp[0] - 30, sp[1] + 80), 'STERN SWINGS IN', size=22, accent=RED, alpha=a * ease(prog(t, t0 + 1.7, 0.5)), anchor='r', mono=True)
    im.alpha_composite(L)
    return im


# ---------------------------------------------------------------------------------------
def r_list(ctx, t):
    """Cross-section listing; lifeboat launch limit at 20 degrees."""
    s = ctx.spec
    im, L = _base(ctx); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, 'Angle of list', a, s.get('title', 'Past 20°, the lifeboats stop working.'))
    keys = s.get('angles', [(0, 0), (4, 20)])
    ang = keys[0][1]
    for (t0, a0), (t1, a1) in zip(keys, keys[1:]):
        T0, T1 = ctx.T(t0), ctx.T(t1)
        if t >= T0:
            ang = lerp(a0, a1, ease_in_out_sine(prog(t, T0, T1 - T0)))
    cx, cy = 820, 640
    wl = cy + 60
    d.rectangle([0, wl, W, H], fill=rgba(SEA, 0.9 * a))
    d.line([(0, wl), (W, wl)], fill=rgba(CYAN, 0.6 * a), width=2)
    th = math.radians(ang)
    # cross-section shape (local coords, y down)
    sec = [(-170, 120), (170, 120), (190, -40), (170, -40), (160, -300), (-160, -300), (-170, -40), (-190, -40)]

    def tr(p):
        return (cx + p[0] * math.cos(th) - p[1] * math.sin(th), cy + p[0] * math.sin(th) + p[1] * math.cos(th))
    d.polygon([tr(p) for p in sec], fill=rgba(INK, 0.88 * a), outline=rgba(DIM, a))
    for k in range(5):
        yy = -60 - k * 48
        d.line([tr((-160, yy)), tr((160, yy))], fill=rgba(FAINT, a), width=2)
    # lifeboats on both sides
    over = ang > 20
    for side in (-1, 1):
        bx = side * 215
        boat = [(bx - 40, -100), (bx + 40, -100), (bx + 30, -70), (bx - 30, -70)]
        col = RED if over else AMBER
        d.polygon([tr(p) for p in boat], fill=rgba(col, a))
    # gauge
    gx, gy, R = 1500, 560, 220
    d.arc([gx - R, gy - R, gx + R, gy + R], 180, 360, fill=rgba(FAINT, a), width=6)
    # 20 deg limit tick
    for lim, col in ((20, RED),):
        for sg in (-1, 1):
            aa = math.radians(-90 + sg * lim)
            d.line([(gx + (R - 30) * math.cos(aa), gy + (R - 30) * math.sin(aa)), (gx + (R + 14) * math.cos(aa), gy + (R + 14) * math.sin(aa))], fill=rgba(col, a), width=5)
    aa = math.radians(-90 + ang)
    d.line([(gx, gy), (gx + (R - 20) * math.cos(aa), gy + (R - 20) * math.sin(aa))], fill=rgba(RED if over else INK, a), width=6)
    d.ellipse([gx - 12, gy - 12, gx + 12, gy + 12], fill=rgba(INK, a))
    draw_text(L, (gx, gy + 80), f'{ang:4.0f}°', size=92, weight='Bold', color=RED if over else INK, alpha=a, anchor='mm', mono=True)
    draw_text(L, (gx, gy + 160), 'LIST TO STARBOARD' if ang >= 0 else 'LIST TO PORT', size=24, color=DIM, alpha=a, anchor='mm', mono=True)
    label_box(L, (gx + R * 0.35 + 30, gy - R - 40), '20° LAUNCH LIMIT', size=22, accent=RED, alpha=a, mono=True)
    if over:
        label_box(L, (cx, 220), 'LIFEBOATS CAN NO LONGER BE LOWERED SAFELY', size=28, accent=RED, alpha=a * ease(prog(t, ctx.T(s.get('warn_at', 3)), 0.4)), anchor='m', mono=True)
    im.alpha_composite(L)
    return im


# ---------------------------------------------------------------------------------------
def r_network(ctx, t):
    """Information flow: truth vs. what was said."""
    s = ctx.spec
    im, L = _base(ctx); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, 'Information flow · 21:45–22:50', a, s.get('title', 'The truth stayed on the bridge.'))
    nodes = {
        'engine': (380, 480, 'ENGINE ROOM'), 'bridge': (900, 600, 'BRIDGE'), 'costa': (1480, 380, 'COSTA CRISIS UNIT'),
        'cg': (1500, 820, 'COAST GUARD'), 'crew': (520, 880, 'CREW'), 'pax': (980, 960, '4,229 ON BOARD'),
    }
    edges = s.get('edges', [])
    for e in edges:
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
        hot = k in ('bridge', 'engine')
        r = 64 if k == 'bridge' else 52
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(PANEL, na), outline=rgba(AMBER if hot else INK, na), width=4)
        draw_text(L, (x, y + r + 26), name, size=22, weight='SemiBold', color=INK, alpha=na, anchor='mm', mono=True)
        if hot and t >= ctx.T(s.get('truth_at', 1)):
            draw_text(L, (x, y), 'KNOWS', size=20, weight='Bold', color=AMBER, alpha=na, anchor='mm', mono=True)
    im.alpha_composite(L)
    return im


# ---------------------------------------------------------------------------------------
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
def r_parbuckle(ctx, t):
    s = ctx.spec
    im, L = _base(ctx); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    steps = s['steps']  # list of (at, title)
    cur = 0
    for i, (at, _) in enumerate(steps):
        if t >= ctx.T(at): cur = i
    _heading(L, f'Parbuckling · step {cur + 1} of {len(steps)}', a, steps[cur][1])
    # seabed slope
    sea_y = 430
    d.rectangle([0, sea_y, W, H], fill=rgba(SEA, a))
    d.line([(0, sea_y), (W, sea_y)], fill=rgba(CYAN, 0.6 * a), width=2)
    bed = [(0, 760), (700, 820), (1100, 900), (1500, 1000), (W, 1060), (W, H), (0, H)]
    d.polygon(bed, fill=rgba((52, 46, 40), a))
    # island at left
    d.polygon([(0, 300), (260, 360), (380, sea_y), (560, 780), (0, 780)], fill=rgba((60, 54, 46), a))
    cx, cy = 900, 760
    # rotation: 65deg (on side) -> 0 upright during step 4
    rot_t0 = ctx.T(steps[3][0]) if len(steps) > 3 else 1e9
    rot = 65 * (1 - ease_in_out_sine(prog(t, rot_t0 + 0.5, 6.0)))
    lift = 0
    if len(steps) > 5:
        lift = 120 * ease_in_out_sine(prog(t, ctx.T(steps[5][0]) + 0.3, 3.0))
    th = math.radians(rot)
    sec = [(-150, 0), (150, 0), (170, -150), (150, -150), (140, -420), (-140, -420), (-150, -150), (-170, -150)]

    def tr(p):
        return (cx + p[0] * math.cos(th) - p[1] * math.sin(th), cy - lift + p[0] * math.sin(th) + p[1] * math.cos(th))
    # platform (step 2+)
    if cur >= 1:
        pa = ease(prog(t, ctx.T(steps[1][0]), 1.0)) * a
        d.rectangle([980, 820, 1350, 860], fill=rgba(AMBER, pa))
        for k in range(4):
            d.line([(1000 + k * 110, 860), (1000 + k * 110, 960)], fill=rgba(AMBER, pa), width=8)
        draw_text(L, (1160, 990), 'PLATFORM', size=20, color=AMBER, alpha=pa, anchor='mm', mono=True)
    # cables (step 1+)
    if cur >= 0 and t >= ctx.T(steps[0][0]):
        ca = ease(prog(t, ctx.T(steps[0][0]), 1.0)) * a
        p1 = tr((-140, -300))
        d.line([(320, 600), p1], fill=rgba(INK, ca), width=3)
        d.line([(300, 650), tr((-150, -100))], fill=rgba(INK, ca), width=3)
    d.polygon([tr(p) for p in sec], fill=rgba(INK, 0.9 * a), outline=rgba(DIM, a))
    # sponsons (step 3: port side = top side when lying)
    if cur >= 2:
        sa = ease(prog(t, ctx.T(steps[2][0]), 1.0)) * a
        for k in range(3):
            box = [(-200, -60 - k * 110), (-150, -60 - k * 110), (-150, -150 - k * 110), (-200, -150 - k * 110)]
            d.polygon([tr(p) for p in box], fill=rgba(RED, sa))
        if cur >= 4:
            sa2 = ease(prog(t, ctx.T(steps[4][0]), 1.0)) * a
            for k in range(3):
                box = [(200, -60 - k * 110), (150, -60 - k * 110), (150, -150 - k * 110), (200, -150 - k * 110)]
                d.polygon([tr(p) for p in box], fill=rgba(RED, sa2))
    if cur >= 3:
        draw_text(L, (1500, 300), f'{rot:4.0f}°', size=80, weight='Bold', alpha=a, anchor='mm', mono=True)
        draw_text(L, (1500, 360), 'HEEL ANGLE', size=22, color=DIM, alpha=a, anchor='mm', mono=True)
    im.alpha_composite(L)
    return im


# ---------------------------------------------------------------------------------------
def r_cheese(ctx, t):
    s = ctx.spec
    im, L = _base(ctx); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, 'The Swiss cheese model', a, s.get('title', 'Every safeguard has holes.'))
    slices = s['slices']  # (name, at)
    n = len(slices)
    align_t = ctx.T(s.get('align_at', 1e9))
    shoot_t = ctx.T(s.get('shoot_at', 1e9))
    al = ease_in_out_sine(prog(t, align_t, 2.0))
    x0, x1 = 300, 1620
    cy = 600
    import random
    for i, (name, at) in enumerate(slices):
        t0 = ctx.T(at)
        sa = ease(prog(t, t0, 0.6)) * a
        if sa <= 0: continue
        x = x0 + (x1 - x0) * i / max(n - 1, 1)
        hl = s.get('highlight')
        hot = hl is not None and t >= ctx.T(hl[i]) if hl else False
        poly = [(x - 40, cy - 260), (x + 40, cy - 230), (x + 40, cy + 260), (x - 40, cy + 230)]
        d.polygon(poly, fill=rgba(AMBER if not hot else RED, 0.85 * sa))
        rnd = random.Random(i * 7 + 3)
        holes = [(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.8, 0.8)) for _ in range(3)]
        # the aligned hole: moves to centre line
        hy = lerp(rnd.uniform(-0.7, 0.7), 0.0, al)
        holes.append((0, hy))
        for hx, hy2 in holes:
            yy = cy + hy2 * 200 + (hx * 15)
            r = 30
            d.ellipse([x - 22 + hx * 10, yy - r, x + 22 + hx * 10, yy + r], fill=rgba(BG, sa))
        draw_text(L, (x, cy + 300 + (i % 2) * 40), name.upper(), size=20, weight='SemiBold', color=INK if not hot else RED, alpha=sa, anchor='mm', mono=True)
    if t >= shoot_t:
        p = prog(t, shoot_t, 2.2)
        xa = x0 - 200; xb = x1 + 200
        xh = lerp(xa, xb, ease_in_out_sine(p))
        glow_line(L, [(xa, cy), (xh, cy)], RED, 6, a)
        arrow(L, (xh - 60, cy), (xh, cy), RED, 1.0, width=6, alpha=a)
        if p >= 1:
            label_box(L, (xb - 60, cy - 90), 'ACCIDENT', size=30, accent=RED, alpha=a * ease(prog(t, shoot_t + 2.2, 0.4)), anchor='r', mono=True)
    im.alpha_composite(L)
    return im


# ---------------------------------------------------------------------------------------
def r_bars(ctx, t):
    s = ctx.spec
    im, L = _base(ctx); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'The bill'), a, s.get('title'))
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
    """Dot grid of people: 4,229 aboard; highlight subset (e.g. 600 without drill / 32 dead)."""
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


RENDERERS = dict(scale=r_scale, compartments=r_compartments, pivot=r_pivot, list=r_list, network=r_network,
                 timeline=r_timeline, parbuckle=r_parbuckle, cheese=r_cheese, bars=r_bars, people=r_people)

# aviation illustrations (jet, envelope, altitude, everest, storm, rings, sequence, fracture)
from aviation import RENDERERS as _AVIATION
RENDERERS.update(_AVIATION)

# operation / market illustrations (odds, circles)
from ops import RENDERERS as _OPS
RENDERERS.update(_OPS)
from evidence import RENDERERS as _EV; RENDERERS.update(_EV)
