"""Procedural sound effects for Constellation. Nobody can listen to them, so each one is built from simple physical
parts and checked by measurement. One function per sound, each with a fixed random seed, so a rerun writes the same file.
  python tools/sfx_synth.py [Key ...]   write assets/audio/gen/<Key>.wav (mono, 16-bit, 44.1 kHz, -1 dBFS peak, no DC),
                                        print duration / peak / RMS and the checks; exits 1 if a check fails
Then: python tools/oc_upload.py assets/audio/gen/<Key>.wav --name <Key> --type Audio, and add the id to
src/shared/AudioConfig.luau and assets/audio/PICKS.md.
Keys (the Aeolus after-fall cutscene, 2026-12-19): StormGust, JarRattle, CorkPop, CorkSqueak, WindHiss; and since the
storm-cloud version (storyboards v3, 2026-12-20) CloudCrackle, which takes over from JarRattle, CorkPop and CorkSqueak."""
import pathlib
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
PEAK = 10 ** (-1 / 20)  # -1 dBFS
OUT = pathlib.Path(__file__).resolve().parents[1] / "assets" / "audio" / "gen"


# ---------- building blocks ----------
def axis(sec):
    return np.arange(int(round(sec * SR))) / SR


def filt(x, lo=None, hi=None, order=2):
    """Causal Butterworth: band-pass lo..hi, high-pass with lo only, low-pass with hi only."""
    kind, fc = ("bandpass", [lo, hi]) if lo and hi else ("highpass", lo) if lo else ("lowpass", hi)
    return signal.sosfilt(signal.butter(order, fc, kind, fs=SR, output="sos"), x)


def unit(x):
    return x / np.sqrt(np.mean(x ** 2))


def noise(rng, n, lo=None, hi=None, order=2):
    return unit(filt(rng.standard_normal(n), lo, hi, order))


def drift(rng, n, hz):
    """Smooth random control signal (unit std) that wanders at about `hz`."""
    return unit(signal.sosfiltfilt(signal.butter(2, hz, "lowpass", fs=SR, output="sos"), rng.standard_normal(n)))


def since(t, t0):
    """Seconds since t0 (0 before it) and the mask of samples from t0 on."""
    return np.maximum(t - t0, 0), t >= t0


def ring(t, t0, f, tau):
    """One damped resonance struck at t0: f in Hz (an array = a pitch glide), tau = 1/e decay in seconds."""
    u, on = since(t, t0)
    return on * np.exp(-u / tau) * np.sin(2 * np.pi * np.cumsum(on * f) / SR)


def squeak(rng, t, t0, t1, f0, f1):
    """Rubber stick-slip squeak from t0 to t1 s: a buzzy harmonic tone gliding f0 -> f1 Hz with jitter, grabby chatter
    and a rubbery 2.5 kHz formant; 12 ms attack, 25 ms release."""
    n = len(t)
    f = f0 * (f1 / f0) ** np.clip((t - t0) / (t1 - t0), 0, 1) * (1 + 0.02 * drift(rng, n, 80))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = sum(k ** -0.9 * (1 + 0.8 * np.exp(-((k * f - 2500) / 900) ** 2)) * np.sin(k * ph) for k in range(1, 14))
    chatter = np.maximum(1 + 0.3 * drift(rng, n, 25), 0.3)
    env = np.sin(0.5 * np.pi * np.clip((t - t0) / 0.012, 0, 1) * np.clip((t1 - t) / 0.025, 0, 1)) ** 2
    return env * chatter * (unit(tone) + 0.05 * noise(rng, n, 2000, 6000))


# ---------- the sounds ----------
def storm_gust():
    """Aeolus's blast (2.0 s): a fast swell peaking at 0.19 s, a deep 60-900 Hz roar whose howl slides 650 -> 210 Hz,
    a rolling 28-120 Hz thunder rumble under it, gusting wobble in the tail, faded to silence. Also played at Pitch 0.6
    as a far thunder roll, so the lows stay full."""
    rng = np.random.default_rng(1101)
    t = axis(2.0)
    n, tp = len(t), 0.19
    u, _ = since(t, tp)
    rise = np.clip(t / tp, 0, 1) ** 2
    gust = np.maximum(1 + 0.25 * np.clip((t - 0.3) / 0.3, 0, 1) * drift(rng, n, 4), 0.4)
    roar = rise * (0.55 * np.exp(-u / 0.12) + 0.45 * np.exp(-u / 0.6)) * gust
    body = unit(filt(noise(rng, n, 60, 900), hi=300, order=1))  # tilted dark: more weight low in the band
    fc = np.where(t < tp, 300 + 350 * rise, 210 * (650 / 210) ** np.exp(-u / 0.5))  # howl centre, Hz
    bands = (140, 200, 290, 420, 600, 860)
    g = np.array([np.exp(-0.5 * (np.log2(b / fc) / 0.4) ** 2) for b in bands])
    g /= np.sqrt((g ** 2).sum(0))  # constant power while the howl slides
    howl = sum(gk * noise(rng, n, b / 1.2, b * 1.2) for gk, b in zip(g, bands))
    air = noise(rng, n, 900, 4500) * rise * np.exp(-u / 0.15)
    roll = np.clip(0.7 + 0.3 * drift(rng, n, 7), 0.2, 1.3)
    rumble = noise(rng, n, 28, 120) * roll * np.clip(t / 0.21, 0, 1) ** 2 * np.exp(-np.maximum(t - 0.21, 0) / 0.6)
    return roar * (body + 0.7 * howl) + 0.2 * air + 0.9 * rumble


