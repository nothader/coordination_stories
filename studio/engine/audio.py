"""Procedural score + sound design + mixing. Everything is synthesized here (no third-party audio)."""
import numpy as np
from scipy import signal

SR = 48000
rng = np.random.default_rng(1234)


def t_arr(dur):
    return np.arange(int(dur * SR)) / SR


def env_adsr(n, a=0.01, d=0.1, s=0.7, r=0.3):
    A, D, R = int(a * SR), int(d * SR), int(r * SR)
    S = max(0, n - A - D - R)
    e = np.concatenate([np.linspace(0, 1, A, False), np.linspace(1, s, D, False), np.full(S, s), np.linspace(s, 0, R)])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def lp(x, fc, order=2):
    b, a = signal.butter(order, min(fc / (SR / 2), 0.99), 'low')
    return signal.lfilter(b, a, x, axis=0)


def hp(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), 'high')
    return signal.lfilter(b, a, x, axis=0)


def bp(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), min(hi / (SR / 2), 0.99)], 'band')
    return signal.lfilter(b, a, x, axis=0)


def noise(n):
    return rng.standard_normal(n).astype(np.float64)


_ir_cache = {}


def reverb(x, decay=2.5, mix=0.3, seed=0):
    """Stereo convolution reverb with synthetic IR. x: (n,) or (n,2)."""
    key = (decay, seed)
    if key not in _ir_cache:
        r = np.random.default_rng(seed)
        n = int(decay * SR)
        tt = np.arange(n) / SR
        env = np.exp(-6.9 * tt / decay)
        irL = r.standard_normal(n) * env; irR = r.standard_normal(n) * env
        irL = lp(irL, 6000); irR = lp(irR, 6000)
        irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())
        _ir_cache[key] = (irL, irR)
    irL, irR = _ir_cache[key]
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    wl = signal.fftconvolve(x[:, 0], irL)[:len(x) + len(irL) - 1]
    wr = signal.fftconvolve(x[:, 1], irR)[:len(x) + len(irR) - 1]
    dry = np.pad(x, ((0, len(wl) - len(x)), (0, 0)))
    return dry * (1 - mix) + np.stack([wl, wr], 1) * mix


def stereo(x, pan=0.0):
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    return np.stack([x * l, x * r], 1)


def norm(x, peak=0.9):
    m = np.abs(x).max() or 1
    return x / m * peak


# =====================================================================================
# SFX
# =====================================================================================
def sfx_boom(dur=4.0):
    tt = t_arr(dur)
    f = 55 * np.exp(-tt * 1.2) + 28
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-tt * 1.1)
    crack = lp(noise(len(tt)), 2500) * np.exp(-tt * 9) * 0.7
    rumble = lp(noise(len(tt)), 120) * np.exp(-tt * 0.8) * 2.5
    x = np.tanh((body * 1.2 + crack + rumble) * 1.5)
    return norm(reverb(x, 3.5, 0.35), 0.95)


def sfx_hit(dur=5.0, root=36.7):
    """Cinematic 'braam': detuned low saws with filter sweep."""
    tt = t_arr(dur)
    x = np.zeros_like(tt)
    for k, det in enumerate([0, 0.07, -0.05, 12.02, 7.0]):
        f = root * 2 ** (det / 12)
        x += signal.sawtooth(2 * np.pi * f * tt + k) * (0.6 if det < 12 else 0.25)
    x = lp(x, 900) * np.exp(-tt * 0.7) * env_adsr(len(tt), 0.02, 0.3, 0.8, 1.5)
    sub = np.sin(2 * np.pi * root / 2 * tt) * np.exp(-tt * 0.8)
    x = np.tanh(x * 1.4 + sub)
    return norm(reverb(x, 4.0, 0.4, 1), 0.9)


