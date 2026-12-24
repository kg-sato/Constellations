"""The films' own sounds (docs/FILM_PLAN.md section 4): what the free library has nothing good enough for, or where the exact
length matters (a riser must top out at 1.5 s or 4 s to the frame). Built from the parts in tools/sfx_synth.py and written in
stereo with a hall around them; nobody can listen here, so every one is checked by measurement (tools/sound_measure.py).
  python tools/film_synth.py [Key ...] [--png sheet.png]   write assets/audio/gen/<Key>.wav (stereo, 16-bit, 44.1 kHz,
      -1 dBFS peak), print the measurements and the checks; exits 1 if a check fails
Then: python tools/oc_upload.py assets/audio/gen/<Key>.wav --name <Key> --type Audio, and add the id to
src/shared/AudioConfig.luau and assets/audio/PICKS.md. A fixed seed each: a rerun writes the same file.
Tonal ones are all in D, the key most of the film cues sit in or near."""
import pathlib
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sound_measure as sm  # noqa: E402
from sfx_synth import OUT, PEAK, SR, axis, drift, filt, noise, ring, unit  # noqa: E402

D = 146.832  # D3, Hz


# ---------- building blocks ----------
def paint(rng, sec, amp, size=2048):
    """Noise whose level at every frequency and moment is amp(f, t): a whoosh or a riser drawn as a picture"""
    n = int(round(sec * SR))
    f, t, z = signal.stft(rng.standard_normal(n + size), SR, nperseg=size, noverlap=size * 3 // 4)
    return signal.istft(z * amp(np.maximum(f, 1)[:, None], t[None, :]), SR, nperseg=size, noverlap=size * 3 // 4)[1][:n] * np.sqrt(size)


def hump(f, centre, octaves):
    return np.exp(-0.5 * (np.log2(f / centre) / octaves) ** 2)


def soft(x, drive):
    """Soft clipping: gives a sub the harmonics a phone speaker can play"""
    return np.tanh(drive * x) / np.tanh(drive)


def tone(freq, phase=0.0):
    """A sine that follows an array of frequencies"""
    return np.sin(2 * np.pi * np.cumsum(freq) / SR + phase)


def wide(x, where=0.0):
    """Mono to stereo at `where` (-1 left, 1 right; a number or an array), equal power"""
    a = (np.clip(where, -1, 1) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)]) * np.sqrt(2)


def hall(x, seconds, bright=1.0, pre=0.02, seed=9):
    """The wet sound only: a big space. Two unlike channels of decaying noise, the highs dying first"""
    rng = np.random.default_rng(seed)
    n = int(seconds * 1.3 * SR)
    t = np.arange(n) / SR
    out = []
    for c in range(2):
        ir = np.zeros(n)
        for lo, hi, life, g in ((40, 250, 1.1, 1.0), (250, 2000, 1.0, 1.0), (2000, 6000, 0.6, 0.8 * bright), (6000, 14000, 0.35, 0.6 * bright)):
            ir += g * filt(rng.standard_normal(n), lo, hi) * 10 ** (-3 * t / (seconds * life))
        ir *= np.minimum(t / 0.012, 1)
        src = x if x.ndim == 1 else x[c]
        w = signal.fftconvolve(src, ir / np.sqrt((ir ** 2).sum()))
        out.append(np.concatenate([np.zeros(int(pre * SR)), w]))
    return np.stack(out)


def lay(sec, *parts):
    """A stereo canvas of `sec` seconds with (gain, start in s, sound) laid on it"""
    n = int(round(sec * SR))
    y = np.zeros((2, n))
    for gain, at, x in parts:
        x = wide(x) if x.ndim == 1 else x
        i = int(at * SR)
        m = min(n - i, x.shape[1])
        if m > 0:
            y[:, i:i + m] += gain * x[:, :m]
    return y


def top(x):
    return x / np.abs(x).max()


def drop(sec, high, low, fall, life, drive=2.0):
    """A sub boom: a sine falling high -> low Hz, saturated"""
    t = axis(sec)
    f = low + (high - low) * np.exp(-t / fall)
    return soft(tone(f) * np.minimum(t / 0.004, 1), drive) * np.exp(-t / life)


def modes(sec, rows, rng, split=0.0015):
    """A struck solid: rows of (Hz, level, seconds until 60 dB down), each a pair a hair apart so it shimmers"""
    t = axis(sec)
    y = np.zeros(len(t))
    for f, a, t60 in rows:
        for k in (-1, 1):
            y += 0.5 * a * np.exp(-6.908 * t / t60) * np.sin(2 * np.pi * f * (1 + k * split * rng.uniform(0.6, 1.4)) * t)
    return y


def round_noise(rng, n, shape):
    """Noise that repeats exactly every n samples: shape(f) = its spectrum. A loop of it has no seam"""
    f = np.fft.rfftfreq(n, 1 / SR)
    z = shape(np.maximum(f, 1)) * np.exp(2j * np.pi * rng.uniform(size=len(f)))
    z[0] = 0
    return unit(np.fft.irfft(z, n))


# ---------- hits ----------
def hit_sub():
    """The low part of every big hit (2.4 s): a boom falling 110 -> 34 Hz in a tenth of a second, saturated so its harmonics
    reach a phone, a soft knock on top and a rumble that rolls away."""
    rng = np.random.default_rng(101)
    t = axis(2.4)
    boom = drop(2.4, 110, 34, 0.09, 0.62, 4.0)
    knock = drop(0.3, 520, 110, 0.02, 0.05, 3.0)
    roll = noise(rng, len(t), 28, 110) * np.exp(-t / 0.7) * np.clip(1 + 0.5 * drift(rng, len(t), 9), 0.1, 2) * np.minimum(t / 0.03, 1)
    dry = lay(2.4, (1.0, 0, boom), (0.75, 0, knock), (0.16, 0, roll))
    return dry + 0.12 * lay(2.4, (1, 0, top(hall(knock, 1.6, 0.4))))


def heart():
    """One heartbeat, heard from the inside (0.6 s): the muscle's push falling 95 -> 56 Hz, and the valve shutting on it at 420 -> 180 Hz,
    the part of it a phone can play. The key plays it at 0.8 and lower."""
    rng = np.random.default_rng(119)
    push = drop(0.6, 95, 56, 0.05, 0.12, 5.0)
    valve = drop(0.2, 420, 180, 0.03, 0.04, 2.0)
    flesh = noise(rng, int(0.2 * SR), 150, 600) * np.exp(-axis(0.2) / 0.03) * np.minimum(axis(0.2) / 0.004, 1)
    dry = lay(0.6, (1.0, 0, push), (0.8, 0.004, valve), (0.3, 0.004, flesh))
    return np.stack([filt(c, 30, 900) for c in dry])


def anvil():
    """A colossal anvil struck once (4 s): a dense, unharmonic clang with its strongest partials between 500 Hz and 2 kHz, the low
    ones ringing longest, a hammer's crack, a sub under it and a mountain hall round it."""
    rng = np.random.default_rng(102)
    base = 176.0
    rows = [(base * r, a, d) for r, a, d in (
        (1.0, 0.55, 5.2), (1.58, 0.45, 4.6), (2.24, 0.6, 4.2), (2.76, 1.0, 4.0), (3.61, 0.75, 3.4), (4.33, 0.6, 3.0), (5.40, 0.95, 2.7),
        (6.82, 0.6, 2.1), (8.93, 0.6, 1.6), (10.7, 0.42, 1.2), (13.34, 0.34, 0.9), (17.1, 0.25, 0.6), (22.4, 0.18, 0.4))]
    clang = modes(4.0, rows, rng)
    t = axis(4.0)
    crack = noise(rng, len(t), 1800, 11000) * (np.exp(-t / 0.004) + 0.25 * np.exp(-t / 0.03))
    body = noise(rng, len(t), 120, 900) * np.exp(-t / 0.035)
    sub = drop(4.0, 95, 41, 0.05, 0.4, 2.2)
    strike = top(clang) + 0.35 * top(crack) + 0.55 * top(body)
    return lay(4.0, (1.0, 0, strike), (0.5, 0, sub), (0.45, 0, top(hall(strike, 3.6, 0.8, 0.045))))


def sky_crack():
    """The sky cracking like glass (3.2 s): three splitting cracks that run away from the first, then the whole pane bursting at
    0.62 s and its shards falling. A low groan under the cracks, a boom under the burst."""
    rng = np.random.default_rng(103)
    sec = 3.2
    t = axis(sec)
    dry = np.zeros((2, len(t)))
    burst = 0.62

    def crack(at, size):
        """a run of sharp ticks, closer and closer, along a split"""
        out = np.zeros((2, len(t)))
        when, gap, side = at, 0.05, rng.uniform(-0.7, 0.7)
        while when < at + 0.26:
            f = rng.uniform(1500, 6500)
            n = int(0.05 * SR)
            u = np.arange(n) / SR
            tick = noise(rng, n, 1200, 13000) * np.exp(-u / rng.uniform(0.0012, 0.004)) + 0.8 * np.sin(2 * np.pi * f * u) * np.exp(-u / 0.006)
            i = int(when * SR)
            side = np.clip(side + rng.uniform(-0.3, 0.3), -1, 1)
            out[:, i:i + n] += size * rng.uniform(0.5, 1) * wide(tick, side)[:, :out.shape[1] - i]
            gap *= rng.uniform(0.62, 0.92)
            when += max(gap, 0.004)
        return out

    for at, size in ((0.0, 0.9), (0.2, 0.7), (0.38, 0.9)):
        dry += crack(at, size)
    u = np.maximum(t - burst, 0)
    on = t >= burst
    smash = on * (noise(rng, len(t), 900, 14000) * (np.exp(-u / 0.02) + 0.35 * np.exp(-u / 0.16)))
    dry += 1.5 * wide(smash) + 1.3 * wide(np.concatenate([np.zeros(int(burst * SR)), drop(sec - burst, 130, 42, 0.05, 0.4, 2.4)])[:len(t)])
    for _ in range(95):  # the shards: glass bars ringing where they fall
        when = burst + 0.02 + rng.exponential(0.5)
        if when > sec - 0.3:
            continue
        f, life = rng.uniform(1700, 9000), rng.uniform(0.02, 0.12)
        n = int(min(0.5, sec - when) * SR)
        v = np.arange(n) / SR
        shard = sum(a * np.sin(2 * np.pi * f * r * v) * np.exp(-v / (life / r)) for r, a in ((1, 1), (2.32, 0.6), (4.25, 0.3)) if f * r < 18000)
        i = int(when * SR)
        dry[:, i:i + n] += 0.3 * rng.uniform(0.3, 1) * np.exp(-(when - burst) / 0.9) * wide(shard, rng.uniform(-1, 1))
    groan = noise(rng, len(t), 45, 170) * np.clip(t / burst, 0, 1) ** 1.5 * (t < burst) * np.clip(1 + drift(rng, len(t), 22), 0, 2)
    dry += 0.35 * wide(groan)
    return dry + 0.35 * lay(sec, (1, 0, top(hall(dry, 2.6, 1.2)) * np.abs(dry).max()))


