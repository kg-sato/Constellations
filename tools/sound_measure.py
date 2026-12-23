"""Measures sounds that nobody here can hear. It reads an asset's samples through Studio itself (AudioPlayer:GetWaveformAsync
in Edit mode; no audio file is downloaded) or a local .wav, and gives length, level, onset, spectrum, silence and loop seam as
numbers, plus a picture (waveform over a spectrogram) to look at.
    python tools/studio_lock.py sound -- python tools/sound_measure.py fetch <id> ...     samples into the cache (needs Studio)
    python tools/sound_measure.py show <id | file.wav | clip.mp4> ... [--png sheet.png]   offline: one line each, and the pictures; for a
                                                             recorded film also where it is silent and how much of it clips
    python tools/sound_measure.py selftest                                                known signals, no Studio needed
The cache is <temp>/constellation_audio, never the repo: library sounds stay on Roblox.
Columns: len s | peak dBFS | mom = loudest 400 ms, LUFS (K-weighted) | phone = the same after a phone speaker's 300 Hz high-pass |
  on = ms until it starts (-30 dB under its loudest 5 ms) | hit = ms until it is within 6 dB of its loudest 5 ms | t40 = s from the
  loudest point until it stays 40 dB under it | sub/low/mid/high = share of the energy under 80, 80-250, 250-2000, over 2000 Hz."""
import base64
import json
import pathlib
import subprocess
import sys
import tempfile
import time

import numpy as np
from scipy import signal
from scipy.io import wavfile

CACHE = pathlib.Path(tempfile.gettempdir()) / "constellation_audio"
SR = 44100
FFMPEG = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
PLACE = "85351115603442"


class Live:
    """One open Studio MCP session for many calls (tools/studio.py starts a new one per call: 0.5 s instead of 0.08 s)"""

    def __init__(self):
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "tools"))
        import studio_live
        self.p, self.rpc = studio_live.session()
        found = []
        for _ in range(8):  # the plugin attaches a few seconds after the server starts
            r = self.rpc("tools/call", {"name": "list_roblox_studios", "arguments": {}})
            found = json.loads(r["result"]["content"][0]["text"]).get("studios", [])
            if found:
                break
            time.sleep(2.5)
        self.sid = ([s for s in found if PLACE in s.get("name", "")] or found)[0]["id"]

    def call(self, tool, args):
        r = self.rpc("tools/call", {"name": tool, "arguments": {**args, "studio_id": self.sid}})
        return "".join(c.get("text", "") for c in r["result"]["content"]) if "result" in r else "ERROR " + json.dumps(r)

    def luau(self, code, dm="Edit"):
        return self.call("execute_luau", {"code": code, "datamodel_type": dm})

    def close(self):
        self.p.kill()


# one GetWaveformAsync call gives at most 8192 samples, so a sound is read in pieces of that size, many at a time
FETCH = r"""
local ids, sr, maxSeconds = %s, %d, %d
local E, S = game:GetService("EncodingService"), game:GetService("SoundService")
_G.SoundMeasure = {}
local out, left = {}, #ids
for _, id in ids do
	task.spawn(function()
		local p = Instance.new("AudioPlayer")
		p.AutoLoad = true
		p.Asset = "rbxassetid://" .. id
		p.Parent = S
		local t0 = os.clock()
		while not p.IsReady and os.clock() - t0 < 25 do task.wait() end
		local len = p.TimeLength
		local n = math.floor(math.min(len, maxSeconds) * sr)
		local b, pieces, bad = buffer.create(n * 2), math.ceil(n / 8192), nil
		for c = 0, pieces - 1 do
			local i0 = c * 8192
			local m = math.min(8192, n - i0)
			local function read()
				local ok, w = pcall(function() return p:GetWaveformAsync(NumberRange.new(i0 / sr, (i0 + m) / sr), m) end)
				if ok then
					for k = 1, math.min(#w, m) do
						buffer.writei16(b, (i0 + k - 1) * 2, math.clamp(math.round(w[k] * 32767), -32767, 32767))
					end
				else
					bad = tostring(w)
				end
				pieces -= 1
			end
			task.spawn(read)
			if c %% 24 == 23 then task.wait() end
		end
		while pieces > 0 and os.clock() - t0 < 90 do task.wait() end
		_G.SoundMeasure[id] = if n > 0 then buffer.tostring(E:Base64Encode(b)) else ""
		table.insert(out, id .. " " .. string.format("%%.4f", len) .. " " .. #_G.SoundMeasure[id] .. " " .. (bad or (if pieces > 0 then pieces .. " pieces missing" else "ok")))
		p:Destroy()
		left -= 1
	end)
end
local t1 = os.clock()
while left > 0 and os.clock() - t1 < 120 do task.wait() end
return table.concat(out, "\n")
"""
TAKE = 98000  # Studio cuts a reply at 100,000 characters


