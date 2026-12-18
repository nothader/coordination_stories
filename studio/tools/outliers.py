#!/usr/bin/env python3
"""What is winning in true crime right now: outlier videos, their formats, titles and thumbnails.

  outliers.py [--channels studio/research/channels.json] [--depth 400] [--top 25] [--min-min 15] [--max-min 90]
              [--min-views 50000] [--thumbs 24]

For every channel it reads the uploads list with yt-dlp (one fast flat listing: views, duration, approximate
upload date, title). Only long-form uploads count (>= --min-min minutes; Shorts and clips are ignored).
A video's score is views / the channel's median long-form views, so a small channel's breakout counts as
much as a big channel's. Three windows:
  RECENT     uploaded in the last 30 days      -> what is pulling this month (also views per day)
  WINNING    uploaded 30-180 days ago          -> what won over the last 3-6 months (settled view counts)
  ALL-TIME   everything read                   -> cases and angles that are proven to pull
Channels have a type: 'doc' (narrated documentary channels: the FORMAT to beat - runtime, titles, thumbnails)
and 'news' (networks, court TV: which CASES are hot). Rankings show both, marked D / N; the patterns and the
thumbnail sheet come from doc channels only; HOT CASES lists names that recur across recent winners of both.
Compilations and marathons (> --max-min) and videos under --min-views are left out of the rankings.
Then the patterns behind the winners against every long-form upload in the same 6 months: runtime,
title shape (words, numbers, a person + a stake, questions, quotes, CAPS) and words that recur in winning
titles. The top --thumbs winners' thumbnails are downloaded to research/.cache/ (gitignored, never
published) with a contact sheet and measured traits (brightness, saturation, contrast, red share,
dominant colours) to read their thumbnail style from.
Films already made (studio/projects/*/brief.json titles) are listed so a case is not repeated.
Writes studio/research/trends_<date>.md and .json and prints the report.
"""
import argparse, collections, concurrent.futures as cf, datetime, glob, json, os, re, statistics, subprocess, sys

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(STUDIO, 'research')
CACHE = os.path.join(RES, '.cache')
TODAY = datetime.date.today()
STOP = set('a an the of in on at to and or for with from by was were is are his her their he she they it this that '
           'who what how why when after before into out up down as be had has have not no one my me we you i'.split())


def uploads(handle, depth):
    url = f'https://www.youtube.com/@{handle}/videos'
    r = subprocess.run(['yt-dlp', '--flat-playlist', '--playlist-end', str(depth), '--ignore-errors', '--no-warnings',
                        '--extractor-args', 'youtubetab:approximate_date',
                        '--print', '%(view_count)s|%(id)s|%(duration)s|%(upload_date)s|%(title)s', url],
                       capture_output=True, text=True, timeout=600)
    vids = []
    for line in r.stdout.splitlines():
        p = line.split('|', 4)
        if len(p) < 5 or not p[0].isdigit():
            continue
        try:
            date = datetime.datetime.strptime(p[3], '%Y%m%d').date()
        except ValueError:
            date = None
        dur = float(p[2]) if p[2] not in ('NA', 'None', '') else 0.0
        vids.append(dict(views=int(p[0]), id=p[1], dur=dur, date=date, title=p[4]))
    return handle, vids


GENERIC = set('murder murders trial case cases hearing parole missing wife husband mom dad life behind bars killer killers '
              'death row sentencing verdict jury police bodycam full episode crime crimes true family new update '
              'live day judge court found dead body home house girl boy woman man secret dark'.split())
ROLE = re.compile(r'\b(mom|mother|dad|father|wife|husband|girlfriend|boyfriend|teen|girl|boy|daughter|son|sister|brother|'
                  r'pastor|priest|cop|officer|deputy|nurse|doctor|teacher|coach|cheerleader|student|neighbor|neighbour|'
                  r'stepdad|stepmom|nanny|babysitter|heiress|millionaire|influencer|youtuber|tiktoker|model|stylist|'
                  r'hairstylist|soldier|ceo|family|couple|kids|children|baby)\b', re.I)


def clean_title(t, series):
    """Drop '| Channel' suffixes and a channel's recurring series prefix ('Prime Crime: ...')."""
    t = re.split(r'\s[|•]\s', t)[0].strip()
    m = re.match(r'^([^:]{3,40}):\s+(.+)$', t)
    if m and m.group(1).lower() in series:
        t = m.group(2)
    return t