def sfx_whoosh(dur=1.4, up=True):
    tt = t_arr(dur)
    n = noise(len(tt))
    out = np.zeros_like(tt)
    seg = 256
    fc = np.linspace(300, 4000, len(tt)) if up else np.linspace(4000, 300, len(tt))
    # time-varying bandpass approximated by blocks
    for i in range(0, len(tt), seg * 8):
        j = min(len(tt), i + seg * 8)
        c = fc[(i + j) // 2]
        out[i:j] = bp(n[max(0, i - 2000):j], c * 0.6, c * 1.4)[-(j - i):]
    e = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 2
    x = out * e
    st = np.stack([x * np.linspace(1, 0.3, len(x)), x * np.linspace(0.3, 1, len(x))], 1)
    return norm(reverb(st, 1.5, 0.25, 2), 0.6)


def sfx_riser(dur=3.0):
    tt = t_arr(dur)
    f = 80 * (2 ** (tt / dur * 3))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4
    n = hp(noise(len(tt)), 1500) * (tt / dur) ** 2 * 0.5
    x = (tone + n) * (tt / dur) ** 1.5
    return norm(reverb(x, 2.0, 0.3, 3), 0.7)


def sfx_tick(n=1):
    dur = 0.06
    tt = t_arr(dur)
    x = bp(noise(len(tt)), 2000, 7000) * np.exp(-tt * 120) + np.sin(2 * np.pi * 3000 * tt) * np.exp(-tt * 200) * 0.3
    return norm(x, 0.5)


def sfx_type():
    tt = t_arr(0.04)
    return norm(bp(noise(len(tt)), 1500, 6000) * np.exp(-tt * 180), 0.25)


def sfx_static(dur=2.0):
    tt = t_arr(dur)
    x = bp(noise(len(tt)), 800, 5000) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt) ** 2)
    beep = np.sin(2 * np.pi * 1200 * tt) * ((tt > dur - 0.25) & (tt < dur - 0.1)) * 0.5
    e = env_adsr(len(tt), 0.05, 0.1, 0.8, 0.3)
    return norm((x * 0.5 + beep) * e, 0.5)




def sfx_creak(dur=3.5):
    tt = t_arr(dur)
    f = 140 + 60 * np.sin(2 * np.pi * 0.4 * tt) + 30 * np.sin(2 * np.pi * 1.3 * tt)
    pulses = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.97).astype(float)
    x = bp(pulses + 0.05 * noise(len(tt)), 200, 1800) * env_adsr(len(tt), 0.4, 0.3, 0.8, 1.0)
    return norm(reverb(x, 3.0, 0.5, 5), 0.5)


def sfx_heartbeat(bpm=62, dur=6):
    tt = t_arr(dur)
    x = np.zeros_like(tt)
    beat = 60 / bpm
    k = t_arr(0.18)
    thump = np.sin(2 * np.pi * 50 * k) * np.exp(-k * 25)
    for b in np.arange(0, dur - 0.5, beat):
        for off, g in ((0, 1.0), (0.22, 0.6)):
            i = int((b + off) * SR)
            x[i:i + len(thump)] += thump[:len(x) - i] * g
    return norm(lp(x, 200), 0.8)


def amb_ocean(dur):
    tt = t_arr(dur)
    n = lp(noise(len(tt)), 700)
    swell = 0.55 + 0.45 * np.sin(2 * np.pi * tt / 7.5) * np.sin(2 * np.pi * tt / 11.3 + 1)
    hiss = hp(noise(len(tt)), 3000) * 0.06 * (swell ** 3)
    x = n * swell + hiss
    st = np.stack([x, np.roll(x, 3000)], 1)
    return norm(st, 0.5)


def amb_room(dur):  # low room tone
    tt = t_arr(dur)
    x = lp(noise(len(tt)), 180) * 0.6 + np.sin(2 * np.pi * 50 * tt) * 0.05
    return norm(stereo(x), 0.4)




