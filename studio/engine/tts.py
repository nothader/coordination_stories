"""Narration -> per-paragraph neural TTS clips with word timings (edge-tts).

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
    asyncio.run(main())
