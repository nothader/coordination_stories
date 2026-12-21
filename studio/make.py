#!/usr/bin/env python3
"""Studio: one command per step, from a three-field brief to a finished documentary.

  make.py new "The Vanishing of <Name>" [--minutes 31] --subtitle "<town, state · date>"
  make.py status   <slug>           # script length vs target, images, beat check
  make.py images   <slug> ...       # = tools/commons.py (search / list / fetch / import-zip)
  make.py clips    <slug> ...       # = tools/clips.py: free video clips (Commons, Internet Archive) + add found media
  make.py plan     <slug> [--force] # write the automatic scene plan to scenes.py for hand-tuning
  make.py check    <slug>           # voice the script, then run the retention beat check only
  make.py stills   <slug>           # 3 stills per scene in build/stills (fast visual QA)
  make.py preview  <slug> [N]       # first N scenes with audio -> output/preview.mp4
  make.py render   <slug> [--force-beats]
  make.py package  <slug>           # thumbnails + tags.txt + title options from brief.json (outlier look)
  make.py publish  <slug>           # split output/<slug>.mp4 into checksummed parts for the Downloads page
  make.py cleanup  <slug> [--all]   # delete images + build cache (keeps output/ unless --all)
  make.py styles                    # list the style, looks and script structures (new rotates looks/structures/voices)
  make.py research                  # what is winning: outliers (30 d / 3-6 mo / all-time), hot cases, title +
                                    # thumbnail patterns of doc channels -> research/trends_<date>.md

Slug = folder under studio/projects/. Each render step voices new/changed paragraphs first.
"""
import datetime, json, os, re, shutil, subprocess, sys

STUDIO = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MINUTES, MINUTES_RANGE = 31, (28, 34)   # "new video": 28-34 min (doc-channel winners run 30-41)
ENGINE = os.path.join(STUDIO, 'engine')
PROJECTS = os.path.join(STUDIO, 'projects')


def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:48]


def proj(slug):
    p = slug if os.path.isdir(slug) else os.path.join(PROJECTS, slug)
    if not os.path.isfile(os.path.join(p, 'brief.json')):
        sys.exit(f'no project "{slug}" (expected {p}/brief.json); create it with: make.py new "<title>"')
    return os.path.abspath(p)


def style_of(p):
    b = json.load(open(os.path.join(p, 'brief.json')))
    st = json.load(open(os.path.join(STUDIO, 'styles', 'default.json')))
    f = os.path.join(STUDIO, 'styles', b.get('style', 'truecrime') + '.json')
    if os.path.exists(f):
        st.update(json.load(open(f)))
    return b, st


def engine(p, script, *args):
    env = dict(os.environ, DOC_PROJECT=p, PYTHONPATH=ENGINE)
    return subprocess.run([sys.executable, os.path.join(ENGINE, script), *args], env=env, cwd=ENGINE).returncode


NARRATION_TEMPLATE = """# {title}

*{style} documentary, target {minutes} min (about {words} words of narration).*

<!--
How this file is read (one paragraph = one narration clip, blank line between paragraphs):
  ## HEADING              starts a chapter (the cold open first, an epilogue last)
  <!- - mood=tension stakes=6 - ->   right under a heading: music mood (calm|hope|sad|tension|dread)
                           and stakes 1-10 (must rise chapter by chapter until the turn)
  <!- - beat=break - ->     right above the paragraph that carries a beat (break|before|turn|land)
Write short, spoken sentences. Quotes in "double quotes" become quote cards, big numbers become stat cards.
-->

## COLD OPEN
<!-- mood=dread -->

<!-- beat=break -->
(Open on the moment everything breaks, in the first two or three lines.)

## CHAPTER ONE: (WHO THEY WERE)
<!-- mood=calm stakes=1 -->

<!-- beat=before -->
(Show the normal: who, where, why it mattered.)

## CHAPTER TWO: (FIRST CRACK)
<!-- mood=tension stakes=3 -->

(Each chapter costs more than the one before.)

## CHAPTER THREE: (THE TURN)
<!-- mood=tension stakes=8 -->

<!-- beat=turn -->
(The idea or payoff that reframes everything, around 70-85% of the runtime.)

## EPILOGUE
<!-- mood=sad stakes=9 -->

<!-- beat=land -->
(End on the peak. One last line, then cut to black.)
"""