def amb_rain(dur):
    tt = t_arr(dur)
    drops = hp(noise(len(tt)), 2500) * (0.7 + 0.3 * lp(np.abs(noise(len(tt))), 3))
    x = drops * 0.4 + lp(noise(len(tt)), 400) * 0.5
    st = np.stack([x, np.roll(x, 2200)], 1)
    return norm(st, 0.45)


def amb_storm(dur):
    x = amb_rain(dur)
    rng = np.random.default_rng(11)
    for k in range(max(1, int(dur / 9))):
        th = sfx_thunder(6.0, seed=int(rng.integers(1e6)))
        i = int(rng.uniform(0, max(dur - 6, 0.1)) * SR)
        seg = x[i:i + len(th)]; seg += th[:len(seg)] * 0.8
    return norm(x, 0.5)


def sfx_thunder(dur=6.0, seed=0):
    tt = t_arr(dur)
    r = np.random.default_rng(seed)
    n = r.normal(0, 1, len(tt))
    x = lp(n, 120) * 3 + lp(n, 600) * np.exp(-tt * 3) * 0.8
    x *= np.exp(-tt * 0.7) * (1 - np.exp(-tt * 30))
    return norm(reverb(x, 4.0, 0.5, seed % 7), 0.8)




def sfx_wind(dur=4.0):  # rushing air, rising
    tt = t_arr(dur)
    n = noise(len(tt))
    x = bp(n, 300, 3000) * (tt / dur) ** 1.2 + lp(n, 250) * 0.6 * (tt / dur)
    return norm(stereo(x * env_adsr(len(tt), 0.3, 0.1, 1.0, 0.4)), 0.7)


def sfx_gunfire(dur=3.0, seed=4):  # distant small-arms bursts: short cracks with a valley echo
    rnd = np.random.default_rng(seed)
    n = int(dur * SR); x = np.zeros(n)
    shot = lp(noise(int(0.12 * SR)), 3500) * np.exp(-np.arange(int(0.12 * SR)) / SR * 45)
    t = 0.05
    while t < dur - 0.3:
        for _ in range(rnd.integers(3, 8)):          # one burst
            i = int(t * SR); m = min(len(shot), n - i)
            x[i:i + m] += shot[:m] * rnd.uniform(0.5, 1.0); t += rnd.uniform(0.07, 0.11)
        t += rnd.uniform(0.35, 0.9)                   # gap between bursts
    x = lp(x, 2200)
    return norm(reverb(x, 2.8, 0.45), 0.6)


def amb_heli(dur):  # helicopter: low rotor thump (~5 Hz blade pass) over turbine noise
    tt = t_arr(dur)
    thump = (0.5 + 0.5 * np.cos(2 * np.pi * 5.2 * tt)) ** 6
    x = lp(noise(len(tt)), 220) * (0.25 + 1.2 * thump) + bp(noise(len(tt)), 1800, 3200) * 0.05
    x += np.sin(2 * np.pi * 2400 * tt) * 0.006
    return norm(stereo(x), 0.45)


def amb_wind(dur):  # steady night wind over hills
    tt = t_arr(dur)
    n = noise(len(tt))
    gust = 0.6 + 0.4 * lp(np.abs(noise(len(tt))), 0.5) / 0.05
    x = bp(n, 200, 1500) * np.clip(gust, 0.3, 1.4) * 0.5 + lp(n, 150) * 0.4
    return norm(stereo(x), 0.35)


# ---- true-crime sounds ------------------------------------------------------------
def sfx_siren(dur=6.0):  # distant police siren: wail sweep, low-passed, roomy
    tt = t_arr(dur)
    f = 900 + 450 * np.sin(2 * np.pi * 0.22 * tt - np.pi / 2)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    x = lp(x, 2600) * env_adsr(len(tt), 1.2, 0.2, 0.9, 1.6) * (0.6 + 0.4 * tt / dur)
    return norm(reverb(x, 3.5, 0.6, 7), 0.4)


