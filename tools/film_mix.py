"""How the films' sounds come out, worked out offline from src/shared/AudioConfig.luau and the samples tools/sound_measure.py keeps in
its cache: every layer at its volume, pitch, start and fades, times its SoundGroup. For balancing without ears.
    python tools/film_mix.py [Key ...] [--png sheet.png]     each key as heard; no key = every key of AudioConfig.Films. For a cue
                                                             or a playlist track also how loud and how steady it is
    python tools/film_mix.py moments [name ...] [--png ...]  the loudest moments (MOMENTS below, also what
                                                             audio_check.py plays and records in the game)
    python tools/film_mix.py worlds [name ...] [--png ...]   every pet reveal from start to end, its cues read from
                                                             src/client/Pets/RevealWorlds, and the hits that do not stand out
    python tools/film_mix.py cuts                            every sound that is let play only in part (For in AudioConfig and in the
                                                             calls) and would sound cut; exits 1 if there is one
    python tools/film_mix.py holes                           every place where a recording itself makes the music dim or a loop drop
                                                             out: tracks, a cue's build-up, where a loop starts over; exits 1 if one
    python tools/film_mix.py ids                             every asset id the films use (feed them to sound_measure.py fetch)
Columns as in sound_measure.py; a key is measured before the limiter (AudioConfig.Limiter), a moment after it, with how hard it worked.
The limiter is on what rings out and the buttons: the music, the loops and the beds go around it, as in the game."""
import pathlib
import re
import sys

import numpy as np
from scipy import signal

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sound_measure as sm  # noqa: E402

