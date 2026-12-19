"""Expressive narration in a cloned voice (Chatterbox, open source, runs on CPU), with a clarity check.

Runs inside the voice environment (studio/tools/setup_voice.sh), called by tts.py:
    <venv>/bin/python tts_clone.py jobs.json
jobs.json = {"ref": "voice.wav", "exaggeration": 0.6, "cfg": 0.5, "temperature": 0.7, "wpm": 142,
             "items": [{"text": ..., "wav": out.wav, "json": out.json}, ...]}

Per paragraph:
  * numbers and dates are written out as words (the model garbles digits: "4:13" -> "four thirteen");
  * each sentence is voiced, transcribed back with Whisper and compared with the script; a sentence that
    does not match is voiced again (up to `tries`), and the clearest take is kept;
  * sentences are joined with short natural pauses, then lightly mastered (EQ, gentle compression);
  * narration pace: the paragraph is time-stretched (pitch and formants kept) to `wpm` words per minute,
    pauses included (documentary narration ~135-150; default 142 = the script's own word target);
  * word timings come from Whisper on the finished paragraph, mapped back onto the script's own words,
    so subtitles and '@word' cues keep the script's spelling ("4:13", "2024").
Writes <wav> (48 kHz mono 16-bit, what build.py reads) and <json> {"words": [[t0, t1, word], ...], "dur": s,
"clarity": 0..1}.
"""
import difflib, json, os, re, subprocess, sys, tempfile
import numpy as np, torch, torchaudio as ta
from num2words import num2words as nw

torch.set_num_threads(max(1, os.cpu_count() or 4))
SR_OUT = 48000
MASTER = ('highpass=f=75,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.5:g=2,'
          'acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2')


SAY = {'911': 'nine one one', '999': 'nine nine nine', '24/7': 'twenty four seven', 'DNA': 'D N A', 'FBI': 'F B I',
       'GPS': 'G P S', 'UVA': 'U V A', 'CCTV': 'C C T V', 'ID': 'I D', 'A.M.': 'A M', 'P.M.': 'P M', 'a.m.': 'A M', 'p.m.': 'P M'}


def speakable(t):
    for k, v in SAY.items():
        t = re.sub(r'(?<![\w.])' + re.escape(k) + r'(?![\w])', v, t)
    t = re.sub(r'\b(\d{1,2}):(\d{2})\s*([ap])\.?m\.?', lambda m: f'{nw(int(m[1]))} {nw(int(m[2])) if m[2] != "00" else ""} {m[3]} m', t, flags=re.I)
    t = re.sub(r'\b(\d{1,2}):(\d{2})\b', lambda m: nw(int(m[1])) + ' ' + (nw(int(m[2])) if m[2] != '00' else "o'clock"), t)
    t = re.sub(r'\$(\d[\d,]*)', lambda m: nw(int(m[1].replace(',', ''))) + ' dollars', t)
    t = re.sub(r'\b(1[0-9]|20)(\d{2})s\b', lambda m: re.sub(r'y$', 'ie', nw(int(m[0][:-1]), to='year')) + 's', t)
    t = re.sub(r'\b(1[89]|20)(\d{2})\b', lambda m: nw(int(m[0]), to='year'), t)
    t = re.sub(r'\b(\d+)(st|nd|rd|th)\b', lambda m: nw(int(m[1]), to='ordinal'), t)
    t = re.sub(r'\b\d[\d,]*(\.\d+)?\b', lambda m: nw(float(m[0].replace(',', '')) if m[1] else int(m[0].replace(',', ''))), t)
    t = t.replace('%', ' percent').replace('&', ' and ')
    return re.sub(r'(?<=\w)-(?=\w)', ' ', t)


def toks(s):
    return re.sub(r"[^a-z' ]", ' ', s.lower()).split()


def sentences(text):
    """Split at . ! ? (optionally closing a quote) followed by a space; never inside 99.9999 or after Dr. / Mr."""
    out, cur = [], ''
    for tok in re.split(r'(\s+)', text.strip()):
        cur += tok
        if re.search(r'[.!?]["”’]?$', tok) and not re.fullmatch(r'(Dr|Mr|Mrs|Ms|St|Jr|Sr|vs)\.', tok):
            out.append(cur.strip()); cur = ''
    if cur.strip():
        out.append(cur.strip())
    return out


