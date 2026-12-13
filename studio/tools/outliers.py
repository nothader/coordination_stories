#!/usr/bin/env python3
"""Find YouTube outliers: videos that beat their own channel's median views by the widest margin.

  outliers.py [--channels studio/research/channels.json] [--recent 15] [--depth 250] [--top 30]

For every channel it reads the uploads list with yt-dlp (flat: titles + view counts, newest first),
then ranks:
  ALL-TIME  every video by views / channel median            -> topics that are proven to pull
  RECENT    the newest --recent uploads by views / median     -> what is pulling right now
Films already made (studio/projects/*/brief.json titles) are listed so a topic is not repeated.
Writes studio/research/outliers_<date>.md and .json and prints the report.
"""
import argparse, concurrent.futures as cf, datetime, glob, json, os, statistics, subprocess, sys

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(STUDIO, 'research')


def uploads(handle, depth):
    url = f'https://www.youtube.com/@{handle}/videos'
    r = subprocess.run(['yt-dlp', '--flat-playlist', '--playlist-end', str(depth), '--ignore-errors', '--no-warnings',
                        '--print', '%(view_count)s|%(id)s|%(title)s', url], capture_output=True, text=True, timeout=300)
    vids = []
    for line in r.stdout.splitlines():
        v, _, rest = line.partition('|'); vid, _, title = rest.partition('|')
        if v.isdigit():
            vids.append(dict(views=int(v), id=vid, title=title))
    return handle, vids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--channels', default=os.path.join(RES, 'channels.json'))
    ap.add_argument('--recent', type=int, default=15); ap.add_argument('--depth', type=int, default=250)
    ap.add_argument('--top', type=int, default=30)
    a = ap.parse_args()
    chans = json.load(open(a.channels))['channels']
    rows_all, rows_recent, failed = [], [], []
    with cf.ThreadPoolExecutor(6) as ex:
        for handle, vids in ex.map(lambda c: uploads(c['handle'], a.depth), chans):
            if len(vids) < 10:
                failed.append(handle); continue
            med = statistics.median(v['views'] for v in vids) or 1
            for k, v in enumerate(vids):
                row = dict(v, channel=handle, ratio=round(v['views'] / med, 2), median=int(med), rank=k)
                rows_all.append(row)
                if k < a.recent:
                    rows_recent.append(row)
    rows_all.sort(key=lambda r: -r['ratio']); rows_recent.sort(key=lambda r: -r['ratio'])
    done = sorted({json.load(open(b)).get('title', '') for b in glob.glob(os.path.join(STUDIO, 'projects', '*', 'brief.json'))})
    today = datetime.date.today().isoformat()
    fmt = lambda r: f"{r['ratio']:5.1f}x  {r['views'] / 1e6:6.2f}M  {r['channel'][:18]:18}  {r['title'][:80]}  https://youtu.be/{r['id']}"
    out = [f'# Outliers · {today}', '', f'Channels: {len(chans) - len(failed)} read' + (f' (failed: {", ".join(failed)})' if failed else ''), '',
           f'## RECENT (newest {a.recent} per channel, views / channel median)', '```', *map(fmt, rows_recent[:a.top]), '```', '',
           '## ALL-TIME (views / channel median)', '```', *map(fmt, rows_all[:a.top]), '```', '',
           '## Already made', *[f'- {t}' for t in done]]
    os.makedirs(RES, exist_ok=True)
    md = os.path.join(RES, f'outliers_{today}.md')
    open(md, 'w').write('\n'.join(out) + '\n')
    json.dump(dict(date=today, recent=rows_recent[:100], all_time=rows_all[:100], done=done),
              open(md[:-3] + '.json', 'w'), indent=1, ensure_ascii=False)
    print('\n'.join(out)); print(f'\nwritten {md}')


if __name__ == '__main__':
    sys.exit(main())
