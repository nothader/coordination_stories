"""True-crime illustrations (vector, generated per frame).

Scene types (vis=...):
  phone      cell-site analysis: towers with coverage sectors, a phone moving along a path, each ping flashing
             the tower it hit and filling a timed call-record log
  document   a court filing / police report page: typed lines, [[redacted]] spans that black out on cue,
             {{highlighted}} phrases that a marker sweeps over on cue
  floorplan  scene plan from above: rooms, doors, numbered evidence markers that drop in on cue, movement paths
Everything here is schematic, not to scale; scenes say so on screen (note=...).
"""
import math, re
from PIL import ImageDraw
from gfx import *
from kit import COL, _base, _fade, _heading, _note

PAPER, PAPER_INK = (226, 222, 212), (28, 28, 30)
MARKER_YELLOW = (250, 204, 21)


# =========================================================================================
# PHONE / CELL-SITE ANALYSIS
# =========================================================================================
def _tower(d, x, y, a, col):
    d.polygon([(x, y - 30), (x - 16, y + 14), (x + 16, y + 14)], outline=rgba(col, a), fill=rgba(PANEL, a))
    d.line([(x, y - 30), (x, y + 14)], fill=rgba(col, a), width=2)
    d.line([(x - 10, y - 2), (x + 10, y - 2)], fill=rgba(col, a), width=2)