def sfx_shutter(dur=0.6):  # camera shutter: two clicks and a short mechanical rattle
    tt = t_arr(dur); x = np.zeros_like(tt)
    k = t_arr(0.02)
    click = bp(noise(len(k)), 1500, 7000) * np.exp(-k * 300)
    for at, g in ((0.0, 1.0), (0.09, 0.7)):
        i = int(at * SR); x[i:i + len(click)] += click * g
    x += bp(noise(len(tt)), 2000, 6000) * np.exp(-tt * 40) * 0.2
    return norm(x, 0.6)


def sfx_phone(dur=4.0):  # old phone ring: two bursts of a 20 Hz-modulated bell
    tt = t_arr(dur)
    bell = (np.sin(2 * np.pi * 440 * tt) + np.sin(2 * np.pi * 480 * tt)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * tt)))
    gate = ((tt % 3.0) < 0.4) | (((tt % 3.0) > 0.6) & ((tt % 3.0) < 1.0))
    x = lp(bell * gate, 3000)
    return norm(reverb(x, 1.2, 0.25, 8), 0.45)


def sfx_footsteps(dur=4.0, pace=0.55):  # slow steps on a hard floor
    tt = t_arr(dur); x = np.zeros_like(tt)
    k = t_arr(0.12)
    step = (lp(noise(len(k)), 900) * 0.8 + bp(noise(len(k)), 2000, 5000) * 0.15) * np.exp(-k * 45)
    r = np.random.default_rng(3)
    for b in np.arange(0.1, dur - 0.15, pace):
        i = int((b + r.uniform(-0.02, 0.02)) * SR); g = r.uniform(0.7, 1.0)
        x[i:i + len(step)] += step[:len(x) - i] * g
    return norm(reverb(x, 1.6, 0.35, 9), 0.5)


def sfx_door(dur=2.5):  # heavy door shutting: thud + latch
    tt = t_arr(dur)
    thud = lp(noise(len(tt)), 160) * np.exp(-tt * 9) + np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 12)
    latch = np.zeros_like(tt); k = t_arr(0.03); i = int(0.06 * SR)
    latch[i:i + len(k)] = bp(noise(len(k)), 2500, 6000) * np.exp(-k * 200) * 0.6
    return norm(reverb(thud + latch, 1.8, 0.35, 10), 0.75)


def sfx_gavel(dur=2.0):  # judge's gavel: two sharp wooden knocks in a big room
    tt = t_arr(dur); x = np.zeros_like(tt)
    k = t_arr(0.08)
    knock = (np.sin(2 * np.pi * 620 * k) + 0.6 * np.sin(2 * np.pi * 1180 * k) + bp(noise(len(k)), 800, 4000) * 0.4) * np.exp(-k * 70)
    for at in (0.0, 0.32):
        i = int(at * SR); x[i:i + len(k)] += knock
    return norm(reverb(x, 2.4, 0.4, 11), 0.7)


def sfx_clang(dur=4.0):  # cell door: metal slam with a long ring
    tt = t_arr(dur)
    x = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in ((187, 1.6), (411, 2.2), (733, 3.0), (1290, 4.5)))
    x = x * 0.4 + lp(noise(len(tt)), 400) * np.exp(-tt * 14)
    return norm(reverb(x, 3.0, 0.45, 12), 0.65)


def amb_night(dur):  # suburban night: crickets over a low distant hum
    tt = t_arr(dur)
    chirp = (np.sin(2 * np.pi * 4300 * tt) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * tt))) *
             ((tt % 0.9) < 0.25)) * 0.05
    chirp2 = np.roll(chirp, int(0.37 * SR)) * 0.7
    x = lp(noise(len(tt)), 120) * 0.5
    return norm(np.stack([x + chirp, x + chirp2], 1), 0.3)