# ---------- risers ----------
def riser(sec, seed, octaves, rolls):
    """Tops out at exactly `sec` and stops dead there (a 90 ms tail): air sweeping up, a stack of saws gliding up `octaves` with its
    filter opening and a tremolo that quickens, a sub swell that lets go just before the top, a last quick suck."""
    rng = np.random.default_rng(seed)
    t = axis(sec)
    p = t / sec
    rise = p ** 2.2
    air = np.stack([paint(np.random.default_rng(seed + c), sec, lambda f, u: hump(f, 260 * (7000 / 260) ** np.clip(u / sec, 0, 1), 0.5 + 0.7 * np.clip(u / sec, 0, 1)))
                    for c in (1, 2)])
    glide = 2 ** (octaves * p ** 1.6)
    saws = np.zeros((2, len(t)))
    for k in range(9):
        note = (D, D * 1.5, D * 2)[k % 3] * (1 + rng.uniform(-0.007, 0.007))
        f = note * glide
        ph = np.cumsum(f) / SR + rng.uniform()
        saws += wide(sum(np.sin(2 * np.pi * h * ph) / h * (h * f < 15000) * np.exp(-h * f / (500 * (16 ** p))) for h in range(1, 28)), rng.uniform(-0.9, 0.9))
    shake = rolls[0] * (rolls[1] / rolls[0]) ** p
    beat = np.cumsum(shake) / SR
    trem = 1 - (0.15 + 0.5 * p) * (0.5 - 0.5 * np.cos(2 * np.pi * (beat - beat[-1])))  # its last beat is the top itself
    sub = soft(tone(38 + 40 * p ** 2), 1.8) * p ** 1.5 * np.clip((sec - 0.05 - t) / 0.05, 0, 1)
    suck = np.stack([paint(np.random.default_rng(seed + 5 + c), sec, lambda f, u: (f > 900) * np.exp((u - sec) / 0.12) * (f / 4000) ** 0.3) for c in (0, 1)])
    y = 0.9 * air / np.abs(air).max() * rise + 0.75 * saws / np.abs(saws).max() * rise * trem + wide(0.14 * sub) + 1.1 * suck / np.abs(suck).max()
    y *= np.clip(t / 0.08, 0, 1)
    k = int(0.006 * SR)
    y[:, -k:] *= np.linspace(1, 0, k)
    out = lay(sec + 0.09, (1, 0, y), (0.16, 0, top(hall(y, 0.8, 0.8, 0.0))))
    q = int(0.09 * SR)
    out[:, -q:] *= np.linspace(1, 0, q) ** 2
    return out


def riser_reverse():
    """Everything sucked backwards into one point (tops out at 2.0 s): a crash of cymbals, a boom and a chord with their halls, played
    backwards."""
    rng = np.random.default_rng(113)
    sec = 2.0
    t = axis(sec)
    crash = sum(noise(rng, len(t), lo, hi) * np.exp(-t / d) for lo, hi, d in ((300, 900, 0.22), (900, 3000, 0.42), (3000, 8000, 0.6), (8000, 15000, 0.4)))
    metal = modes(sec, [(rng.uniform(900, 9000), rng.uniform(0.3, 1), rng.uniform(1, 3)) for _ in range(60)], rng)
    chord = modes(sec, [(D * r, a, 2.6) for r, a in ((1, 1), (1.5, 0.7), (2, 0.8), (3, 0.5), (4, 0.4), (6, 0.25))], rng)
    hit = 0.8 * top(crash) + 0.35 * top(metal) + 0.5 * top(chord) + 0.12 * drop(sec, 120, 45, 0.08, 0.35)
    y = lay(sec, (1, 0, hit), (0.8, 0, top(hall(hit, 2.2, 1.0, 0.0)) * np.abs(hit).max()))
    y = y[:, ::-1] * np.clip(t / 0.5, 0, 1) ** 1.5 * (0.3 + 0.5 * (t / sec) ** 3 + 0.6 * np.exp((t - sec) / 0.07))
    y[:, -int(0.004 * SR):] *= np.linspace(1, 0, int(0.004 * SR))
    return lay(sec + 0.05, (1, 0, y))


# ---------- time ----------
def clockwork(sec, rng):
    """What the world sounds like while time runs: a chord, wind and a clock ticking eight times a second"""
    t = axis(sec)
    chord = sum(np.sin(2 * np.pi * D * r * (1 + rng.uniform(-0.002, 0.002)) * t + rng.uniform(0, 6)) / h for h in (1, 2, 3, 5) for r in (h, 1.5 * h, 2.4 * h, 4 * h) if D * r < 9000)
    wind = paint(rng, sec, lambda f, u: hump(f, 900, 1.2))
    ticks = np.zeros(len(t))
    for k in range(int(sec * 8)):
        n = int(0.09 * SR)
        u = np.arange(n) / SR
        tick = (np.sin(2 * np.pi * (2300 if k % 2 else 1750) * u) * np.exp(-u / 0.012) + 0.6 * noise(rng, n, 1500, 9000) * np.exp(-u / 0.003))
        i = int(k / 8 * SR)
        m = min(n, len(t) - i)
        ticks[i:i + m] += tick[:m]
    return 0.5 * top(chord) + 0.35 * top(wind) + 0.9 * top(ticks)


def run_at(x, speed):
    """Plays x at a changing speed (an array): tape stopping, tape starting"""
    return np.interp(np.cumsum(speed), np.arange(len(x)), x, right=0)


def time_stop():
    """Time stopping (2.2 s): the world's clockwork grinding down to nothing in 1.15 s like a tape held by hand, a deep thud where it
    stops, and a thin ring left in the stillness."""
    rng = np.random.default_rng(121)
    t = axis(2.2)
    stop = 1.15
    speed = np.clip(1 - (t / stop) ** 0.75, 0, 1)
    world = run_at(clockwork(1.2, rng), speed) * np.clip((stop - t) / 0.08, 0, 1) * (0.55 + 0.45 * speed)
    groan = soft(tone(30 + 190 * speed ** 1.4), 3) * np.clip((stop + 0.05 - t) / 0.1, 0, 1) * np.clip(t / 0.05, 0, 1)
    thud = drop(0.9, 90, 32, 0.06, 0.22, 2.4)
    ringing = modes(1.0, [(D * 16, 1, 2.2), (D * 24, 0.5, 1.8), (D * 16 * 2.32, 0.3, 1.0)], rng) * np.minimum(axis(1.0) / 0.05, 1)
    dry = lay(2.2, (0.9, 0, world), (0.45, 0, groan), (0.95, stop - 0.03, thud), (0.07, stop, ringing))
    return dry + 0.22 * lay(2.2, (1, 0, top(hall(dry, 1.6, 0.8))))


def time_resume():
    """Time slamming forward (2 s): the clockwork spinning up from nothing in 0.3 s, faster than it ever ran, then the slam. Short,
    because the films play it on the cut where the world moves again and hit something a third of a second later."""
    rng = np.random.default_rng(122)
    sec = 2.0
    t = axis(sec)
    go = 0.3
    p = np.clip(t / go, 0, 1)
    world = run_at(clockwork(1.2, rng), 0.03 + 2.1 * p ** 2.2) * (t < go) * p ** 0.8
    air = paint(rng, sec, lambda f, u: hump(f, 200 * 30 ** np.clip(u / go, 0, 1), 0.8) * np.clip(u / go, 0, 1) ** 2 * (u < go))
    u = np.maximum(t - go, 0)
    on = t >= go
    rush = paint(rng, sec, lambda f, v: hump(f, 5200 * np.exp(-np.maximum(v - go, 0) / 0.35) + 300, 1.3) * (v >= go - 0.02) * np.exp(-np.maximum(v - go, 0) / 0.3))
    crack = on * noise(rng, len(t), 700, 12000) * np.exp(-u / 0.02)
    boom = np.concatenate([np.zeros(int(go * SR)), drop(sec - go, 150, 38, 0.06, 0.4, 2.4)])[:len(t)]
    glass = np.concatenate([np.zeros(int(go * SR)), modes(1.4, [(D * 8 * r, a, 1.1 / r) for r, a in ((1, 1), (1.5, 0.7), (2.32, 0.5), (3.4, 0.4), (4.25, 0.3))], rng)])
    dry = lay(sec, (0.6, 0, top(world)), (0.5, 0, top(air)), (1.0, 0, boom), (0.6, 0, top(crack)), (0.6, 0, top(rush)), (0.2, 0, top(glass)))
    return dry + 0.3 * lay(sec, (1, 0, top(hall(dry * on, 1.8, 1.0))))


# ---------- magic ----------
def bell_toll():
    """A cathedral bell the size of a house (7 s): hum an octave under the strike note (D3), the minor third every real bell has, slow
    beats between its split partials, a clapper, a hall."""
    rng = np.random.default_rng(131)
    rows = [(D * r, a, d) for r, a, d in (
        (0.5, 0.95, 13), (1.0, 0.75, 9), (1.183, 0.8, 7.5), (1.506, 0.35, 5), (2.0, 1.0, 5.5), (2.514, 0.35, 3), (2.662, 0.42, 2.8), (3.011, 0.5, 2.4),
        (4.166, 0.42, 1.7), (5.433, 0.32, 1.2), (6.796, 0.24, 0.85), (8.215, 0.17, 0.6), (9.7, 0.12, 0.45))]
    bell = top(modes(7.0, rows, rng, 0.0009))
    t = axis(7.0)
    clapper = noise(rng, len(t), 900, 7000) * np.exp(-t / 0.006) + 0.8 * noise(rng, len(t), 150, 600) * np.exp(-t / 0.02)
    dry = lay(7.0, (1.0, 0, bell), (0.3, 0, top(clapper)))
    return dry + 0.35 * lay(7.0, (1, 0, top(hall(dry, 4.0, 0.7, 0.04))))


def crystal_ring():
    """A wet finger on a crystal glass, struck (3.4 s): glass partials on D6, a fifth answering softly, slow beating, a bright hall."""
    rng = np.random.default_rng(132)

    def glass(f, sec):
        return modes(sec, [(f * r, a, d) for r, a, d in ((1, 1, 4.2), (2.32, 0.55, 2.0), (4.25, 0.3, 1.0), (6.63, 0.14, 0.5)) if f * r < 17000], rng, 0.0003)
    t = axis(0.02)
    ting = noise(rng, len(t), 4000, 14000) * np.exp(-t / 0.002)
    dry = lay(3.4, (1.0, 0, wide(glass(D * 8, 3.4), -0.2)), (0.4, 0.09, wide(glass(D * 12, 3.2), 0.4)), (0.22, 0.17, wide(glass(D * 16, 3.0), -0.6)), (0.1, 0, ting))
    return dry + 0.4 * lay(3.4, (1, 0, top(hall(dry, 2.8, 1.4))))


SCALE = (0, 2, 4, 7, 9)  # major pentatonic: no two notes of it clash