# name: (seconds, the hits in it that must land, (second, key, options of PlaySfx) ...), as the films play them (2026-12-21)
MOMENTS = {
    # FallFilm, the whole one: all of him in three flashes, his roar, his hand
    "monster": (9, [1.88, 2.65, 4.48], [(0, "BedStorm"), (0, "CueDread"), (0, "RainLoop", {"Volume": 0.4}), (0.05, "HitThunder1", {"Volume": 0.9, "For": 2.0, "FadeOut": 1.5}),
                (0.08, "RockDebris", {"Volume": 0.6}), (0.15, "WhooshBig", {"Volume": 0.8, "Pitch": 0.7}), (0.82, "PetYelp", {"Volume": 0.3, "Pitch": 1.02}),
                (0.95, "RiserShort", {"Volume": 0.6, "Land": 0.94}), (1.12, "HitThunder2", {"Volume": 0.8, "For": 2.0, "FadeOut": 1.5}),
                (1.88, "HitBraam", {"Volume": 1, "Pitch": 0.92, "For": 2.0, "FadeOut": 1.5}), (1.92, "HitThunder1", {"Volume": 0.9, "Pitch": 0.9, "For": 2.0, "FadeOut": 1.5}),
                (1.92, "MonsterGrowl", {"Volume": 0.8}), (2.25, "Hush", {"For": 0.7, "To": 0.06}), (2.28, "MonsterBreath", {"Volume": 0.9}),
                (2.65, "MonsterRoar", {"Volume": 1.35, "For": 3.92, "FadeOut": 1.5}), (2.65, "HitBoom", {"Volume": 0.8, "For": 2.0, "FadeOut": 1.2}),
                (2.95, "FeatherFlutter", {"Volume": 0.6}), (2.98, "WhooshBig", {"Volume": 0.8}), (4.05, "WhipPan", {"Volume": 0.7}),
                (4.05, "WhooshBig", {"Volume": 0.8, "Pitch": 0.8, "Land": 0.46}), (4.15, "PetYelp", {"Volume": 0.5, "Pitch": 1.0}), (4.48, "HitBoom", {"Volume": 1.4}),
                (4.48, "HitSub", {"Volume": 1.2}), (4.48, "Whack", {"Volume": 1.5}), (4.55, "PetYelp", {"Volume": 0.6, "Pitch": 1.22}), (4.55, "WingSlam", {"Volume": 0.7}),
                (4.82, "Whack", {"Volume": 0.35, "Pitch": 1.4}), (4.85, "WhooshBig", {"Volume": 0.7, "Pitch": 0.9}), (5.25, "TimeStop", {"Volume": 0.7}),
                (5.25, "Hush", {"For": 1.6, "To": 0.04}), (5.32, "Heartbeat", {"Volume": 1})]),
    # FallFilm, the short one: the held breath, the blow, the crash
    "crash": (9, [2.18, 5.58], [(0, "BedStorm"), (0, "CueDread"), (0, "RainLoop", {"Volume": 0.4}), (0.02, "Whack", {"Volume": 0.6}), (0.28, "PetYelp", {"Volume": 0.5, "Pitch": 1.32}),
                (0.38, "HitThunder1", {"Volume": 0.6, "Pitch": 1.05, "For": 2, "FadeOut": 1.5}), (0.45, "ClothRush", {"Volume": 0.4}), (0.65, "Hush", {"For": 1.15, "To": 0.3}),
                (0.65, "WhooshLow", {"Volume": 0.7, "Pitch": 0.55}), (0.72, "Heartbeat", {"Volume": 0.8}), (1.42, "Heartbeat", {"Volume": 0.9}),
                (1.72, "WhooshBig", {"Volume": 1, "Land": 0.45}), (1.82, "Heartbeat", {"Volume": 1}), (2.18, "HitBoom", {"Volume": 1}), (2.18, "Whack", {"Volume": 0.9}),
                (2.18, "FeatherFlutter", {"Volume": 0.8}), (2.18, "CloudCrackle", {"Volume": 0.6}), (2.18, "HitThunder2", {"Volume": 0.7, "Pitch": 1.1, "For": 2, "FadeOut": 1.5}),
                (2.52, "WhooshLow", {"Volume": 0.7}), (2.72, "WhooshFast", {"Volume": 0.8, "Pitch": 0.9}), (3.08, "DiveWhoosh", {"Volume": 0.8}), (3.12, "ClothRush", {"Volume": 0.6}),
                (3.38, "RiserShort", {"Volume": 0.6, "Land": 2.2}), (3.82, "WhooshFast", {"Volume": 0.7, "Pitch": 0.75}), (4.28, "WhooshLow", {"Volume": 0.6, "Pitch": 1.2}),
                (4.58, "WhooshBig", {"Volume": 0.9, "Land": 1.0}), (4.92, "HitBoom", {"Volume": 0.75, "Pitch": 1.13}), (5.15, "HitBoom", {"Volume": 0.75, "Pitch": 1.06}),
                (5.35, "HitBoom", {"Volume": 0.75, "Pitch": 0.99}), (5.58, "HitCrater", {"Volume": 1.15}), (5.58, "LandingBoom", {"Volume": 0.6}), (5.78, "RockDebris", {"Volume": 0.8}),
                (6.45, "WhooshBig", {"Volume": 0.6, "Pitch": 0.75}), (6.75, "Hush", {"For": 0.75, "To": 0.05})]),
    # RevealRamp: the last knock of a rare storm cloud
    "knock": (8, [5.0], [(0, "BedStorm"), (0, "RainLoop"), (0, "CueDread", {"Volume": 0.9, "FadeIn": 1.2}), (1, "RiserLong", {"Volume": 0.95, "Land": 4}), (5, "LaunchThump", {"Volume": 0.62, "Pitch": 0.8}),
                         (5, "CrystalRing", {"Volume": 0.55}), (5, "HitSub", {"Pitch": 0.92}), (5, "HitBoom", {"Volume": 0.9, "Pitch": 0.96}), (5, "HitBraam", {"Volume": 0.9}),
                         (5.05, "HitThunder1", {"Volume": 0.9, "Pitch": 0.95}), (5.12, "RockDebris", {"Volume": 0.7})]),
    # RevealWorlds/Cosmic: the star bursts
    "nova": (9, [1.4, 2.6], [(0, "BedVoid"), (0, "CueLegendary", {"Land": 2.64}), (0, "RiserReverse"), (1.05, "TimeStop", {"Volume": 0.5}), (1.4, "HitBoom"), (1.44, "ChoirHit"), (2.6, "HitBraam"), (3.44, "HitMagic"),
                             (4.6, "PetJoy")]),
    # RevealWorlds/Secret: the sky breaks
    "glass": (11, [3.5], [(0, "BedStorm"), (0, "HitThunder1"), (0.95, "HitThunder2"), (1.5, "TimeStop", {"Volume": 1.4}), (3, "BedVoid"), (3.5, "HitGlass", {"Volume": 0.6, "Pitch": 0.6}),
                          (4.05, "HitGlass", {"Pitch": 0.8}), (4.5, "HitGlass", {"Volume": 1.2, "Pitch": 0.65}), (4.95, "HitGlass", {"Volume": 1.3, "Pitch": 0.5}), (5.6, "HitBraam"),
                          (6.1, "WhooshBig", {"Pitch": 0.6}), (6.6, "HitCrater"), (7.1, "HitGlass", {"Volume": 1.4, "Pitch": 0.45}), (8.2, "SpiritCall")]),
    # SetsForge: the three blows, the wings on his back
    "forge": (10, [3.0, 4.8], [(0, "BedForge"), (0, "CueForge", {"Land": 3}), (0.6, "ChainRattle"), (2.45, "WhooshLow", {"Land": 0.55}), (3, "HitMetal"), (3, "HitSub"), (3.04, "RockDebris", {"Volume": 0.5}),
                               (3.35, "WhooshLow", {"Land": 0.55}), (3.9, "HitMetal", {"Pitch": 0.94}), (3.9, "HitSub"), (3.94, "RockDebris", {"Volume": 0.5}), (4.25, "WhooshLow", {"Land": 0.55}),
                               (4.8, "HitMetal", {"Pitch": 0.88}), (4.8, "HitSub"), (4.8, "HitBoom"), (4.84, "RockDebris", {"Volume": 0.5}), (7.2, "WingSlam"), (7.2, "HitBoom", {"Volume": 0.6}),
                               (7.65, "WingUnfurl"), (7.65, "ChoirSwell")]),
    # SetsFusion: three comets into one
    "fusion": (10, [6.0], [(0, "BedStorm"), (0, "CueFusion", {"Land": 6}), (1, "RiserLong", {"Land": 4}), (1.5, "TornadoLoop", {"FadeIn": 0.4, "For": 3.2}), (3.5, "RiserShort", {"Volume": 0.6, "Land": 1.5}),
                           (5, "Hush", {"For": 1, "To": 0.04}), (5.15, "Heartbeat", {"Volume": 0.6}), (6, "HitBoom"), (6, "HitMagic"), (6, "ChoirHit"), (6.03, "HitThunder1", {"Volume": 0.7}),
                           (6.8, "WingFlapBig"), (6.85, "PetJoy")]),
    # SetsGift: it lands like a meteor, strains at its ribbon, opens
    "gift": (10, [4.6, 6.2], [(0, "BedSky"), (0, "CueGift", {"Land": 6.2}), (3.3, "HitSub", {"Volume": 0.5}), (3.7, "GiftFall", {"Land": 0.9}), (4.6, "HitCrater"), (4.6, "HitBoom"), (4.65, "RockDebris", {"Volume": 0.6}),
                              (4.9, "ClothRush", {"Volume": 0.5}), (4.98, "Hush", {"For": 0.75, "To": 0.05}), (5.1, "FeatherFlutter", {"Volume": 0.6}), (5.75, "RibbonUnwrap"),
                              (5.75, "RiserReverse", {"Land": 0.45, "Volume": 0.6}), (6.2, "HitBoom"), (6.2, "HitMagic"), (6.2, "ChoirHit"), (7.5, "LandingBoom", {"Volume": 0.6})]),
    # RevealWorlds/Divine: the sun opens
    "sun": (10, [6.12], [(0, "BedTemple"), (0, "CueEpic", {"Land": 6.15}), (3.4, "RiserReverse", {"Land": 2.72}), (3.4, "SparkleRise", {"Volume": 0.5}), (5.12, "FireWings"), (6.12, "HitBoom"), (6.12, "HitBraam"),
                         (6.7, "HitCrater", {"Volume": 0.6}), (8.5, "PetJoy")]),
    # TakeoffFilm and HomecomingFilm, the long ones: every run plays them, the short ones after the first time
    "takeoff": (7, [2.1], [(0.02, "WingUnfurl", {"Volume": 0.9}), (0.02, "RiserLong", {"Volume": 0.7, "Land": 2.1}), (0.1, "WhooshLow"), (0.4, "RockDebris", {"Volume": 0.45}), (1.05, "BreathIn"),
                           (1.4, "Hush", {"For": 0.7, "To": 0.05}), (2.1, "LaunchThump"), (2.1, "LaunchWhoosh"), (2.1, "HitSub"), (2.1, "HitBoom", {"Volume": 0.8}), (2.1, "WingSlam"), (2.13, "RockDebris"),
                           (2.82, "CloudShatter"), (2.82, "WhooshBig"), (2.82, "ChoirHit"), (3.3, "WhooshBy"), (3.35, "FeatherFlutter", {"Volume": 0.6})]),
    "home": (7, [3.5], [(0, "CueHome", {"FadeIn": 0.3}), (0.02, "GlideWind", {"For": 2.4, "FadeOut": 0.4}), (0.36, "WhooshBig"), (0.5, "WhooshBy"), (1, "PetJoy", {"Volume": 0.5}), (1.6, "WingFlapBig", {"Volume": 0.6}),
                        (2.59, "WhooshFast"), (2.78, "Hush", {"For": 0.66, "To": 0.08}), (3.5, "LandingBoom"), (3.5, "HitCrater"), (3.5, "HitSub"), (3.5, "RockDebris", {"Volume": 0.5}),
                        (3.62, "BodyThud", {"Volume": 0.4}), (3.95, "CrowdPets", {"Volume": 0.6}), (4.35, "CoinGain", {"Volume": 0.5})]),
    # Flight/EventArrival: the sky events, no film is running then
    "solar": (7, [2.3], [(0, "RiserReverse", {"Land": 2.3}), (0.75, "HitSub", {"Volume": 0.5}), (1.45, "HitSub", {"Volume": 0.8}), (2.3, "EventStart"), (2.3, "HitBoom"), (2.3, "ChoirHit", {"Volume": 0.8}),
                         (3.35, "FireWings", {"Volume": 0.9})]),
    "storm": (12, [3.4], [(0, "StormGust"), (0, "RiserLong", {"Land": 2.6, "Volume": 0.7}), (1.2, "HitThunder1", {"Volume": 0.45, "Pitch": 0.85}), (2, "HitThunder1", {"Volume": 0.8}), (2.65, "Hush", {"For": 1.2}),
                          (3.4, "EventStart"), (3.4, "HitThunder2"), (3.4, "HitBraam", {"Volume": 0.7}), (4.5, "WhooshBig"), (4.7, "RainLoop", {"For": 7, "FadeOut": 2, "Volume": 0.6})]),
    "eclipse": (9, [3.7], [(0, "RiserLong", {"Land": 3.7, "Volume": 0.8}), (3.1, "CrystalRing", {"Volume": 0.9}), (3.1, "Hush", {"For": 0.9}), (3.7, "EventStart"), (3.7, "HitSub"), (3.7, "BellToll"),
                           (3.7, "ChoirSwell", {"Volume": 0.8}), (4.75, "WhooshLow")]),
}
SKY = {"solar", "storm", "eclipse"}  # the moments that play while no film runs
CONFIG = pathlib.Path(__file__).resolve().parents[1] / "src" / "shared" / "AudioConfig.luau"
WORLDS = CONFIG.parents[1] / "client" / "Pets" / "RevealWorlds"
SR = 44100
# as in AudioController:
FULL_HIT = 0.4  # a hit played softer than this does not end a held breath
HUSH_DOWN = 0.6  # seconds a held breath takes to come (AudioController's HUSH)
DIRECT = {"Music", "Cue", "Loop", "Bed", "Ambience"}  # the groups that do not go through the limiter
TRIM_FADE = 0.5  # the end of a sound that is let play only in part
FADE_OUT = 1.2  # a stopped loop, one bed over into the next
CUE_IN = 0.8  # one cue over into the next
LIFT_BACK = 0.3  # s: the end of a cue's Lift