LOOKS = os.path.join(STUDIO, 'looks')
STRUCTURES = os.path.join(STUDIO, 'structures')


def _names(d):
    return sorted(f[:-5] for f in os.listdir(d) if f.endswith('.json'))


def _recent_choices(n=3):
    """Looks, structures and voices of the n most recently created projects (older briefs count as ember/flash_forward)."""
    briefs = []
    for d in os.listdir(PROJECTS):
        f = os.path.join(PROJECTS, d, 'brief.json')
        if os.path.exists(f):
            b = json.load(open(f))
            briefs.append((b.get('created') or '', os.path.getmtime(f), b))
    briefs.sort(key=lambda x: (x[0], x[1]), reverse=True)
    out = dict(look=[], structure=[], voice=[])
    for _, _, b in briefs[:n]:
        out['look'].append(b.get('look', 'ember'))
        out['structure'].append(b.get('structure', 'flash_forward'))
        out['voice'].append((b.get('style_overrides') or {}).get('voice', 'en-US-AndrewNeural'))
    return out


def _choose(options, avoid, seed):
    """First option (in a seed-shuffled order) not used recently; least recently used if all were."""
    import random
    order = list(options); random.Random(seed).shuffle(order)
    fresh = [o for o in order if o not in avoid]
    if fresh:
        return fresh[0]
    return max(order, key=lambda o: avoid.index(o))  # oldest use


def structure_template(title, style, minutes, words, sname, look):
    st = json.load(open(os.path.join(STRUCTURES, sname + '.json')))
    head = NARRATION_TEMPLATE.split('## COLD OPEN')[0].format(title=title, style=style, minutes=minutes, words=words)
    head += (f'<!--\nSTRUCTURE: {sname}. {st["about"]}\n'
             f'  Cold open:  {st["cold_open"]}\n  Chapters:   {st["chapter_names"]}\n'
             f'  Device:     {st["device"]}\n  Motif:      {st["motif"]}\n  Voice:      {st["voice"]}\n'
             f'  Ending:     {st["ending"]}\nLOOK: {look}. Keep the beats (before/break/climb/turn/land) and the fact rules.\n-->\n\n')
    body = []
    for c in st['chapters']:
        meta = f'mood={c["mood"]}' + (f' stakes={c["stakes"]}' if c.get('stakes') else '')
        body.append(f'## {c["heading"]}\n<!-- {meta} -->\n')
        if c.get('beat'):
            body.append(f'<!-- beat={c["beat"]} -->')
        body.append(c['hint'] + '\n')
    return head + '\n'.join(body)