def sparkle_rise():
    """A spray of tiny bells climbing three octaves (tops out at 1.5 s, 2.8 s with the ring-off), thicker and louder as it goes."""
    rng = np.random.default_rng(133)
    parts = []
    count = 46
    for k in range(count):
        p = (k + rng.uniform(-0.4, 0.4)) / count
        when = 1.5 * np.clip(p, 0, 1) ** 0.8
        step = int(np.clip(p * 16 + rng.integers(-1, 2), 0, 16))
        f = D * 4 * 2 ** (step // 5 + SCALE[step % 5] / 12)
        bell = modes(0.9, [(f * r, a, d) for r, a, d in ((1, 1, 1.0), (2.76, 0.45, 0.45), (5.4, 0.22, 0.2)) if f * r < 17000], rng)
        parts.append(((0.25 + 0.75 * p) * rng.uniform(0.5, 1), when, wide(bell, rng.uniform(-0.9, 0.9))))
    last = modes(1.4, [(D * 32, 1, 1.8), (D * 24, 0.7, 1.8), (D * 16, 0.6, 2.0)], rng)
    air = paint(rng, 1.7, lambda f, u: hump(f, 2500 * 4 ** np.clip(u / 1.5, 0, 1), 0.5) * np.clip(u / 1.5, 0, 1) ** 1.5 * (u < 1.52))
    dry = lay(2.8, *parts, (1.4, 1.5, last), (0.35, 0, top(air)))
    return dry + 0.35 * lay(2.8, (1, 0, top(hall(dry, 2.0, 1.5)) * np.abs(dry).max()))


def pluck(f, sec, rng):
    """One harp string: warm when it is low, glassy when it is high, with the fingertip that lets go of it"""
    life = 1.5 * (D / f) ** 0.35
    t = axis(sec)
    y = np.zeros(len(t))
    for h in range(1, 22):
        fh = h * f * np.sqrt(1 + 0.0001 * h * h)
        if fh > 15000:
            break
        y += np.sin(np.pi * h * 0.28) / h ** 1.15 * np.exp(-t / (life / (1 + 0.28 * h))) * np.sin(2 * np.pi * fh * t)
    return y + 0.05 * noise(rng, len(t), 1500, 7000) * np.exp(-t / 0.004)


def harp_gliss():
    """A harp swept from D3 up to D7 (the sweep 1.2 s, 3.2 s with the strings ringing): 29 plucked strings, warm at the bottom and
    glassy at the top, from left to right, in the D lydian scale."""
    rng = np.random.default_rng(134)
    lydian = (0, 2, 4, 6, 7, 9, 11)
    parts = []
    for k in range(29):
        f = D * 2 ** (k // 7 + lydian[k % 7] / 12)
        string = pluck(f, 3.2, rng)
        p = k / 28
        parts.append(((0.55 + 0.45 * p) * rng.uniform(0.85, 1.1), 1.2 * p ** 0.88, wide(string, -0.7 + 1.4 * p)))
    dry = lay(3.2, *parts)
    return dry + 0.35 * lay(3.2, (1, 0, top(hall(dry, 2.4, 1.0)) * np.abs(dry).max()))


# ---------- single notes: a film climbs a scale with them by PlaySfx's Pitch, so each is one clean note, tuned to its film's music ----------
def harp_note():
    """One harp string, A4 (2.8 s)."""
    note = pluck(440, 2.8, np.random.default_rng(151))
    return wide(note) + 0.22 * lay(2.8, (1, 0, top(hall(note, 1.8, 1.1)) * np.abs(note).max()))


def glass_ping():
    """One pane of crystal touched, A5 (3.2 s): its octave and twelfth with it, so that a scale of them stays in tune, and only a breath of the
    partial that says glass."""
    rng = np.random.default_rng(152)
    t = axis(3.2)
    note = modes(3.2, [(880 * r, a, d) for r, a, d in ((1, 1, 3.6), (2, 0.34, 2.2), (3, 0.16, 1.3), (4.24, 0.12, 0.5), (6.63, 0.06, 0.2))], rng, 0.0003)
    note = note * np.minimum(t / 0.002, 1) + 0.12 * noise(rng, len(t), 5000, 14000) * np.exp(-t / 0.0015)
    return wide(note) + 0.35 * lay(3.2, (1, 0, top(hall(note, 2.6, 1.3)) * np.abs(note).max()))


def star_ping():
    """One note of a celesta, F5 (2.4 s): a felt hammer on a steel bar over a wooden box, twinkling a little."""
    rng = np.random.default_rng(153)
    t = axis(2.4)
    bar = modes(2.4, [(698.456 * r, a, d) for r, a, d in ((1, 1, 2.4), (2, 0.22, 1.5), (4, 0.3, 0.9), (8, 0.05, 0.3))], rng, 0.0004)
    note = bar * np.minimum(t / 0.0015, 1) * (1 + 0.12 * np.sin(2 * np.pi * 7 * t)) + 0.1 * noise(rng, len(t), 300, 2500) * np.exp(-t / 0.006)
    return wide(note) + 0.3 * lay(2.4, (1, 0, top(hall(note, 2.0, 1.4)) * np.abs(note).max()))


def trumpet_note():
    """Three trumpets and a horn an octave under them on one long note, D5 (2.6 s, 1.1 s of it blown): a tongued start that scoops up into the
    note, brighter the louder they blow, a little vibrato at the end, and a stair of marble answering."""
    rng = np.random.default_rng(154)
    sec = 1.5
    t = axis(sec)
    dry = np.zeros((2, len(t)))
    for f0, side, lag, cents, g in ((587.33, -0.45, 0.0, -4, 1.0), (587.33, 0.45, 0.012, 5, 1.0), (587.33, 0.0, 0.02, 0, 0.9), (293.665, 0.1, 0.008, 2, 0.9)):
        u = np.maximum(t - lag, 0)
        blow = np.clip(u / 0.035, 0, 1) ** 1.5 * (0.8 + 0.3 * np.exp(-u / 0.09) + 0.12 * np.clip((u - 0.3) / 0.7, 0, 1)) * np.clip((1.12 - u) / 0.16, 0, 1) ** 1.2
        f = f0 * 2 ** ((cents - 60 * np.exp(-u / 0.022) + 9 * np.sin(2 * np.pi * 5.4 * u) * np.clip((u - 0.45) / 0.4, 0, 1) + 3 * drift(rng, len(t), 12)) / 1200)
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = np.zeros(len(t))
        for h in range(1, 28):
            fh = h * f0
            if fh > 13000:
                break
            colour = (1 + 1.5 * np.exp(-((fh - 1300) / 700) ** 2)) / (1 + (fh / 2600) ** 2.2)  # the bell of the horn
            y += colour * blow ** (0.8 + 0.22 * h) * np.sin(h * ph + 0.7 * h)
        y += 0.10 * noise(rng, len(t), 900, 6000) * np.exp(-u / 0.02) * (u > 0)
        dry += g * wide(y, side)
    return lay(2.6, (1, 0, dry), (0.4, 0, top(hall(dry, 2.2, 0.9, 0.03)) * np.abs(dry).max()))


def go_beep():
    """A starting light coming on (0.45 s): one clean beep, A5."""
    t = axis(0.45)
    y = sum(a * np.sin(2 * np.pi * 880 * h * t) for h, a in ((1, 1), (2, 0.3), (3, 0.22), (5, 0.08))) * swell(t, 0, 0.27, 0.006, 0.06)
    return wide(y) + 0.12 * lay(0.45, (1, 0, top(hall(y, 0.5, 1.0)) * np.abs(y).max()))


# ---------- an old video game ----------
def chip(freq, duty=0.5):
    """The square voice of an old console following an array of frequencies, without the harmonics that would fold back"""
    ph = 2 * np.pi * np.cumsum(freq) / SR
    return sum(np.sin(np.pi * h * duty) / h * np.cos(h * ph) * (h * freq < 15000) for h in range(1, int(15000 / freq.min()) + 1))


def score(sec, rows):
    """Chip notes on a canvas: rows of (start, seconds until it has died away, Hz, duty, gain); an old console turned its notes down in steps of 1/60 s"""
    parts = []
    for at, life, f, duty, gain in rows:
        u = axis(life)
        fall = np.floor(u * 60) / 60 / life
        parts.append((gain, at, chip(np.full(len(u), float(f)), duty) * (1 - fall) ** 1.6 * np.minimum(u / 0.001, 1)))
    return lay(sec, *parts)


def game_jump():
    """The hop of a figure in an old game (0.24 s): a thin square voice gliding up."""
    t = axis(0.24)
    return wide(chip(310 * (3.1 ** np.clip(t / 0.17, 0, 1) ** 0.8), 0.25) * (1 - t / 0.24) ** 0.7 * np.minimum(t / 0.001, 1))


def game_coin():
    """A coin (0.45 s): one square note, C6."""
    return score(0.45, ((0, 0.42, 1046.5, 0.5, 1),))


def game_power():
    """A part of the wings picked up (0.85 s): a run up C, the last note held with its own echo."""
    run = (523.25, 659.26, 880.0, 1174.66, 1567.98)
    rows = [(0.05 * k, 0.12, f, 0.25, 0.8) for k, f in enumerate(run)] + [(0.05 * k, 0.12, f / 2, 0.5, 0.5) for k, f in enumerate(run)]
    return score(0.85, rows + [(0.25, 0.4, 2093.0, 0.25, 0.8), (0.25, 0.4, 1046.5, 0.5, 0.5), (0.4, 0.4, 2093.0, 0.25, 0.25)])


def game_count():
    """One tick of a counter that runs up (0.06 s), G6."""
    return score(0.06, ((0, 0.05, 1567.98, 0.5, 1),))


def game_win():
    """The level is won (1.9 s): five notes up to a long one, two voices, a bass and a chord that ripples as only a console ripples it, C major."""
    lead = ((0, 0.13, 783.99), (0.13, 0.13, 1046.5), (0.26, 0.13, 1318.51), (0.39, 0.22, 1174.66), (0.65, 1.2, 1567.98))
    rows = [(a, s * 1.15, f, 0.25, 0.8) for a, s, f in lead] + [(a, s * 1.15, f * 0.75, 0.5, 0.35) for a, s, f in lead]
    rows += [(a, 0.24, f, 0.5, 0.55) for a, f in ((0, 130.81), (0.26, 196.0), (0.39, 174.61))] + [(0.65, 1.1, 130.81, 0.5, 0.6)]
    rows += [(0.65 + k / 30, 0.09, (523.25, 659.26, 783.99)[k % 3], 0.125, 0.45 * (1 - k / 32)) for k in range(30)]
    return score(1.9, rows)


# ---------- glass that comes back ----------
def glass_gather():
    """Broken glass flying backwards into one pane (3.6 s, the last piece clicks in at 2.25 s): ninety shards ringing in reverse, closer and closer,
    from all sides to the middle, the air they move, two clicks, and the whole pane ringing."""
    rng = np.random.default_rng(156)
    home, sec = 2.25, 3.6
    parts = []
    for k in range(90):
        end = home * (1 - 0.94 * rng.uniform() ** 1.7)
        f = 880 * 2 ** (rng.integers(0, 3) + rng.choice((0, 3, 5, 7, 10)) / 12) * rng.choice((1, 1, 2))
        size = rng.uniform(0.12, 0.5)
        shard = modes(size, [(f, 1, size * 0.9), (f * 2.32, 0.5, size * 0.5), (f * 4.25, 0.3, size * 0.3)], rng, 0.0005)[::-1] * np.linspace(0, 1, int(round(size * SR))) ** 0.5
        side = rng.choice((-1, 1)) * rng.uniform(0.3, 1) * (1 - end / home) ** 0.5
        parts.append((rng.uniform(0.3, 1) * (0.25 + 0.75 * (end / home) ** 2), max(0, end - size), wide(shard, side)))
    t = axis(home)
    air = paint(rng, home, lambda f, u: hump(f, 1500 + 3500 * (u / home) ** 2, 0.7)) * (t / home) ** 2.2 * np.clip((home - t) / 0.02, 0, 1)
    snap = noise(rng, int(0.03 * SR), 2500, 12000) * np.exp(-axis(0.03) / 0.003)
    whole = modes(1.3, [(880, 1, 1.8), (1318.5, 0.6, 1.5), (1760, 0.5, 1.2), (3740, 0.25, 0.5), (5830, 0.15, 0.25)], rng, 0.0004) * np.minimum(axis(1.3) / 0.001, 1)
    dry = lay(sec, *parts, (0.4, 0, unit(air)), (2.2, home - 0.09, snap), (3.4, home, snap), (1.9, home, whole))
    return dry + 0.22 * lay(sec, (1, 0, top(hall(dry, 1.6, 1.4)) * np.abs(dry).max()))


# ---------- creatures ----------
def chick():
    """A phoenix chick as large as a pony (0.75 s): "chee-ip!", two bright calls through a small beak, the second one higher."""
    rng = np.random.default_rng(157)
    t = axis(0.75)

    def pitch(u):
        one = 1250 + 900 * np.sin(np.pi * np.clip(u / 0.22, 0, 1)) ** 1.3
        two = 1550 + 1250 * np.sin(np.pi * np.clip((u - 0.3) / 0.26, 0, 1)) ** 1.1
        return np.where(u < 0.27, one, two)
    v = voice(0.75, pitch, ((2300, 700, 1.0), (4300, 900, 0.6), (6500, 1200, 0.25)), rng, 0.06, 0.004)
    y = v * (0.75 * swell(t, 0.0, 0.24, 0.02, 0.1) + swell(t, 0.3, 0.62, 0.02, 0.2)) * (1 + 0.25 * np.sin(2 * np.pi * 34 * t))
    return lay(1.1, (1, 0, y), (0.25, 0, top(hall(y, 1.2, 1.2)) * np.abs(y).max()))


def voice(sec, pitch, formants, rng, breath=0.05, rough=0.0):
    """A small animal's voice: a buzzing throat (pitch(t) in Hz) through the resonances of a small mouth"""
    t = axis(sec)
    f = pitch(t) * (1 + 0.012 * drift(rng, len(t), 30) + rough * drift(rng, len(t), 90))
    ph = np.cumsum(f) / SR
    y = np.zeros(len(t))
    for h in range(1, 26):
        fh = h * f
        shape = sum(g * np.exp(-0.5 * ((fh - (c(t) if callable(c) else c)) / w) ** 2) for c, w, g in formants) + 0.04
        y += h ** -0.7 * shape * (fh < 16000) * np.sin(2 * np.pi * h * ph)
    return unit(y) + breath * noise(rng, len(t), 2500, 9000)


def swell(t, a, b, up, down):
    """1 between a and b seconds, rising over `up` and falling over `down`"""
    return np.sin(0.5 * np.pi * np.clip((t - a) / up, 0, 1) * np.clip((b - t) / down, 0, 1)) ** 2


def pet_yelp():
    """A small creature startled (0.55 s): "yip!" leaping 620 -> 1350 Hz and falling away, and a smaller one after it."""
    rng = np.random.default_rng(141)
    t = axis(0.55)

    def pitch(u):
        a = 620 + 730 * np.exp(-((u - 0.075) / 0.05) ** 2)
        b = 560 + 480 * np.exp(-((u - 0.34) / 0.045) ** 2)
        return np.where(u < 0.24, a, b)
    v = voice(0.55, pitch, ((1500, 420, 1.0), (3100, 600, 0.55), (4700, 800, 0.25)), rng, 0.05, 0.006)
    y = v * (swell(t, 0.0, 0.21, 0.012, 0.13) + 0.55 * swell(t, 0.27, 0.46, 0.015, 0.13))
    return lay(0.75, (1, 0, y), (0.12, 0, top(hall(y, 0.5, 0.8)) * np.abs(y).max()))


def pet_joy():
    """A happy little creature (1.0 s): a rolled "prrr" climbing into two bright "yip"s."""
    rng = np.random.default_rng(142)
    t = axis(1.0)

    def pitch(u):
        purr = 430 + 420 * np.clip(u / 0.36, 0, 1) ** 1.6
        one = 900 + 420 * np.sin(np.pi * np.clip((u - 0.42) / 0.17, 0, 1)) ** 1.2
        two = 1050 + 560 * np.sin(np.pi * np.clip((u - 0.66) / 0.2, 0, 1)) ** 1.2
        return np.where(u < 0.4, purr, np.where(u < 0.63, one, two))
    v = voice(1.0, pitch, ((1700, 480, 1.0), (3300, 650, 0.5), (5000, 900, 0.22)), rng, 0.04)
    roll = 0.3 + 0.7 * (0.5 + 0.5 * np.sin(2 * np.pi * 27 * t)) ** 1.5
    y = v * (0.6 * swell(t, 0.0, 0.4, 0.03, 0.05) * roll + 0.85 * swell(t, 0.42, 0.6, 0.014, 0.1) + swell(t, 0.66, 0.9, 0.014, 0.15))
    return lay(1.2, (1, 0, y), (0.12, 0, top(hall(y, 0.5, 0.9)) * np.abs(y).max()))


def spirit_call():
    """A spirit as tall as a mountain calling once (5 s): three soft voices sliding D3 -> A3 -> F#3 like a whale, an octave of breath over
    them, very far away in a very large hall."""
    rng = np.random.default_rng(143)
    sec = 3.4
    t = axis(sec)
    dry = np.zeros((2, len(t)))
    for k, (mult, side, lag) in enumerate(((1, -0.4, 0.0), (1.004, 0.4, 0.05), (2.003, 0.0, 0.12), (0.5, 0.0, 0.02))):
        def pitch(u, m=mult, q=lag):
            v = np.maximum(u - q, 0)
            up = 1 / (1 + np.exp(-(v - 0.75) / 0.13))
            down = 1 / (1 + np.exp(-(v - 2.05) / 0.22))
            return m * D * 2 ** ((7 * up - 3 * down) / 12) * (1 + 0.007 * np.sin(2 * np.pi * 4.6 * v + k) * np.clip((v - 1) / 0.6, 0, 1))
        v = voice(sec, pitch, ((380, 170, 1.0), (820, 260, 0.45), (2500, 500, 0.12)), rng, 0.02)
        dry += (0.9, 0.9, 0.45, 0.7)[k] * wide(v * swell(t, 0.0, 3.3, 0.55, 1.3), side)
    breath = paint(rng, sec, lambda f, u: hump(f, 900 + 700 * np.clip(u - 0.6, 0, 1), 0.7)) * swell(t, 0, 3.2, 0.7, 1.6)
    dry += 0.35 * wide(unit(breath))
    return lay(5.2, (0.55, 0, dry), (1.0, 0, top(hall(dry, 4.2, 0.9, 0.06)) * np.abs(dry).max()))


def beast_low():
    """What a throat the size of a cave adds under an animal's roar (3 s): 30 to 48 pulses a second, uneven, through a huge chest."""
    rng = np.random.default_rng(144)
    sec = 3.0
    t = axis(sec)
    f = (31 + 17 * np.exp(-((t - 0.7) / 0.55) ** 2)) * (1 + 0.12 * drift(rng, len(t), 14))
    ph = np.cumsum(f) / SR
    pulse = np.exp(-((ph % 1) / 0.13)) * np.repeat(rng.uniform(0.5, 1, int(ph[-1]) + 2), 1)[ph.astype(int)]
    grit = pulse * (1 + 0.9 * noise(rng, len(t), 200, 2500))
    y = sum(g * filt(grit, c / 1.35, c * 1.35) for c, g in ((62, 1.5), (130, 1.3), (290, 1.0), (620, 0.7), (1200, 0.35)))
    y = soft(unit(y) * 0.6, 2.4) * swell(t, 0, 2.95, 0.16, 1.5)
    return lay(sec, (1, 0, y), (0.2, 0, top(hall(y, 1.8, 0.5)) * np.abs(y).max()))


# ---------- the small comic sounds of the new cutscenes: soft edges, round colours, nothing shrill ----------
def breath_of(rng, sec, bands):
    """Breath through a mouth: noise in bands of (Hz, gain), each half an octave wide"""
    return unit(sum(g * noise(rng, int(round(sec * SR)), c / 1.2, c * 1.2) for c, g in bands))


def boing(sec, seed, low, high, rise, wobble, centre, depth, life):
    """A rubber spring let go: its note climbs low -> high Hz in `rise` seconds, while its colour swings `depth` Hz round `centre`,
    "boi-oi-oing", `wobble` = (at first, at last) times a second"""
    t = axis(sec)

    def pitch(u):
        return low * (high / low) ** np.clip(u / rise, 0, 1) ** 0.7
    turn = 2 * np.pi * np.cumsum(wobble[1] + (wobble[0] - wobble[1]) * np.exp(-t / 0.2)) / SR
    v = voice(sec, pitch, ((lambda u: centre - depth * np.cos(turn), 0.3 * centre, 1.0), (1.5 * high, high, 0.4)), np.random.default_rng(seed), 0.0)
    return wide((top(v) + 0.3 * tone(pitch(t))) * np.minimum(t / 0.006, 1) * np.exp(-t / life))


def hue_splat():
    """A blob of colour landing on the lens (0.3 s): a wet smack, a soft "plop" falling 420 -> 170 Hz, three bubbles rising out of it."""
    rng = np.random.default_rng(160)
    t, u = axis(0.3), axis(0.12)
    smack = noise(rng, len(t), 350, 3200) * np.minimum(t / 0.003, 1) * np.exp(-t / 0.022)
    bubbles = [(g, at, tone(f * (1 + 4 * u)) * np.minimum(u / 0.004, 1) * np.exp(-u / 0.02)) for at, f, g in ((0.03, 430, 0.5), (0.075, 620, 0.3), (0.115, 800, 0.18))]
    return lay(0.3, (1, 0, drop(0.3, 420, 170, 0.02, 0.05, 1.5)), (0.3, 0, smack), *bubbles)


def hair_fizz():
    """Hair standing on end, still full of sparks (0.9 s): tiny crackles from all over his head, 120 a second thinning out to 12, over a soft hiss."""
    rng = np.random.default_rng(161)
    sec, when, parts = 0.9, 0.0, []
    while when < sec - 0.05:
        u = axis(rng.uniform(0.005, 0.012))
        spark = 0.35 * noise(rng, len(u), 1300, 6000) * np.exp(-u / 0.0012) + tone(np.full(len(u), rng.uniform(1500, 4500))) * np.exp(-u / 0.0018)
        parts.append((np.exp(-when / 0.3) * rng.uniform(0.25, 1) ** 2, when, wide(spark * np.minimum(u / 0.0005, 1), rng.uniform(-0.8, 0.8))))
        when += rng.exponential(1 / (120 * 0.1 ** (when / sec)))
    t = axis(sec)
    hiss = paint(rng, sec, lambda f, u: hump(f, 3600, 0.5)) * np.exp(-t / 0.22) * np.minimum(t / 0.01, 1)
    return lay(sec, *parts, (0.035, 0, unit(hiss)))


def crab_snap():
    """A crab's claw, twice (0.3 s): "clack-clack", two hard hollow shells, bright but short."""
    rng = np.random.default_rng(163)
    u = axis(0.15)

    def clack(k):
        shell = modes(0.15, [(1250 * k, 1, 0.07), (1900 * k, 0.8, 0.055), (2750 * k, 0.55, 0.04), (3900 * k, 0.2, 0.03), (430 * k, 0.6, 0.08)], rng, 0.004)
        return soft(top(shell + 0.25 * noise(rng, len(u), 1000, 5000) * np.exp(-u / 0.0012)), 2.5) * np.minimum(u / 0.001, 1)
    return lay(0.3, (0.8, 0, wide(clack(1.0), -0.2)), (1, 0.095, wide(clack(1.12), 0.2)))


def teeth_chatter():
    """Teeth chattering with cold (1.35 s): three shivers of small dry clicks, 13 a second, the one a shade higher than the other."""
    rng = np.random.default_rng(164)
    u, parts = axis(0.06), []
    for start, count in ((0.005, 6), (0.545, 4), (0.935, 5)):
        for k in range(count):
            p = 0.92 if k % 2 else 1
            click = modes(0.06, [(1550 * p, 1, 0.022), (2600 * p, 0.5, 0.017), (3900 * p, 0.15, 0.013), (520 * p, 0.9, 0.03)], rng, 0.004)
            click += 0.12 * noise(rng, len(u), 900, 4000) * np.minimum(u / 0.0004, 1) * np.exp(-u / 0.001)
            parts.append((rng.uniform(0.6, 1), start + k / 13 + rng.uniform(-0.005, 0.005), wide(click, 0.12 if k % 2 else -0.12)))
    return lay(1.35, *parts)


def dizzy_stars():
    """Stars going round a dizzy head (1.7 s): ten soft notes of a music box, twice round the same ring from ear to ear, slower and softer."""
    rng = np.random.default_rng(166)
    parts, when = [], 0.0
    for k in range(10):
        f = D * 4 * 2 ** ((12, 16, 14, 7, 9)[k % 5] / 12)
        u = axis(0.8)
        bell = modes(0.8, [(f, 1, 0.9), (2 * f, 0.18, 0.5), (3.93 * f, 0.1, 0.2)], rng, 0.0006) * np.minimum(u / 0.003, 1) * (1 + 0.1 * np.sin(2 * np.pi * 7 * u))
        parts.append((1 - 0.055 * k, when, wide(bell, 0.75 * np.sin(2 * np.pi * k / 5))))
        when += 0.088 + 0.007 * k
    dry = lay(1.75, *parts)
    return dry + 0.16 * lay(1.75, (1, 0, top(hall(dry, 0.9, 0.9)) * np.abs(dry).max()))


def small_cough():
    """A small dry cough (0.28 s): "kuh!", a puff through a small throat and a scrap of voice falling after it."""
    rng = np.random.default_rng(167)
    t = axis(0.28)
    puff = breath_of(rng, 0.28, ((750, 1), (1350, 0.9), (2700, 0.4))) * np.minimum(t / 0.004, 1) * np.exp(-t / 0.032)
    v = voice(0.28, lambda u: 340 - 140 * np.clip(u / 0.18, 0, 1), ((750, 220, 1.0), (1350, 260, 0.7), (2700, 400, 0.2)), rng, 0.12, 0.03)
    return lay(0.28, (1.5, 0, puff), (0.6, 0, v * swell(t, 0.014, 0.2, 0.03, 0.14)))


def star_whistle():
    """Something falling out of the sky from a long way off (2.2 s, it is down at 1.85 s): a whistle sliding 1500 -> 440 Hz, nearer and nearer."""
    rng = np.random.default_rng(168)
    sec, down = 2.2, 1.85
    t = axis(sec)

    def pitch(u):
        return 1500 * (440 / 1500) ** np.clip(u / down, 0, 1) ** 1.25
    f = pitch(t) * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(t / 0.4, 1))
    air = paint(rng, sec, lambda x, u: hump(x, pitch(u), 0.14))
    y = (tone(f) + 0.14 * tone(2 * f) + 0.04 * tone(3 * f) + 0.2 * unit(air)) * (0.3 + 0.7 * np.clip(t / down, 0, 1) ** 1.4) * np.minimum(t / 0.06, 1) * np.clip((down + 0.05 - t) / 0.07, 0, 1)
    return lay(sec, (1, 0, y), (0.25, 0, top(hall(y, 1.0, 0.8))))


def ceremony_drum():
    """One soft stroke on a big ceremonial drum (0.6 s): a skin at 88 Hz with a drum's own overtones, its note easing down, a felt mallet."""
    rng = np.random.default_rng(169)
    t = axis(0.6)
    ph = 2 * np.pi * 88 * (t + 0.0024 * (1 - np.exp(-t / 0.03)))
    skin = sum(a * np.exp(-t / d) * np.sin(r * ph) for r, a, d in ((1, 1, 0.13), (1.59, 0.75, 0.09), (2.14, 0.6, 0.07), (2.65, 0.45, 0.055), (3.5, 0.4, 0.045), (4.24, 0.34, 0.04), (5.13, 0.26, 0.03), (6.2, 0.18, 0.022)))
    mallet = noise(rng, len(t), 200, 900) * np.minimum(t / 0.003, 1) * np.exp(-t / 0.018)
    dry = soft(0.6 * skin, 2.2) * np.minimum(t / 0.003, 1) + 0.22 * mallet
    return lay(0.6, (1, 0, dry), (0.14, 0, top(hall(dry, 0.7, 0.6))))


def ice_skate():
    """A blade on smooth ice (2.4 s): three strokes, each biting in and running off, then one long glide that thins out by itself."""
    def level(f, u):
        y = 0
        for a, b, g in ((0, 0.4, 0.75), (0.33, 0.78, 0.9), (0.7, 1.2, 1.0)):
            x = np.clip((u - a) / (b - a), 0, 1)
            y = y + g * np.sin(np.pi * x ** 0.6) ** 1.4 * (hump(f, 2300 + 1000 * x, 0.5) + 0.5 * np.exp(-x / 0.2) * hump(f, 800, 0.5))
        x = np.clip((u - 1.05) / 1.3, 0, 1)
        return y + 0.7 * np.clip((u - 1.05) / 0.15, 0, 1) * (1 - x) ** 1.2 * hump(f, 3100 - 900 * x, 0.45)
    one, two = (unit(paint(np.random.default_rng(170 + c), 2.4, level)) for c in (0, 1))
    return np.stack([one + 0.4 * two, two + 0.4 * one])


def scan_sweep():
    """A machine looking him over from top to toe (0.95 s): a soft electronic note gliding 1760 -> 330 Hz with a flutter, its octave under it."""
    t = axis(0.95)
    p = np.clip(t / 0.88, 0, 1)
    f = 1760 * (330 / 1760) ** (p * p * (3 - 2 * p))
    y = sum(wide(filt(chip(f * (1 + 0.003 * s), 0.5), hi=2400) + 0.6 * tone(f * (1 + 0.003 * s) / 2), 0.5 * s) for s in (-1, 1))
    y = y * (0.72 + 0.28 * np.cos(2 * np.pi * 22 * t)) * swell(t, 0, 0.95, 0.05, 0.16)
    return y + 0.12 * lay(0.95, (1, 0, top(hall(y, 0.5, 0.9)) * np.abs(y).max()))


def finger_flick():
    """A giant finger flicked off its thumb (0.16 s): one short dry snap."""
    rng = np.random.default_rng(172)
    t = axis(0.16)
    snap = noise(rng, len(t), 1200, 3800) * np.exp(-t / 0.0035)
    return wide(soft(top(0.45 * snap + modes(0.16, [(900, 1, 0.07), (1900, 0.8, 0.05), (2900, 0.25, 0.03)], rng, 0.004) + 0.5 * drop(0.16, 300, 150, 0.01, 0.02)), 2.5) * np.minimum(t / 0.001, 1))


def wood_creak():
    """A bough bending (0.45 s): the wood sticks and slips, 45 to 95 times a second and slower again, and a thick branch sounds with it."""
    rng = np.random.default_rng(173)
    t = axis(0.45)
    f = (45 + 50 * np.sin(np.pi * np.clip(t / 0.42, 0, 1)) ** 1.2) * (1 + 0.08 * drift(rng, len(t), 20))
    slips = np.diff(np.floor(np.cumsum(f) / SR), prepend=0) * rng.uniform(0.5, 1, len(t))
    branch = modes(0.12, [(320, 1, 0.075), (610, 0.9, 0.065), (980, 0.6, 0.05), (1500, 0.35, 0.035), (2300, 0.15, 0.025)], rng, 0.01)
    return wide(soft(top(signal.fftconvolve(slips, branch)[:len(t)]), 1.5) * swell(t, 0, 0.44, 0.06, 0.18))


def leaf_giggle():
    """A tree that giggles (0.65 s): five quick shakes of its leaves, "hihihihi", with the ghost of a small voice in them."""
    rng = np.random.default_rng(174)
    parts = []
    for k, loud in enumerate((0.75, 1, 0.9, 0.7, 0.5)):
        at = k / 8.6
        for _ in range(28):
            u = axis(rng.uniform(0.004, 0.014))
            lo = rng.uniform(1500, 3000) * (1 - 0.05 * k)
            parts.append((0.3 * loud * rng.uniform(0.2, 1) ** 2, at + 0.075 * rng.beta(2, 3), wide(noise(rng, len(u), lo, lo * 1.8) * np.sin(np.pi * u / u[-1]), rng.uniform(-0.7, 0.7))))
        v = voice(0.11, lambda u, n=720 - 35 * k: n * (1 + 0.12 * np.sin(np.pi * np.clip(u / 0.1, 0, 1))), ((1000, 350, 1.0), (2300, 450, 0.35)), rng, 0.2)
        parts.append((0.2 * loud, at, v * swell(axis(0.11), 0, 0.095, 0.02, 0.055)))
    return lay(0.65, *parts)


def giant_sneeze():
    """A giant's sneeze (2 s): "hah... haaah..." drawn in, the second higher and fuller, a held moment, and at 1.08 s "TCHOO!"."""
    rng = np.random.default_rng(175)
    sec, blow = 2.0, 1.08
    mouth = ((460, 170, 1.0), (780, 220, 0.8), (1750, 350, 0.22))  # an "ah" through a head a good deal larger than ours
    parts = []
    for at, long, lo, hi, loud, down in ((0.0, 0.38, 88, 112, 0.42, 0.14), (0.5, 0.44, 104, 165, 0.7, 0.05)):
        t = axis(long)
        v = voice(long, lambda u, a=lo, b=hi, s=long: a * (b / a) ** np.clip(u / s, 0, 1), mouth, rng, 0.03, 0.02)
        parts.append((loud, at, (0.6 * v + 0.5 * breath_of(rng, long, ((500, 1), (850, 0.8), (1800, 0.3)))) * swell(t, 0, long - 0.005, 0.6 * long, down)))
    t = axis(sec - blow)
    hiss = noise(rng, len(t), 1500, 4500) * np.minimum(t / 0.004, 1) * (np.exp(-t / 0.045) + 0.12 * np.exp(-t / 0.2))
    oo = voice(sec - blow, lambda u: 78 + 105 * np.exp(-np.maximum(u - 0.04, 0) / 0.16), ((300, 130, 1.0), (640, 190, 0.7), (1500, 350, 0.12)), rng, 0.02, 0.03)
    wind = breath_of(rng, sec - blow, ((300, 1), (520, 0.8), (900, 0.5))) * np.minimum(t / 0.02, 1) * np.exp(-t / 0.2)
    parts += [(0.55, blow, hiss), (1.3, blow, soft(0.4 * oo, 2.0) * np.clip((t - 0.035) / 0.03, 0, 1) * np.exp(-t / 0.2)), (0.6, blow, wind), (0.9, blow, drop(0.6, 130, 50, 0.05, 0.14))]
    dry = lay(sec, *parts)
    return dry + 0.13 * lay(sec, (1, 0, top(hall(dry, 0.8, 0.6)) * np.abs(dry).max()))


def teeth_clack():
    """Jaws as big as a barn door falling shut (0.4 s): two rows of teeth 25 ms apart, heavy and dry."""
    rng = np.random.default_rng(176)
    t = axis(0.35)

    def row(k):
        tooth = modes(0.35, [(180 * k, 1, 0.13), (420 * k, 1, 0.12), (900 * k, 0.9, 0.09), (1700 * k, 0.45, 0.06)], rng, 0.008)
        return soft(top(tooth + 0.25 * noise(rng, len(t), 700, 3500) * np.exp(-t / 0.003)), 2.5) * np.minimum(t / 0.0015, 1)
    return lay(0.4, (1, 0, wide(row(1), -0.3)), (0.85, 0.025, wide(row(1.16), 0.3)), (0.6, 0, drop(0.35, 140, 60, 0.03, 0.06)))


def heel_skid():
    """Two heels skidding over grass (0.55 s): a rough rush that sinks as he slows, turf tearing in it, the thump of the heels going in."""
    rng = np.random.default_rng(177)
    sec = 0.55
    t = axis(sec)
    slide = paint(rng, sec, lambda f, u: hump(f, 1500 * (650 / 1500) ** np.clip(u / 0.5, 0, 1), 0.75) * np.clip(1 - u / 0.52, 0, 1) ** 0.8)
    parts = [(0.45, 0, unit(slide) * np.clip(1 + 0.35 * drift(rng, len(t), 55), 0.15, 2) * np.minimum(t / 0.02, 1)), (0.9, 0, drop(0.25, 180, 80, 0.02, 0.045, 1.5))]
    for _ in range(20):
        u, lo = axis(rng.uniform(0.005, 0.016)), rng.uniform(500, 1700)
        at = 0.42 * rng.uniform() ** 1.3
        parts.append((0.5 * rng.uniform(0.3, 1) * (1 - at / 0.5), at, wide(noise(rng, len(u), lo, lo * 2) * np.sin(np.pi * u / u[-1]), rng.uniform(-0.6, 0.6))))
    return lay(sec, *parts)


def worm_squeak():
    """A worm that has just seen him (0.2 s): one tiny rubbery squeak, up and down again."""
    v = voice(0.2, lambda u: 880 + 420 * np.sin(np.pi * np.clip(u / 0.17, 0, 1)) ** 1.2, ((1300, 500, 1.0), (2600, 550, 0.25)), np.random.default_rng(178), 0.03, 0.004)
    return wide(v * swell(axis(0.2), 0, 0.185, 0.022, 0.08))


def metal_nod():
    """A golden giant bows his head and lifts it again (1.1 s): a neck of bronze that sticks and slips, a deep soft groan down (0 to 0.4 s) and
    another one up (to 0.8 s), in a hall."""
    rng = np.random.default_rng(179)
    t = axis(1.1)
    turn = np.sin(2 * np.pi * np.minimum(t, 0.8) / 0.8) ** 2  # how fast his head moves
    f = (27 + (26 + 8 * (t > 0.4)) * turn) * (1 + 0.06 * drift(rng, len(t), 12))
    slips = np.diff(np.floor(np.cumsum(f) / SR), prepend=0) * rng.uniform(0.6, 1, len(t))
    neck = modes(0.5, [(112, 1, 0.4), (187, 0.9, 0.34), (296, 0.9, 0.28), (455, 0.7, 0.22), (690, 0.4, 0.15), (1040, 0.15, 0.09)], rng, 0.004)
    dry = soft(top(signal.fftconvolve(slips, neck)[:len(t)]), 1.5) * (0.12 + 0.88 * turn) * swell(t, 0, 0.95, 0.08, 0.3)
    return lay(1.1, (1, 0, dry), (0.2, 0, top(hall(dry, 1.2, 0.4))))


def cloud_trot():
    """A cloud on four woolly feet trots in and stops (0.95 s): thirteen soft pats at the very beats its body bounces at in the homecoming
    film (Cine/HomeWays, the third), quick and far at first, slower and nearer, and the fleece that swings along."""
    rng = np.random.default_rng(180)
    t, u, parts = axis(0.95), axis(0.12), []
    beats = [0.86 * (1 - (1 - 2.5 * k / 29) ** (1 / 1.7)) for k in range(12)] + [0.85]  # it bounces every 2.5 of its 29 studs
    for k, at in enumerate(beats):
        paw = drop(0.12, *((330, 190) if k % 2 else (290, 165)), 0.012, 0.02, 1.5)
        wool = noise(rng, len(u), 350, 1900) * np.minimum(u / 0.005, 1) * np.exp(-u / 0.017)
        parts.append((min(0.3 + 0.09 * k, 1) * rng.uniform(0.88, 1), at, wide(0.6 * paw + 0.8 * wool, 0.25 if k % 2 else -0.25)))
    step = np.interp(t, beats, np.arange(len(beats)))
    fleece = noise(rng, len(t), 500, 2200) * (0.25 + 0.75 * np.sin(np.pi * (step % 1)) ** 2) * swell(t, 0, 0.95, 0.4, 0.15)
    return lay(0.95, *parts, (0.09, 0, fleece))


def wet_dog_shake():
    """Something woolly shakes itself like a wet dog (0.55 s): from side to side seven times a second, a soft floppy "fwup" at every turn,
    from ear to ear, with small tufts flying off."""
    rng = np.random.default_rng(181)
    sec, parts, u = 0.55, [], axis(0.1)
    for k, loud in enumerate((0.65, 0.95, 1, 1, 0.85, 0.6, 0.3)):
        side = 0.6 if k % 2 else -0.6
        whip = noise(rng, len(u), 260, 2300) * swell(u, 0, 0.085, 0.03, 0.05)
        parts.append((loud, 0.006 + k / 14, wide(0.8 * whip, side)))
        parts.append((0.9 * loud, 0.026 + k / 14, wide(drop(0.1, 230, 110, 0.015, 0.02, 1.5), 0.5 * side)))
        for _ in range(5):
            v, lo = axis(rng.uniform(0.004, 0.01)), rng.uniform(700, 2000)
            parts.append((0.3 * loud * rng.uniform(0.3, 1), 0.02 + k / 14 + rng.uniform(0, 0.05), wide(noise(rng, len(v), lo, lo * 2) * np.sin(np.pi * v / v[-1]), rng.uniform(-0.8, 0.8))))
    return lay(sec, *parts)


def slide_whistle_down():
    """A slide whistle pulled down in one go (0.4 s): 1450 -> 400 Hz, faster and faster, as he falls out of the still air; down at 0.33 s."""
    rng = np.random.default_rng(182)
    sec, down = 0.4, 0.33
    t = axis(sec)

    def pitch(u):
        return 1450 * (400 / 1450) ** np.clip(u / down, 0, 1) ** 1.5
    f = pitch(t) * (1 + 0.008 * np.sin(2 * np.pi * 9 * t))
    air = paint(rng, sec, lambda x, u: hump(x, pitch(u), 0.2))
    y = (tone(f) + 0.18 * tone(2 * f) + 0.07 * tone(3 * f) + 0.25 * unit(air)) * np.minimum(t / 0.018, 1) * np.clip((down + 0.03 - t) / 0.05, 0, 1)
    return lay(sec, (1, 0, y), (0.15, 0, top(hall(y, 0.4, 0.8))))


def swell_rush():
    """The edge of a shadow runs over a whole valley at us (1.7 s): a wide soft rush out of nothing, darker than wind, that is here at 1.5 s
    and gone at the cut."""
    rng = np.random.default_rng(183)
    sec, here = 1.7, 1.5
    t = axis(sec)
    grow = np.clip(t / here, 0, 1) ** 1.7 * swell(t, -1, sec, 0.5, 0.24)
    side = [unit(paint(rng, sec, lambda f, u: hump(f, 240 * (680 / 240) ** np.clip(u / here, 0, 1) ** 1.5, 0.8))) for _ in range(2)]
    deep = unit(noise(rng, len(t), 55, 130))
    return (np.stack(side) + 0.35 * wide(side[0] + side[1], 0) + 0.5 * wide(deep)) * grow * (1 + 0.12 * drift(rng, len(t), 5))


def giant_inhale():
    """The god of the north wind breathes in (2.3 s, full at 2.1 s): air streaming past us toward him, higher and faster, and the hollow of
    a chest as big as a house filling under it."""
    rng = np.random.default_rng(190)
    sec, full = 2.3, 2.1
    t = axis(sec)
    grow = np.clip(t / full, 0, 1) ** 1.6 * swell(t, -1, sec, 0.5, 0.18)
    side = [unit(paint(rng, sec, lambda f, u: hump(f, 420 * (1500 / 420) ** np.clip(u / full, 0, 1) ** 1.4, 0.6))) for _ in range(2)]
    chest = breath_of(rng, sec, ((230, 1), (520, 0.8), (980, 0.5)))
    return (np.stack(side) + 0.55 * wide(chest)) * grow * (1 + 0.15 * drift(rng, len(t), 7))


def giant_blow():
    """... and blows (3.6 s): "fffOOOoo", a gale out of a round mouth that is on us at once, holds for a second and a half and rolls away."""
    rng = np.random.default_rng(191)
    sec = 3.6
    t = axis(sec)
    loud = np.minimum(t / 0.09, 1) * np.where(t < 1.5, 1 - 0.12 * t, 0.82 * np.exp(-np.maximum(t - 1.5, 0) / 0.62))
    side = [unit(paint(rng, sec, lambda f, u: hump(f, 620 * (260 / 620) ** np.clip(u / 2.6, 0, 1), 0.85))) for _ in range(2)]
    mouth = breath_of(rng, sec, ((310, 1), (640, 0.9), (1500, 0.35)))
    deep = unit(noise(rng, len(t), 45, 120))
    gust = np.clip(1 + 0.4 * drift(rng, len(t), 6), 0.35, 1.8)
    y = (np.stack(side) + 0.6 * wide(mouth) + 0.5 * wide(deep)) * loud * gust + lay(sec, (2.0, 0, drop(0.8, 150, 48, 0.06, 0.2)))
    return np.stack([soft(c / 4, 1.6) for c in y])


def snow_burst():
    """A heap of snow flies apart, or he drops into one (0.9 s): "fwump", soft and heavy, and the powder raining down."""
    rng = np.random.default_rng(192)
    t = axis(0.9)
    fwump = noise(rng, len(t), 140, 1100) * np.minimum(t / 0.008, 1) * np.exp(-t / 0.07)
    parts = [(1, 0, drop(0.6, 170, 62, 0.04, 0.09, 1.5)), (0.8, 0, fwump), (0.16, 0.04, unit(noise(rng, len(t), 1100, 3800)) * np.minimum(t / 0.05, 1) * np.exp(-t / 0.2))]
    for _ in range(46):
        u, lo = axis(rng.uniform(0.004, 0.014)), rng.uniform(900, 2600)
        at = 0.08 + 0.7 * rng.beta(1.3, 2.6)
        parts.append((0.3 * rng.uniform(0.2, 1) ** 2, at, wide(noise(rng, len(u), lo, lo * 1.8) * np.sin(np.pi * u / u[-1]), rng.uniform(-0.8, 0.8))))
    return lay(0.9, *parts)


def snow_step():
    """A boot in fresh snow (0.3 s): "krrump", grains that give way one after another, with the small squeak of cold snow in them."""
    rng = np.random.default_rng(193)
    t = axis(0.3)
    parts = [(0.55, 0, drop(0.2, 210, 95, 0.02, 0.035, 1.5))]
    for _ in range(60):
        u, lo = axis(rng.uniform(0.002, 0.007)), rng.uniform(700, 2300)
        at = 0.19 * rng.beta(1.4, 1.8)
        parts.append((0.55 * rng.uniform(0.25, 1), at, wide(noise(rng, len(u), lo, lo * 1.9) * np.sin(np.pi * u / u[-1]), rng.uniform(-0.3, 0.3))))
    creak = voice(0.3, lambda u: 420 + 170 * np.clip(u / 0.16, 0, 1), ((1100, 400, 1.0), (2100, 500, 0.3)), rng, 0.0, 0.08)
    return lay(0.3, *parts, (0.16, 0.02, creak * swell(t, 0, 0.17, 0.05, 0.06)))


def giant_laugh():
    """A giant with a cloud for a beard laughs (2.4 s): "HO, ho, ho, hoo", from the belly, each lower than the one before, over a wide valley."""
    rng = np.random.default_rng(194)
    parts = []
    for k, (at, long, note, loud) in enumerate(((0.0, 0.36, 128, 0.9), (0.42, 0.32, 120, 1.0), (0.8, 0.32, 110, 0.85), (1.18, 0.6, 98, 0.7))):
        t = axis(long)
        v = voice(long, lambda u, n=note, s=long: n * (1.12 - 0.22 * np.clip(u / s, 0, 1)), ((430, 130, 1.0), (790, 170, 0.75), (2400, 420, 0.12)), rng, 0.03, 0.02)
        huff = breath_of(rng, long, ((420, 1), (820, 0.8), (1900, 0.3))) * np.minimum(t / 0.012, 1) * np.exp(-t / 0.05)
        parts += [(loud, at + 0.03, soft(0.5 * v, 1.6) * swell(t, 0, long - 0.01, 0.05, 0.65 * long)), (0.5 * loud, at, huff)]
    dry = lay(1.9, *parts)
    return lay(2.4, (1, 0, dry), (0.3, 0, top(hall(dry, 1.6, 0.5, 0.05)) * np.abs(dry).max()))


def hiccup():
    """A boy's hiccup (0.3 s): "h-IC!", a sip of air, a voice that leaps from 300 to 760 Hz and is shut off."""
    rng = np.random.default_rng(195)
    t = axis(0.3)
    sip = breath_of(rng, 0.3, ((900, 1), (1700, 0.9), (2900, 0.4))) * swell(t, 0, 0.07, 0.05, 0.02)
    v = voice(0.3, lambda u: 300 * (760 / 300) ** np.clip((u - 0.055) / 0.075, 0, 1) ** 1.3, ((560, 200, 1.0), (2100, 380, 0.5), (3000, 450, 0.2)), rng, 0.04, 0.01)
    shut = noise(rng, len(t), 700, 2600) * np.where(t < 0.152, 0, np.exp(-np.maximum(t - 0.152, 0) / 0.006))
    return lay(0.3, (0.4, 0, sip), (1, 0, v * swell(t, 0.05, 0.156, 0.02, 0.012)), (0.35, 0, shut))


def gulp():
    """One big swallow out of a bottle (0.45 s): "g-lug", a drop of a throat and a round bubble climbing out of the neck."""
    rng = np.random.default_rng(196)
    u = axis(0.2)
    throat = drop(0.25, 300, 120, 0.03, 0.05, 1.8)
    bubble = [(g, at, tone(f * (1 + r * u / 0.12)) * np.minimum(u / 0.008, 1) * np.exp(-u / life)) for at, f, r, life, g in ((0.1, 210, 0.9, 0.05, 1.0), (0.105, 430, 0.9, 0.035, 0.4), (0.24, 330, 1.1, 0.03, 0.45))]
    wet = noise(rng, len(u), 500, 1900) * np.minimum(u / 0.004, 1) * np.exp(-u / 0.018)
    return lay(0.45, (0.9, 0, throat), (0.25, 0, wet), *bubble)


def shutter():
    """A small camera takes a picture (0.2 s): "ka-chick", the mirror up, the curtain 60 ms later."""
    rng = np.random.default_rng(197)

    def click(k, life):
        t = axis(0.09)
        return top(modes(0.09, [(820 * k, 1, 0.05), (1650 * k, 0.8, 0.04), (2700 * k, 0.5, 0.03)], rng, 0.01) + 0.8 * noise(rng, len(t), 900, 5000) * np.exp(-t / life)) * np.minimum(t / 0.0008, 1)
    return lay(0.2, (0.75, 0, wide(click(0.8, 0.006), -0.15)), (1, 0.06, wide(click(1.12, 0.009), 0.15)), (0.4, 0.06, drop(0.1, 260, 130, 0.01, 0.02)))


def boy_giggle():
    """He giggles (0.85 s): "hih-hih-hih-heh", breath first, then a scrap of voice, each a little lower."""
    rng = np.random.default_rng(198)
    parts = []
    for k, (at, note, loud) in enumerate(((0.0, 430, 0.8), (0.17, 455, 1.0), (0.34, 420, 0.9), (0.52, 370, 0.7))):
        t = axis(0.22)
        v = voice(0.22, lambda u, n=note: n * (1.1 - 0.3 * np.clip(u / 0.2, 0, 1)), ((520, 190, 1.0), (1950, 330, 0.5), (2900, 420, 0.2)), rng, 0.05, 0.012)
        huff = breath_of(rng, 0.22, ((1100, 1), (2100, 0.9), (3200, 0.4))) * np.minimum(t / 0.006, 1) * np.exp(-t / 0.03)
        parts += [(loud, at + 0.028, v * swell(t, 0, 0.16, 0.025, 0.1)), (0.3 * loud, at, huff)]
    return lay(0.85, *parts)


def biscuit_crunch():
    """A biscuit bitten through and chewed twice (0.75 s): crumbs breaking, dry and close."""
    rng = np.random.default_rng(199)
    parts = []
    for at, many, long, loud in ((0.0, 34, 0.1, 1.0), (0.3, 20, 0.11, 0.55), (0.53, 16, 0.1, 0.4)):
        for _ in range(many):
            u, lo = axis(rng.uniform(0.0015, 0.006)), rng.uniform(700, 2600)
            parts.append((loud * rng.uniform(0.2, 1) ** 1.5, at + long * rng.beta(1.2, 2.2), wide(noise(rng, len(u), lo, lo * 2.1) * np.exp(-u / (0.35 * u[-1])), rng.uniform(-0.35, 0.35))))
        parts.append((0.35 * loud, at, drop(0.12, 330, 160, 0.015, 0.02)))
    return lay(0.75, *parts)


def flame_catch():
    """A dry tree catches fire at once (1.3 s): "fwoomp", the air sucked in and thrown back, then its bark crackling."""
    rng = np.random.default_rng(200)
    sec = 1.3
    t = axis(sec)
    rush = paint(rng, sec, lambda f, u: hump(f, 300 + 500 * np.exp(-((u - 0.16) / 0.14) ** 2), 0.8)) * np.where(t < 0.16, np.clip(t / 0.16, 0, 1) ** 1.5, 0.2 + 0.8 * np.exp(-np.maximum(t - 0.16, 0) / 0.2))
    parts = [(0.9, 0, unit(rush) * (1 + 0.3 * drift(rng, len(t), 16)) * swell(t, -1, sec, 0.5, 0.5)), (1.0, 0.1, drop(0.6, 140, 55, 0.05, 0.12))]
    when = 0.22
    while when < sec - 0.05:
        u = axis(rng.uniform(0.003, 0.012))
        parts.append((0.9 * rng.uniform(0.15, 1) ** 2, when, wide(noise(rng, len(u), 700, 3600) * np.exp(-u / 0.002) * np.minimum(u / 0.0006, 1), rng.uniform(-0.7, 0.7))))
        when += rng.exponential(1 / 34)
    return lay(sec, *parts)


def candle_out():
    """A candle blown out (0.45 s): "ffu", a short breath through round lips, and the wick that sizzles after it."""
    rng = np.random.default_rng(201)
    t = axis(0.45)
    puff = breath_of(rng, 0.45, ((480, 1), (900, 0.9), (1800, 0.4))) * np.minimum(t / 0.015, 1) * np.exp(-t / 0.06)
    wick = noise(rng, len(t), 1800, 4200) * swell(t, 0.12, 0.42, 0.04, 0.24) * np.clip(1 + 0.8 * drift(rng, len(t), 60), 0, 2.5)
    return lay(0.45, (1, 0, puff), (0.07, 0, wick))


def purr():
    """Something large and furry is happy (1.8 s): a purr of 24 beats a second, out for one second, in for the rest, lighter."""
    rng = np.random.default_rng(202)
    sec = 1.8
    t = axis(sec)
    rate = np.where(t < 1.0, 24, 27) * (1 + 0.05 * drift(rng, len(t), 6))
    ph = np.cumsum(rate) / SR
    beat = np.exp(-(ph % 1) / 0.17) * rng.uniform(0.75, 1, int(ph[-1]) + 2)[ph.astype(int)]
    body = noise(rng, len(t), 90, 260) + 0.7 * noise(rng, len(t), 260, 700) + 0.25 * noise(rng, len(t), 700, 1500)
    return wide(unit(body * beat) * (swell(t, 0, 1.0, 0.12, 0.16) + 0.6 * swell(t, 1.0, sec, 0.12, 0.35)))


# ---------- loops ----------
def tornado_loop():
    """Inside a cyclone 300 studs tall (8 s, no seam: every part repeats exactly): a rumble in the ground, a roar that goes round the
    listener every 1.33 s, two howls that climb and fall, hiss and flying grit."""
    rng = np.random.default_rng(151)
    N = 8 * SR
    t = np.arange(N) / SR

    def cyc(m, p=0.0):
        return np.sin(2 * np.pi * m * t / 8 + p)
    rumble = round_noise(rng, N, lambda f: hump(f, 48, 0.6)) * (1 + 0.35 * cyc(5) + 0.2 * cyc(11, 2))
    out = 0.75 * wide(soft(rumble * 0.6, 1.4))
    for k in range(2):  # two walls of wind, opposite each other
        body = round_noise(rng, N, lambda f: hump(f, 240, 0.9) + 0.25 * hump(f, 900, 0.8))
        turn = cyc(6, np.pi * k)
        out += 0.55 * wide(body * (0.55 + 0.45 * cyc(6, np.pi * k + np.pi / 2)), 0.85 * turn)
    for k, (f0, m, q) in enumerate(((310, 3, 0.4), (465, 2, 2.6))):  # the howls: a narrow band carried round by a wandering tone
        f = f0 * 2 ** (0.32 * cyc(m, q) + 0.12 * cyc(m + 4, q * 2))
        f *= np.round(f.mean() * 8) / (f.mean() * 8)  # whole cycles in 8 s
        narrow = np.abs(round_noise(rng, N, lambda x: np.exp(-(x / 9) ** 2)) + 1j * round_noise(rng, N, lambda x: np.exp(-(x / 9) ** 2)))
        out += (0.32, 0.22)[k] * wide(np.sin(2 * np.pi * np.cumsum(f) / SR) * narrow * (0.6 + 0.4 * cyc(m, q)), 0.6 * cyc(6, k * np.pi))
    hiss = round_noise(rng, N, lambda f: hump(f, 4200, 0.8)) * np.maximum(0.6 + 0.4 * cyc(6, 1) + 0.25 * cyc(19, 1), 0.05)
    out += 0.16 * wide(hiss, 0.7 * cyc(6, 0.8))
    for _ in range(70):  # grit and rubble, wrapped round the end
        n = int(0.12 * SR)
        u = np.arange(n) / SR
        lo = rng.uniform(300, 2500)
        bit = noise(rng, n, lo, lo * 3) * np.exp(-u / rng.uniform(0.004, 0.025))
        at = (int(rng.uniform(0, N)) + np.arange(n)) % N
        out[:, at] += rng.uniform(0.05, 0.22) * wide(bit, rng.uniform(-1, 1))
    return out


def balloon_pop():
    """A fat rubber balloon bursts (0.3 s): a soft-edged crack, its "pwop" falling 640 -> 190 Hz, and the scrap of rubber that flaps away to the right."""
    rng = np.random.default_rng(184)
    t = axis(0.3)
    crack = noise(rng, len(t), 500, 3000) * np.exp(-t / 0.007)
    scrap = noise(rng, len(t), 900, 2400) * np.clip(np.sin(2 * np.pi * 38 * t), 0, 1) * swell(t, 0.05, 0.27, 0.02, 0.15)
    return lay(0.3, (1, 0, wide(soft(top(0.8 * crack + drop(0.3, 640, 190, 0.02, 0.045, 1.5)), 2) * np.minimum(t / 0.0015, 1))), (0.3, 0, wide(scrap, np.linspace(0, 0.8, len(t)))))


def cork_squeak():
    """A cork is worked loose in a glass neck (0.36 s): three tiny squeaks of rubbed cork, each higher and a little longer than the last."""
    rng = np.random.default_rng(204)
    rows = []
    for at, f, sec, g in ((0.0, 1050, 0.075, 0.7), (0.11, 1250, 0.085, 0.8), (0.225, 1500, 0.12, 1.0)):
        u = axis(sec)
        # it sticks and slips: the tone is rough, some 90 catches a second
        catch = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 92 * u + rng.uniform(0, 6)))
        v = voice(sec, lambda x, f=f, sec=sec: f * (1 + 0.28 * x / sec), ((f * 1.2, 500, 1.0), (f * 2.1, 700, 0.4)), rng, 0.12, 0.02)
        rows.append((g, at, v * catch * swell(u, 0, sec, 0.01, 0.025)))
    return lay(0.36, *rows)