def table(text, at):
    """Reads the Luau table that starts at text[at] == '{': (a dict with 1, 2 .. for the unnamed entries, index after it)"""
    token = re.compile(r'\s*(?:--[^\n]*\n\s*)*(?:([A-Za-z_]\w*)\s*=\s*)?')
    value = re.compile(r'id\("(\d+)"\)|"([^"]*)"|(-?\d+(?:\.\d+)?)|(true|false|nil)|([A-Za-z_]\w*)')
    out, n, i = {}, 0, at + 1
    while True:
        i = re.compile(r'(?:\s|,|--[^\n]*\n)*').match(text, i).end()
        if text[i] == "}":
            return out, i + 1
        m = token.match(text, i)
        key, i = m.group(1), m.end()
        if key is None:
            n += 1
            key = n
        if text[i] == "{":
            out[key], i = table(text, i)
            continue
        v = value.match(text, i)
        assert v, text[i:i + 60]
        out[key] = v.group(1) or v.group(2) if v.group(3) is None and v.group(4) is None else float(v.group(3)) if v.group(3) else v.group(4) == "true"
        if v.group(5):
            out[key] = v.group(5)
        i = v.end()


def config():
    text = CONFIG.read_text(encoding="utf-8")
    pick = lambda name: table(text, text.index("{", text.index("AudioConfig." + name + " = ")))[0]
    return pick("Films"), pick("Groups")