def jar_rattle():
    """Three small clay jars knocking (0.6 s): hollow 'tok's 0.14 and 0.165 s apart, each four damped resonances
    (740-2390 Hz, 26-52 ms) detuned per clink, a contact click and a faint grit rattle inside. Re-triggered often, so
    the first clink lands at 0.5 ms."""
    rng = np.random.default_rng(2202)
    t = axis(0.6)
    n, x = len(t), np.zeros(len(t))
    modes = ((740, 1.0, 0.052), (1170, 0.65, 0.040), (1690, 0.42, 0.032), (2390, 0.26, 0.026))  # Hz, level, decay s
    for t0, gain in ((0.0005, 1.0), (0.1405, 0.8), (0.3055, 0.9)):
        det = 1 + rng.uniform(-0.04, 0.04)  # each clink sounds like a slightly different jar
        for f, a, tau in modes:
            x += gain * a * ring(t, t0, f * det * (1 + rng.uniform(-0.01, 0.01)), tau)
        u, on = since(t, t0)
        x += gain * 0.3 * on * noise(rng, n, 1500, 6000) * np.exp(-u / 0.0015)
        for _ in range(rng.integers(3, 6)):
            x += gain * rng.uniform(0.05, 0.12) * ring(t, t0 + rng.uniform(0.01, 0.1), rng.uniform(2600, 4200),
                                                       rng.uniform(0.003, 0.007))
    return x


def cork_pop():
    """A cork pulled out of a jar (0.4 s): a 58 ms rubbery squeak, then at 66 ms a hollow 'thoonk' (a resonance diving
    880 -> 520 Hz with an odd overtone, plus a bright click), then a short airy hiss."""
    rng = np.random.default_rng(3303)
    t = axis(0.4)
    n, tp = len(t), 0.066
    u, on = since(t, tp)
    f = 520 + 360 * np.exp(-u / 0.018)
    pop = ring(t, tp, f, 0.045) + 0.3 * ring(t, tp, 3 * f, 0.02)  # odd overtone = hollow, like a short tube
    click = 0.4 * on * noise(rng, n, 2000, 9000) * np.exp(-u / 0.0012)
    air = 0.1 * on * noise(rng, n, 1800, 7000) * (1 - np.exp(-u / 0.004)) * np.exp(-u / 0.07)
    return 0.15 * squeak(rng, t, 0.004, 0.062, 720, 960) + pop + click + air


def cork_squeak():
    """A cork twisting in its neck, no pop (0.3 s): one rubbery stick-slip squeak rising 600 -> 1100 Hz."""
    rng = np.random.default_rng(4404)
    return squeak(rng, axis(0.3), 0.004, 0.292, 600, 1100)


def wind_hiss():
    """Wind hissing out of a jar's cracks (4.0 s seamless loop): 1.5-8 kHz hiss whose extra end is crossfaded into its
    start, plus a soft whistle wavering about 1.33-1.63 kHz that repeats exactly every loop; steady level, no fades."""
    rng = np.random.default_rng(5505)
    N, F = int(4.0 * SR), int(0.5 * SR)
    t = np.arange(N) / SR

    def looped(lo=None, hi=None, order=2):
        # render 0.5 s filter warm-up + 4 s + 0.5 s extra, then crossfade the extra (equal power) into the start
        x = filt(rng.standard_normal(F + N + F), lo, hi, order)[F:]
        a = 0.5 * np.pi * np.arange(F) / F
        x[:F] = x[:F] * np.sin(a) + x[N:] * np.cos(a)
        return unit(x[:N])

    def cyc(m, p):  # m whole cycles per loop
        return np.sin(2 * np.pi * m * t / 4.0 + p)

    # the whistle is not crossfaded (it would beat against itself): it is built to repeat exactly every 4 s instead
    f = 1480 + 90 * cyc(1, 0.3) + 40 * cyc(2, 1.9) + 20 * cyc(5, 4.0)
    ph = 2 * np.pi * (np.cumsum(f) - f) / SR  # 1480 Hz x 4 s = 5920 whole cycles: the phase wraps exactly at the seam
    whistle = np.sin(ph) * (1 + 0.18 * cyc(1, 2.2) + 0.08 * cyc(3, 0.7)) * np.maximum(1 + 0.35 * looped(hi=60), 0.1)
    return looped(1500, 8000, 4) + 0.4 * unit(whistle)