def cork_pop():
    """The cork leaves the bottle (0.26 s): "plop", a hollow neck whose note jumps up as it opens, a puff of air after it."""
    rng = np.random.default_rng(205)
    t = axis(0.26)
    f = 330 + 470 * np.clip(t / 0.03, 0, 1) ** 0.7
    neck = (tone(f) + 0.35 * tone(2.02 * f)) * np.minimum(t / 0.002, 1) * np.exp(-t / 0.042)
    burst = noise(rng, len(t), 600, 2600) * np.exp(-t / 0.006)
    puff = noise(rng, len(t), 1200, 4200) * swell(t, 0.02, 0.24, 0.02, 0.19)
    return lay(0.26, (1, 0, soft(neck, 1.6)), (0.5, 0, burst), (0.12, 0, puff))


def paw_step():
    """A paw as big as a car comes down in the grass (0.45 s): a round thump 135 -> 62 Hz with the overtones a phone can play, on a cushion of fur."""
    rng = np.random.default_rng(185)
    t = axis(0.45)
    fur = noise(rng, len(t), 160, 900) * np.minimum(t / 0.012, 1) * np.exp(-t / 0.05)
    return lay(0.45, (1, 0, soft(top(drop(0.45, 135, 62, 0.05, 0.11, 1.5) + 0.35 * drop(0.45, 270, 130, 0.04, 0.05)), 3) * np.minimum(t / 0.006, 1)), (0.45, 0, fur))