def every():
    """Every key the game has, the ones from before the films too"""
    text = CONFIG.read_text(encoding="utf-8")
    return {**table(text, text.index("{", text.index("AudioConfig.Sounds = ")))[0], **config()[0]}


def parts(d):
    return [d, *(d.get("Layers") or {}).values()]


def play(aid, volume, pitch=1.0, start=0.0, last=None, fade_in=0.0, fade_out=TRIM_FADE):
    """One voice as the game starts it"""
    y, sr, _ = sm.load(aid)
    y = y[int(start * sr):]
    n = int(len(y) / sr / pitch * SR)
    if last:
        n = min(n, int(last * SR))
    pos = np.arange(n) * pitch * sr / SR
    out = np.interp(pos, np.arange(len(y)), y) * volume
    fade_in = fade_in or (0.015 if start > 0 else 0)
    if fade_in:
        k = min(int(fade_in * SR), n)
        out[:k] *= np.sin(0.5 * np.pi * np.linspace(0, 1, k))
    if last and fade_out:
        k = min(int(fade_out * SR), n)
        out[n - k:] *= np.cos(0.5 * np.pi * np.linspace(0, 1, k))
    return out


def lifted(d, start, speed, n):
    """How much louder the player plays a cue's own quiet place (its Lift), sample by sample"""
    a, b, by = d["Lift"].values()
    at = start + np.arange(n) * speed / SR
    return by ** np.clip(np.where(at < b, (at - a) / (b - a), 1 - (at - b) / LIFT_BACK), 0, 1)


def heard(d, groups, limit=30.0, speed=1.0):
    """A whole key as it comes out of the speakers with the Settings sliders at their default (speed = PlaySfx's Pitch)"""
    g = groups["Over" if d.get("Over") else d["Group"]] * d.get("Gain", 1)
    voices = []
    if d.get("Till"):
        limit = min(limit, (d["Till"] - d.get("From", 0)) / d.get("Pitch", 1))
    for p in parts(d):
        last = p["For"] / speed if p.get("For") else None  # a part of the recording: played faster, it is over sooner
        if d.get("Group") in ("Bed", "Cue", "Music") or d.get("Looped"):
            last = min(last or limit, limit)
        y = play(p["Id"], p.get("Volume", 1) * g, p.get("Pitch", 1) * speed, p.get("From", 0), last, p.get("FadeIn", 0), p.get("FadeOut", TRIM_FADE))
        if d.get("Lift"):
            y *= lifted(d, p.get("From", 0), p.get("Pitch", 1) * speed, len(y))
        voices.append((int(p.get("Wait", 0) * SR), y))
    out = np.zeros(max(a + len(y) for a, y in voices))
    for a, y in voices:
        out[a:a + len(y)] += y
    return out


