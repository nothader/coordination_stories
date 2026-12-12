"""Generate narration audio per paragraph with edge-tts; store word timings."""
import asyncio, json, re, sys, hashlib, os, subprocess
import edge_tts, ssl
import edge_tts.communicate as _ec
# trust the environment's CA bundle (outbound HTTPS goes through a TLS-inspecting proxy)
_ca=os.environ.get('SSL_CERT_FILE') or '/root/.ccr/ca-bundle.crt'
if os.path.exists(_ca): _ec.SSL_CTX=ssl.create_default_context(cafile=_ca)
_PROXY=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
VOICE = os.environ.get('VOICE', 'en-US-AndrewNeural')
RATE = os.environ.get('RATE', '-6%')
OUT = sys.argv[2] if len(sys.argv) > 2 else 'build/tts'

def paragraphs(md):
    out = []; chap = None
    for block in re.split(r'\n\s*\n', open(md).read()):
        b = block.strip()
        if not b or b.startswith('---') or b.startswith('*A documentary'): continue
        if b.startswith('# '): continue
        if b.startswith('## '): chap = b[3:].strip(); out.append({'chapter': chap}); continue
        out.append({'text': re.sub(r'\*', '', b.replace('\n', ' ')), 'chapter_name': chap})
    return out

async def synth(text, path):
    c = edge_tts.Communicate(text, VOICE, rate=RATE, boundary='WordBoundary', proxy=_PROXY)
    words = []
    with open(path, 'wb') as f:
        async for ch in c.stream():
            if ch['type'] == 'audio': f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                words.append([ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7, ch['text']])
    return words

async def main():
    os.makedirs(OUT, exist_ok=True)
    items = paragraphs(sys.argv[1]); sem = asyncio.Semaphore(4)
    async def one(i, it):
        if 'text' not in it: return
        h = hashlib.md5((VOICE + RATE + it['text']).encode()).hexdigest()[:10]
        mp3 = f'{OUT}/{h}.mp3'; js = f'{OUT}/{h}.json'
        if not os.path.exists(js):
            async with sem:
                for k in range(4):
                    try: words = await synth(it['text'], mp3); break
                    except Exception as e: print('retry', i, e); await asyncio.sleep(3)
            dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3]))
            json.dump({'words': words, 'dur': dur}, open(js, 'w'))
        it['audio'] = mp3; it.update(json.load(open(js)))
    await asyncio.gather(*[one(i, it) for i, it in enumerate(items)])
    json.dump(items, open(f'{OUT}/index.json', 'w'), indent=1)
    tot = sum(it.get('dur', 0) for it in items)
    print(len(items), 'items', f'{tot/60:.1f} min narration')
asyncio.run(main())