def box_slam():
    """A hollow wooden box as big as a house comes down, open side first (0.75 s): boards that knock, the air inside that booms, and a short dark room."""
    rng = np.random.default_rng(186)
    t = axis(0.7)
    boards = modes(0.7, [(118, 0.8, 0.42), (196, 1, 0.38), (318, 1, 0.32), (505, 0.85, 0.24), (790, 0.6, 0.17), (1240, 0.3, 0.1)], rng, 0.012)
    knock = noise(rng, len(t), 300, 2200) * np.exp(-t / 0.012)
    dry = soft(top(0.8 * boards + 0.5 * knock + 0.45 * drop(0.7, 105, 58, 0.05, 0.16)), 2.4) * np.minimum(t / 0.002, 1)
    return lay(0.75, (1, 0, dry), (0.3, 0, top(hall(dry, 0.45, 0.4, 0.008))))


# ---------- the list: key -> (builder, seconds it must reach its top, checks) ----------
def under(a, b):
    return lambda m: (m[a] <= b, f"{m[a]:.2f}")


def over(a, b):
    return lambda m: (m[a] >= b, f"{m[a]:.2f}")


def near(a, b, d):
    return lambda m: (abs(m[a] - b) <= d, f"{m[a]:.3f}")


def soft_top(hz):
    return ("not shrill: its middle under %d Hz" % hz, under("centre", hz))


