"""Narration -> per-paragraph TTS clips with word timings.

Two engines (style key "tts_engine"; default "auto" = "clone" when the narrator recording and the voice
environment are present, else "edge"):
  "edge"  (default) Microsoft Edge neural voices via edge-tts: fast, flat delivery.
  "clone" an expressive cloned narrator (Chatterbox, engine/tts_clone.py) from a reference recording, with
          numbers spoken as words, a Whisper clarity check per sentence and a narration-pace target.
          Needs the voice environment (tools/setup_voice.sh) and the reference: env NARRATOR_REF, else
          style "narrator_ref", else studio/voices/narrator.wav (never committed: the repo is public).
          Style keys: clone_exaggeration (0.5), clone_cfg (0.3), clone_wpm (142).

Reads <project>/narration.md, writes <project>/build/tts/{hash}.mp3/.json + index.json.
Markers (HTML comments, never spoken):
  right under a '## heading':   <!-- mood=tension stakes=6 -->
  right above a paragraph:      <!-- beat=break -->   (break | before | turn | land)
  a dramatic pause (b-roll, no voice) before the next paragraph:  <!-- pause=5 -->  (seconds)
"""
import asyncio, hashlib, json, os, re, ssl, subprocess, sys
import edge_tts
import edge_tts.communicate as _ec
import project

# trust a TLS-inspecting proxy's CA bundle when one is configured
_ca = os.environ.get('SSL_CERT_FILE') or '/root/.ccr/ca-bundle.crt'
if os.path.exists(_ca):
    _ec.SSL_CTX = ssl.create_default_context(cafile=_ca)
_PROXY = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')

VOICE = os.environ.get('VOICE') or project.STYLE.get('voice', 'en-US-AndrewNeural')
RATE = os.environ.get('RATE') or project.STYLE.get('rate', '-6%')
OUT = os.path.join(project.B, 'tts')
MD = os.path.join(project.P, 'narration.md')

META = re.compile(r'<!--([^\n]*?)-->')          # single-line markers only
COMMENT = re.compile(r'<!--.*?-->', re.S)       # any comment (help text) is never spoken


def _kv(s):
    return dict(re.findall(r'(\w+)\s*=\s*([^\s,]+)', s))


def paragraphs(md):
    out = []; chap = None; pending = []; pause = 0.0
    for block in re.split(r'\n\s*\n', open(md).read()):
        b = block.strip()
        if not b or b.startswith('---') or (b.startswith('*') and b.endswith('*') and not out):
            continue
        if b.startswith('# '):
            continue
        metas = [_kv(m) for m in META.findall(b)]
        b = COMMENT.sub('', b).strip()
        if b.startswith('## '):
            chap = b[3:].split('\n')[0].strip()
            it = {'chapter': chap}
            for m in metas:
                if 'mood' in m: it['mood'] = m['mood']
                if 'stakes' in m: it['stakes'] = int(m['stakes'])
            out.append(it); pending = []
            continue
        for m in metas:
            if 'beat' in m: pending.append(m['beat'])
            if 'pause' in m: pause += float(m['pause'])
            if out and 'chapter' in out[-1]:
                if 'mood' in m: out[-1]['mood'] = m['mood']
                if 'stakes' in m: out[-1]['stakes'] = int(m['stakes'])
        if not b:
            continue
        it = {'text': re.sub(r'\*', '', b.replace('\n', ' ')), 'chapter_name': chap}
        if pending:
            it['beats'] = pending; pending = []
        if pause:
            it['pause'] = round(pause, 2); pause = 0.0
        out.append(it)
    return out


async def synth(text, path):
    c = edge_tts.Communicate(text, VOICE, rate=RATE, boundary='WordBoundary', proxy=_PROXY)
    words = []
    with open(path, 'wb') as f:
        async for ch in c.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                words.append([ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7, ch['text']])
    return words


def duration(mp3):
    try:
        return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3]))
    except (OSError, subprocess.CalledProcessError):
        r = subprocess.run(['ffmpeg', '-i', mp3], capture_output=True, text=True)
        h, m, s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', r.stderr).groups()
        return int(h) * 3600 + int(m) * 60 + float(s)