def amb_city(dur):  # city at night: traffic rumble, occasional passing swell
    tt = t_arr(dur)
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * tt / 9.0) ** 2
    x = lp(noise(len(tt)), 400) * swell + bp(noise(len(tt)), 800, 2500) * 0.08 * swell
    return norm(np.stack([x, np.roll(x, 2400)], 1), 0.35)


def amb_buzz(dur):  # interview room: fluorescent 100 Hz buzz and air
    tt = t_arr(dur)
    x = (np.sin(2 * np.pi * 100 * tt) + 0.4 * np.sin(2 * np.pi * 200 * tt) + 0.2 * np.sin(2 * np.pi * 300 * tt)) * 0.04
    x += lp(noise(len(tt)), 300) * 0.4
    return norm(stereo(x), 0.3)


# =====================================================================================
# MUSIC
# =====================================================================================
NOTE = {'D': 0, 'Eb': 1, 'E': 2, 'F': 3, 'Gb': 4, 'G': 5, 'Ab': 6, 'A': 7, 'Bb': 8, 'B': 9, 'C': 10, 'Db': 11}
BASE_D = 73.42  # D2

CHORDS = {
    'calm': [('D', [0, 3, 7, 10]), ('Bb', [0, 4, 7, 11]), ('F', [0, 4, 7, 14]), ('C', [0, 4, 7, 9])],
    'tension': [('D', [0, 3, 7]), ('Eb', [0, 4, 7]), ('D', [0, 3, 7, 13]), ('C', [0, 3, 7])],
    'dread': [('D', [0, 1, 7]), ('D', [0, 3, 6]), ('Db', [0, 4, 7]), ('D', [0, 3, 6, 10])],
    'hope': [('F', [0, 4, 7, 11]), ('C', [0, 4, 7, 14]), ('D', [0, 3, 7, 10]), ('Bb', [0, 4, 7, 9])],
    'sad': [('D', [0, 3, 7, 14]), ('G', [0, 3, 7, 10]), ('Bb', [0, 4, 7, 11]), ('A', [0, 3, 7])],
}


def pad_voice(freq, n, bright=1.0, seed=0):
    tt = np.arange(n) / SR
    r = np.random.default_rng(seed)
    x = np.zeros(n)
    for det in (-0.08, 0.0, 0.07):
        f = freq * 2 ** (det / 12)
        x += signal.sawtooth(2 * np.pi * f * tt + r.uniform(0, 6.28), 0.5)  # triangle-ish
    x = lp(x, 600 + 900 * bright)
    return x