FAST = ("starts within 30 ms", under("on", 30))
SOUNDS = {
    "FilmSub": (hit_sub, [FAST, ("most of it under 80 Hz", over("sub", 0.5)), ("still there on a phone", over("phone", -26))]),
    "FilmHeart": (heart, [FAST, ("short", under("t40", 0.6)), ("still there on a phone", over("phone", -30))]),
    "FilmAnvil": (anvil, [FAST, ("rings on for 1.5 s or more", over("t40", 1.5)), ("a clang: 40 % or more over 250 Hz", lambda m: (m["mid"] + m["high"] >= 0.4, f"{m['mid'] + m['high']:.2f}"))]),
    "FilmSkyCrack": (sky_crack, [FAST, ("bursts at 0.62 s", near("top", 0.62, 0.05)), ("bright", over("high", 0.3))]),
    "FilmRiserShort": (lambda: riser(1.5, 111, 1.0, (7, 18)), [("tops out at 1.5 s", near("top", 1.48, 0.04))]),
    "FilmRiserLong": (lambda: riser(4.0, 112, 1.0, (4, 17)), [("tops out at 4.0 s", near("top", 3.98, 0.04))]),
    "FilmRiserReverse": (riser_reverse, [("tops out at 2.0 s", near("top", 1.98, 0.04))]),
    "FilmTimeStop": (time_stop, [FAST, ("the thud at 1.15 s or before", under("top", 1.25))]),
    "FilmTimeResume": (time_resume, [("slams at 0.3 s", near("hit", 300, 30))]),
    "FilmBell": (bell_toll, [FAST, ("rings on for 4 s or more", over("t40", 4))]),
    "FilmCrystal": (crystal_ring, [FAST, ("bright", over("centre", 1000))]),
    "FilmSparkle": (sparkle_rise, [("bright", over("centre", 1500)), ("tops out late", over("top", 1.0))]),
    "FilmHarp": (harp_gliss, [FAST]),
    "FilmYelp": (pet_yelp, [FAST, ("short", under("t40", 0.6))]),
    "FilmJoy": (pet_joy, [FAST]),
    "FilmSpirit": (spirit_call, []),
    "FilmBeastLow": (beast_low, []),
    "FilmTornado": (tornado_loop, []),
    "FilmHarpNote": (harp_note, [FAST]),
    "FilmGlassPing": (glass_ping, [FAST, ("rings on for 1 s or more", over("t40", 1))]),
    "FilmStarPing": (star_ping, [FAST, ("rings on for 1 s or more", over("t40", 1))]),
    "FilmTrumpet": (trumpet_note, [("starts within 60 ms", under("on", 60))]),
    "FilmBeep": (go_beep, [FAST, ("short", under("t40", 0.5))]),
    "FilmGameJump": (game_jump, [FAST]),
    "FilmGameCoin": (game_coin, [FAST]),
    "FilmGamePower": (game_power, [FAST]),
    "FilmGameCount": (game_count, [FAST, ("a tick", under("t40", 0.08))]),
    "FilmGameWin": (game_win, [FAST]),
    "FilmGlassGather": (glass_gather, [("clicks in at 2.25 s", near("top", 2.25, 0.03)), ("bright", over("centre", 1500))]),
    "FilmChick": (chick, [FAST]),
    "FilmHueSplat": (hue_splat, [FAST, soft_top(1800), ("a plop", under("t40", 0.25))]),
    "FilmHairFizz": (hair_fizz, [FAST, soft_top(4500), ("loudest at its start", under("top", 0.25))]),
    "FilmMoonBoing": (lambda: boing(0.75, 162, 90, 150, 0.15, (14, 9), 700, 400, 0.2), [FAST, soft_top(900), ("still there on a phone", over("phone", -26))]),
    "FilmCrabSnap": (crab_snap, [FAST, soft_top(2500), ("short", under("t40", 0.2))]),
    "FilmTeethChatter": (teeth_chatter, [FAST, soft_top(2500)]),
    "FilmStoneSkip": (lambda: boing(0.4, 165, 220, 440, 0.24, (9, 9), 1150, 600, 0.11), [FAST, soft_top(1500), ("short", under("t40", 0.4))]),
    "FilmDizzyStars": (dizzy_stars, [FAST, soft_top(2000)]),
    "FilmSmallCough": (small_cough, [FAST, soft_top(2000), ("short", under("t40", 0.25))]),
    "FilmStarWhistle": (star_whistle, [soft_top(1500), ("down at 1.85 s", lambda m: (1.4 <= m["top"] <= 1.9, f"{m['top']:.2f}"))]),
    "FilmCeremonyDrum": (ceremony_drum, [FAST, soft_top(500), ("still there on a phone", over("phone", -28))]),
    "FilmIceSkate": (ice_skate, [soft_top(3500)]),
    "FilmScanSweep": (scan_sweep, [soft_top(1500)]),
    "FilmFingerFlick": (finger_flick, [FAST, soft_top(2200), ("a snap", under("t40", 0.1))]),
    "FilmWoodCreak": (wood_creak, [soft_top(1200)]),
    "FilmLeafGiggle": (leaf_giggle, [FAST, soft_top(3500)]),
    "FilmGiantSneeze": (giant_sneeze, [("sneezes at 1.08 s", near("top", 1.13, 0.06)), soft_top(1500), ("still there on a phone", over("phone", -24))]),
    "FilmTeethClack": (teeth_clack, [FAST, soft_top(1200), ("dry", under("t40", 0.3))]),
    "FilmHeelSkid": (heel_skid, [FAST, soft_top(1700)]),
    "FilmWormSqueak": (worm_squeak, [FAST, soft_top(1700), ("tiny", under("t40", 0.2))]),
    "FilmMetalNod": (metal_nod, [soft_top(500), ("still there on a phone", over("phone", -26))]),
    "FilmCloudTrot": (cloud_trot, [FAST, soft_top(1200)]),
    "FilmWetDogShake": (wet_dog_shake, [FAST, soft_top(1800), ("gone in half a second", under("t40", 0.5))]),
    "FilmSlideWhistleDown": (slide_whistle_down, [FAST, soft_top(1500), ("short", under("t40", 0.4))]),
    "FilmBalloonPop": (balloon_pop, [FAST, soft_top(1700), ("short", under("t40", 0.25)), ("still there on a phone", over("phone", -28))]),
    "FilmPawStep": (paw_step, [FAST, soft_top(400), ("still there on a phone", over("phone", -30))]),
    "FilmBoxSlam": (box_slam, [FAST, soft_top(700), ("still there on a phone", over("phone", -26))]),
    "FilmSwellRush": (swell_rush, [soft_top(900), ("here at 1.5 s", near("top", 1.45, 0.12)), ("still there on a phone", over("phone", -28))]),
    "FilmGiantInhale": (giant_inhale, [soft_top(1700), ("full at 2.1 s", near("top", 2.05, 0.15))]),
    "FilmGiantBlow": (giant_blow, [("on us at once", under("on", 120)), soft_top(900), ("still there on a phone", over("phone", -26))]),
    "FilmSnowBurst": (snow_burst, [FAST, soft_top(1500), ("still there on a phone", over("phone", -28))]),
    "FilmSnowStep": (snow_step, [FAST, soft_top(2400), ("short", under("t40", 0.3))]),
    "FilmGiantLaugh": (giant_laugh, [FAST, soft_top(900), ("still there on a phone", over("phone", -26))]),
    "FilmHiccup": (hiccup, [soft_top(1800), ("shut off", under("t40", 0.25))]),
    "FilmGulp": (gulp, [FAST, soft_top(900), ("still there on a phone", over("phone", -26))]),
    "FilmCorkSqueak": (cork_squeak, [FAST, soft_top(2200), ("tiny", under("t40", 0.36))]),
    "FilmCorkPop": (cork_pop, [FAST, soft_top(1300), ("short", under("t40", 0.25)), ("still there on a phone", over("phone", -28))]),
    "FilmShutter": (shutter, [FAST, soft_top(2600), ("two clicks", under("t40", 0.2))]),
    "FilmBoyGiggle": (boy_giggle, [FAST, soft_top(1900)]),
    "FilmBiscuitCrunch": (biscuit_crunch, [FAST, soft_top(2700)]),
    "FilmFlameCatch": (flame_catch, [("catches at 0.16 s", near("top", 0.2, 0.09)), soft_top(1300), ("still there on a phone", over("phone", -26))]),
    "FilmCandleOut": (candle_out, [FAST, soft_top(1700), ("short", under("t40", 0.45))]),
    "FilmPurr": (purr, [soft_top(500), ("still there on a phone", over("phone", -28))]),
}
LOOPS = {"FilmTornado"}
NOTES = {"FilmHarpNote": 440, "FilmGlassPing": 880, "FilmStarPing": 698.456, "FilmTrumpet": 587.33, "FilmBeep": 880, "FilmGameCoin": 1046.5}  # Hz: a film plays them up a scale