def moment(name, only=None):
    """One of MOMENTS worked out offline, with the held breath: [the effects, the loops, the music]; only = what starts with the hit at that second, alone"""
    films, groups = config()
    keys = every()
    seconds, _, given = MOMENTS[name]
    n = int(seconds * SR)
    cues = []  # (second, key, its row, how loud, how fast)
    for at, key, *rest in given:
        d, o = keys.get(key, {}), rest[0] if rest else {}
        loud, speed = o.get("Volume", 1), o.get("Pitch", o.get("Speed", 1))
        if key not in films and key != "Hush":  # an older key's call gives volume and pitch outright, and its Pair comes with it
            loud = o["Volume"] / d["Volume"] if "Volume" in o else 1
            speed = o["Pitch"] / d.get("Pitch", 1) if "Pitch" in o else 1
            if d.get("Pair"):
                cues.append((at, d["Pair"], keys[d["Pair"]], loud, 1, {}))
        cues.append((at, key, d, loud, speed, o))
    hits = [at for at, _, d, loud, *_ in cues if d.get("Break") and loud >= FULL_HIT]
    for group, cross in (("Bed", FADE_OUT), ("Cue", CUE_IN)):  # one at a time: the next one ends it
        row = sorted((c for c in cues if c[2].get("Group") == group), key=lambda c: c[0])
        for now, then in zip(row, row[1:]):
            cues[cues.index(now)] = (*now[:5], {**now[5], "For": then[0] - now[0] + cross, "FadeOut": cross})
    t = np.arange(n) / SR
    breath = np.ones(n)
    for at, key, *_, o in cues:
        if key == "Hush":
            on = (t >= at) & (t < min([at + o.get("For", 1), *(h for h in hits if h > at)]))
            breath[on] = o.get("To", 0.03) + (1 - o.get("To", 0.03)) * (1 - np.minimum((t[on] - at) / HUSH_DOWN, 1)) ** 2
    out = np.zeros((3, n))
    for at, key, d, loud, speed, o in cues:
        if not d.get("Id") or (only is not None and (d["Group"] in ("Cue", "Bed") or abs(at - only) > 0.12)):
            continue
        if "Land" in o:
            at += o["Land"] - d["Hit"] / speed
            lead = min(max(o["Land"] - d["Hit"] / speed, 0), d.get("Lead", 0))
            at -= lead
            d = {**d, "From": d.get("From", 0) - lead * speed * d.get("Pitch", 1)}
        y = heard({**d, **{k: o[k] * (speed if k == "For" else 1) for k in ("For", "FadeIn", "FadeOut") if k in o}}, groups, seconds, speed) * loud
        i = int(at * SR)
        y = y[max(0, -i):]
        i = max(0, i)
        m = min(len(y), n - i)
        if m <= 0:
            continue
        group = "Over" if d.get("Over") or o.get("Over") else "Loop" if d.get("Looped") and d["Group"] == "SFX" else d["Group"]
        row = 2 if group in ("Music", "Cue") else 1 if group in DIRECT else 0
        out[row, i:i + m] += y[:m] * (breath[i:i + m] if group not in ("UI", "Over", "Music", "Cue") else 1)
    return out


