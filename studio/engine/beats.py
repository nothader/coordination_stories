"""Retention beat sheet: BEFORE -> BREAK -> CLIMB -> TURN -> LAND.

Rule of thumb: before you build, write the 5 beats in one line each. A beat you can't fill in is
where people will scroll. `check()` runs before every render and validates the *actual timed cut*:

  BEFORE  show who they were        -> decide the ending first, open on its opposite
  BREAK   interrupt the normal      -> the break lands in the first few lines (long form: <= ~30 s)
  CLIMB   raise the stakes per beat -> each beat costs more than the one before; flag plateaus
  TURN    show the moment it changes-> the idea / payoff enters at the turn, late in the runtime
  LAND    end higher than you began -> end on the peak or right after it; cut the outro
"""

# ---- the beat sheet comes from the project (beats.json) -----------------------------------
import json, os, re
import project

BEATS = project.BEATSHEET.get('beats', {})


def _beat_paras():
    """Paragraphs carrying each beat: '<!-- beat=break -->' markers in narration.md (tts.py records
    them), plus explicit ids or text snippets in beats.json 'paras'."""
    idx = os.path.join(project.B, 'tts', 'index.json')
    tts = json.load(open(idx)) if os.path.exists(idx) else []
    out = {k: [] for k in ('break', 'before', 'turn', 'land')}
    for i, it in enumerate(tts):
        for k in it.get('beats', []):
            out.setdefault(k, []).append(i)
    for k, v in project.BEATSHEET.get('paras', {}).items():
        for x in (v if isinstance(v, list) else [v]):
            if isinstance(x, int):
                out.setdefault(k, []).append(x)
            else:  # text snippet
                out.setdefault(k, []).extend(i for i, it in enumerate(tts) if x.lower() in it.get('text', '').lower())
    return out


BEAT_PARAS = _beat_paras()

# Stake intensity per scene mood (used for the CLIMB curve).
INTENSITY = {'calm': 1, 'hope': 1, 'sad': 2, 'tension': 3, 'dread': 4}

LIMITS = dict(break_max_s=30.0, outro_max_s=6.0, turn_min_frac=0.70, plateau_max_s=150.0)
LIMITS.update(project.STYLE.get('limits', {}))


def check(timeline, total, verbose=True):
    """timeline: list of dicts {start, end, mood, paras:[(idx,start,end)], chapter}. Returns (ok, report lines)."""
    rep, ok = [], True

    def flag(level, msg):
        nonlocal ok
        if level == 'FAIL':
            ok = False
        rep.append(f'[{level}] {msg}')

    # 1. every beat written, one line each
    for k in ('ending', 'before', 'break', 'climb', 'turn', 'land'):
        v = BEATS.get(k, '').strip()
        if not v:
            flag('FAIL', f'beat "{k}" is empty: that is where people will scroll')
        elif '\n' in v or len(v) > 160:
            flag('WARN', f'beat "{k}" is longer than one line; tighten it')
    for k in ('break', 'turn', 'land'):
        if not BEAT_PARAS.get(k):
            flag('FAIL', f'no paragraph is marked as the {k.upper()} beat (<!-- beat={k} --> in narration.md)')
    if not ok:
        if verbose:
            print('\n'.join(rep))
        return ok, rep
    pstart = {i: s for sc in timeline for (i, s, e) in sc['paras']}
    pend = {i: e for sc in timeline for (i, s, e) in sc['paras']}

    # 2. BREAK early
    b = min(pstart.get(i, 1e9) for i in BEAT_PARAS['break'])
    if b > LIMITS['break_max_s']:
        flag('FAIL', f'BREAK lands at {b:.1f}s (> {LIMITS["break_max_s"]:.0f}s). Move it into the first few lines.')
    else:
        flag('OK', f'BREAK lands at {b:.1f}s')

    # 3. CLIMB: stakes per chapter must rise until the turn (cold open = flash-forward, excluded)
    turn_t = min(pstart.get(i, 1e9) for i in BEAT_PARAS['turn'])
    curve, seen = [], set()
    for sc in timeline:
        c = sc.get('chapter') or '?'
        if c == 'COLD OPEN' or c in seen:
            continue
        seen.add(c)
        v = sc.get('stakes')
        if v is None:  # fall back to music mood
            v = max(INTENSITY.get(x.get('mood') or 'calm', 1) for x in timeline if x.get('chapter') == c)
        curve.append((c, v, sc['start']))
    rep.append('       CLIMB: ' + ' > '.join(f'{c[:18]}({v})' for c, v, _ in curve))
    peak = 0
    for c, v, st in curve:
        if st >= turn_t:
            break
        if v < peak:
            flag('WARN', f'CLIMB drops at "{c}" (stakes {v} after {peak}): this beat must cost more than the last')
        elif v == peak:
            flag('WARN', f'CLIMB plateaus at "{c}" (stakes {v}): same tension as the beat before')
        peak = max(peak, v)
    run_mood, run_start = None, 0
    for sc in timeline:
        if sc['start'] >= turn_t or sc.get('chapter') == 'COLD OPEN':
            continue
        m = INTENSITY.get(sc.get('mood') or 'calm', 1)
        if m != run_mood:
            run_mood, run_start = m, sc['start']
        elif sc['end'] - run_start > LIMITS['plateau_max_s']:
            flag('WARN', f'Pacing plateau: {sc["end"] - run_start:.0f}s at one intensity, ending at {sc["end"]/60:.1f} min. Vary the beat.')
            run_start = sc['end']

    # 4. TURN late
    frac = turn_t / max(total, 1)
    if frac < LIMITS['turn_min_frac']:
        flag('WARN', f'TURN at {frac:.0%} of runtime; it should come once the problem is fully set up')
    else:
        flag('OK', f'TURN at {turn_t/60:.1f} min ({frac:.0%} of runtime)')

    # 5. LAND: end on the peak, short outro
    last_word = max(pend.values())
    outro = total - last_word
    if outro > LIMITS['outro_max_s']:
        flag('FAIL', f'Outro runs {outro:.1f}s after the last line (> {LIMITS["outro_max_s"]:.0f}s). Cut it.')
    else:
        flag('OK', f'LAND: {outro:.1f}s after the final line')
    if verbose:
        print('\n'.join(['== RETENTION BEAT CHECK =='] + [f'  {k.upper():7} {v}' for k, v in BEATS.items()] + rep))
    return ok, rep