def cloud_crackle():
    """Lightning crackling in a little storm cloud (0.55 s; the game pitches it 1.0 / 1.2 / 1.4 by tier): five sharp
    'tzk' sparks 40-110 ms apart, each a bright 1.5 ms click and a short 95-160 Hz electric buzz (band 400-5000 Hz),
    over a soft rumble (60-240 Hz) that dies away. Re-triggered often, so the first spark lands at 1 ms."""
    rng = np.random.default_rng(6606)
    t = axis(0.55)
    n = len(t)
    x = np.zeros(n)
    t0 = 0.001
    for k in range(5):
        gain = (1.0, 0.75, 0.9, 0.6, 0.45)[k]
        u, on = since(t, t0)
        x += gain * 1.2 * on * noise(rng, n, 1500, 10000) * np.exp(-u / 0.0015)
        f = rng.uniform(95, 160) * (1 + 0.03 * drift(rng, n, 40))
        buzz = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))           # a square buzz: the electric 'zz'
        life = rng.uniform(0.015, 0.035)
        x += gain * 0.35 * on * filt(buzz, 400, 5000) * np.exp(-u / life) * (1 + 0.5 * noise(rng, n, 30, 300))
        t0 += rng.uniform(0.04, 0.11)
    u, on = since(t, 0.004)
    rumble = on * noise(rng, n, 60, 240) * (1 - np.exp(-u / 0.02)) * np.exp(-u / 0.14)
    return x + 0.1 * rumble


def write(key, x, fade):
    """One-shots: 20 Hz high-pass (no DC), last `fade` s faded to zero. Loop (fade None): mean removed only, so the
    seam stays intact. Then -1 dBFS peak, 16-bit mono."""
    if fade is None:
        x = x - x.mean()
    else:
        x = filt(x, lo=20)
        k = int(fade * SR)
        x[-k:] *= np.cos(0.5 * np.pi * np.linspace(0, 1, k)) ** 2
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{key}.wav"
    wavfile.write(path, SR, np.round(x * (PEAK * 32767 / np.abs(x).max())).astype(np.int16))
    return path


# ---------- measurement ----------
def db(v):
    return 20 * np.log10(np.maximum(v, 1e-12))


def rms(y):
    return np.sqrt(np.mean(y ** 2))


def env(y, ms, hop_ms=1.0):
    """RMS envelope: window centre times (s) and RMS of `ms` windows every `hop_ms`."""
    w, h = int(SR * ms / 1000), max(1, int(SR * hop_ms / 1000))
    c = np.concatenate([[0.0], np.cumsum(y ** 2)])
    i = np.arange(0, len(y) - w + 1, h)
    return (i + w / 2) / SR, np.sqrt(np.maximum(c[i + w] - c[i], 0) / w)


def share(y, lo, hi):
    """Fraction of the energy between lo and hi Hz."""
    p = np.abs(np.fft.rfft(y)) ** 2
    f = np.fft.rfftfreq(len(y), 1 / SR)
    return p[(f >= lo) & (f < hi)].sum() / p.sum()


def peak_hz(y, t0, t1, lo, hi):
    """Strongest frequency between lo and hi Hz in the stretch t0..t1 s (Hann window, zero-padded)."""
    s = y[int(t0 * SR):int(t1 * SR)]
    p = np.abs(np.fft.rfft(s * np.hanning(len(s)), 1 << 16))
    f = np.fft.rfftfreq(1 << 16, 1 / SR)
    m = (f >= lo) & (f <= hi)
    return f[m][np.argmax(p[m])]