def world(name):
    """A pet's reveal (RevealWorlds/<name>.luau, the whole film) as a row of MOMENTS, every cue at the real second it falls on.
    shortcut: reads the cue tables as text, so what a cue works out from other variables is left out and named; the game knows better."""
    text = (WORLDS / f"{name}.luau").read_text(encoding="utf-8")

    def end(i):
        depth = 0
        for j in range(i, len(text)):
            depth += (text[j] == "{") - (text[j] == "}")
            if not depth:
                return j + 1

    first = text.index("Kit.Plan({") + 9
    length, shot = 0.0, {}
    for s in table(text, first)[0].values():
        shot[s[1]] = length
        length += s[2]
    slow = re.search(r"\bSlow = \{", text)
    slows = sorted((shot[s[1]] + s[2], s) for s in table(text, slow.end() - 1)[0].values()) if slow else []
    clock, real, since = 0.0, [], None  # Film.luau's clock: real[i] = the film's second after i / 60 s
    while clock < length:
        speed = 1.0
        if slows and clock >= slows[0][0]:
            s = slows[0][1]
            since = len(real) / 60 if since is None else since
            t, up, down = len(real) / 60 - since, s.get("In", 0.12), s.get("Out", 0.2)
            speed = 1 + (s["Speed"] - 1) * min(t / up, 1, max(1 - (t - up - s["For"]) / down, 0))
            if t >= up + s["For"] + down:
                slows, since = slows[1:], None
        clock += speed / 60
        real.append(clock)
    when = lambda t: float(np.searchsorted(real, t)) / 60

    fixed = {k: float(v) for k, v in re.findall(r"^local (\w+) = ([\d.]+)\b(?! *[-+*/])", text, re.M)}

    def number(expr, known):
        expr = re.sub(r"\bif .+? then .+? else ", "", re.sub(r"\bAT\.(\w+)", lambda m: str(shot[m.group(1)]), expr))  # a computer's film
        return float(eval(expr, {"__builtins__": {}}, {**fixed, **known}))  # our own source, digits and loop counters

    def loop(i):
        """The values of the counters of the loop that text[i] stands in"""
        line = text[text.rfind("\n", 0, i) + 1:i]
        for m in reversed(list(re.finditer(r"\n(\t*)for (\w+)(?:, (\w+))? (?:= ([^,\n]+), ([^,\n]+?)|in (\w+|\{[\d., ]+\})) do\b", text[:i]))):
            if len(m.group(1)) < len(line) - len(line.lstrip("\t")):
                if m.group(4):
                    return [{m.group(2): k} for k in range(int(number(m.group(4), {})), int(number(m.group(5), {})) + 1)]
                at = m.start(6) if m.group(6)[0] == "{" else re.search(rf"local {m.group(6)} = \{{", text).end() - 1
                return [{m.group(2): k, m.group(3): v} for k, v in table(text, at)[0].items()]
        return [{}]

    cues, left = [], []
    for m in re.finditer(r'\{ "(\w+)", ([^,{}"]+), ', text):
        if m.group(1) not in shot or m.start() < end(first) or slow and slow.start() < m.start() < end(slow.end() - 1):
            continue
        body = text[m.start():end(m.start())]
        if 'Only = "Short"' in body:
            continue
        sounds = [(k, o or "") for k, o in re.findall(r'\bSfx = [^"{}]*"(\w+)"(?:[^{}]*?Opts = (\{[^{}]*\}))?', body)] + re.findall(r'env\.Sfx\("(\w+)"(?:, (\{[^{}]*\}))?', body)
        if not sounds:
            continue
        if any(not re.fullmatch(r"[\d .+*/()-]|AT\.\w+", x) for x in re.findall(r"AT\.\w+|[A-Za-z_]\w*|.", m.group(2))):
            try:
                rounds = loop(m.start())
            except Exception:
                rounds = [{}]
        else:
            rounds = [{}]
        land = re.search(r'\bLand = \{ "(\w+)", ([\d.]+) \}', body)
        for known in rounds:
            try:
                at = shot[m.group(1)] + number(m.group(2), known)
            except Exception:
                left.append(f"{m.group(1)} {m.group(2)} {sounds[0][0]}")
                break
            for key, given in sounds:
                o = {}
                for k, v in re.findall(r"(\w+) = ([^,{}]+)", given):
                    try:
                        o[k] = v.strip() == "true" or number(v, known)
                    except Exception:
                        pass
                if land and key == sounds[0][0]:
                    o["Land"] = max(when(shot[land.group(1)] + float(land.group(2))) - when(at), 0)
                cues.append((when(at), key, o))
                if "Gap = true" in body and key == sounds[0][0]:  # RareWorldKit's blink of silence before the blow
                    cues.append((when(at) - 0.15, "Hush", {"For": 0.4, "To": 0.06}))
    for word, at in (("Bed", 0.02), ("Music", 0.04)):
        m = re.search(rf'\b{word} = (?:"(\w+)"|\{{ "(\w+)", "(\w+)", ([\d.]+) \}})', text[end(first):])
        if m:
            cues.append((at, m.group(1) or m.group(2), {"Land": when(shot[m.group(3)] + float(m.group(4)))} if m.group(2) else {}))
    cues.sort(key=lambda c: c[0])
    for i, (at, key, o) in enumerate(cues):  # a loop that is stopped
        if o.get("Stop"):
            for j in reversed(range(i)):
                if cues[j][1] == key:
                    cues[j] = (*cues[j][:2], {**cues[j][2], "For": at - cues[j][0] + FADE_OUT, "FadeOut": FADE_OUT})
                    break
    cues = [c for c in cues if not c[2].get("Stop")]
    films, hits = config()[0], []
    for at, key, o in cues:
        if films.get(key, {}).get("Break") and o.get("Volume", 1) >= FULL_HIT and all(abs(at - h) > 0.12 for h in hits):
            hits.append(round(at, 2))
    return (len(real) / 60 + 1.5, hits, cues), left


def lands(name, t, whole=None):
    """How far the hit at second t is over everything else that sounds in its first 400 ms: (dB, dB on a phone's speaker)"""
    hit = moment(name, t).sum(0)
    rest, a = (moment(name) if whole is None else whole).sum(0) - hit, int(t * SR)
    phone = signal.butter(4, 250, "high", fs=SR, output="sos")
    return tuple(float(sm.loudness(f(hit)[a:a + int(0.4 * SR)], SR)[0] - sm.loudness(f(rest)[a:a + int(0.4 * SR)], SR)[0])
                 for f in (lambda y: y, lambda y: signal.sosfilt(phone, y)))