def fetch(ids, live=None, sr=SR, max_seconds=420, say=print):
    """Puts each asset's samples in the cache; returns {id: length in s} of those that loaded."""
    CACHE.mkdir(exist_ok=True)
    ids = [i for i in dict.fromkeys(ids) if not (CACHE / f"{i}.npz").exists()]
    got, own = {}, live is None
    live = live or (Live() if ids else None)
    for k in range(0, len(ids), 6):
        part = ids[k:k + 6]
        rows = live.luau(FETCH % ("{" + ",".join(f'"{i}"' for i in part) + "}", sr, max_seconds))
        for row in rows.splitlines():
            bits = row.split(" ", 3)
            if len(bits) < 4 or not bits[2].isdigit():
                say("fetch:", row[:200])
                continue
            aid, length, size, state = bits[0], float(bits[1]), int(bits[2]), bits[3]
            if size == 0 or state != "ok":
                say(f"fetch: {aid} did not load ({state})")
                continue
            text = "".join(live.luau(f'return string.sub(_G.SoundMeasure["{aid}"], {a + 1}, {a + TAKE})').strip()
                           for a in range(0, size, TAKE))
            y = np.frombuffer(base64.b64decode(text), dtype=np.int16)
            np.savez(CACHE / f"{aid}.npz", y=y, sr=sr, length=length)
            got[aid] = length
    if own and live:
        live.luau("_G.SoundMeasure = nil")
        live.close()
    return got


def clip(path):
    """The sound of a recording Studio made (video_capture, tools/cine_clip.py): samples x 2 channels. Studio leaves stretches out of
    the audio track where nothing plays; they are filled in, else everything after them would come too early"""
    CACHE.mkdir(exist_ok=True)
    wav = CACHE / "clip.wav"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(path), "-vn", "-af", "aresample=async=1:first_pts=0", "-ac", "2", "-ar", str(SR), str(wav)], check=True)
    return wavfile.read(wav)[1].astype(np.float64) / 32767


def load(what):
    """(samples -1..1, sample rate, full length in s) of a cached asset id, a .wav path or a recorded clip"""
    if str(what).lower().endswith(".mp4"):
        y = clip(what)
        return y.mean(1), SR, len(y) / SR
    if str(what).lower().endswith(".wav"):
        sr, y = wavfile.read(what)
        y = y.astype(np.float64) / 32767
        return (y.mean(1) if y.ndim > 1 else y), sr, len(y) / sr
    d = np.load(CACHE / f"{what}.npz")
    return d["y"].astype(np.float64) / 32767, int(d["sr"]), float(d["length"])


# ---------- numbers ----------
def db(v):
    return 20 * np.log10(np.maximum(v, 1e-9))