def title_traits(t):
    words = t.split()
    return dict(
        words=len(words),
        number=bool(re.search(r'\d', t)),
        question=t.rstrip().endswith('?'),
        quote=bool(re.search(r'["“”]', t)),
        caps=any(len(w) > 2 and w.isupper() for w in words),
        colon=':' in t or ' - ' in t or ' | ' in t,
        role=bool(ROLE.search(t)),          # a person by role ("Mom", "Pastor", "Teen") = a person + a stake
        named=bool(re.search(r"\b[A-Z][a-z]+ [A-Z][a-z]+(?:'s)?\b", t)),   # a full name
        first_person=bool(re.search(r'\b(I|my|we)\b', t)),
    )


def pct(rows, key):
    return 100 * sum(1 for r in rows if r['traits'][key]) / max(1, len(rows))


def thumbs(rows, n):
    """Download winners' thumbnails, measure them, build a contact sheet."""
    from PIL import Image, ImageDraw, ImageStat
    d = os.path.join(CACHE, f'thumbs_{TODAY}'); os.makedirs(d, exist_ok=True)
    out, tiles = [], []
    for r in rows[:n]:
        f = os.path.join(d, r['id'] + '.jpg')
        if not os.path.exists(f):
            for q in ('maxresdefault', 'hqdefault'):
                c = subprocess.run(['curl', '-s', '-f', '--max-time', '30', '-o', f, f'https://i.ytimg.com/vi/{r["id"]}/{q}.jpg'])
                if c.returncode == 0 and os.path.getsize(f) > 5000:
                    break
        if not os.path.exists(f):
            continue
        im = Image.open(f).convert('RGB').resize((640, 360))
        hsv = im.convert('HSV'); h, s, v = [list(ch.getdata()) for ch in hsv.split()]
        st = ImageStat.Stat(im.convert('L'))
        red = sum(1 for hh, ss, vv in zip(h, s, v) if (hh < 12 or hh > 240) and ss > 120 and vv > 90) / len(h)
        yellow = sum(1 for hh, ss, vv in zip(h, s, v) if 25 < hh < 50 and ss > 120 and vv > 120) / len(h)
        pal = im.quantize(5).convert('RGB').getcolors(10) or []
        pal = ['#%02x%02x%02x' % c for _, c in sorted(pal, reverse=True)[:4]]
        m = dict(id=r['id'], channel=r['channel'], ratio=r['ratio'], title=r['title'], brightness=round(st.mean[0]),
                 contrast=round(st.stddev[0]), saturation=round(sum(s) / len(s)), red=round(100 * red, 1),
                 yellow=round(100 * yellow, 1), palette=pal)
        out.append(m)
        t = im.resize((480, 270)); dr = ImageDraw.Draw(t)
        dr.rectangle([0, 248, 480, 270], fill=(0, 0, 0)); dr.text((6, 252), f"{r['ratio']:.1f}x  {r['channel'][:20]}", fill=(255, 255, 255))
        tiles.append(t)
    if tiles:
        cols = 4; sheet = Image.new('RGB', (480 * cols, 270 * ((len(tiles) + cols - 1) // cols)))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % cols) * 480, (i // cols) * 270))
        sheet.save(os.path.join(CACHE, f'thumbs_{TODAY}.jpg'), quality=85)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--channels', default=os.path.join(RES, 'channels.json'))
    ap.add_argument('--depth', type=int, default=400, help='uploads read per channel (newest first)')
    ap.add_argument('--top', type=int, default=25); ap.add_argument('--min-min', type=float, default=15)
    ap.add_argument('--thumbs', type=int, default=24); ap.add_argument('--max-min', type=float, default=90)
    ap.add_argument('--min-views', type=int, default=50000)
    a = ap.parse_args()
    chans = json.load(open(a.channels))['channels']
    ctype = {c['handle']: c.get('type', 'doc') for c in chans}
    rows, failed = [], []
    with cf.ThreadPoolExecutor(6) as ex:
        for handle, vids in ex.map(lambda c: uploads(c['handle'], a.depth), chans):
            long = [v for v in vids if a.min_min * 60 <= v['dur'] <= a.max_min * 60]
            pre = collections.Counter(m.group(1).lower() for v in long for m in [re.match(r'^([^:]{3,40}):\s', v['title'])] if m)
            series = {k for k, c in pre.items() if c >= 3}
            if len(long) < 8:
                failed.append(handle); continue
            # baseline: long-form uploads old enough to have settled (>= 30 days), newest 60 of them
            settled = [v['views'] for v in long if v['date'] and (TODAY - v['date']).days >= 30][:60] or [v['views'] for v in long]
            med = statistics.median(settled) or 1
            for v in long:
                age = (TODAY - v['date']).days if v['date'] else 9999
                ct = clean_title(v['title'], series)
                rows.append(dict(v, channel=handle, type=ctype[handle], median=int(med), ratio=round(v['views'] / med, 2),
                                 age=age, per_day=int(v['views'] / max(1, age)), date=v['date'].isoformat() if v['date'] else None,
                                 clean=ct, traits=title_traits(ct)))
    ranked = [r for r in rows if r['views'] >= a.min_views]
    recent = sorted([r for r in ranked if r['age'] < 30], key=lambda r: -r['ratio'])
    winning = sorted([r for r in ranked if 30 <= r['age'] <= 180], key=lambda r: -r['ratio'])
    alltime = sorted(ranked, key=lambda r: -r['ratio'])
    six = [r for r in rows if r['age'] <= 180 and r['type'] == 'doc']   # the format to beat: doc channels only
    win_set = [r for r in sorted(six, key=lambda r: -r['ratio']) if r['ratio'] >= 1.5][:60] or sorted(six, key=lambda r: -r['ratio'])[:30]

    # patterns: winners vs everything in the same 6 months
    def mins(rs):
        return statistics.median(r['dur'] / 60 for r in rs) if rs else 0
    q = lambda rs, p: sorted(r['dur'] / 60 for r in rs)[int(p * (len(rs) - 1))] if rs else 0
    traits = ['role', 'named', 'number', 'question', 'quote', 'caps', 'colon', 'first_person']
    pat = dict(winners=len(win_set), baseline=len(six),
               runtime=dict(winners_median=round(mins(win_set), 1), winners_iqr=[round(q(win_set, 0.25), 1), round(q(win_set, 0.75), 1)],
                            all_median=round(mins(six), 1)),
               title_words=dict(winners=round(statistics.median(r['traits']['words'] for r in win_set), 1) if win_set else 0,
                                all=round(statistics.median(r['traits']['words'] for r in six), 1) if six else 0),
               traits={k: dict(winners=round(pct(win_set, k)), all=round(pct(six, k))) for k in traits})
    wc = collections.Counter(w for r in win_set for w in set(re.findall(r"[a-z']+", r['clean'].lower())) if w not in STOP and len(w) > 2)
    bc = collections.Counter(w for r in six for w in set(re.findall(r"[a-z']+", r['clean'].lower())) if w not in STOP and len(w) > 2)
    lift = sorted(((w, c, c / max(1, len(win_set)) / max(1e-9, bc[w] / max(1, len(six)))) for w, c in wc.items() if c >= 3),
                  key=lambda x: -x[2])[:20]
    pat['winning_words'] = [dict(word=w, in_winners=c, lift=round(l, 1)) for w, c, l in lift]

    # hot cases: capitalised names recurring in winners of the last 60 days (news + doc)
    hot = collections.defaultdict(list)
    for r in [r for r in ranked if r['age'] <= 60 and r['ratio'] >= 1.5]:
        for nm in set(re.findall(r"\b([A-Z][a-z]+(?:\s[A-Z][a-z]+)+)(?:'s|’s)?\b", r['clean'])):
            nm = re.sub(r'\s(Case|Trial|Murder|Murders|Story|Family|Update)$', '', nm)
            if nm.split()[0] in ('The', 'Inside', 'Where', 'Who', 'When', 'How', 'Why', 'New', 'Court', 'Police'):
                continue
            if all(w.lower() in GENERIC for w in nm.split()) or ' ' not in nm:
                continue
            if r not in hot[nm]:
                hot[nm].append(r)
    hot_cases = sorted(((k, v) for k, v in hot.items() if len(v) >= 2), key=lambda kv: -sum(r['views'] for r in kv[1]))[:15]
    pat['hot_cases'] = [dict(name=k, videos=len(v), channels=sorted({r['channel'] for r in v}),
                             views=sum(r['views'] for r in v), best=max(v, key=lambda r: r['ratio'])['id']) for k, v in hot_cases]

    docw = [r for r in winning + recent if r['type'] == 'doc']
    docw.sort(key=lambda r: -r['ratio'])
    th = thumbs(docw, a.thumbs)
    if th:
        pat['thumbnails'] = {k: round(statistics.median(m[k] for m in th), 1) for k in ('brightness', 'contrast', 'saturation', 'red', 'yellow')}

    done = {json.load(open(b)).get('title', '') for b in glob.glob(os.path.join(STUDIO, 'projects', '*', 'brief.json'))}
    mp = os.path.join(RES, 'made.json')
    made = json.load(open(mp)).get('films', []) if os.path.exists(mp) else []
    done = sorted(done | {f"{f['title']} (case: {f.get('case', '')})" for f in made})
    for h in pat['hot_cases']:   # flag hot cases we already covered
        h['made'] = any(h['name'].lower() in (f.get('case', '') + ' ' + f.get('title', '')).lower() for f in made)
    fmt = lambda r: (f"{'D' if r['type'] == 'doc' else 'N'} {r['ratio']:5.1f}x {r['views'] / 1e6:6.2f}M {int(r['dur'] // 60):3d}m {r['date'] or '?':10} "
                     f"{r['channel'][:16]:16} {r['title'][:78]}  https://youtu.be/{r['id']}")
    tr = pat['traits']
    out = [f'# True-crime trends · {TODAY}', '',
           f'Channels: {len(chans) - len(failed)} read' + (f' (too few long-form uploads: {", ".join(failed)})' if failed else ''),
           f'Long-form uploads read: {len(rows)} (>= {a.min_min:g} min). Score = views / channel median.', '',
           '## RECENT (last 30 days)', '```', *[fmt(r) + f'  ({r["per_day"]:,}/day)' for r in recent[:a.top]], '```', '',
           '## WINNING (30-180 days ago: the last 3-6 months)', '```', *map(fmt, winning[:a.top]), '```', '',
           '## ALL-TIME', '```', *map(fmt, alltime[:a.top]), '```', '',
           '## HOT CASES (names recurring in winners of the last 60 days; D = doc channel, N = news)',
           *[f'- {"(MADE) " if h.get("made") else ""}{h["name"]}: {h["videos"]} winning videos, {h["views"] / 1e6:.1f}M views ({", ".join(h["channels"])})  '
             f'https://youtu.be/{h["best"]}' for h in pat['hot_cases']], '',
           '## DOC-CHANNEL WINNERS, last 6 months (the format to beat)', '```',
           *map(fmt, sorted([r for r in ranked if r['type'] == 'doc' and r['age'] <= 180], key=lambda r: -r['ratio'])[:a.top]), '```', '',
           f'## What doc-channel winners share (top {pat["winners"]} of the last 6 months vs all {pat["baseline"]} doc uploads)',
           f'- Runtime: winners median {pat["runtime"]["winners_median"]} min (middle half {pat["runtime"]["winners_iqr"][0]}-'
           f'{pat["runtime"]["winners_iqr"][1]}), all uploads {pat["runtime"]["all_median"]} min',
           f'- Title length: {pat["title_words"]["winners"]} words (all: {pat["title_words"]["all"]})',
           *[f'- {k.replace("_", " ")}: {v["winners"]}% of winners vs {v["all"]}% of all' for k, v in tr.items()],
           '- Words that lift: ' + ', '.join(f'{x["word"]} ({x["lift"]}x)' for x in pat['winning_words']), '']
    if th:
        t = pat['thumbnails']
        out += ['## Winning doc-channel thumbnails (medians of the top ones)',
                f'- brightness {t["brightness"]}/255, contrast {t["contrast"]}, saturation {t["saturation"]}/255, '
                f'red {t["red"]}% of pixels, yellow {t["yellow"]}%',
                f'- contact sheet: research/.cache/thumbs_{TODAY}.jpg  (LOOK at it: faces, words, colours, framing)', '']
    out += ['## Already made', *[f'- {t}' for t in done]]
    os.makedirs(RES, exist_ok=True)
    md = os.path.join(RES, f'trends_{TODAY}.md')
    open(md, 'w').write('\n'.join(out) + '\n')
    strip = lambda rs: [{k: v for k, v in r.items() if k != 'traits'} for r in rs]
    json.dump(dict(date=str(TODAY), recent=strip(recent[:60]), winning=strip(winning[:60]), all_time=strip(alltime[:60]),
                   patterns=pat, thumbnails=th, done=done), open(md[:-3] + '.json', 'w'), indent=1, ensure_ascii=False)
    print('\n'.join(out)); print(f'\nwritten {md}')


if __name__ == '__main__':
    sys.exit(main())