def cmd_new(argv):
    import argparse, datetime, hashlib
    ap = argparse.ArgumentParser(prog='make.py new')
    ap.add_argument('title'); ap.add_argument('--minutes', type=float, default=DEFAULT_MINUTES); ap.add_argument('--style', default='truecrime')
    ap.add_argument('--subtitle', default=''); ap.add_argument('--slug')
    ap.add_argument('--look', help=f'visual look ({", ".join(_names(LOOKS))}); default: rotate, avoiding the last 3 films')
    ap.add_argument('--structure', help=f'script structure ({", ".join(_names(STRUCTURES))}); default: rotate')
    ap.add_argument('--voice', help='edge-tts voice; default: the look\'s voice, rotated away from recent films')
    a = ap.parse_args(argv)
    slug = a.slug or slugify(a.title)
    p = os.path.join(PROJECTS, slug)
    if os.path.exists(p):
        sys.exit(f'{p} already exists')
    if not os.path.exists(os.path.join(STUDIO, 'styles', a.style + '.json')):
        print(f'note: no style preset "{a.style}"; using defaults. Presets: {", ".join(list_styles())}')
    recent = _recent_choices()
    seed = int(hashlib.md5(slug.encode()).hexdigest()[:8], 16)
    look = a.look or _choose(_names(LOOKS), recent['look'], seed)
    structure = a.structure or _choose(_names(STRUCTURES), recent['structure'], seed + 1)
    for kind, name, d in (('look', look, LOOKS), ('structure', structure, STRUCTURES)):
        if not os.path.exists(os.path.join(d, name + '.json')):
            sys.exit(f'no {kind} "{name}": {", ".join(_names(d))}')
    ov = json.load(open(os.path.join(LOOKS, look + '.json')))['style_overrides']
    voices = [json.load(open(os.path.join(LOOKS, l + '.json')))['style_overrides'].get('voice') for l in _names(LOOKS)]
    if a.voice:
        ov['voice'] = a.voice
    elif ov.get('voice') in recent['voice']:
        ov['voice'] = _choose([v for v in voices if v], recent['voice'], seed + 2)
    os.makedirs(os.path.join(p, 'assets', 'img'))
    _, st = style_of_dict(a.style)
    words = int(a.minutes * st.get('film_wpm', 150) * 0.9)
    brief = dict(title=a.title, subtitle=a.subtitle, slug=slug, minutes=a.minutes, style=a.style, description='',
                 created=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S'), look=look, structure=structure,
                 sources=[], credits=[], style_overrides=ov)
    json.dump(brief, open(os.path.join(p, 'brief.json'), 'w'), indent=1)
    open(os.path.join(p, 'narration.md'), 'w').write(structure_template(a.title, a.style, a.minutes, words, structure, look))
    json.dump(dict(beats=dict(ending='', before='', **{'break': ''}, climb='', turn='', land=''), paras={}),
              open(os.path.join(p, 'beats.json'), 'w'), indent=1)
    print(f'created {p}\n  target: {a.minutes:g} min ~ {words} words | style: {a.style}\n'
          f'  look: {look} | structure: {structure} | voice: {ov.get("voice")} {ov.get("rate", "")}\n'
          f'  (recent films used looks {recent["look"]}, structures {recent["structure"]})')


def style_of_dict(name):
    st = json.load(open(os.path.join(STUDIO, 'styles', 'default.json')))
    f = os.path.join(STUDIO, 'styles', name + '.json')
    if os.path.exists(f):
        st.update(json.load(open(f)))
    return name, st


def list_styles():
    return sorted(f[:-5] for f in os.listdir(os.path.join(STUDIO, 'styles')) if f.endswith('.json') and f != 'default.json')


MADE = os.path.join(STUDIO, 'research', 'made.json')


def record_made(b, slug):
    """Keep a permanent list of films made (projects get cleaned up; research must still skip their cases)."""
    m = json.load(open(MADE)) if os.path.exists(MADE) else {'films': []}
    if not any(f.get('slug') == slug for f in m['films']):
        m['films'].append(dict(slug=slug, title=b.get('title', ''), case=b.get('case', b.get('title', '')),
                               date=datetime.date.today().isoformat()))
        json.dump(m, open(MADE, 'w'), indent=1, ensure_ascii=False)


def cmd_status(p):
    b, st = style_of(p)
    md = open(os.path.join(p, 'narration.md')).read()
    body = re.sub(r'<!--.*?-->', '', md, flags=re.S)
    body = '\n'.join(l for l in body.splitlines() if not l.startswith('#') and not (l.startswith('*') and l.endswith('*')))
    words = len(re.findall(r"[\w'’-]+", body))
    est = words / st.get('film_wpm', 150)
    imgs = len([f for f in os.listdir(os.path.join(p, 'assets', 'img')) if f.endswith('.jpg')]) if os.path.isdir(os.path.join(p, 'assets', 'img')) else 0
    print(f'{b["title"]}  [{b.get("style")}]')
    print(f'  script: {words} words -> ~{est:.1f} min (target {b.get("minutes")} min)')
    lo, hi = MINUTES_RANGE
    if not lo - 0.5 <= est <= hi + 0.5:
        print(f'  ! outside the default {lo}-{hi} min window: write to {lo}-{hi} min unless the brief asked otherwise')
    print(f'  images: {imgs} downloaded | scenes: {"scenes.py (hand-made)" if os.path.exists(os.path.join(p, "scenes.py")) else "autoplan"}')
    beats = json.load(open(os.path.join(p, 'beats.json'))).get('beats', {})
    missing = [k for k, v in beats.items() if not v.strip()]
    print('  beats: ' + ('all 6 written' if not missing else 'MISSING ' + ', '.join(missing)))