def check_storm(y):
    tpk = np.argmax(np.abs(y)) / SR
    te, e = env(y, 20)
    end = db(rms(y[-int(0.05 * SR):])) - db(e.max())
    return [("peak sample at 0.15-0.25 s", 0.15 <= tpk <= 0.25, f"{tpk:.3f} s"),
            ("loudest 20 ms at 0.15-0.25 s", 0.15 <= te[np.argmax(e)] <= 0.25, f"{te[np.argmax(e)]:.3f} s"),
            ("energy 25-900 Hz >= 80 %", share(y, 25, 900) >= 0.8, f"{share(y, 25, 900):.0%}"),
            ("energy under 150 Hz >= 25 % (full lows at Pitch 0.6)", share(y, 0, 150) >= 0.25, f"{share(y, 0, 150):.0%}"),
            ("fades to silence: last 50 ms <= -45 dB under the loudest 20 ms", end <= -45, f"{end:.1f} dB")]


def check_jar(y):
    onset = np.argmax(np.abs(y) >= 0.01 * np.abs(y).max()) / SR
    te, e = env(y, 2)
    pk, _ = signal.find_peaks(e, height=0.4 * e.max(), distance=60)  # envelope hop 1 ms: peaks 60+ ms apart
    gaps = np.diff(te[pk])
    decay = [te[p + np.argmax(e[p:] < e[p] / np.e)] - te[p] for p in pk]
    f1 = peak_hz(y, 0, 0.12, 100, 10000)
    return [("first clink starts within 5 ms (-40 dB)", onset <= 0.005, f"{onset * 1000:.1f} ms"),
            ("three clinks", len(pk) == 3, "at " + ", ".join(f"{v:.3f}" for v in te[pk]) + " s"),
            ("clinks 0.12-0.18 s apart", len(gaps) == 2 and all(0.12 <= g <= 0.18 for g in gaps),
             ", ".join(f"{g:.3f}" for g in gaps) + " s"),
            ("each clink decays 25-60 ms (to 1/e)", all(0.025 <= d <= 0.06 for d in decay),
             ", ".join(f"{d * 1000:.0f}" for d in decay) + " ms"),
            ("strongest resonance 700-2600 Hz", 700 <= f1 <= 2600, f"{f1:.0f} Hz"),
            ("energy 650-2700 Hz >= 70 %", share(y, 650, 2700) >= 0.7, f"{share(y, 650, 2700):.0%}")]


def check_pop(y):
    tpk = np.argmax(np.abs(y)) / SR
    te, e = env(y, 1)
    start, tpop = te[np.argmax(e >= 0.01 * e.max())], te[np.argmax(e >= 0.5 * e.max())]
    lead = db(rms(y[int((start + 0.005) * SR):int((tpop - 0.008) * SR)])) - db(e.max())
    hi, lo = peak_hz(y, tpop, tpop + 0.01, 400, 1000), peak_hz(y, tpop + 0.03, tpop + 0.05, 400, 1000)
    return [("peak within the first 0.12 s", tpk <= 0.12, f"{tpk:.3f} s"),
            ("squeak lead-in 30-80 ms before the pop", 0.03 <= tpop - start < 0.08, f"{(tpop - start) * 1000:.0f} ms"),
            ("lead-in squeak 6-30 dB under the pop", -30 <= lead <= -6, f"{lead:.1f} dB"),
            ("pop resonance dives inside 480-920 Hz", 650 <= hi <= 920 and 480 <= lo <= 650 and hi - lo >= 100,
             f"{hi:.0f} -> {lo:.0f} Hz")]


def check_squeak(y):
    a, b = peak_hz(y, 0.02, 0.05, 400, 1300), peak_hz(y, 0.245, 0.275, 400, 1300)
    _, e = env(y, 5)
    spread = db(e.max()) - db(np.median(e[e >= 0.1 * e.max()]))
    return [("starts near 600 Hz (540-720)", 540 <= a <= 720, f"{a:.0f} Hz"),
            ("rises to near 1100 Hz (950-1200)", 950 <= b <= 1200, f"{b:.0f} Hz"),
            ("harmonics: energy over 1.5 kHz >= 25 %", share(y, 1500, SR / 2) >= 0.25, f"{share(y, 1500, SR / 2):.0%}"),
            ("no pop: loudest 5 ms <= 6 dB over the median", spread <= 6, f"{spread:.1f} dB")]