def write(key, y):
    if key not in LOOPS:
        y = np.stack([filt(c, lo=20) for c in y])
        k = int(0.02 * SR) if "Riser" in key else min(int(0.25 * SR), y.shape[1] // 8)  # a riser is loudest where it stops
        y[:, -k:] *= np.cos(0.5 * np.pi * np.linspace(0, 1, k)) ** 2
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{key}.wav"
    wavfile.write(path, SR, np.round(y * (PEAK * 32767 / np.abs(y).max())).astype(np.int16).T)
    return path


def main(args):
    png = args[args.index("--png") + 1] if "--png" in args else None
    keys = [a for a in args if a not in ("--png", png)]
    unknown = set(keys) - SOUNDS.keys()
    if unknown:
        sys.exit(f"unknown key(s) {sorted(unknown)}; known: {', '.join(SOUNDS)}")
    failed, pics = 0, []
    for key in keys or SOUNDS:
        build, checks = SOUNDS[key]
        path = write(key, build())
        y, sr, _ = sm.load(str(path))
        m = sm.measure(y, sr)
        print(sm.line(key, m))
        if key in LOOPS:
            s = sm.seam(y, sr)
            checks = checks + [("no seam", lambda _m, s=s: (abs(s["step"]) < 1.5 and s["jump"] <= 1.2, f"step {s['step']:.2f} dB, jump {s['jump']:.2f}"))]
        if key in NOTES:
            z = np.abs(np.fft.rfft(y[int(0.03 * sr):] * np.hanning(len(y) - int(0.03 * sr)), 1 << 19))
            f = np.fft.rfftfreq(1 << 19, 1 / sr)
            band = np.abs(np.log2(np.maximum(f, 1) / NOTES[key])) < 0.25
            cents = 1200 * np.log2(f[band][np.argmax(z[band])] / NOTES[key])
            checks = checks + [("in tune, and its own note the strongest", lambda _m, c=cents, own=z[band].max() / z.max(): (abs(c) < 6 and own > 0.5, f"{c:+.1f} cents, {own:.2f}"))]
        for label, test in checks:
            ok, value = test(m)
            failed += not ok
            print(f"  {'PASS' if ok else 'FAIL'} {label}: {value}")
        pics.append((key, y, sr))
    if png:
        sm.sheet(pics, png)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