def align(script, wwords):
    """Map Whisper word timings [(t0, t1, w)] onto the script's words (by their spoken form)."""
    sw = script.split()
    spoken = [toks(speakable(w)) for w in sw]           # each script word -> 0+ spoken tokens
    flat, owner = [], []
    for i, sp in enumerate(spoken):
        for t in sp:
            flat.append(t); owner.append(i)
    hyp = [toks(w)[0] if toks(w) else '' for _, _, w in wwords]
    t0 = [None] * len(sw); t1 = [None] * len(sw)
    for a, b, n in difflib.SequenceMatcher(None, flat, hyp, autojunk=False).get_matching_blocks():
        for k in range(n):
            i = owner[a + k]; s, e, _ = wwords[b + k]
            t0[i] = s if t0[i] is None else min(t0[i], s); t1[i] = e if t1[i] is None else max(t1[i], e)
    # fill gaps by interpolating between known neighbours
    end = wwords[-1][1] if wwords else 1.0
    known = [i for i in range(len(sw)) if t0[i] is not None]
    for i in range(len(sw)):
        if t0[i] is None:
            p = max([k for k in known if k < i], default=None); q = min([k for k in known if k > i], default=None)
            a = t1[p] if p is not None else 0.0; b = t0[q] if q is not None else end
            lo, hi = (p if p is not None else -1), (q if q is not None else len(sw))
            f0 = (i - lo) / (hi - lo); f1 = (i + 1 - lo) / (hi - lo)
            t0[i], t1[i] = a + (b - a) * f0, a + (b - a) * f1
    return [[round(t0[i], 3), round(t1[i], 3), sw[i]] for i in range(len(sw))]


def main():
    job = json.load(open(sys.argv[1]))
    from chatterbox.tts import ChatterboxTTS
    from faster_whisper import WhisperModel
    m = ChatterboxTTS.from_pretrained(device='cpu')
    asr = WhisperModel(job.get('asr_model', 'small.en'), device='cpu', compute_type='int8')
    ex, cfg, temp = job.get('exaggeration', 0.6), job.get('cfg', 0.5), job.get('temperature', 0.7)
    m.prepare_conditionals(job['ref'], exaggeration=ex)
    tries, good = job.get('tries', 3), job.get('good', 0.93)

    def hear(w):
        a = ta.functional.resample(w, m.sr, 16000)[0].numpy()
        return ' '.join(x.text for x in asr.transcribe(a, beam_size=1)[0])

    for n, it in enumerate(job['items']):
        parts, scores = [], []
        for s in sentences(it['text']):
            say = speakable(s); best = (-1.0, None)
            for k in range(tries):
                w = m.generate(say, exaggeration=ex, cfg_weight=cfg, temperature=temp)
                r = difflib.SequenceMatcher(None, toks(say), toks(speakable(hear(w))), autojunk=False).ratio()
                if r > best[0]:
                    best = (r, w)
                if r >= good:
                    break
            w = best[1][0]
            a = torch.nonzero(w.abs() > 0.004)
            if len(a):                                   # trim silence the model leaves around a sentence
                w = w[max(0, int(a[0]) - 240): int(a[-1]) + 1200]
            scores.append(best[0])
            gap = 0.55 if s.endswith(('"', '”')) or len(s) < 28 else 0.36
            parts += [w, torch.zeros(int(m.sr * gap))]
        x = torch.cat(parts[:-1])[None]
        tmp = tempfile.mktemp(suffix='.wav'); ta.save(tmp, x, m.sr)
        # narration pace: stretch (pitch kept) so the paragraph reads at the target words per minute
        wpm = len(toks(speakable(it['text']))) / (x.shape[1] / m.sr) * 60
        tempo = min(1.15, max(0.8, job.get('wpm', 142) / wpm)) if job.get('wpm') else job.get('tempo', 1.0)
        af = MASTER + (f',rubberband=tempo={tempo:.3f}:pitch=1:formant=preserved:pitchq=quality' if abs(tempo - 1) > 0.02 else '')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', af, '-ar', str(SR_OUT), '-ac', '1',
                        '-c:a', 'pcm_s16le', it['wav']], check=True)
        os.remove(tmp)
        y = subprocess.run(['ffmpeg', '-v', 'error', '-i', it['wav'], '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                           capture_output=True, check=True).stdout
        y = np.frombuffer(y, np.float32)
        segs, _ = asr.transcribe(y, beam_size=1, word_timestamps=True)
        ww = [(w.start, w.end, w.word) for sg in segs for w in (sg.words or [])]
        json.dump({'words': align(it['text'], ww), 'dur': len(y) / 16000, 'clarity': round(float(np.mean(scores)), 3)},
                  open(it['json'], 'w'))
        print(f'[{n + 1}/{len(job["items"])}] clarity {np.mean(scores):.2f}  pace {wpm:.0f}->{wpm * tempo:.0f} wpm  {it["text"][:50]}', flush=True)


if __name__ == '__main__':
    main()
