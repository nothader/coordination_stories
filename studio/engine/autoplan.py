"""Automatic scene plan: narration (build/tts/index.json) + images -> list of scene dicts.

Used when a project has no scenes.py. It is a solid first cut, not a final edit: run
`make.py plan <slug>` to write it out as scenes.py and then hand-tune the scenes that matter
(maps, diagrams, annotations on key photos).

Rules
  * chapter heading        -> chapter card (mood/stakes from the heading's <!-- --> marker,
                              otherwise from the style's mood arc and rising stakes)
  * end of the cold open   -> title card (brief title, first photo)
  * quoted paragraph       -> typewriter quote card
  * paragraph with a big   -> stat card that counts the number up
    number
  * everything else        -> photos with Ken Burns moves; long passages crossfade 2-3 photos;
                              one short line from the passage is called out as a red label
  * last paragraph         -> closing title card, short tail (LAND <= 6 s)
  * dramatic pauses        -> 'breath' scenes (no voice, letterboxed b-roll, music swells): after each
                              chapter card, after the 'turn' beat, and wherever narration.md
                              has <!-- pause=N -->. Uses fetched clips first, then photos. Tune with the
                              style's "breath": {"auto", "after_chapter", "after_beat", "swell"}.
"""
import os, re
import project

ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen'.split()
SCENE_MAX_S = 24.0      # narration per scene before cutting to a new visual
CROSSFADE_S = 11.0      # add another photo every ~11 s inside a long scene
NUM = re.compile(r'(?<![\w.:])(?!\d+:\d)(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?!:\d)(?:\s*(%|percent|per cent|million|billion|thousand))?((?:\s+(?!and\b|but\b|or\b)[A-Za-z][\w-]*){1,3})?')
QUOTE = re.compile(r'["“]([^"”]{6,160})["”]')


def _chapter_parts(name, n):
    if ':' in name:
        a, b = name.split(':', 1)
        return a.strip().capitalize(), b.strip().title()
    return (f'Chapter {ONES[n] if n < len(ONES) else n}', name.title())


def _short_line(text):
    sents = [x.strip() for x in re.split(r'(?<=[.!?])\s+', text) if 8 <= len(x.strip()) <= 58]
    return min(sents, key=len) if sents else None


def _first_word(text):
    m = re.search(r'[A-Za-z][\w\-]{2,}', text)
    return '@' + m.group(0) if m else 0.4


def _number(text):
    best = None
    for m in NUM.finditer(text):
        raw, unit, tail = m.group(1), (m.group(2) or '').strip(), (m.group(3) or '').strip()
        try:
            v = float(raw.replace(',', ''))
        except ValueError:
            continue
        if 1900 <= v <= 2100 and not unit and ',' not in raw:  # a year, not a stat
            continue
        if v < 10 and not unit:
            continue
        score = (bool(tail or unit), v * (1e6 if unit in ('million',) else 1e9 if unit == 'billion' else 1))  # labelled numbers first
        if best is None or score > best[0]:
            best = (score, raw, unit, tail)
    if not best:
        return None
    _, raw, unit, tail = best
    if unit in ('%', 'percent', 'per cent'):
        return dict(value=raw + '%', label=tail or 'percent')
    if unit in ('million', 'billion', 'thousand'):
        return dict(value=f'{raw} {unit}', label=tail or '')
    v = float(raw.replace(',', ''))
    return dict(value=int(v) if v.is_integer() else raw, label=tail or '')