def kweight(y, sr):
    """The two filters of ITU-R BS.1770 (a high shelf, then a high-pass), worked out for any sample rate"""
    k, q = np.tan(np.pi * 1681.974450955533 / sr), 0.7071752369554196
    vh = 10 ** (3.999843853973347 / 20)
    vb, a0 = vh ** 0.4996667741545416, 1 + k / q + k * k
    shelf = [(vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0, 1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
    k, q = np.tan(np.pi * 38.13547087602444 / sr), 0.5003270373238773
    a0 = 1 + k / q + k * k
    high = [1, -2, 1, 1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
    return signal.sosfilt(np.array([shelf, high]), y)


def loudness(y, sr, window=0.4):
    """Loudness (LUFS) of every `window` s, a value each 50 ms; a sound shorter than the window is padded with silence"""
    k = kweight(np.concatenate([y, np.zeros(max(0, int(window * sr) - len(y)))]), sr)
    c, w = np.concatenate([[0], np.cumsum(k ** 2)]), int(window * sr)
    i = np.arange(0, len(k) - w + 1, max(1, int(0.05 * sr)))
    return -0.691 + 10 * np.log10(np.maximum((c[i + w] - c[i]) / w, 1e-12))


def silent(y, sr, floor=-50, least=0.4):
    """The stretches of at least `least` s in which nothing is heard (every 400 ms under `floor` LUFS): [(from, to)] in s"""
    out, a = [], None
    loud = loudness(y, sr)
    for i, v in enumerate([*loud, 0.0]):
        if v < floor:
            a = i if a is None else a
        elif a is not None:
            if (i - 1 - a) * 0.05 + 0.4 >= least:
                out.append((round(a * 0.05, 2), round((i - 1) * 0.05 + 0.4, 2)))
            a = None
    return out


def envelope(y, sr, ms=5.0, hop=1.0):
    w, h = max(1, int(sr * ms / 1000)), max(1, int(sr * hop / 1000))
    p = np.concatenate([y, np.zeros(w)])
    c = np.concatenate([[0], np.cumsum(p ** 2)])
    i = np.arange(0, len(y), h)
    return i / sr, np.sqrt(np.maximum(c[i + w] - c[i], 0) / w)


def shares(y, sr, edges=(80, 250, 2000)):
    p = np.abs(np.fft.rfft(y)) ** 2
    f = np.fft.rfftfreq(len(y), 1 / sr)
    cut = [0, *edges, sr]
    return [float(p[(f >= a) & (f < b)].sum() / max(p.sum(), 1e-20)) for a, b in zip(cut, cut[1:])]


def phone(y, sr):
    return signal.sosfilt(signal.butter(4, 300, "highpass", fs=sr, output="sos"), y)


def measure(y, sr):
    te, e = envelope(y, sr)
    top = e.max() if len(e) and e.max() > 0 else 1e-9
    k = int(np.argmax(e))
    under = np.nonzero(e > top * 0.01)[0]
    p = np.abs(np.fft.rfft(y)) ** 2
    f = np.fft.rfftfreq(len(y), 1 / sr)
    tail = np.nonzero(e >= top * 10 ** (-50 / 20))[0]
    m = {
        "len": len(y) / sr, "peak": float(db(np.abs(y).max())), "mom": float(loudness(y, sr).max()),
        "phone": float(loudness(phone(y, sr), sr).max()),
        "on": float(te[np.argmax(e >= top * 10 ** (-30 / 20))] * 1000), "hit": float(te[np.argmax(e >= top * 0.5)] * 1000),
        "top": float(te[k]), "t40": float(te[under[-1]] - te[k]) if len(under) else 0.0,
        "end": float(len(y) / sr - te[tail[-1]]) if len(tail) else 0.0,
        "centre": float((f * p).sum() / max(p.sum(), 1e-20)),
    }
    m["sub"], m["low"], m["mid"], m["high"] = shares(y, sr)
    return m


def seam(y, sr):
    """How a loop's end meets its start: the level step in dB, the spectrum difference in dB (24 bands), and the sample jump
    against the sound's usual sample-to-sample steps (over 1 = a click)"""
    n = min(int(0.4 * sr), len(y) // 4)
    a, b = y[-n:], y[:n]
    fb = np.geomspace(60, min(16000, sr / 2.2), 25)

    def bands(x):
        p = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
        f = np.fft.rfftfreq(len(x), 1 / sr)
        return np.array([10 * np.log10(p[(f >= lo) & (f < hi)].sum() + 1e-12) for lo, hi in zip(fb, fb[1:])])

    usual = np.percentile(np.abs(np.diff(y)), 99.5)
    return {"step": float(db(np.sqrt(np.mean(b ** 2))) - db(np.sqrt(np.mean(a ** 2)))),
            "tone": float(np.sqrt(np.mean((bands(a) - bands(b)) ** 2))), "jump": float(abs(y[0] - y[-1]) / max(usual, 1e-9))}


def line(name, m):
    return (f"{name[:34]:34} {m['len']:6.2f}s pk {m['peak']:6.1f} mom {m['mom']:6.1f} phone {m['phone']:6.1f} on {m['on']:5.0f} hit {m['hit']:5.0f} "
            f"top {m['top']:5.2f} t40 {m['t40']:5.2f} end {m['end']:4.2f} | {m['sub']:4.0%} {m['low']:4.0%} {m['mid']:4.0%} {m['high']:4.0%} c {m['centre']:5.0f}")


# ---------- the picture ----------
def picture(y, sr, title, w=560, h=250):
    """Waveform over a log-frequency spectrogram (40 Hz to 16 kHz, 80 dB range); time marks each 0.5, 1, 5 or 10 s"""
    from PIL import Image, ImageDraw
    n = 2048 if len(y) > 0.4 * sr else 1024
    pad = np.concatenate([np.zeros(n // 2), y, np.zeros(n)])
    hop = max(1, len(y) // w)
    i = np.minimum(np.arange(w) * len(y) // w, len(y))
    fr = np.stack([pad[a:a + n] for a in i]) * np.hanning(n)
    s = db(np.abs(np.fft.rfft(fr, axis=1)) / n * 4)
    f = np.fft.rfftfreq(n, 1 / sr)
    sh, wh = int(h * 0.66), int(h * 0.34) - 16
    want = np.geomspace(16000, 40, sh)
    img = np.stack([np.interp(want, f, row) for row in s], 1)
    v = np.clip((img - (img.max() - 80)) / 80, 0, 1)
    stops = np.array([[8, 8, 24], [70, 20, 110], [190, 50, 90], [250, 150, 40], [255, 250, 200]], float)
    k = v * 4
    j = np.minimum(k.astype(int), 3)
    rgb = stops[j] + (stops[j + 1] - stops[j]) * (k - j)[..., None]
    im = Image.new("RGB", (w, h), (14, 14, 20))
    im.paste(Image.fromarray(rgb.astype(np.uint8)), (0, h - sh))
    d = ImageDraw.Draw(im)
    top = max(np.abs(y).max(), 1e-6)
    for x in range(w):
        part = y[x * len(y) // w:max((x + 1) * len(y) // w, x * len(y) // w + 1)]
        if len(part):
            mid = 16 + wh / 2
            d.line([(x, mid - part.max() / top * wh / 2), (x, mid - part.min() / top * wh / 2)], fill=(120, 200, 255))
    sec = len(y) / sr
    tick = 0.1 if sec < 1.2 else 0.5 if sec < 6 else 1 if sec < 12 else 5 if sec < 70 else 10
    for q in np.arange(0, sec, tick):
        x = q / sec * w
        d.line([(x, 16), (x, h)], fill=(60, 60, 80))
        d.text((x + 2, h - 11), f"{q:g}", fill=(200, 200, 210))
    for hz in (80, 250, 2000, 8000):
        yy = h - sh + np.argmin(np.abs(want - hz))
        d.line([(0, yy), (6, yy)], fill=(255, 255, 255))
        d.text((8, yy - 5), str(hz), fill=(255, 255, 255))
    d.text((3, 2), title[:92], fill=(255, 255, 255))
    return im


def sheet(items, path, cols=3):
    """items: [(title, samples, sample rate)]"""
    from PIL import Image
    pics = [picture(y, sr, t) for t, y, sr in items]
    w, h = pics[0].size
    rows = (len(pics) + cols - 1) // cols
    out = Image.new("RGB", (w * min(cols, len(pics)) + 4 * (cols - 1), (h + 6) * rows), (40, 40, 50))
    for i, p in enumerate(pics):
        out.paste(p, ((i % cols) * (w + 4), (i // cols) * (h + 6)))
    out.save(path)


def selftest():
    t = np.arange(SR) / SR
    tone = 10 ** (-20 / 20) * np.sin(2 * np.pi * 997 * t)
    assert abs(loudness(tone, SR).max() - -23.0) < 0.2, loudness(tone, SR).max()  # BS.1770: a -20 dBFS sine, one channel
    late = np.concatenate([np.zeros(int(0.1 * SR)), np.sin(2 * np.pi * 50 * t) * np.exp(-t / 0.1)])
    m = measure(late, SR)
    assert 90 < m["on"] < 110 and m["sub"] > 0.95 and m["phone"] < m["mom"] - 20, m
    assert silent(np.concatenate([tone, np.zeros(SR), tone]), SR) == [(1.0, 2.0)], silent(np.concatenate([tone, np.zeros(SR), tone]), SR)
    loop = np.sin(2 * np.pi * 100 * t)
    assert seam(loop, SR)["jump"] < 1.01 and abs(seam(loop, SR)["step"]) < 0.1
    assert seam(np.concatenate([loop[: SR // 2], 0.1 * loop[SR // 2:]]), SR)["step"] > 15
    print("selftest ok")


def main(a):
    if a[:1] == ["selftest"]:
        return selftest()
    if a[:1] == ["fetch"]:
        got = fetch(a[1:])
        return print(f"{len(got)} fetched into {CACHE}")
    if a[:1] != ["show"]:
        sys.exit(__doc__)
    png = a[a.index("--png") + 1] if "--png" in a else None
    names = [x for x in a[1:] if x not in ("--png", png)]
    items = []
    for x in names:
        y, sr, _ = load(x)
        print(line(pathlib.Path(x).stem, measure(y, sr)))
        if x.lower().endswith(".mp4"):
            print("    silent: " + (", ".join(f"{a:g} to {b:g} s" for a, b in silent(y, sr)) or "nowhere") + f"; {np.mean(np.abs(y) > 0.999):.3%} of it clips")
        items.append((pathlib.Path(x).stem, y, sr))
    if png:
        sheet(items, png)


if __name__ == "__main__":
    main(sys.argv[1:])