def cuts():
    """Every sound that is let play only in part and is still loud when its end begins (less than 20 dB under its own loudest), but gone
    (20 dB further down) in under a quarter of a second, where left alone it would have rung on.
    shortcut: a call whose For is worked out from other variables is left out; audio_test.luau checks the player's own fades"""
    keys, films, found = every(), config()[0], []
    rows = [("AudioConfig", k, {}) for k in keys]
    for f in sorted((CONFIG.parents[1] / "client").rglob("*.luau")):
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for k, o in re.findall(r'"(\w+)", (?:Opts = )?\{([^{}]*\bFor = [^{}]*)\}', line):
                o = {a: float(v) for a, v in re.findall(r"(\w+) = ([\d.]+)(?= *(?:,|$))", o)}
                if k in keys and "For" in o:
                    rows.append((f"{f.name}:{n}", k, o))
    for place, k, o in rows:
        d = keys[k]
        speed = o.get("Pitch", 1) / (1 if k in films or "Pitch" not in o else d.get("Pitch", 1))
        for i, p in enumerate(parts(d) if d["Id"] else []):
            last = o.get("For", p.get("For"))
            if not last:
                continue
            fade = min(o.get("FadeOut", p.get("FadeOut", TRIM_FADE)), last)
            a = p["Id"], 1, p.get("Pitch", 1) * speed, p.get("From", 0)
            z, (part, whole) = int((last - fade) * 100), (sm.envelope(play(*a, last=t, fade_out=fade), SR, 20, 10)[1] for t in (last, None))
            if z >= len(whole):
                continue  # it had rung out by then
            at = whole[max(0, z - 8):z + 1].max()
            gone, alone = (float(np.argmax(np.append(e[z + 1:], 0) <= at * 0.1) + 1) / 100 for e in (part, whole))  # to its first quiet
            if at > whole[:z + 1].max() * 0.1 and gone < 0.25 and (d.get("Looped") or alone > max(2 * gone, gone + 0.1)):
                found.append(f"{place}: {k}{'#%d' % (i + 1) if i else ''} is {sm.db(at / whole[:z + 1].max()):.0f} dB under its loudest at {last - fade:.2f} s and gone {gone:.2f} s later; alone it rings for {alone:.2f} s more")
    return found


def holes():
    """Where the sound drops by itself, however steady the player keeps its volumes: a track, or a cue from the start of its build-up
    (Lead) until the next piece comes in, that is over 6 dB under the music round it for 0.6 s after the leveller; a loop that dips by
    9 dB as it starts over; and a hit whose recording begins with silence, so that it always comes late"""
    keys, groups, found = every(), config()[1], []
    hub = np.median(sm.loudness(levelled(heard(keys["MusicHub"], groups, 600)), SR, 1.0))
    for k, d in keys.items():
        if d["Group"] in ("Music", "Cue"):
            track, rate = d["Group"] == "Music", d.get("Pitch", 1)
            begin = d.get("From", 0) - d.get("Lead", 0) * rate
            loud = sm.loudness(levelled(heard({**d, "From": begin, "FadeIn": 0}, groups, 600)), SR, 1.0)
            loud = loud[: int(((d.get("Till") or sm.load(d["Id"])[2]) - begin) / rate / 0.05) - 25]  # (there it is on its way out)
            under = (np.array([np.median(loud[max(0, i - 160):i + 160]) for i in range(len(loud))]) if track else hub) - loud
            edge = np.flatnonzero(np.diff(np.concatenate([[0], under > 6, [0]])))
            found += [f"{k} is up to {under[a:b].max():.0f} dB under the music round it for {(b - a) * 0.05:.1f} s, {a * 0.05 * rate + begin:.1f} s into the recording" for a, b in zip(edge[::2], edge[1::2]) if b - a >= 12]
        elif not d.get("Looped") and not d.get("Hit"):
            t, e = sm.envelope(heard(d, groups, 4), SR, 10, 2)
            first = t[np.argmax(e > e.max() / 100)]
            if first > 0.045:
                found.append(f"{k} says nothing for its first {first * 1000:.0f} ms (move its From on)")
        for i, p in enumerate(parts(d) if d.get("Looped") else []):
            name = k + (f"#{i + 1}" if i else "")
            y, sr, length = sm.load(p["Id"])
            a, b = (p.get("From", 0), p["Till"]) if p.get("Till") else (0, length)
            if b * sr > len(y) + sr * 0.05:
                found.append(f"{name}: only {len(y) / sr:.0f} of {length:.0f} s are in the cache, so the place where it starts over is not known")
                continue
            turn = np.concatenate([y[int((b - 0.8) * sr):int(b * sr)], y[int(a * sr):int((a + 0.8) * sr)]])
            dip = sm.db(np.median(sm.envelope(y, sr, 50, 10)[1]) / max(sm.envelope(turn, sr, 50, 10)[1][:-6].min(), 1e-9))
            if dip > 9:
                found.append(f"{name} drops by {dip:.0f} dB where it starts over")
    return found


def compressor(name):
    text = CONFIG.read_text(encoding="utf-8")
    return table(text, text.index("{", text.index(f"AudioConfig.{name} = ")))[0]


LEVEL_LOWER = 4.0  # dB: Roblox's own leveller comes out this much under the sum below, and moves the same (2026-12-23, against Studio's recording:
#                    the hub's music 4.4, the gift film's 3.6; it hears both channels, these samples are their middle)


def turned_down(by, how):
    """By how many dB a compressor that listens to `by` turns its sound down at every sample, roughly"""
    up, down = (np.exp(-1 / (how[k] * SR)) for k in ("Attack", "Release"))
    over = np.maximum(sm.db(np.abs(by) + 1e-9) - how["Threshold"], 0) * (1 - 1 / how["Ratio"])
    cut, g = np.empty(len(by)), 0.0
    for i, want in enumerate(over.tolist()):
        k = up if want > g else down
        g = want + (g - want) * k
        cut[i] = g
    return cut


def levelled(music):
    """The music as it is heard, after its leveller"""
    how = compressor("Level")
    return music * 10 ** ((how["GainMakeup"] - LEVEL_LOWER - turned_down(music, how)) / 20)