ENGINE = os.environ.get('TTS_ENGINE') or project.STYLE.get('tts_engine', 'auto')
VOICE_PY = os.environ.get('VOICE_PY') or '/root/.cache/studio_voice/bin/python'
if ENGINE == 'auto':   # the cloned narrator whenever its recording and environment are here, else Edge
    ENGINE = 'clone' if os.path.exists(VOICE_PY) and any(r and os.path.exists(r) for r in (
        os.environ.get('NARRATOR_REF'), project.STYLE.get('narrator_ref'),
        os.path.join(project.STUDIO, 'voices', 'narrator.wav'))) else 'edge'


def narrator_ref():
    for r in (os.environ.get('NARRATOR_REF'), project.STYLE.get('narrator_ref'),
              os.path.join(project.STUDIO, 'voices', 'narrator.wav')):
        if r and os.path.exists(r):
            return r
    raise SystemExit('the channel narrator (the user\'s cloned voice) needs their recording: ask them to attach it, then run '
                     'bash studio/tools/setup_voice.sh <recording>  (or set NARRATOR_REF / tts_engine "edge" for a stand-in)')


def clone_main():
    import hashlib as hl
    os.makedirs(OUT, exist_ok=True)
    items = paragraphs(MD); ref = narrator_ref()
    params = dict(exaggeration=project.STYLE.get('clone_exaggeration', 0.5), cfg=project.STYLE.get('clone_cfg', 0.3),
                  temperature=0.7, wpm=project.STYLE.get('clone_wpm', 142), good=0.97, tries=5,
                  pronounce=project.BRIEF.get('pronounce', {}), names=project.BRIEF.get('names', []))
    key = hl.md5(open(ref, 'rb').read()).hexdigest()[:8] + json.dumps(params, sort_keys=True)
    todo = []
    for it in items:
        if 'text' not in it:
            continue
        h = hashlib.md5(('clone' + key + it['text']).encode()).hexdigest()[:10]
        it['audio'] = f'{OUT}/{h}.wav'; js = f'{OUT}/{h}.json'
        if not os.path.exists(js):
            todo.append(dict(text=it['text'], wav=it['audio'], json=js))
    if todo:
        if not os.path.exists(VOICE_PY):
            raise SystemExit(f'voice environment missing ({VOICE_PY}): run studio/tools/setup_voice.sh')
        job = os.path.join(OUT, 'clone_jobs.json')
        json.dump(dict(ref=ref, items=todo, **params), open(job, 'w'))
        print(f'voicing {len(todo)} paragraphs in the cloned narrator voice (about 10 s of work per second of speech)')
        subprocess.run([VOICE_PY, os.path.join(os.path.dirname(__file__), 'tts_clone.py'), job], check=True)
    for it in items:
        if 'text' in it:
            it.update(json.load(open(it['audio'][:-4] + '.json')))
    json.dump(items, open(f'{OUT}/index.json', 'w'), indent=1)
    tot = sum(it.get('dur', 0) for it in items)
    cl = [it['clarity'] for it in items if 'clarity' in it]
    print(len(items), 'items', f'{tot/60:.1f} min narration (cloned narrator, clarity {sum(cl)/max(1,len(cl)):.2f})')


async def main():
    os.makedirs(OUT, exist_ok=True)
    items = paragraphs(MD); sem = asyncio.Semaphore(4)

    async def one(i, it):
        if 'text' not in it:
            return
        h = hashlib.md5((VOICE + RATE + it['text']).encode()).hexdigest()[:10]
        mp3 = f'{OUT}/{h}.mp3'; js = f'{OUT}/{h}.json'
        if not os.path.exists(js):
            async with sem:
                for k in range(5):
                    try:
                        words = await synth(it['text'], mp3); break
                    except Exception as e:
                        print('retry', i, e); await asyncio.sleep(3)
                else:
                    raise RuntimeError(f'TTS failed for paragraph {i}')
            json.dump({'words': words, 'dur': duration(mp3)}, open(js, 'w'))
        it['audio'] = mp3; it.update(json.load(open(js)))

    await asyncio.gather(*[one(i, it) for i, it in enumerate(items)])
    json.dump(items, open(f'{OUT}/index.json', 'w'), indent=1)
    tot = sum(it.get('dur', 0) for it in items)
    print(len(items), 'items', f'{tot/60:.1f} min narration ({VOICE}, {RATE})')


if __name__ == '__main__':
    clone_main() if ENGINE == 'clone' else asyncio.run(main())