def check_hiss(y):
    seam, step = abs(y[0] - y[-1]), np.percentile(np.abs(np.diff(y)), 99.9)
    _, e = env(y, 250, 250)
    med = np.median(e)
    _, es = env(np.concatenate([y[-int(0.05 * SR):], y[:int(0.05 * SR)]]), 20, 5)  # 50 ms each side of the seam
    across = np.abs(db(es) - db(np.median(env(y, 20, 20)[1]))).max()
    track, prom = [], []
    for s in np.arange(0, 3.81, 0.2):
        seg = y[int(s * SR):int((s + 0.2) * SR)]
        p = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        f = np.fft.rfftfreq(len(seg), 1 / SR)
        w = (f >= 1200) & (f <= 1800)
        track.append(f[w][np.argmax(p[w])])
        prom.append(10 * np.log10(p[w].max() / np.median(p[(f >= 2000) & (f <= 7000)])))
    ends = max(abs(db(e[0] / med)), abs(db(e[-1] / med)))
    return [("exactly 4.000 s", len(y) == 4 * SR, f"{len(y)} samples"),
            ("seam step <= 99.9th percentile of sample steps", seam <= step, f"{seam:.4f} vs {step:.4f}"),
            ("20 ms RMS across the seam within 2 dB of the median", across <= 2, f"{across:.2f} dB"),
            ("steady: 250 ms RMS range <= 1.5 dB", np.ptp(db(e)) <= 1.5, f"{np.ptp(db(e)):.2f} dB"),
            ("no fade: first and last 250 ms within 1 dB of the median", ends <= 1, f"{ends:.2f} dB"),
            ("whistle 10+ dB over the hiss in every 0.2 s", min(prom) >= 10, f"min {min(prom):.1f} dB"),
            ("whistle wavers 100+ Hz inside 1.2-1.8 kHz", np.ptp(track) >= 100 and 1200 < min(track) and max(track) < 1800,
             f"{min(track):.0f}-{max(track):.0f} Hz"),
            ("energy 1.2-9 kHz >= 85 %", share(y, 1200, 9000) >= 0.85, f"{share(y, 1200, 9000):.0%}")]


def check_crackle(y):
    onset = np.argmax(np.abs(y) >= 0.01 * np.abs(y).max()) / SR
    te, e = env(y, 5)
    peaks = [i for i in signal.find_peaks(e, height=0.3 * e.max(), distance=int(0.03 * SR / (SR * 0.001)))[0]]
    te2, e2 = env(y, 20)
    end = db(rms(y[-int(0.03 * SR):])) - db(e2.max())
    return [("first spark within 3 ms", onset <= 0.003, f"{onset * 1000:.1f} ms"),
            ("at least 4 sparks (5 ms peaks over 30 % of the loudest, 30 ms apart)", len(peaks) >= 4, f"{len(peaks)}"),
            ("loudest 20 ms in the first 0.15 s", te2[np.argmax(e2)] <= 0.15, f"{te2[np.argmax(e2)]:.3f} s"),
            ("energy 1-8 kHz >= 35 % (bright sparks)", share(y, 1000, 8000) >= 0.35, f"{share(y, 1000, 8000):.0%}"),
            ("energy under 300 Hz >= 8 % (the rumble)", share(y, 0, 300) >= 0.08, f"{share(y, 0, 300):.0%}"),
            ("fades to silence: last 30 ms <= -40 dB under the loudest 20 ms", end <= -40, f"{end:.1f} dB")]


SOUNDS = {  # key: (builder, end fade in s or None for a seamless loop, checks)
    "StormGust": (storm_gust, 0.3, check_storm),
    "JarRattle": (jar_rattle, 0.015, check_jar),
    "CorkPop": (cork_pop, 0.02, check_pop),
    "CorkSqueak": (cork_squeak, 0.005, check_squeak),
    "WindHiss": (wind_hiss, None, check_hiss),
    "CloudCrackle": (cloud_crackle, 0.06, check_crackle),
}


def main(keys):
    unknown = set(keys) - SOUNDS.keys()
    if unknown:
        sys.exit(f"unknown key(s) {sorted(unknown)}; known: {', '.join(SOUNDS)}")
    failed = 0
    for key in keys or SOUNDS:
        build, fade, check = SOUNDS[key]
        path = write(key, build(), fade)
        sr, pcm = wavfile.read(path)
        y = pcm / 32767
        print(f"{key}: {len(y) / SR:.3f} s, peak {db(np.abs(y).max()):.2f} dBFS, RMS {db(rms(y)):.2f} dBFS"
              f" -> {path.relative_to(OUT.parents[2])}")
        base = [("mono 16-bit 44.1 kHz", sr == SR and pcm.ndim == 1 and pcm.dtype == np.int16, f"{sr} Hz {pcm.dtype}"),
                ("no clipping, DC under -60 dBFS", np.abs(pcm).max() < 32767 and abs(y.mean()) < 1e-3,
                 f"max {np.abs(pcm).max()}, DC {y.mean():+.1e}")]
        for label, ok, val in base + check(y):
            failed += not ok
            print(f"  {'PASS' if ok else 'FAIL'} {label}: {val}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