def cmd_plan(p, force):
    out = os.path.join(p, 'scenes.py')
    if os.path.exists(out) and not force:
        sys.exit(f'{out} exists (pass --force to overwrite)')
    code = ("import json, os, project, autoplan\n"
            "tts = json.load(open(os.path.join(project.B, 'tts', 'index.json')))\n"
            "ip = os.path.join(project.P, 'assets', 'images.json')\n"
            "imgs = json.load(open(ip)) if os.path.exists(ip) else {}\n"
            "cp = os.path.join(project.P, 'assets', 'clips.json')\n"
            "clips = json.load(open(cp)) if os.path.exists(cp) else {}\n"
            f"open({out!r}, 'w').write(autoplan.to_python(autoplan.plan(tts, imgs, project.STYLE, project.BRIEF, clips)))\n"
            "print('wrote', " + repr(out) + ")\n")
    env = dict(os.environ, DOC_PROJECT=p, PYTHONPATH=ENGINE)
    return subprocess.run([sys.executable, '-c', code], env=env, cwd=ENGINE).returncode


def cmd_package(p):
    """YouTube packaging from brief.json: thumbnails (outlier look), tags.txt, title options."""
    b = json.load(open(os.path.join(p, 'brief.json'))); slug = b.get('slug') or os.path.basename(p)
    o = os.path.join(p, 'output'); os.makedirs(o, exist_ok=True)
    sys.path.insert(0, os.path.join(STUDIO, 'tools')); import thumbnail
    for i, spec in enumerate(b.get('thumbnails', [])):
        spec = dict(spec); src = spec.get('source', f'output/{slug}.mp4')
        spec['source'] = src if os.path.isabs(src) else os.path.normpath(os.path.join(p, src))
        for key in ('panels', 'photos'):  # nested images resolve against the project too
            spec[key] = [dict(x, source=x['source'] if os.path.isabs(x['source']) else os.path.normpath(os.path.join(p, x['source'])))
                         if x.get('source') else x for x in spec.get(key) or []]
        out = os.path.join(o, f'thumbnail_{chr(65 + i)}.jpg'); thumbnail.make(spec, out)
        print(f'{out}  ({os.path.getsize(out) // 1024} KB)')
    tags = b.get('tags', [])
    if tags:
        line = ', '.join(tags)
        while len(line) > 500: tags = tags[:-1]; line = ', '.join(tags)  # YouTube's tag box limit
        txt = 'TAGS (paste into YouTube Studio > Tags):\n' + line + '\n'
        if b.get('title_options'):
            txt += '\nTITLE OPTIONS:\n' + '\n'.join('- ' + t for t in b['title_options']) + '\n'
        if b.get('hashtags'):
            txt += '\nHASHTAGS (first three show above the title):\n' + ' '.join(b['hashtags']) + '\n'
        open(os.path.join(o, 'tags.txt'), 'w').write(txt); print(os.path.join(o, 'tags.txt'), f'({len(line)} chars of tags)')
    return 0