def music_bed(dur, mood='calm', bar=8.0, pulse=False, seed=0, level=1.0, transpose=0, bright_mul=1.0):
    """Generate a stereo music bed of given mood and duration (transpose in semitones; the look sets it)."""
    n = int(dur * SR)
    out = np.zeros((n, 2))
    prog = CHORDS[mood]
    nb = int(np.ceil(dur / bar)) + 1
    bright = {'calm': 0.6, 'tension': 0.5, 'dread': 0.25, 'hope': 1.0, 'sad': 0.45}[mood] * bright_mul
    base = BASE_D * 2 ** (transpose / 12)
    for b in range(nb):
        root, iv = prog[b % len(prog)]
        start = int(b * bar * SR)
        L = int((bar + 2.5) * SR)
        if start >= n:
            break
        seg = np.zeros(L)
        rf = base * 2 ** (NOTE[root] / 12)
        for k, i in enumerate(iv):
            f = rf * 2 ** (i / 12) * 2  # pad octave
            seg += pad_voice(f, L, bright, seed + b * 10 + k) * 0.18
        # bass
        tt = np.arange(L) / SR
        seg += np.sin(2 * np.pi * rf / 1 * tt) * 0.35 + np.sin(2 * np.pi * rf / 2 * tt) * 0.25
        e = env_adsr(L, 2.0, 0.5, 0.9, 2.5)
        seg *= e
        end = min(n, start + L)
        pan = 0.25 * np.sin(b)
        out[start:end] += stereo(seg[:end - start], pan)
    if mood in ('hope', 'calm', 'sad'):
        # gentle piano-like plucks (sine with decay) on chord tones
        r = np.random.default_rng(seed + 99)
        step = bar / 4
        for k in range(int(dur / step)):
            root, iv = prog[int(k * step / bar) % len(prog)]
            rf = base * 2 ** (NOTE[root] / 12) * 4
            f = rf * 2 ** (r.choice(iv) / 12) * (2 if r.random() < 0.3 else 1)
            ln = int(2.5 * SR); tt = np.arange(ln) / SR
            note = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 2.2) * 0.12
            s = int(k * step * SR + r.uniform(0, 0.08) * SR)
            if s + ln > n: break
            if r.random() < 0.65:
                out[s:s + ln] += stereo(note, r.uniform(-0.5, 0.5))
    if pulse:
        bpm = 72 if mood != 'tension' else 84
        beat = 60 / bpm
        k = np.arange(int(0.35 * SR)) / SR
        kick = np.sin(2 * np.pi * (40 + 60 * np.exp(-k * 30)) * k) * np.exp(-k * 9)
        tick = hp(noise(int(0.05 * SR)), 5000) * np.exp(-np.arange(int(0.05 * SR)) / SR * 90) * 0.25
        for b in np.arange(0, dur, beat):
            i = int(b * SR)
            if i + len(kick) < n:
                out[i:i + len(kick)] += stereo(kick * 0.5)
            j = int((b + beat / 2) * SR)
            if j + len(tick) < n:
                out[j:j + len(tick)] += stereo(tick, 0.3)
    # shimmer
    tt = np.arange(n) / SR
    sh = lp(hp(noise(n), 6000), 9000) * 0.02 * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 13))
    out += stereo(sh)
    out = reverb(out, 4.5, 0.45, 7)[:n]
    # fades
    f = min(int(2.0 * SR), n // 3)
    out[:f] *= np.linspace(0, 1, f)[:, None]
    out[-f:] *= np.linspace(1, 0, f)[:, None]
    return norm(out, 0.5) * level


SFX = dict(boom=sfx_boom, hit=sfx_hit, whoosh=sfx_whoosh, riser=sfx_riser, tick=sfx_tick, static=sfx_static,
           creak=sfx_creak, heartbeat=sfx_heartbeat, type=sfx_type, thunder=sfx_thunder, wind=sfx_wind,
           gunfire=sfx_gunfire, siren=sfx_siren, shutter=sfx_shutter, phone=sfx_phone, footsteps=sfx_footsteps,
           door=sfx_door, gavel=sfx_gavel, clang=sfx_clang)

AMB = dict(room=amb_room, rain=amb_rain, storm=amb_storm, wind=amb_wind, ocean=amb_ocean, heli=amb_heli,
           night=amb_night, city=amb_city, buzz=amb_buzz)


def place(bus, clip, t, gain=1.0):
    i = int(t * SR)
    if i >= len(bus):
        return
    if clip.ndim == 1:
        clip = stereo(clip)
    j = min(len(bus), i + len(clip))
    bus[i:j] += clip[:j - i] * gain


def duck_env(voice_mask, depth=0.35, attack=0.15, release=0.6):
    """Given a boolean/float voice activity array (per sample), return music gain envelope."""
    target = 1 - (1 - depth) * voice_mask
    # smooth with one-pole filters at reduced rate
    step = 480
    tgt = target[::step]
    out = np.empty_like(tgt); g = 1.0
    a_c = np.exp(-step / (attack * SR)); r_c = np.exp(-step / (release * SR))
    for i, v in enumerate(tgt):
        c = a_c if v < g else r_c
        g = v + (g - v) * c
        out[i] = g
    return np.repeat(out, step)[:len(target)]
