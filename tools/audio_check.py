"""Checks the game's sound in Play by measuring it, since nobody here can hear it. Needs Studio, so run it in the lock:
    python tools/studio_lock.py sound -- python tools/audio_check.py [moment ...] [--png sheet.png]
0. AudioController and AudioConfig as they are on the disk go into the place (ship.py, without its own Play).
1. gates/audio_test.luau: every film option of AudioController (layers, From, Land, fades, cues and the playlist, beds, the held
   breath, the end of a film and a skip), that the music keeps its level and no sound is cut, then every AudioConfig.Films key once.
2. The films' loudest moments (MOMENTS) played by the game itself and recorded: each hit must be as loud as film_mix.py worked it
   out, there it must be louder than everything else in the mix together, and nothing may clip.
Exits 1 when a check fails or the console has an error of the sound code."""
import json
import pathlib
import re
import subprocess
import sys
import time

import numpy as np

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import film_mix  # noqa: E402
import sound_measure as sm  # noqa: E402
import studio  # noqa: E402
import studio_win  # noqa: E402

SEED = ('{"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": true, '
        '"IntroDone": true, "FtueStep": 6}')  # ProfileManager's Studio seam TestOldSave: straight to the hub, no intro film
NEAR = 3  # dB by which a recorded hit may differ from the offline mix, after the level all recordings share (Studio's own volume)


def lua(v):
    if isinstance(v, dict):
        return "{" + ",".join(f"{k}={lua(x)}" for k, x in v.items()) + "}"
    if isinstance(v, (list, tuple)):
        return "{" + ",".join(lua(x) for x in v) + "}"
    return json.dumps(v)


def seed(value):
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {'nil' if value is None else studio.lstr(value)}) return 1", "Edit")


def self_check():
    """gates/audio_test.luau in the running game: it takes minutes, longer than one call to Studio may, so it runs beside and is asked for"""
    test = (TOOLS / "gates" / "audio_test.luau").read_text(encoding="utf-8")
    studio.run("_G.AudioTest = nil task.spawn(function() local ok, r = xpcall(function()\n" + test +
               "\nend, debug.traceback) _G.AudioTest = if ok then r else table.concat(_G.AudioLines or {}, '\\n') .. '\\nFAIL the test stopped: ' .. tostring(r) end) return 1", "Client")
    out = ""
    for _ in range(100):
        out = studio.run("return _G.AudioTest or 'WAIT'", "Client")
        if "WAIT" not in out:
            break
        time.sleep(3)
    return out


def stalled(y):
    """The longest stretch without any signal at all, in s: every moment has a bed under it, so there Studio stood still"""
    none = np.concatenate([[False], np.abs(y).max(1) < 1e-4, [False]])
    edges = np.flatnonzero(none[1:] != none[:-1])
    return float(max((b - a for a, b in zip(edges[::2], edges[1::2]) if a > sm.SR and b < len(y) - sm.SR), default=0)) / sm.SR


def record(cues, seconds, film):
    """What the players hear while the game plays these cues: samples at 44.1 kHz"""
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    try:
        studio.run(f"_G.AudioMoment({lua(cues)}, {seconds}, {lua(film)}) return 1", "Client")
    finally:
        r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not m:
        raise SystemExit("no recording: " + r[-300:])
    return sm.clip(m.group(1).replace("\\\\", "\\"))


def main(a):
    png = a[a.index("--png") + 1] if "--png" in a else None
    want = [x for x in a if x not in ("--png", png)] or list(film_mix.MOMENTS)
    if set(want) - set(film_mix.MOMENTS):  # --help too: nothing below may touch Studio by mistake
        raise SystemExit(__doc__)
    bad, takes = [], {}
    subprocess.run([sys.executable, str(TOOLS / "ship.py"), "AudioController", "AudioConfig", "--no-smoke"])  # an error in another file is not ours
    seed(SEED)
    studio_win.run("show")  # a minimized Studio draws nothing and records nothing
    try:
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        try:
            for _ in range(60):
                if "|Hub|" in studio.run("local p = game:GetService('Players').LocalPlayer return '|' .. tostring(p:GetAttribute('ActiveState')) .. '|'", "Client"):
                    break
                time.sleep(2)
            time.sleep(3)
            out = self_check()
            print(out, flush=True)
            bad += re.findall(r"^FAIL.*", out, re.M) + ([] if "PASS" in out else ["the self-check did not run"])
            for name in want if "PASS" in out and "the test stopped" not in out else []:
                seconds, _, cues = film_mix.MOMENTS[name]
                for _ in range(3):
                    takes[name] = record(cues, seconds, name not in film_mix.SKY)
                    if stalled(takes[name]) < 0.1:
                        break
                else:
                    bad.append(f"{name}: UNVERIFIED, Studio stood still for {stalled(takes.pop(name)):.1f} s in all three recordings")
            con = studio.call("get_console_output", {})
            bad += [x for x in con.splitlines() if re.search(r"AudioController|AudioConfig|Sfx_|audio_test", x) and "TestNever" not in x][:5]  # (that one must fail to load)
        finally:
            print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
    finally:
        time.sleep(2)
        seed(None)
    got = []
    for name, y in takes.items():
        m, plan = y.mean(1), film_mix.moment(name)
        loud, planned = sm.loudness(m, sm.SR), sm.loudness(film_mix.limited(plan)[0], sm.SR)
        shift = film_mix.lag(plan.sum(0), m)  # the recording starts a little before the first cue
        got += [(name, t, film_mix.contrast(loud, t + shift)[1], film_mix.contrast(planned, t)[1], film_mix.lands(name, t)[0]) for t in film_mix.MOMENTS[name][1]]
        clipped = float(np.mean(np.abs(y) > 0.999))
        print(f"{name}: peak {sm.db(np.abs(y).max()):.1f} dBFS, loudest {loud.max():.1f} LUFS")
        if clipped > 1e-4:
            bad.append(f"{name}: {clipped:.3%} of the samples clip")
    if got:
        level = float(np.median([at - plan for _, _, at, plan, _ in got]))
        print(f"the recordings are {level:+.1f} dB from the offline mix")
        for name, t, at, plan, over in got:
            print(f"{name}: hit at {t:g} s {at:.1f} LUFS, {at - plan - level:+.1f} dB from what it should be, {over:+.1f} dB over the rest of the mix")
            if abs(at - plan - level) > NEAR:
                bad.append(f"{name}: the hit at {t:g} s is {at - plan - level:+.1f} dB from the offline mix")
            if over <= 0:
                bad.append(f"{name}: the hit at {t:g} s is under the rest of the mix by {-over:.1f} dB")
    if png and takes:
        sm.sheet([(f"{name} as the players hear it", y.mean(1), sm.SR) for name, y in takes.items()], png, cols=2)
    print("AUDIO " + ("PASS" if not bad else "FAIL\n" + "\n".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