def r_phone(ctx, t):
    """spec: towers=[dict(x, y, label, r=230, sectors=[0, 120, 240])] (screen px, schematic),
    path=[(x, y), ...] the phone's route, pings=[dict(at, tower=index, time='21:14', text='call to ...')],
    places=[dict(x, y, label, at)], phone='SUSPECT PHONE', head, title, note.
    The phone travels the path from the first ping to the last; each ping flashes a line to its tower."""
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'Cell-site records'), s.get('title'), a)
    towers = s['towers']; pings = s.get('pings', [])
    # coverage sectors
    for i, tw in enumerate(towers):
        ta = ease(prog(t, ctx.T(tw.get('at', 0.3 + 0.2 * i)), 0.5)) * a
        if ta <= 0: continue
        r = tw.get('r', 230)
        hit = [p for p in pings if p['tower'] == i and t >= ctx.T(p['at'])]
        live = hit and t - ctx.T(hit[-1]['at']) < 2.2
        for az in tw.get('sectors', [0, 120, 240]):
            start = az - 90 - 55
            d.pieslice([tw['x'] - r, tw['y'] - r, tw['x'] + r, tw['y'] + r], start, start + 110,
                       fill=rgba(AMBER if live else CYAN, (0.16 if live else 0.07) * ta), outline=rgba(CYAN, 0.35 * ta), width=2)
        _tower(d, tw['x'], tw['y'], ta * 1.0, AMBER if hit else INK)
        draw_text(L, (tw['x'], tw['y'] + 40), tw.get('label', f'TOWER {i + 1}'), size=20, color=DIM, alpha=ta,
                  anchor='mm', mono=True)
    for pl in s.get('places', []):
        pa = ease(prog(t, ctx.T(pl.get('at', 0.5)), 0.5)) * a
        if pa <= 0: continue
        d.rectangle([pl['x'] - 7, pl['y'] - 7, pl['x'] + 7, pl['y'] + 7], fill=rgba(INK, pa))
        label_box(L, (pl['x'] + 18, pl['y']), pl['label'], size=22, accent=INK, alpha=pa, mono=True)
    # the phone
    path = s.get('path')
    if path and pings:
        t0, t1 = ctx.T(pings[0]['at']), ctx.T(pings[-1]['at'])
        p = ease_in_out_sine(prog(t, t0, max(t1 - t0, 0.01)))
        pa = ease(prog(t, t0 - 0.6, 0.5)) * a
        if pa > 0:
            glow_line(L, polyline_partial(path, p), RED, 3, 0.7 * pa, glow=False, dash=(14, 10))
            (x, y), _ = point_along(path, p) if p > 0 else (path[0], 0)
            for ping in pings:
                pt = ctx.T(ping['at'])
                if 0 <= t - pt < 1.6:
                    tw = towers[ping['tower']]; k = (t - pt) / 1.6
                    glow_line(L, [(x, y), (tw['x'], tw['y'])], AMBER, 3, (1 - k) * pa, glow=True)
                    rr = 14 + 60 * k
                    d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=rgba(AMBER, (1 - k) * pa), width=3)
            d.rounded_rectangle([x - 11, y - 18, x + 11, y + 18], 4, fill=rgba(INK, pa), outline=rgba(RED, pa), width=3)
            d.rectangle([x - 7, y - 12, x + 7, y + 8], fill=rgba(PANEL, pa))
            if s.get('phone'):
                label_box(L, (x - 24, y - 44), s['phone'], size=20, accent=RED, alpha=pa, anchor='r', mono=True)
    # call-record log
    lx, ly = s.get('log_x', 1330), 300
    shown = [pg for pg in pings if t >= ctx.T(pg['at'])]
    if pings:
        la = ease(prog(t, ctx.T(pings[0]['at']) - 0.4, 0.5)) * a
        d.rectangle([lx - 30, ly - 50, W - 80, ly + 60 + 64 * len(pings)], fill=rgba(PANEL, 0.85 * la), outline=rgba(FAINT, la), width=2)
        draw_text(L, (lx, ly - 20), s.get('log_head', 'CALL DETAIL RECORDS'), size=22, weight='Bold', color=DIM, alpha=la, mono=True, tracking=3)
        for j, pg in enumerate(shown):
            ea = ease(prog(t, ctx.T(pg['at']), 0.4)) * a
            y = ly + 34 + 64 * j
            draw_text(L, (lx, y), pg.get('time', ''), size=26, weight='Bold', color=AMBER, alpha=ea, mono=True)
            draw_text(L, (lx + 120, y), towers[pg['tower']].get('label', f"TOWER {pg['tower'] + 1}"), size=22, color=CYAN, alpha=ea, mono=True)
            if pg.get('text'):
                draw_text(L, (lx + 120, y + 28), pg['text'], size=20, color=INK, alpha=ea, mono=True)
    _note(L, s.get('note', 'Schematic · tower positions and coverage illustrative'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# DOCUMENT (court filing / police report) WITH REDACTIONS AND HIGHLIGHTS
# =========================================================================================
_TOK = re.compile(r'\[\[(.+?)\]\]|\{\{(.+?)\}\}|(\S+)')


def _tokens(text):
    """-> [(word, kind, group)]; kind '' | 'r' (redacted) | 'h' (highlighted); group numbers spans in order."""
    out, rg, hg = [], 0, 0
    for m in _TOK.finditer(text):
        if m.group(1):
            out += [(w, 'r', rg) for w in m.group(1).split()]; rg += 1
        elif m.group(2):
            out += [(w, 'h', hg) for w in m.group(2).split()]; hg += 1
        else:
            out.append((m.group(3), '', 0))
    return out


def r_document(ctx, t):
    """spec: doc='SUPERIOR COURT OF ... · CASE NO. ...', doc_title='AFFIDAVIT IN SUPPORT OF ARREST WARRANT',
    text=['text with [[redacted words]] and {{highlighted phrase}}', ...], redact_at=[at, ...] (one per [[ ]] span,
    else all at 1.0), highlight_at=[at, ...] (one per {{ }} span), source='Court filing, 2019 (public record)',
    size=30. The page types in line by line over type_dur seconds (0 = shown at once)."""
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    zoom = 1 + 0.04 * ease_in_out_sine(clamp(t / max(ctx.dur, 0.1)))
    pw = int(1180 * zoom)
    px = (W - pw) // 2
    m = int(70 * zoom); sz = int(s.get('size', 30) * zoom)
    f = font(sz, 'Regular', True)
    space = f.getlength(' ')
    ra = s.get('redact_at'); ha = s.get('highlight_at', [])
    type_dur = s.get('type_dur', 0)
    # lay the text out relative to the page top, then size the page to fit
    y = m + int(46 * zoom)
    head_y = y
    if s.get('doc_title'):
        y += int(56 * zoom) + int(30 * zoom)
    lines = []  # (y, [(x, w, word, kind, group)])
    for para in s['text']:
        x = m; row = []
        for word, kind, grp in _tokens(para):
            wl = f.getlength(word)
            if x + wl > pw - m and row:
                lines.append((y, row)); y += int(sz * 1.55); x = m; row = []
            row.append((x, wl, word, kind, grp)); x += wl + space
        if row:
            lines.append((y, row))
        y += int(sz * 1.55 * 1.5)
    ph = max(int(520 * zoom), y + int(60 * zoom))
    py = (H - ph) // 2 + int(20 * (1 - ease_out(prog(t, 0, 0.8))))
    d.rectangle([px + 10, py + 12, px + pw + 10, py + ph + 12], fill=rgba((0, 0, 0), 0.5 * a))
    d.rectangle([px, py, px + pw, py + ph], fill=rgba(PAPER, a))
    if s.get('doc'):
        draw_text(L, (px + pw // 2, py + m), s['doc'].upper(), size=int(22 * zoom), weight='Bold', color=PAPER_INK,
                  alpha=0.85 * a, anchor='mt', mono=True, tracking=2, shadow=False)
    if s.get('doc_title'):
        draw_text(L, (px + pw // 2, py + head_y), s['doc_title'].upper(), size=int(26 * zoom), weight='Bold', color=PAPER_INK,
                  alpha=a, anchor='mt', mono=True, shadow=False)
        ly_ = py + head_y + int(56 * zoom)
        d.line([(px + m, ly_), (px + pw - m, ly_)], fill=rgba(PAPER_INK, 0.6 * a), width=2)
    lines = [(py + ly, [(px + x, wl, w, k, g) for (x, wl, w, k, g) in row]) for ly, row in lines]
    n = max(len(lines), 1)
    for li, (ly, row) in enumerate(lines):
        la = a if not type_dur else ease(prog(t, 0.4 + type_dur * li / n, 0.3)) * a
        if la <= 0: continue
        for (x, wl, word, kind, grp) in row:
            if kind == 'h':
                at = ctx.T(ha[grp]) if grp < len(ha) else ctx.T(1.0)
                hp_ = ease_out(prog(t, at, 0.6))
                if hp_ > 0:
                    d.rectangle([x - 4, ly - 2, x + (wl + space) * hp_, ly + sz + 4], fill=rgba(MARKER_YELLOW, 0.75 * la))
            draw_text(L, (x, ly), word, size=sz, color=PAPER_INK, alpha=la, mono=True, shadow=False)
            if kind == 'r':
                at = ctx.T(ra[grp]) if ra and grp < len(ra) else ctx.T(1.0)
                rp = ease_out(prog(t, at, 0.35))
                if rp > 0:
                    d.rectangle([x - 3, ly - 3, x - 3 + (wl + space) * rp, ly + sz + 5], fill=rgba((8, 8, 10), la))
    if s.get('source'):
        draw_text(L, (px + pw - m, py + ph - int(30 * zoom)), s['source'], size=int(18 * zoom), color=PAPER_INK,
                  alpha=0.6 * a, anchor='rs', mono=True, shadow=False)
    _note(L, s.get('note'), a)
    im.alpha_composite(L)
    return im


# =========================================================================================
# FLOOR PLAN WITH EVIDENCE MARKERS
# =========================================================================================
def _marker(d, L, x, y, num, a, drop):
    y = y - 40 * (1 - drop)
    d.polygon([(x - 20, y + 16), (x + 20, y + 16), (x + 12, y - 22), (x - 12, y - 22)], fill=rgba(MARKER_YELLOW, a),
              outline=rgba((40, 32, 0), a))
    draw_text(L, (x, y - 2), str(num), size=22, weight='Bold', color=(20, 20, 20), alpha=a, anchor='mm', mono=True)


def r_floorplan(ctx, t):
    """spec: rooms=[dict(box=(x0, y0, x1, y1), label, at)], doors=[dict(x, y, w=70, side='h'|'v')] (gaps in walls,
    drawn as a swing arc), items=[dict(x, y, num, label, at, lx, ly)] numbered evidence markers,
    paths=[dict(pts, at, until, color='red', label)], head, title, note. Screen px; schematic."""
    s = ctx.spec
    im, L = _base(); a = _fade(ctx, t); d = ImageDraw.Draw(L)
    _heading(L, s.get('head', 'The scene'), s.get('title'), a)
    for i, rm in enumerate(s.get('rooms', [])):
        ra = ease(prog(t, ctx.T(rm.get('at', 0.2 + 0.15 * i)), 0.6)) * a
        if ra <= 0: continue
        x0, y0, x1, y1 = rm['box']
        d.rectangle([x0, y0, x1, y1], fill=rgba(PANEL, 0.7 * ra), outline=rgba(INK, 0.85 * ra), width=6)
        if rm.get('label'):
            draw_text(L, (x0 + 18, y0 + 16), rm['label'].upper(), size=20, weight='SemiBold', color=DIM, alpha=ra,
                      mono=True, tracking=3)
    for dr in s.get('doors', []):
        da = ease(prog(t, ctx.T(dr.get('at', 0.6)), 0.5)) * a
        if da <= 0: continue
        x, y, w = dr['x'], dr['y'], dr.get('w', 70)
        if dr.get('side', 'h') == 'h':
            d.rectangle([x, y - 5, x + w, y + 5], fill=rgba(BG, da))
            d.arc([x - w, y - w, x + w, y + w], 270, 360, fill=rgba(DIM, da), width=2)
            d.line([(x, y), (x, y - w)], fill=rgba(DIM, da), width=3)
        else:
            d.rectangle([x - 5, y, x + 5, y + w], fill=rgba(BG, da))
            d.arc([x - w, y - w, x + w, y + w], 0, 90, fill=rgba(DIM, da), width=2)
            d.line([(x, y), (x + w, y)], fill=rgba(DIM, da), width=3)
    for pth in s.get('paths', []):
        t0 = ctx.T(pth.get('at', 1.0)); t1 = ctx.T(pth['until']) if 'until' in pth else t0 + 3
        p = ease_in_out_sine(prog(t, t0, max(t1 - t0, 0.01)))
        if p <= 0: continue
        col = COL[pth.get('color', 'red')]
        glow_line(L, polyline_partial(pth['pts'], p), col, 4, a, glow=True, dash=(16, 10))
        (x, y), _ = point_along(pth['pts'], p)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=rgba(col, a))
        if pth.get('label') and p > 0.2:
            px_, py_ = pth['pts'][0]
            label_box(L, (px_ + 16, py_ - 30), pth['label'], size=22, accent=col, alpha=a * ease(prog(t, t0 + 0.4, 0.4)), mono=True)
    for i, it in enumerate(s.get('items', [])):
        t0 = ctx.T(it.get('at', 1.0 + 0.6 * i)); ia = ease(prog(t, t0, 0.3)) * a
        if ia <= 0: continue
        _marker(d, L, it['x'], it['y'], it.get('num', i + 1), ia, ease_out(prog(t, t0, 0.35)))
        if it.get('label'):
            label_box(L, (it['x'] + it.get('lx', 34), it['y'] + it.get('ly', -4)), it['label'], size=22, accent=AMBER,
                      alpha=ia * ease(prog(t, t0 + 0.3, 0.4)), mono=True)
    _note(L, s.get('note', 'Schematic · not to scale'), a)
    im.alpha_composite(L)
    return im


RENDERERS = dict(phone=r_phone, document=r_document, floorplan=r_floorplan)