def plan(tts, imgs, style, brief, clips=None):
    S = []
    clips = clips or {}
    have_clips = sorted(int(k) for k, v in clips.items() if os.path.exists(os.path.join(project.P, v['file'])))
    cused = []
    bstyle = style.get('breath', {})

    def pick_clip(chapter):
        key = re.sub(r'[^a-z0-9]+', '-', (chapter or '').lower()).strip('-')
        pool = [k for k in have_clips if (clips[str(k)].get('group') or '') and clips[str(k)]['group'] in key] or have_clips
        fresh = [k for k in pool if k not in cused[-max(2, len(pool) - 1):]] or pool
        if not fresh:
            return None
        k = fresh[0]; cused.append(k)
        n = cused.count(k) - 1   # reuse a clip from a later point each time
        src = float(clips[str(k)].get('dur') or 0)
        skip = max(1.5, 0.12 * src) if src > 10 else 0   # sources often open on a title card or slate
        return dict(clip=k, start=round(skip + (n * 7.0) % max(1.0, src - skip - 8), 1) if src > 10 else 0, speed=0.85)

    def breath(dur):
        """A dramatic pause: no voice, b-roll only. Clips first, then photos."""
        if not (have or have_clips) or not bstyle.get('auto', True):
            return
        n = 2 if dur >= 4.5 else 1
        shots = []
        for _ in range(n):
            c = pick_clip(chapter)
            shots.append(c if c else dict(img=pick(chapter)))
        if any(x.get('img') is None and x.get('clip') is None for x in shots):
            return
        S.append(dict(paras=[], vis='breath', dur=round(dur, 1), shots=shots, mood=mood,
                      swell=bstyle.get('swell', 0.5)))
    have = sorted(int(k) for k, v in imgs.items() if os.path.exists(os.path.join(project.P, v['file'])))
    groups = {}
    for k in have:
        groups.setdefault(imgs[str(k)].get('group') or '', []).append(k)
    used = []

    def pick(chapter):
        key = re.sub(r'[^a-z0-9]+', '-', (chapter or '').lower()).strip('-')
        pool = [k for g, ks in groups.items() if g and (g in key or key.endswith(g)) for k in ks] or have
        fresh = [k for k in pool if k not in used[-max(3, len(pool) - 1):]] or pool
        k = fresh[0] if fresh else None
        if k is not None:
            used.append(k)
        return k

    moods = style.get('default_moods', ['calm', 'tension', 'dread'])
    chap_n = 0; chapter = None; in_cold = True; mood = moods[0]; chip = ''
    kb_moves = [dict(z0=1.04, z1=1.18, c0=(0.5, 0.5), c1=(0.52, 0.46)),
                dict(z0=1.2, z1=1.05, c0=(0.45, 0.5), c1=(0.55, 0.5)),
                dict(z0=1.06, z1=1.2, c0=(0.6, 0.5), c1=(0.4, 0.5)),
                dict(z0=1.15, z1=1.02, c0=(0.5, 0.4), c1=(0.5, 0.6))]
    paras = [(i, it) for i, it in enumerate(tts) if 'text' in it]
    last_i = paras[-1][0] if paras else -1
    title_done = False

    def flush(buf):
        if not buf:
            return
        ids = [i for i, _ in buf]
        text = ' '.join(it['text'] for _, it in buf)
        dur = sum(it.get('dur', 5) for _, it in buf)
        q = QUOTE.search(text) if len(buf) == 1 else None
        num = _number(text) if len(buf) == 1 else None
        last_vis = S[-1]['vis'] if S else None
        if q and len(q.group(1)) < 120 and last_vis != 'quote':
            S.append(dict(paras=ids, vis='quote', mood=mood, img=pick(chapter) if have else None,
                          lines=[dict(text=f'"{q.group(1).strip()}"', at=_first_word(q.group(1)), size=60 if len(q.group(1)) < 50 else 44,
                                      weight='Bold', color='white')],
                          sfx=[(0.0, 'static', 0.25)]))
            return
        if num and last_vis != 'stat':
            it = dict(value=num['value'], label=(num['label'] or chip.title())[:40], at=0.5, color='white')
            if isinstance(num['value'], int):
                it['fmt'] = '{:,.0f}'
            S.append(dict(paras=ids, vis='stat', items=[it], img=pick(chapter) if have else None, mood=mood,
                          sfx=[(0.5, 'hit', 0.35)]))
            return
        if not have:
            line = _short_line(text) or text[:80]
            S.append(dict(paras=ids, vis='quote', mood=mood, lines=[dict(text=line, at=0.3, size=48, weight='Bold', color='white')]))
            return
        k = pick(chapter)
        sc = dict(paras=ids, vis='photo', img=k, kb=kb_moves[len(S) % len(kb_moves)], chip=chip, mood=mood)
        if dur > CROSSFADE_S * 1.4 and len(have) > 2:
            seq = [(0, k)]
            for j in range(1, min(3, int(dur // CROSSFADE_S) + 1)):
                seq.append((f'f{j / (int(dur // CROSSFADE_S) + 1):.2f}', pick(chapter)))
            sc['seq'] = seq
        line = _short_line(text)
        if line and len(S) % 2 == 0:
            sc['ann'] = [dict(type='label', xy=(0.06, 0.82), text=line, at=_first_word(line), color='red', size=34)]
        S.append(sc)

    buf, acc = [], 0.0
    for i, it in enumerate(tts):
        if 'chapter' in it:
            flush(buf); buf, acc = [], 0.0
            name = it['chapter']
            if in_cold and not S and name.upper().startswith('COLD'):
                chapter = name; mood = it.get('mood', 'dread'); chip = ''
                continue
            if in_cold and S and not title_done:
                S.append(dict(paras=[], vis='title', title=brief.get('title', '').upper(), sub=brief.get('subtitle', '').upper(),
                              img=have[0] if have else None, mood=mood, dur=5.0,
                              sfx=[(0.0, 'riser', 0.4), (1.2, 'boom', 0.8)]))
                title_done = True
            in_cold = False
            if name.upper().startswith('EPILOGUE'):
                num_s, title = ('Epilogue', name.split(':', 1)[1].strip().title()) if ':' in name else ('', 'Epilogue')
            else:
                chap_n += 1
                num_s, title = _chapter_parts(name, chap_n)
            mood = it.get('mood') or moods[min(chap_n, len(moods) - 1)]
            stakes = it.get('stakes', chap_n)
            S.append(dict(paras=[], vis='chapter', num=num_s, title=title, sub=None, dur=4.2, stakes=stakes, mood=mood,
                          sfx=[(0.0, 'whoosh', 0.5), (0.7, 'hit', 0.55)]))
            chapter = name; chip = title.upper()
            breath(bstyle.get('after_chapter', 5.0))
            continue
        if 'text' not in it:
            continue
        if i == last_i:
            flush(buf); buf, acc = [], 0.0
            S.append(dict(paras=[i], vis='title', title=brief.get('title', '').upper(), sub=brief.get('subtitle', '').upper(),
                          img=pick(chapter) if have else None, mood=mood, tail=3.0,
                          foot='Sources and image credits are in the description.', sfx=[('end-3', 'boom', 0.6)]))
            continue
        if it.get('pause'):
            flush(buf); buf, acc = [], 0.0
            breath(float(it['pause']))
        d = it.get('dur', 5)
        standalone = bool(QUOTE.search(it['text'])) or bool(_number(it['text']))
        if buf and (acc + d > SCENE_MAX_S or standalone or len(buf) >= 3):
            flush(buf); buf, acc = [], 0.0
        buf.append((i, it)); acc += d
        if standalone:
            flush(buf); buf, acc = [], 0.0
        nxt = tts[i + 1] if i + 1 < len(tts) else {}
        if 'turn' in it.get('beats', []) and nxt and not nxt.get('pause') and 'chapter' not in nxt:
            flush(buf); buf, acc = [], 0.0
            breath(bstyle.get('after_beat', 4.0))
    flush(buf)
    if not title_done and S:
        S.insert(min(1, len(S)), dict(paras=[], vis='title', title=brief.get('title', '').upper(), sub=brief.get('subtitle', '').upper(),
                                      img=have[0] if have else None, mood=mood, dur=5.0, sfx=[(0.0, 'riser', 0.4), (1.2, 'boom', 0.8)]))
    for sc in S:
        if sc.get('img') is None:
            sc.pop('img', None)
    return S


def to_python(S):
    """Render a plan as an editable scenes.py."""
    lines = ['"""Scene plan (generated by autoplan.py, then hand-tuned). Edit freely: this file now overrides autoplan."""', '',
             'S = [']
    for sc in S:
        lines.append(f'    {sc!r},')
    lines.append(']')
    return '\n'.join(lines) + '\n'