def limited(y, lim=None):
    """A moment as it is heard: its effects through the limiter, the loops and the levelled music round it. (the result, by how many dB
    the limiter turned the effects down at every sample)"""
    fx, loops, music = y
    cut = turned_down(fx, lim or compressor("Limiter"))
    return fx * 10 ** (-cut / 20) + loops + levelled(music), cut


def contrast(loud, t):
    """How far a hit at second t stands out: (dB over the 400 ms before it, its own loudest 400 ms in LUFS)"""
    k = int(round(t / 0.05))
    at = float(loud[max(0, k - 1):k + 10].max())
    return at - float(loud[max(0, k - 9)]), at


def steady(y):
    """How loud a piece of music is, and where the recording itself dims: its longest stretch 5 dB or more under its middle loudness"""
    loud = sm.loudness(y, SR)
    up = np.flatnonzero(np.concatenate([[True], loud > np.median(loud) - 5, [True]]))
    k = int(np.argmax(np.diff(up)))
    return f" middle {np.median(loud):.1f} LUFS, 5 dB under it for {(up[k + 1] - up[k] - 1) * 0.05:.1f} s at {up[k] * 0.05:.0f} s"


def lag(want, got):
    """Seconds by which a recording is behind the offline mix of the same moment"""
    a, b = (sm.envelope(y, SR, 20, 5)[1] for y in (want, got))
    a, b = np.log10(a + 1e-3), np.log10(b + 1e-3)
    c = signal.correlate(b - b.mean(), a - a.mean(), "full")
    return float((np.argmax(c) - (len(a) - 1)) * 0.005)


def main(a):
    films, groups = config()
    if a[:1] == ["ids"]:
        return print(" ".join(dict.fromkeys(p["Id"] for d in films.values() for p in parts(d) if p.get("Id"))))
    if a[:1] == ["cuts"]:
        found = cuts()
        return print("\n".join(found) or "no sound is cut") or bool(found)
    if a[:1] == ["holes"]:
        found = holes()
        return print("\n".join(found) or "no hole in the music or a loop") or bool(found)
    png = a[a.index("--png") + 1] if "--png" in a else None
    names = [x for x in a if x not in ("--png", png)]
    if names[:1] == ["moments"]:
        pics = []
        for name in names[1:] or MOMENTS:
            y, cut = limited(moment(name))
            loud = sm.loudness(y, SR)
            print(f"{name:9} peak {sm.db(np.abs(y).max()):5.1f} dBFS at {np.abs(y).argmax() / SR:.2f} s, loudest {loud.max():.1f} LUFS | limiter {cut.max():.1f} dB at most, over 3 dB for {np.mean(cut > 3) * len(y) / SR:.2f} s")
            for t in MOMENTS[name][1]:
                print("          hit at %g s: %.1f LUFS, %+.1f dB over the 400 ms before it; %+.1f dB over the rest of the mix, %+.1f on a phone" % (t, contrast(loud, t)[1], contrast(loud, t)[0], *lands(name, t)))
            pics.append((name, y, SR))
        return sm.sheet(pics, png, cols=2) if png else None
    if names[:1] == ["worlds"]:
        pics = []
        for name in names[1:] or sorted(p.stem for p in WORLDS.glob("*.luau") if "Kit.Plan({\n" in p.read_text(encoding="utf-8")):
            MOMENTS[name], left = world(name)
            whole = moment(name)
            y, cut = limited(whole)
            loud, found = sm.loudness(y, SR), {t: lands(name, t, whole) for t in MOMENTS[name][1]}
            print(f"{name:10} {len(y) / SR - 1.5:4.1f} s, {len(MOMENTS[name][2])} sounds, peak {sm.db(np.abs(y).max()):5.1f} dBFS at {np.abs(y).argmax() / SR:.2f} s, loudest {loud.max():.1f} LUFS, middle {np.median(loud):.1f} | "
                  f"limiter {cut.max():.1f} dB at most, over 6 dB for {np.mean(cut > 6) * len(y) / SR:.2f} s | {len(found)} hits, {sum(v[0] >= 2 for v in found.values())} at least 2 dB over the rest")
            for t, v in found.items():
                if v[0] < 2:
                    print(f"           {t:5.2f} s {v[0]:+.1f} dB, {v[1]:+.1f} on a phone: " + ", ".join(f"{k} {o.get('Volume', 1):g}" for at, k, o in MOMENTS[name][2] if abs(at - t) < 0.12))
            if left:
                print("           left out: " + "; ".join(left))
            pics.append((name, y, SR))
        return sm.sheet(pics, png, cols=2) if png else None
    pics = []
    for key in names or films:
        d = every()[key]
        if not d.get("Id"):
            print(f"{key[:34]:34} no asset")
            continue
        try:
            y = heard(d, groups, {"Cue": 25, "Music": 600}.get(d["Group"], 30))
        except FileNotFoundError as e:
            print(f"{key[:34]:34} not in the cache: {pathlib.Path(e.filename).stem}")
            continue
        print(sm.line(key, sm.measure(y, SR)) + (f" Hit {d['Hit']:.2f}" if d.get("Hit") else "") + (steady(y) if d["Group"] in ("Cue", "Music") else ""))
        pics.append((key, y, SR))
    if png and pics:
        sm.sheet(pics, png, cols=4)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
