"""Aviation illustrations and animations (vector, generated per frame).

Scene types (vis=...):
  jet        Learjet-style side view: part callouts, elevator highlight, pitch demo, flutter, elevator break-up
  envelope   speed/altitude envelope: stall vs max-speed lines closing into the coffin corner, a dot that climbs / overspeeds
  altitude   altitude-vs-time profile with live ALT and V/S readouts and radio-call markers
  everest    the fall drawn against Mount Everest: an altitude bar that drops with a jet icon
  storm      thunderstorm cross-section: updrafts, droplets freezing to crystals at -40 C, jet at cruise level
  rings      debris-distance diagram: main field + ring band for pieces found far away
  sequence   two possible orders of events side by side, converging on the same wreckage
  fracture   overload vs fatigue (beach marks) fracture surfaces
Everything drawn here is illustrative; scenes say so on screen where it matters.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from gfx import *
from visuals import dark_bg, caption_chip, credit

COL = {'red': RED, 'amber': AMBER, 'cyan': CYAN, 'green': GREEN, 'white': INK, 'dim': DIM}


def _base():
    return dark_bg('grid'), new_layer()


def _fade(ctx, t):
    return (1 - ease(prog(t, ctx.dur - 0.5, 0.5))) * ease(prog(t, 0, 0.4))


def _heading(L, head, title, a):
    draw_text(L, (110, 100), head.upper(), size=30, weight='SemiBold', color=RED, alpha=a, tracking=6, mono=True)
    if title:
        draw_text(L, (110, 150), title, size=46, weight='Bold', alpha=a)


def _note(L, s, a):
    if s:
        draw_text(L, (W - 60, H - 50), s, size=20, color=DIM, alpha=0.9 * a, anchor='rs', mono=True)


def _rot(pts, ang, cx, cy):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


# =========================================================================================
# JET
# =========================================================================================
def jet_shapes(L0, X, Y):
    """Side-view polygons of a Learjet-60-like business jet, nose pointing left.
    Unit coordinates: x 0..1 along the length, y up; scaled by L0 px and placed with the nose at (X, Y)."""
    def P(pts):
        return [(X + u * L0, Y - v * L0) for u, v in pts]
    # fuselage: pointed nose, round cabin, tapering tail cone
    top = [(0.0, 0.0), (0.02, 0.022), (0.06, 0.042), (0.11, 0.058), (0.16, 0.066), (0.70, 0.066), (0.82, 0.060), (0.92, 0.050), (0.985, 0.040)]
    bot = [(0.985, 0.022), (0.92, 0.012), (0.80, -0.006), (0.62, -0.024), (0.20, -0.026), (0.10, -0.022), (0.05, -0.014), (0.015, -0.006)]
    fus = P(top + bot)
    windscreen = P([(0.085, 0.050), (0.115, 0.061), (0.160, 0.064), (0.150, 0.048), (0.110, 0.043)])
    windows = []
    for i in range(7):
        u = 0.235 + i * 0.058
        windows.append([X + (u - 0.011) * L0, Y - 0.046 * L0, X + (u + 0.011) * L0, Y - 0.024 * L0])
    wing = P([(0.36, -0.018), (0.52, -0.020), (0.64, -0.030), (0.70, -0.034), (0.66, -0.040), (0.50, -0.036), (0.40, -0.030)])
    winglet = P([(0.665, -0.034), (0.705, -0.034), (0.73, 0.012), (0.715, 0.012)])
    pylon = P([(0.66, 0.050), (0.74, 0.050), (0.73, 0.068), (0.68, 0.068)])
    nacelle = P([(0.60, 0.062), (0.62, 0.092), (0.78, 0.094), (0.80, 0.082), (0.79, 0.064), (0.62, 0.058)])
    intake = P([(0.598, 0.064), (0.608, 0.090), (0.62, 0.091), (0.612, 0.061)])
    fin = P([(0.80, 0.058), (0.90, 0.060), (0.985, 0.235), (0.945, 0.240), (0.865, 0.120)])
    rudder = P([(0.955, 0.050), (0.985, 0.040), (1.012, 0.232), (0.985, 0.235)])
    stab = P([(0.925, 0.232), (0.985, 0.248), (1.040, 0.250), (1.040, 0.236), (0.985, 0.230)])
    hinge = (X + 1.040 * L0, Y - 0.243 * L0)
    elev = P([(1.040, 0.250), (1.080, 0.247), (1.080, 0.240), (1.040, 0.236)])
    return dict(fus=fus, windscreen=windscreen, windows=windows, wing=wing, winglet=winglet, pylon=pylon, nacelle=nacelle,
                intake=intake, fin=fin, rudder=rudder, stab=stab, elev=elev, hinge=hinge)


PARTS = {  # callout anchor points in unit coords and default text
    'nose': ((0.03, 0.0), 'NOSE'),
    'cockpit': ((0.13, 0.058), 'COCKPIT · TWO PILOTS'),
    'cabin': ((0.40, 0.04), 'CABIN · 7 PASSENGERS'),
    'wing': ((0.55, -0.03), 'SWEPT WING'),
    'engine': ((0.70, 0.093), 'PW305A ENGINES ×2'),
    'fin': ((0.92, 0.16), 'VERTICAL FIN · RUDDER'),
    'stab': ((0.99, 0.25), 'HORIZONTAL STABILISER (T-TAIL)'),
    'elevator': ((1.06, 0.25), 'ELEVATOR · PITCH CONTROL'),
}


def draw_jet(L, cx, cy, length, pitch=0.0, elev_deg=0.0, a=1.0, elev_col=None, hide_elev=False, flutter=0.0, t=0.0, livery=True):
    """Draw the jet centred at (cx, cy). pitch in degrees (nose up positive). Supersampled for smooth edges."""
    S = 2
    big = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    L0 = length * S
    X, Y = cx * S - 0.5 * L0, cy * S + 0.10 * L0
    sh = jet_shapes(L0, X, Y)
    ang = -math.radians(pitch)
    pc = (cx * S, cy * S)
    R = lambda pts: _rot(pts, ang, *pc)
    white = (236, 240, 244); grey = (150, 160, 172); dark = (40, 48, 58)
    d.polygon(R(sh['wing']), fill=rgba((190, 198, 208), a))
    d.polygon(R(sh['fin']), fill=rgba(white, a))
    d.polygon(R(sh['rudder']), fill=rgba((215, 220, 228), a))
    d.polygon(R(sh['fus']), fill=rgba(white, a))
    if livery:  # cheat line
        u0, u1 = X + 0.02 * L0, X + 0.98 * L0
        band = [(u0 + 0.02 * L0, Y - 0.002 * L0), (u1, Y - 0.026 * L0), (u1, Y - 0.032 * L0), (u0 + 0.03 * L0, Y - 0.010 * L0)]
        d.polygon(R(band), fill=rgba((30, 36, 48), a))
    d.polygon(R(sh['windscreen']), fill=rgba(dark, a))
    for x0, y0, x1, y1 in sh['windows']:
        cxw, cyw = (x0 + x1) / 2, (y0 + y1) / 2
        oval = [(cxw + (x1 - x0) / 2 * math.cos(k / 12 * 2 * math.pi), cyw + (y1 - y0) / 2 * math.sin(k / 12 * 2 * math.pi)) for k in range(12)]
        d.polygon(R(oval), fill=rgba(dark, a))
    d.polygon(R(sh['winglet']), fill=rgba(grey, a))
    d.polygon(R(sh['pylon']), fill=rgba(grey, a))
    d.polygon(R(sh['nacelle']), fill=rgba((222, 226, 232), a))
    d.polygon(R(sh['intake']), fill=rgba(dark, a))
    d.polygon(R(sh['stab']), fill=rgba(white, a))
    if not hide_elev:
        hx, hy = sh['hinge']
        e = elev_deg + flutter * 14 * math.sin(t * 2 * math.pi * 6)
        ep = _rot(sh['elev'], math.radians(e), hx, hy)
        d.polygon(R(ep), fill=rgba(elev_col or (205, 212, 222), a))
    small = big.resize((W, H), Image.LANCZOS)
    L.alpha_composite(small)
    # return helpers to map unit coords to screen (for callouts)
    def to_screen(u, v):
        x, y = X + u * L0, Y - v * L0
        (x, y), = _rot([(x, y)], ang, *pc)
        return x / S, y / S
    return to_screen, sh


def r_jet(ctx, t):
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t)
    _heading(L, s.get('head', 'The aircraft'), s.get('title'), a)
    cx, cy, length = s.get('cx', 860), s.get('cy', 600), s.get('length', 1180)
    # pitch keyframes: (at, pitch_deg, elevator_deg)
    pitch, elev = 0.0, 0.0
    keys = [(ctx.T(k[0]),) + tuple(k[1:]) for k in s.get('pitch', [])]
    for (t0, p0, e0), (t1, p1, e1) in zip(keys, keys[1:]):
        if t >= t0:
            q = ease_in_out_sine(prog(t, t0, max(t1 - t0, 0.01)))
            pitch, elev = lerp(p0, p1, q), lerp(e0, e1, q)
    if keys and t < keys[0][0]:
        pitch, elev = keys[0][1], keys[0][2]
    hl_t = ctx.T(s['highlight_at']) if 'highlight_at' in s else None
    hot = hl_t is not None and t >= hl_t
    flutter = 0.0
    if 'flutter_at' in s:
        f0 = ctx.T(s['flutter_at']); flutter = ease(prog(t, f0, 3.0)) * (1 + 1.5 * prog(t, f0 + 3.0, 2.5))
    det_t = ctx.T(s['detach_at']) if 'detach_at' in s else None
    detached = det_t is not None and t >= det_t
    elev_col = None
    if hot:
        pulse = 0.5 + 0.5 * math.sin((t - hl_t) * 5)
        elev_col = tuple(int(lerp(c1, c2, pulse)) for c1, c2 in zip((205, 212, 222), RED))
    to_screen, sh = draw_jet(L, cx, cy, length, pitch, elev, a, elev_col, hide_elev=detached, flutter=min(flutter, 1.6), t=t)
    d = ImageDraw.Draw(L)
    # break-up: three elevator pieces peel away and tumble down-right with dashed trails
    if detached:
        p = prog(t, det_t, 3.2)
        hx, hy = to_screen(1.06, 0.243)
        for k in range(3):
            ang0 = [0.4, -0.2, 0.9][k]
            dx = lerp(0, [180, 300, 120][k], ease_out(p)); dy = lerp(0, [380, 520, 640][k], p * p)
            x, y = hx + dx, hy + dy
            seg = [(-28, -9), (28, -6), (26, 8), (-30, 7)]
            spin = ang0 + p * [4, -6, 8][k]
            poly = _rot([(x + u, y + v) for u, v in seg], spin, x, y)
            d.polygon(poly, fill=rgba(RED, a))
            glow_line(L, [(hx, hy), (hx + dx * 0.5, hy + dy * 0.25), (x, y)], RED, 2, a * 0.6, glow=False, dash=(10, 10))
        if p > 0.6:
            label_box(L, (hx - 260, min(hy + 560, H - 170)), s.get('detach_label', 'LEFT ELEVATOR · 3 PIECES · 1.3–3.8 MI AWAY'),
                      size=28, accent=RED, alpha=a * ease(prog(t, det_t + 2.0, 0.5)), mono=True)
    # callouts: (part, at[, text]) leader line from part to a label above/below
    for i, c in enumerate(s.get('callouts', [])):
        part, at = c[0], c[1]
        (u, v), txt = PARTS[part]
        txt = c[2] if len(c) > 2 else txt
        t0 = ctx.T(at); ca = ease(prog(t, t0, 0.5)) * a
        if 'callouts_off' in s:
            ca *= 1 - ease(prog(t, ctx.T(s['callouts_off']), 0.4))
        if ca <= 0: continue
        x, y = to_screen(u, v)
        up = v >= 0.04 or part in ('fin', 'stab', 'elevator', 'engine', 'cockpit')
        lx, ly = x + (-40 if part in ('elevator', 'stab') else 0), y + (-150 if up else 150)
        if part == 'elevator': lx, ly = x - 60, y - 230
        if part == 'stab': lx, ly = x - 260, y - 120
        if part == 'fin': lx, ly = x + 90, y + 40
        col = RED if part == 'elevator' else AMBER
        d.line([(x, y), (lx, ly)], fill=rgba(col, ca), width=2)
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=rgba(col, ca))
        anchor = 'r' if lx > W - 420 else 'l'
        label_box(L, (lx, ly - 22), txt, size=24, accent=col, alpha=ca, mono=True, anchor=anchor)
    # pitch readout
    if keys:
        draw_text(L, (W - 140, 330), f'{pitch:+.0f}°', size=72, weight='Bold', alpha=a, anchor='rm', mono=True)
        draw_text(L, (W - 140, 390), 'NOSE PITCH', size=20, color=DIM, alpha=a, anchor='rm', mono=True)
        draw_text(L, (W - 140, 470), f'{elev:+.0f}°', size=52, weight='Bold', color=RED, alpha=a, anchor='rm', mono=True)
        draw_text(L, (W - 140, 520), 'ELEVATOR', size=20, color=DIM, alpha=a, anchor='rm', mono=True)
    if flutter > 0.05 and not detached:
        label_box(L, (cx + 360, 300), 'FLUTTER: OSCILLATION GROWS', size=26, accent=RED, alpha=a * ease(prog(t, ctx.T(s['flutter_at']), 0.5)), mono=True)
    _note(L, s.get('note', 'Illustration · not to scale'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# ENVELOPE (illustrative)
# =========================================================================================
def r_envelope(ctx, t):
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'The flight envelope'), s.get('title', 'The higher you fly, the narrower the band.'), a)
    x0, x1, y0, y1 = 250, 1650, 930, 300  # plot box (speed right, altitude up)
    alt = lambda ft: y0 + (y1 - y0) * ft / 50000
    # illustrative true-airspeed curves (knots): stall rises with altitude, max speed falls above ~28k (Mach limit)
    def stall(ft): return 120 + 260 * (ft / 50000) ** 1.6
    def vmax(ft): return 330 + 160 * min(ft, 28000) / 28000 - (0 if ft < 28000 else 125 * ((ft - 28000) / 22000) ** 1.3)
    spd = lambda kt: x0 + (x1 - x0) * (kt - 100) / 450
    # axes
    d.line([(x0, y0), (x1, y0)], fill=rgba(DIM, a), width=2); d.line([(x0, y0), (x0, y1 - 20)], fill=rgba(DIM, a), width=2)
    for ft in range(0, 50001, 10000):
        d.line([(x0 - 8, alt(ft)), (x0, alt(ft))], fill=rgba(DIM, a), width=2)
        draw_text(L, (x0 - 16, alt(ft)), f'{ft // 1000}k ft', size=20, color=DIM, alpha=a, anchor='rm', mono=True)
    draw_text(L, (x1, y0 + 34), 'SPEED →', size=20, color=DIM, alpha=a, anchor='rm', mono=True)
    pdraw = ease_out(prog(t, 0.3, 2.0))
    fts = [f for f in range(0, 50001, 500) if f <= 50000 * pdraw]
    if len(fts) > 1:
        left = [(spd(stall(f)), alt(f)) for f in fts]; right = [(spd(vmax(f)), alt(f)) for f in fts]
        band = left + right[::-1]
        d.polygon(band, fill=rgba(CYAN, 0.10 * a))
        glow_line(L, left, AMBER, 4, a); glow_line(L, right, RED, 4, a)
    if pdraw > 0.9:
        draw_text(L, (spd(stall(12000)) - 20, alt(12000)), 'TOO SLOW: STALL', size=24, weight='SemiBold', color=AMBER, alpha=a, anchor='rm', mono=True)
        draw_text(L, (spd(vmax(12000)) + 20, alt(12000)), 'TOO FAST: OVERSPEED', size=24, weight='SemiBold', color=RED, alpha=a, anchor='lm', mono=True)
    ct = ctx.T(s.get('corner_at', 3))
    if t >= ct:
        ca = ease(prog(t, ct, 0.6)) * a
        cxp, cyp = (spd(stall(47500)) + spd(vmax(47500))) / 2, alt(47500)
        circle_mark(L, (cxp, cyp), 70, RED, ease_out(prog(t, ct, 0.8)), 4, ca)
        label_box(L, (cxp + 90, cyp - 40), 'COFFIN CORNER', size=28, accent=RED, alpha=ca, mono=True)
    # the dot: cruise at 35k, optional climb to 37k, optional overspeed excursion
    dt = ctx.T(s.get('dot_at', 1e9))
    if t >= dt:
        da = ease(prog(t, dt, 0.5)) * a
        ft = 35000 + 2000 * ease_in_out_sine(prog(t, ctx.T(s.get('climb_at', 1e9)), 2.0))
        mid = (stall(ft) + vmax(ft)) / 2
        kt = mid + (vmax(ft) - mid) * 1.6 * ease_in_out_sine(prog(t, ctx.T(s.get('over_at', 1e9)), 2.0))
        x, y = spd(kt), alt(ft)
        gl, gr = spd(stall(ft)), spd(vmax(ft))
        d.line([(gl, y), (gr, y)], fill=rgba(INK, 0.5 * da), width=2)
        draw_text(L, ((gl + gr) / 2, y + 30), f'{(vmax(ft) - stall(ft)):.0f} kt of margin', size=20, color=INK, alpha=da, anchor='mm', mono=True)
        over = kt > vmax(ft)
        r = 14
        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(RED if over else INK, da), outline=(0, 0, 0, int(200 * da)), width=3)
        draw_text(L, (x, y - 34), f'{ft:,.0f} FT', size=22, weight='Bold', alpha=da, anchor='mm', mono=True)
        if over:
            label_box(L, (x + 30, y + 40), 'OVERSPEED', size=30, accent=RED, alpha=da, mono=True)
    _note(L, s.get('note', 'Illustrative curves · not Learjet 60 data'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# ALTITUDE PROFILE
# =========================================================================================
def r_altitude(ctx, t):
    """spec: pts [(sec, ft)], events [(sec, label, at, color)], draw_at, draw_dur, unknown_after (sec)."""
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'Altitude'), s.get('title'), a)
    pts = s['pts']; s0, s1 = s.get('range', (pts[0][0], pts[-1][0]))
    x0, x1, y0, y1 = 200, 1500, 940, 300
    X = lambda sec: x0 + (x1 - x0) * (sec - s0) / (s1 - s0)
    Y = lambda ft: y0 + (y1 - y0) * ft / 40000
    for ft in range(0, 40001, 10000):
        d.line([(x0, Y(ft)), (x1, Y(ft))], fill=(255, 255, 255, int(18 * a)), width=1)
        draw_text(L, (x0 - 16, Y(ft)), f'{ft:,}', size=20, color=DIM, alpha=a, anchor='rm', mono=True)
    for tick in s.get('ticks', []):
        d.line([(X(tick[0]), y0), (X(tick[0]), y0 + 10)], fill=rgba(DIM, a), width=2)
        draw_text(L, (X(tick[0]), y0 + 30), tick[1], size=20, color=DIM, alpha=a, anchor='mm', mono=True)
    draw_text(L, (x0 - 16, y1 - 50), 'FEET', size=18, color=DIM, alpha=a, anchor='rm', mono=True)
    # animate the line: progress maps to time on the x axis
    t_d = ctx.T(s.get('draw_at', 0.5)); dd = s.get('draw_dur', ctx.dur * 0.7)
    if isinstance(dd, str):  # a time cue = when the line finishes drawing
        dd = max(0.5, ctx.T(dd) - t_d)
    p = prog(t, t_d, dd)
    tnow = s0 + (s1 - s0) * p
    # dense interpolation
    dense = []
    for (sa, fa), (sb, fb) in zip(pts, pts[1:]):
        n = max(2, int((sb - sa) * 2))
        for k in range(n):
            u = k / n; sec = lerp(sa, sb, u)
            if sec > tnow: break
            if sec < s0: continue
            wob = s.get('wobble', 0) * (0.7 * math.sin(sec * 0.31) + 0.3 * math.sin(sec * 0.83 + 1)) * (1 if fa == fb and fa > 30000 else 0)
            dense.append((sec, lerp(fa, fb, u) + wob, lerp(fa, fb, u)))
    unknown = s.get('unknown_after')
    solid = [(X(sec), Y(ft)) for sec, ft, _ in dense if unknown is None or sec <= unknown]
    dashed = [(X(sec), Y(ft)) for sec, ft, _ in dense if unknown is not None and sec >= unknown]
    if len(solid) > 1: glow_line(L, solid, RED if any(ft < 30000 for _, ft, _b in dense) else CYAN, 5, a)
    if len(dashed) > 1: glow_line(L, dashed, DIM, 3, a, glow=False, dash=(12, 10))
    if dense:
        sec, ft, base = dense[-1]
        x, y = X(sec), Y(ft)
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=rgba(INK, a))
        # readouts: altitude and vertical speed from the curve
        prev = [q for q in dense if q[0] <= sec - 3] or dense[:1]
        vs = (base - prev[-1][2]) / max(sec - prev[-1][0], 0.5) * 60
        lost = unknown is not None and sec > unknown
        draw_text(L, (1830, 360), 'NO DATA' if lost else f'{ft:,.0f}', size=72, weight='Bold', alpha=a, anchor='rm', mono=True)
        draw_text(L, (1830, 420), 'ALTITUDE · FT', size=20, color=DIM, alpha=a, anchor='rm', mono=True)
        col = RED if vs < -6000 else INK
        draw_text(L, (1830, 540), '—' if lost else f'{vs:+,.0f}', size=60, weight='Bold', color=col, alpha=a, anchor='rm', mono=True)
        draw_text(L, (1830, 595), 'VERTICAL SPEED · FT/MIN', size=20, color=DIM, alpha=a, anchor='rm', mono=True)
    for i, ev in enumerate(s.get('events', [])):
        sec, lab, at = ev[0], ev[1], ev[2]
        col = COL[ev[3] if len(ev) > 3 else 'amber']
        ea = ease(prog(t, ctx.T(at), 0.5)) * a
        if ea <= 0: continue
        x = X(sec)
        yy = 280 + (i % 3) * 64
        d.line([(x, yy + 40), (x, y0)], fill=rgba(col, 0.5 * ea), width=2)
        label_box(L, (x, yy), lab, size=22, accent=col, alpha=ea, mono=True, anchor='r' if x > 1150 else 'l')
    _note(L, s.get('note', 'Times approximate · NTSB briefing, FAA statement'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# EVEREST COMPARISON
# =========================================================================================
def r_everest(ctx, t):
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'Scale'), s.get('title', 'Almost the height of Everest. In about a minute.'), a)
    gy, top = 960, 260
    Y = lambda ft: gy - (gy - top) * ft / 36000
    # mountain silhouette (Everest 29,032 ft)
    pa = ease(prog(t, 0.3, 1.0)) * a
    m = [(300, gy), (520, Y(14000)), (640, Y(20000)), (760, Y(26500)), (840, Y(29032)), (900, Y(27000)), (1010, Y(21000)), (1150, Y(12000)), (1320, gy)]
    d.polygon(m, fill=rgba((70, 80, 96), pa))
    snow = [(700, Y(23500)), (760, Y(26500)), (840, Y(29032)), (900, Y(27000)), (950, Y(24000)), (880, Y(25000)), (820, Y(24200))]
    d.polygon(snow, fill=rgba((220, 228, 236), pa))
    draw_text(L, (840, Y(29032) - 30), 'MOUNT EVEREST · 29,032 FT', size=22, color=DIM, alpha=pa, anchor='mm', mono=True)
    d.line([(150, gy), (W - 150, gy)], fill=rgba(DIM, a), width=2)
    # the fall bar
    bx = 1500
    ft0, ft1 = s.get('from', 35250), s.get('to', 8750)
    fp = ease_in_out_sine(prog(t, ctx.T(s.get('fall_at', 1.5)), s.get('fall_dur', 4.0)))
    ft = lerp(ft0, ft1, fp)
    d.line([(bx, Y(ft0)), (bx, Y(ft))], fill=rgba(RED, a), width=10)
    for f, lab in ((ft0, f'{ft0:,} FT'), (ft1, f'{ft1:,} FT')):
        d.line([(bx - 30, Y(f)), (bx + 30, Y(f))], fill=rgba(INK, 0.6 * a), width=2)
        draw_text(L, (bx + 50, Y(f)), lab, size=24, alpha=a, anchor='lm', mono=True)
    # jet icon (small side view) at the bottom of the bar, nose down
    draw_jet(L, bx - 6, Y(ft) - 8, 150, pitch=-70 * min(1, fp * 4) if fp > 0 else 0, a=a, livery=False)
    if fp >= 1:
        label_box(L, (bx - 40, Y((ft0 + ft1) / 2)), f'{ft0 - ft1:,} FT', size=36, accent=RED, alpha=a * ease(prog(t, ctx.T(s.get('fall_at', 1.5)) + s.get('fall_dur', 4.0), 0.5)), anchor='r', mono=True)
    _note(L, s.get('note', 'FAA: 35,250 ft to 8,750 ft in a little over a minute'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# STORM CROSS-SECTION
# =========================================================================================
_storm_cache = {}


def _cloud_layer():
    if 'c' in _storm_cache:
        return _storm_cache['c']
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    rnd = random.Random(4)
    # tower
    for k in range(140):
        y = rnd.uniform(330, 960); spread = 120 + 160 * (1 - (y - 330) / 630) ** 0.3
        x = 760 + rnd.gauss(0, spread * 0.45)
        r = rnd.uniform(40, 95)
        g = int(lerp(120, 225, 1 - (y - 330) / 630))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(g, g + 4, g + 10, 255))
    # anvil
    for k in range(90):
        x = rnd.uniform(420, 1500); y = 300 + rnd.gauss(0, 22) + abs(x - 800) * 0.02
        r = rnd.uniform(30, 70)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(215, 220, 228, 255))
    c = c.filter(ImageFilter.GaussianBlur(14))
    # darken base
    shade = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shade)
    for y in range(600, 980, 4):
        sd.line([(0, y), (W, y)], fill=(10, 14, 20, int(110 * (y - 600) / 380)))
    c = Image.alpha_composite(c, Image.composite(shade, Image.new('RGBA', (W, H)), c.split()[3]))
    _storm_cache['c'] = c
    return c


def r_storm(ctx, t):
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    gy = 980
    ft2y = lambda ft: gy - (gy - 230) * ft / 50000
    ca = ease(prog(t, 0.2, 1.2)) * a
    cl = _cloud_layer().copy(); cl.putalpha(cl.split()[3].point(lambda v: int(v * ca * 0.92)))
    im.alpha_composite(cl)
    d.rectangle([0, gy, W, H], fill=rgba((24, 30, 26), a))
    # altitude scale left
    for ft in range(0, 50001, 10000):
        draw_text(L, (90, ft2y(ft)), f'{ft // 1000}k', size=20, color=DIM, alpha=a, anchor='rm', mono=True)
        d.line([(100, ft2y(ft)), (115, ft2y(ft))], fill=rgba(DIM, a), width=2)
    _heading(L, s.get('head', 'Inside a thunderstorm'), None, a)
    # temperature levels (approximate, tropical atmosphere)
    lv = [(15000, '0 °C · FREEZING LEVEL (APPROX.)', CYAN, s.get('zero_at', 1.5)),
          (31000, '≈ −40 °C · DROPLETS FREEZE ON THEIR OWN', AMBER, s.get('forty_at', 3.0))]
    for ft, lab, col, at in lv:
        la = ease(prog(t, ctx.T(at), 0.6)) * a
        if la <= 0: continue
        glow_line(L, [(130, ft2y(ft)), (W - 80, ft2y(ft))], col, 2, la, glow=False, dash=(16, 12))
        draw_text(L, (140, ft2y(ft) - 22), lab, size=22, weight='SemiBold', color=col, alpha=la, anchor='lm', mono=True)
    # updraft arrows + particles
    ua = ease(prog(t, ctx.T(s.get('updraft_at', 2.0)), 0.8)) * a
    if ua > 0:
        rnd = random.Random(9)
        for k in range(70):
            x = 760 + rnd.gauss(0, 110)
            sp = rnd.uniform(90, 160)
            y = gy - 40 - ((t * sp + rnd.uniform(0, 700)) % 700)
            ft = (gy - y) / (gy - 230) * 50000
            if ft > 31000:
                d.polygon([(x, y - 6), (x + 5, y), (x, y + 6), (x - 5, y)], fill=rgba((235, 245, 255), ua))
            else:
                d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=rgba(CYAN if ft > 15000 else (120, 170, 220), ua))
        for k in range(3):
            ax = 700 + k * 60; yy = 860 - ((t * 120 + k * 90) % 300)
            arrow(L, (ax, yy + 60), (ax, yy - 40), AMBER, 1.0, 5, ua * 0.8, 20)
        draw_text(L, (940, 820), 'UPDRAFTS', size=22, weight='SemiBold', color=AMBER, alpha=ua, anchor='lm', mono=True)
    # jet at cruise
    ja = ease(prog(t, ctx.T(s.get('jet_at', 4.0)), 0.6)) * a
    if ja > 0:
        jx = lerp(1500, 1120, ease_out(prog(t, ctx.T(s.get('jet_at', 4.0)), 6.0)))
        y35 = ft2y(35000)
        draw_jet(L, jx, y35 - 6, 170, a=ja, livery=False)
        L2 = new_layer()
        label_box(L2, (jx + 120, y35 + 18), '35,000 FT · −47 °C REPORTED · "LIGHT CLEAR ICE"', size=22, accent=RED, alpha=ja, mono=True,
                  anchor='l' if jx + 120 + 640 < W else 'r')
        L.alpha_composite(L2)
    _note(L, s.get('note', 'Illustration · levels approximate'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# DEBRIS RINGS
# =========================================================================================
def r_rings(ctx, t):
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'The debris'), s.get('title'), a)
    cx, cy, ppm = 960, 610, 105  # pixels per mile
    fa = ease(prog(t, 0.4, 0.8)) * a
    # main field 0.5 x 0.4 mi
    d.ellipse([cx - 0.25 * ppm, cy - 0.2 * ppm, cx + 0.25 * ppm, cy + 0.2 * ppm], fill=rgba(AMBER, 0.35 * fa), outline=rgba(AMBER, fa), width=2)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=rgba(RED, fa))
    label_box(L, (cx + 40, cy + 40), 'MAIN WRECKAGE · ½ × 0.4 MI', size=22, accent=AMBER, alpha=fa, mono=True)
    ra = ease(prog(t, ctx.T(s.get('ring_at', 2.0)), 1.0)) * a
    if ra > 0:
        band = new_layer(); bd = ImageDraw.Draw(band)
        r1, r2 = 1.3 * ppm, 3.8 * ppm
        bd.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=rgba(RED, 0.10 * ra))
        bd.ellipse([cx - r1, cy - r1, cx + r1, cy + r1], fill=(0, 0, 0, 0))
        L.alpha_composite(band)
        for r, lab in ((r1, '1.3 MI'), (r2, '3.8 MI')):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgba(RED, ra), width=3)
            draw_text(L, (cx + r * 0.71 + 10, cy - r * 0.71 - 10), lab, size=24, weight='Bold', color=RED, alpha=ra, anchor='lm', mono=True)
    pa = ease(prog(t, ctx.T(s.get('pieces_at', 3.5)), 0.6)) * a
    if pa > 0:
        for k, (ang, dist) in enumerate(((-2.4, 1.5), (-0.5, 2.6), (1.9, 3.5))):
            x, y = cx + math.cos(ang) * dist * ppm, cy + math.sin(ang) * dist * ppm
            d.rectangle([x - 14, y - 6, x + 14, y + 6], fill=rgba(INK, pa))
            draw_text(L, (x, y - 26), '?', size=26, weight='Bold', color=INK, alpha=pa, anchor='mm', mono=True)
        label_box(L, (cx - 160, 980 - 40), 'LEFT ELEVATOR · 3 PIECES · POSITIONS NOT RELEASED', size=22, accent=RED, alpha=pa, mono=True, anchor='m')
    d.line([(W - 330, H - 120), (W - 330 + ppm, H - 120)], fill=rgba(INK, 0.8 * a), width=3)
    draw_text(L, (W - 330 + ppm / 2, H - 146), '1 MILE', size=20, color=INK, alpha=0.8 * a, anchor='mm', mono=True)
    _note(L, s.get('note', 'Schematic · distances from NTSB briefing'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# TWO SEQUENCES
# =========================================================================================
def r_sequence(ctx, t):
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'Same wreckage. Two crashes.'), s.get('title'), a)
    cols = [(470, s.get('a_title', 'STORY A'), s['a'], s.get('a_at', 1.0)), (1450, s.get('b_title', 'STORY B'), s['b'], s.get('b_at', 5.0))]
    for cx, title, steps, at in cols:
        t0 = ctx.T(at)
        ta = ease(prog(t, t0, 0.5)) * a
        draw_text(L, (cx, 290), title, size=30, weight='Bold', color=AMBER, alpha=ta, anchor='mm', mono=True)
        for i, st in enumerate(steps):
            sa = ease(prog(t, t0 + 0.6 + i * s.get('step', 1.1), 0.5)) * a
            if sa <= 0: continue
            y = 370 + i * 130
            red = st.startswith('!'); txt = st.lstrip('!')
            box = [cx - 300, y, cx + 300, y + 86]
            d.rectangle(box, fill=rgba((10, 12, 16), 0.85 * sa), outline=rgba(RED if red else DIM, sa), width=3 if red else 2)
            draw_text(L, (cx, y + 43), txt, size=28, weight='SemiBold', color=RED if red else INK, alpha=sa, anchor='mm')
            if i < len(steps) - 1:
                arrow(L, (cx, y + 90), (cx, y + 126), DIM, 1.0, 3, sa, 14)
    jt = ctx.T(s.get('join_at', 10))
    ja = ease(prog(t, jt, 0.6)) * a
    if ja > 0:
        n = max(len(cols[0][2]), len(cols[1][2])); yb = 370 + n * 130 + 10
        for cx, *_ in cols:
            arrow(L, (cx, yb - 30), (960 + (cx - 960) * 0.25, yb + 40), RED, ease_out(prog(t, jt, 0.8)), 4, ja, 18)
        label_box(L, (960, yb + 50), s.get('join', 'THE SAME WRECKAGE'), size=32, accent=RED, alpha=ja, anchor='m', mono=True)
    _note(L, s.get('note', 'Possibilities, not findings · NTSB has not determined a cause'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# FRACTURE TYPES
# =========================================================================================
def r_fracture(ctx, t):
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'Reading the metal'), s.get('title', 'Metal remembers how it broke.'), a)
    # left: overload (rough, torn, necked)
    la = ease(prog(t, ctx.T(s.get('a_at', 0.8)), 0.6)) * a
    cx, cy = 560, 620
    if la > 0:
        rnd = random.Random(3)
        edge = [(cx - 230 + k * 23, cy + rnd.uniform(-38, 38)) for k in range(21)]
        d.polygon([(cx - 230, cy - 230)] + [(cx + 230, cy - 230)] + edge[::-1], fill=rgba((150, 158, 168), la))
        d.polygon([(cx - 230, cy + 260)] + [(cx + 230, cy + 260)] + [(x, y + 30) for x, y in edge[::-1]], fill=rgba((150, 158, 168), la))
        for k in range(160):
            x = rnd.uniform(cx - 220, cx + 220); y = rnd.uniform(cy - 210, cy - 40)
            d.point((x, y), fill=rgba((90, 96, 104), la))
        draw_text(L, (cx, cy + 320), 'OVERLOAD', size=34, weight='Bold', color=AMBER, alpha=la, anchor='mm', mono=True)
        draw_text(L, (cx, cy + 364), 'one violent moment · rough, torn, stretched', size=24, color=INK, alpha=la, anchor='mm')
    # right: fatigue (smooth zone with beach marks from an origin)
    ra = ease(prog(t, ctx.T(s.get('b_at', 4.0)), 0.6)) * a
    cx = 1360
    if ra > 0:
        d.rectangle([cx - 240, cy - 230, cx + 240, cy + 230], fill=rgba((150, 158, 168), ra))
        ox, oy = cx - 240, cy + 230
        grow = ease_out(prog(t, ctx.T(s.get('b_at', 4.0)) + 0.4, 3.0))
        for k in range(1, 12):
            r = k * 34 * grow
            d.arc([ox - r, oy - r, ox + r, oy + r], 270, 360, fill=rgba((90, 98, 110), ra), width=3)
        d.ellipse([ox - 8, oy - 8, ox + 8, oy + 8], fill=rgba(RED, ra))
        label_box(L, (ox + 20, oy + 20), 'ORIGIN', size=20, accent=RED, alpha=ra, mono=True)
        draw_text(L, (cx, cy + 320), 'FATIGUE', size=34, weight='Bold', color=AMBER, alpha=ra, anchor='mm', mono=True)
        draw_text(L, (cx, cy + 364), 'a crack that grew over time · "beach marks"', size=24, color=INK, alpha=ra, anchor='mm')
    _note(L, s.get('note', 'Illustration'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# POINTS (generic bulleted list) and CREW (two seats)
# =========================================================================================
def r_points(ctx, t):
    """items: [(text, at)]; '!' prefix = red, '~' prefix = dim."""
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', ''), s.get('title'), a)
    items = s['items']
    gap = min(130, 640 // max(len(items), 1))
    y = 320 + max(0, (5 - len(items))) * 30
    for txt, at in items:
        ia = ease(prog(t, ctx.T(at), 0.5)) * a
        if ia > 0:
            red = txt.startswith('!'); dim = txt.startswith('~'); txt2 = txt.lstrip('!~')
            col = RED if red else (DIM if dim else INK)
            dx = 30 * (1 - ease_out(prog(t, ctx.T(at), 0.5)))
            d.rectangle([150 + dx, y + 10, 162 + dx, y + 50], fill=rgba(RED if red else AMBER, ia))
            draw_text(L, (200 + dx, y + 30), txt2, size=s.get('size', 44), weight='Bold' if red else 'SemiBold', color=col, alpha=ia, anchor='lm')
        y += gap
    _note(L, s.get('note'), a)
    im.alpha_composite(L)
    return im


def _seat(L, d, cx, cy, col, a):
    d.rounded_rectangle([cx - 90, cy - 150, cx + 90, cy + 40], 30, fill=rgba(PANEL, a), outline=rgba(col, a), width=4)
    d.rounded_rectangle([cx - 120, cy + 30, cx + 120, cy + 110], 24, fill=rgba(PANEL, a), outline=rgba(col, a), width=4)
    d.ellipse([cx - 50, cy - 270, cx + 50, cy - 170], outline=rgba(col, a), width=4)


def r_crew(ctx, t):
    """seats: [dict(role, name, sub, at, color, duties=[...])] (left, right)."""
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'The flight deck'), s.get('title'), a)
    for k, st in enumerate(s['seats']):
        cx = 560 if k == 0 else 1360
        sa = ease(prog(t, ctx.T(st.get('at', 0.5 + k)), 0.6)) * a
        if sa <= 0: continue
        col = COL[st.get('color', 'amber')]
        _seat(L, d, cx, 560, col, sa)
        draw_text(L, (cx, 720), st['role'], size=34, weight='Bold', color=col, alpha=sa, anchor='mm', mono=True, tracking=3)
        if st.get('name'):
            draw_text(L, (cx, 775), st['name'], size=30, weight='SemiBold', alpha=sa, anchor='mm')
        for j, du in enumerate(st.get('duties', [])):
            da = ease(prog(t, ctx.T(st.get('at', 0.5 + k)) + 0.8 + j * 0.5, 0.4)) * a
            draw_text(L, (cx, 840 + j * 44), du, size=26, color=DIM, alpha=da, anchor='mm')
    _note(L, s.get('note'), a)
    im.alpha_composite(L)
    return im


RENDERERS = dict(jet=r_jet, envelope=r_envelope, altitude=r_altitude, everest=r_everest, storm=r_storm, rings=r_rings,
                 sequence=r_sequence, fracture=r_fracture, points=r_points, crew=r_crew)