def cmd_cleanup(p, everything):
    img = os.path.join(p, 'assets', 'img')
    n = len(os.listdir(img)) if os.path.isdir(img) else 0
    shutil.rmtree(img, ignore_errors=True); os.makedirs(img, exist_ok=True)
    clips = os.path.join(p, 'assets', 'clips')
    nc = len(os.listdir(clips)) if os.path.isdir(clips) else 0
    shutil.rmtree(clips, ignore_errors=True)
    shutil.rmtree(os.path.join(p, 'build'), ignore_errors=True)
    b = json.load(open(os.path.join(p, 'brief.json')))
    dsv = os.path.join(p, 'download_page', 'videos', b.get('slug') or os.path.basename(p))
    for f in (os.listdir(dsv) if os.path.isdir(dsv) else []):
        if f.startswith('part') and f.endswith('.zip'):
            os.remove(os.path.join(dsv, f))  # parts already live on the Downloads page
    if everything:
        shutil.rmtree(os.path.join(p, 'output'), ignore_errors=True)
    print(f'deleted {n} images, {nc} clips and the build cache' + (' and output/' if everything else ' (output/ kept)'))


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print(__doc__); return 0
    c, rest = sys.argv[1], sys.argv[2:]
    if c == 'new':
        return cmd_new(rest)
    if c == 'research':
        return subprocess.run([sys.executable, os.path.join(STUDIO, 'tools', 'outliers.py'), *rest]).returncode
    if c == 'styles':
        for s in list_styles():
            print(f'{s:12} {json.load(open(os.path.join(STUDIO, "styles", s + ".json"))).get("about", "")}')
        print('\nLOOKS (visual identity, rotated per film; --look to force)')
        for s in _names(LOOKS):
            print(f'  {s:14} {json.load(open(os.path.join(LOOKS, s + ".json"))).get("about", "")}')
        print('\nSTRUCTURES (script shape, rotated per film; --structure to force)')
        for s in _names(STRUCTURES):
            print(f'  {s:14} {json.load(open(os.path.join(STRUCTURES, s + ".json"))).get("about", "")}')
        print('\nRecent films:', _recent_choices())
        return 0
    if not rest:
        sys.exit(f'usage: make.py {c} <slug>')
    p = proj(rest[0]); extra = rest[1:]
    if c == 'images':
        sub = extra[0] if extra else 'list'
        return subprocess.run([sys.executable, os.path.join(STUDIO, 'tools', 'commons.py'), sub, p, *extra[1:]]).returncode
    if c == 'clips':
        sub = extra[0] if extra else 'list'
        return subprocess.run([sys.executable, os.path.join(STUDIO, 'tools', 'clips.py'), sub, p, *extra[1:]]).returncode
    if c == 'status':
        return cmd_status(p)
    if c == 'cleanup':
        return cmd_cleanup(p, '--all' in extra)
    if c == 'package':
        return cmd_package(p)
    if c == 'publish':
        b = json.load(open(os.path.join(p, 'brief.json'))); slug = b.get('slug') or os.path.basename(p)
        o = os.path.join(p, 'output')
        extra_files = [os.path.join(o, f) for f in ('youtube_description.txt', 'tags.txt', f'{slug}.srt', 'CREDITS.txt') if os.path.exists(os.path.join(o, f))]
        site = os.path.join(p, 'download_page')  # this film's own Downloads page
        shutil.rmtree(site, ignore_errors=True); os.makedirs(site)
        shutil.copy(os.path.join(STUDIO, 'downloads_site', 'index.html'), site)
        r = subprocess.run([sys.executable, os.path.join(STUDIO, 'tools', 'split.py'), os.path.join(o, f'{slug}.mp4'),
                            site, '--slug', slug, '--title', b['title'], '--extra', *extra_files]).returncode
        print(f'page files in {site}' + (f" (existing page: {b['download_page']})" if b.get('download_page') else ' (new page: publish, then save its slug as brief.json download_page)'))
        if r == 0:
            record_made(b, slug)
        return r
    if engine(p, 'tts.py'):
        sys.exit('TTS failed')
    if c == 'plan':
        return cmd_plan(p, '--force' in extra)
    flags = {'check': ['--check'], 'stills': ['--stills'], 'render': []}.get(c)
    if c == 'preview':
        flags = ['--preview', extra[0] if extra and extra[0].isdigit() else '8']
    if flags is None:
        sys.exit(f'unknown command {c}\n' + __doc__)
    if '--force-beats' in extra:
        flags.append('--force-beats')
    if '--only' in extra:
        flags += ['--only', extra[extra.index('--only') + 1]]
    return engine(p, 'build.py', *flags)


if __name__ == '__main__':
    sys.exit(main() or 0)
