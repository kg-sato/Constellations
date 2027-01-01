"""How the films' sounds come out, worked out offline from src/shared/AudioConfig.luau and the samples tools/sound_measure.py keeps in
its cache: every layer at its volume, pitch, start and fades, times its SoundGroup. For balancing without ears.
    python tools/film_mix.py [Key ...] [--png sheet.png]     each key as heard; no key = every key of AudioConfig.Films. For a
                                                             tune also how loud and how steady it is
    python tools/film_mix.py moments [name ...] [--png ...]  the loudest moments (MOMENTS below, also what
                                                             audio_check.py plays and records in the game)
    python tools/film_mix.py worlds [name ...] [--png ...]   every pet reveal from start to end, its cues read from
                                                             src/client/Pets/RevealWorlds, and the hits that do not stand out
    python tools/film_mix.py cuts                            every sound that is let play only in part (For in AudioConfig and in the
                                                             calls) and would sound cut; exits 1 if there is one
    python tools/film_mix.py holes                           every place where a recording itself makes the music dim or a loop drop
                                                             out: the tunes, where a loop starts over; exits 1 if one
    python tools/film_mix.py ids                             every asset id the films use (feed them to sound_measure.py fetch)
    python tools/film_mix.py levels                          assets/audio/LEVELS.md: every key, who plays it and when, how loud its file is
                                                             (ffmpeg) and how loud it is heard; exits 1 if one is over its step (STEPS)
    python tools/film_mix.py tune <Music key> [from to]      for a tune of AudioConfig.Tunes: its beat, the best places to go round between (From
                                                             and Till play the same bar) and the Volume at which it is as loud as the others
Columns as in sound_measure.py; a key is measured before the limiter (AudioConfig.Limiter), a moment after it, with how hard it worked.
The limiter is on what rings out and the buttons: the music, the loops and the beds go around it, as in the game.
AudioConfig.Kinds is applied as in the game: every kind's Level, and what finds no Room does not start."""
import pathlib
import re
import subprocess
import sys
import tempfile

import numpy as np
from scipy import signal

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sound_measure as sm  # noqa: E402

# name: (seconds, the hits in it that must land, (second, key, options of PlaySfx) ...), as the films play them (2026-12-21)
MOMENTS = {
    # RevealRamp: the last knock of a rare storm cloud
    "knock": (8, [5.0], [(0, "BedStorm"), (0, "RainLoop"), (1, "RiserLong", {"Volume": 0.95, "Land": 4}), (5, "LaunchThump", {"Volume": 0.62, "Pitch": 0.8}),
                         (5, "CrystalRing", {"Volume": 0.55}), (5, "HitSub", {"Pitch": 0.92}), (5, "HitBoom", {"Volume": 0.9, "Pitch": 0.96}), (5, "HitBraam", {"Volume": 0.9}),
                         (5.05, "HitThunder1", {"Volume": 0.9, "Pitch": 0.95}), (5.12, "RockDebris", {"Volume": 0.7})]),
    # RevealWorlds/Cosmic: the star bursts
    "nova": (9, [1.4, 2.6], [(0, "BedVoid"), (0, "RiserReverse"), (1.05, "TimeStop", {"Volume": 0.5}), (1.4, "HitBoom"), (1.44, "ChoirHit"), (2.6, "HitBraam"), (3.44, "HitMagic"),
                             (4.6, "PetJoy")]),
    # RevealWorlds/Secret: the sky breaks
    "glass": (11, [3.5], [(0, "BedStorm"), (0, "HitThunder1"), (0.95, "HitThunder2"), (1.5, "TimeStop", {"Volume": 1.4}), (3, "BedVoid"), (3.5, "HitGlass", {"Volume": 0.6, "Pitch": 0.6}),
                          (4.05, "HitGlass", {"Pitch": 0.8}), (4.5, "HitGlass", {"Volume": 1.2, "Pitch": 0.65}), (4.95, "HitGlass", {"Volume": 1.3, "Pitch": 0.5}), (5.6, "HitBraam"),
                          (6.1, "WhooshBig", {"Pitch": 0.6}), (6.6, "HitCrater"), (7.1, "HitGlass", {"Volume": 1.4, "Pitch": 0.45}), (8.2, "SpiritCall")]),
    # SetsForge: the one blow, the first beat of the new wings
    "forge": (12, [5.77, 7.81], [(0, "BedForge"), (0.02, "ChainRattle", {"Volume": 0.35}), (1.05, "BodyThud", {"Volume": 0.5}), (4.05, "SparkleRise"), (4.75, "StoneRise"),
                                 (5.13, "BodyThud", {"Volume": 0.5}), (5.47, "WhooshLow", {"Land": 0.3, "Volume": 0.7}), (5.77, "HitMetal", {"Volume": 1.4}), (6.12, "MoltenPour", {"Volume": 0.45}), (6.2, "HarpGliss", {"Pitch": 0.9}),
                                 (7.81, "HitMagic"), (7.95, "WingFlapBig"), (7.97, "WhooshBig"), (8.4, "WingUnfurl"), (8.5, "Fanfare")]),
    # SetsFusion: three comets into one
    "fusion": (10, [6.0], [(0, "BedStorm"), (1, "RiserLong", {"Land": 4}), (1.5, "TornadoLoop", {"FadeIn": 0.4, "For": 3.2}), (3.5, "RiserShort", {"Volume": 0.6, "Land": 1.5}),
                           (5, "Hush", {"For": 1, "To": 0.04}), (5.15, "Heartbeat", {"Volume": 0.6}), (6, "HitBoom"), (6, "HitMagic"), (6, "ChoirHit"), (6.03, "HitThunder1", {"Volume": 0.7}),
                           (6.8, "WingFlapBig"), (6.85, "PetJoy")]),
    # SetsGift: it lands like a meteor, strains at its ribbon, opens
    "gift": (10, [4.6, 6.2], [(0, "BedSky"), (3.3, "HitSub", {"Volume": 0.5}), (3.7, "GiftFall", {"Land": 0.9}), (4.6, "HitCrater"), (4.6, "HitBoom"), (4.65, "RockDebris", {"Volume": 0.6}),
                              (4.9, "ClothRush", {"Volume": 0.5}), (4.98, "Hush", {"For": 0.75, "To": 0.05}), (5.1, "FeatherFlutter", {"Volume": 0.6}), (5.75, "RibbonUnwrap"),
                              (5.75, "RiserReverse", {"Land": 0.45, "Volume": 0.6}), (6.2, "HitBoom"), (6.2, "HitMagic"), (6.2, "ChoirHit"), (7.5, "LandingBoom", {"Volume": 0.6})]),
    # RevealWorlds/Divine: the sun opens
    "sun": (10, [6.12], [(0, "BedTemple"), (3.4, "RiserReverse", {"Land": 2.72}), (3.4, "SparkleRise", {"Volume": 0.5}), (5.12, "FireWings"), (6.12, "HitBoom"), (6.12, "HitBraam"),
                         (6.7, "HitCrater", {"Volume": 0.6}), (8.5, "PetJoy")]),
    # TakeoffFilm and HomecomingFilm, the long ones: every run plays them, the short ones after the first time
    "takeoff": (7, [2.1], [(0.02, "WingUnfurl", {"Volume": 0.9}), (0.02, "RiserLong", {"Volume": 0.7, "Land": 2.1}), (0.1, "WhooshLow"), (0.4, "RockDebris", {"Volume": 0.45}), (1.05, "BreathIn"),
                           (1.4, "Hush", {"For": 0.7, "To": 0.05}), (2.1, "LaunchThump"), (2.1, "LaunchWhoosh"), (2.1, "HitSub"), (2.1, "HitBoom", {"Volume": 0.8}), (2.1, "WingSlam"), (2.13, "RockDebris"),
                           (2.82, "CloudShatter"), (2.82, "WhooshBig"), (2.82, "ChoirHit"), (3.3, "WhooshBy"), (3.35, "FeatherFlutter", {"Volume": 0.6})]),
    "home": (7, [3.5], [(0.02, "GlideWind", {"For": 2.4, "FadeOut": 0.4}), (0.36, "WhooshBig"), (1, "PetJoy", {"Volume": 0.5}), (1.6, "WingFlapBig", {"Volume": 0.6}),
                        (2.59, "WhooshFast"), (2.78, "Hush", {"For": 0.66, "To": 0.08}), (3.5, "LandingBoom"), (3.5, "HitCrater"), (3.5, "HitSub"), (3.5, "RockDebris", {"Volume": 0.5}),
                        (3.62, "BodyThud", {"Volume": 0.4}), (3.95, "CrowdPets", {"Volume": 0.6}), (4.35, "CoinGain", {"Volume": 0.5})]),
    # Flight/EventArrival: the sky events, no film is running then
    "solar": (7, [2.3], [(0, "RiserReverse", {"Land": 2.3}), (0.75, "HitSub", {"Volume": 0.5}), (1.45, "HitSub", {"Volume": 0.8}), (2.3, "EventStart"), (2.3, "HitBoom"), (2.3, "ChoirHit", {"Volume": 0.8}),
                         (3.35, "FireWings", {"Volume": 0.9})]),
    "storm": (12, [3.4], [(0, "StormGust"), (0, "RiserLong", {"Land": 2.6, "Volume": 0.7}), (1.2, "HitThunder1", {"Volume": 0.45, "Pitch": 0.85}), (2, "HitThunder1", {"Volume": 0.8}), (2.65, "Hush", {"For": 1.2}),
                          (3.4, "EventStart"), (3.4, "HitThunder2"), (3.4, "HitBraam", {"Volume": 0.7}), (4.5, "WhooshBig"), (4.7, "RainLoop", {"For": 7, "FadeOut": 2, "Volume": 0.6})]),
    "eclipse": (9, [3.7], [(0, "RiserLong", {"Land": 3.7, "Volume": 0.8}), (3.1, "CrystalRing", {"Volume": 0.9}), (3.1, "Hush", {"For": 0.9}), (3.7, "EventStart"), (3.7, "HitSub"), (3.7, "BellToll"),
                           (3.7, "ChoirSwell", {"Volume": 0.8}), (4.75, "WhooshLow")]),
    "frost": (9, [4.0], [(0, "WindHiss", {"For": 1.6, "FadeIn": 0.3, "FadeOut": 0.5, "Volume": 0.5}), (0.35, "WhooshFast", {"Land": 0.45, "Volume": 0.7, "Pitch": 1.2}), (1.05, "WingFlapBig", {"Volume": 0.7, "Pitch": 1.4}),
                         (1.45, "GiantInhale", {"Land": 2.05, "Pitch": 1.4}), (3.55, "GiantBlow", {"Pitch": 1.2}), (4, "HitBoom", {"Volume": 0.6}), (4, "EventStart"), (4.75, "IceBreath", {"Volume": 0.6})]),
    # what is heard all day, over the music (the game's own playlist plays it there: PlaySfx takes no Music key).
    # Fast wings: six rings a second, a star now and then, a gate
    "rings": (6, [], [(0, "MusicSky"), (0, "WindLoop"), *((0.4 * i, "WingFlap") for i in range(14)), *((0.5 + i / 6, "RingChime") for i in range(28)), *((1 + 0.8 * i, "PickupChime") for i in range(5)),
                      (3, "GateShatter"), (4.2, "CloudShatter")]),
    # the wind tunnel: four coins a second, three of them paid, a step up, a Mega Gust
    "coins": (6, [], [(0, "MusicHub"), (0, "FallWind", {"Volume": 0.19}), *((0.74 * i, "WingFlap", {"Volume": 0.26}) for i in range(8)), *((0.2 + 0.25 * i, "PickupChime", {"Volume": 0.34}) for i in range(22)),
                      *((0.3 + i / 3, "CoinGain", {"Volume": 0.26}) for i in range(16)), (2, "TimingGood", {"Volume": 0.3}), (3.8, "StormGust", {"Volume": 0.34}), (4, "WingSlam", {"Volume": 0.5}), (4, "RingChime", {"Volume": 0.5}), *((4.4 + 0.08 * i, "TrainNote", {"Volume": 0.3}) for i in range(8))]),
    # a new level in the wind tunnel; then a quick run of five buys at the Sky Tree
    "buying": (7, [], [(0, "MusicHub"), (0, "FallWind", {"Volume": 0.19}), (2, "WingGrow", {"Volume": 0.6}),
                       *((4 + 0.2 * i, "Purchase") for i in range(5)), (5.3, "CoinGain", {"Volume": 0.35})]),
    # UI/CineUI: the box of a small gift
    "box": (5, [], [(0, "MusicHub"), (0, "WhooshLow", {"Volume": 0.5}), (0.45, "BodyThud", {"Volume": 0.8}), (0.45, "HitSub", {"Volume": 0.35}), (0.45, "RiserShort", {"Land": 1.1, "Volume": 0.6}),
                    *((0.7 + 0.25 * i, "TimingTick", {"Volume": 0.5 + 0.1 * i}) for i in range(3)), (1.55, "HitMagic", {"Volume": 0.55}), (1.55, "RevealPop", {"Volume": 0.6}),
                    (2.2, "CoinGain", {"Volume": 0.5}), (2.2, "BodyThud", {"Volume": 0.35})]),
}
SKY = {"solar", "storm", "eclipse", "frost", "rings", "coins", "buying", "box"}  # the moments that play while no film runs
CONFIG = pathlib.Path(__file__).resolve().parents[1] / "src" / "shared" / "AudioConfig.luau"
WORLDS = CONFIG.parents[1] / "client" / "Pets" / "RevealWorlds"
SR = 44100
# as in AudioController:
FULL_HIT = 0.4  # a hit played softer than this does not end a held breath
HUSH_DOWN = 0.6  # seconds a held breath takes to come (AudioController's HUSH)
DIRECT = {"Music", "Loop", "Bed", "Ambience"}  # the groups that do not go through the limiter
TRIM_FADE = 0.5  # the end of a sound that is let play only in part
FADE_OUT = 1.2  # a stopped loop, one bed over into the next
FADING = 0.6  # the share of its time (Kinds Long) over which an effect dies away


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


def number(text, name):
    return float(re.search(rf"AudioConfig\.{name} = (-?[\d.]+)", text).group(1))


def config():
    """(the films' keys, the SoundGroups' volumes, all keys), as the end of AudioConfig leaves them"""
    text = CONFIG.read_text(encoding="utf-8")
    pick = lambda name: table(text, text.index("{", text.index("AudioConfig." + name + " = ")))[0]
    films, groups, kinds, loud = pick("Films"), pick("Groups"), pick("Kinds"), number(text, "Loudness")
    for d in films.values():
        if d["Group"] == "SFX" and not d.get("Looped"):
            d["Gain"] = d.get("Gain", 1) * number(text, "FilmGain")
    keys = {**pick("Sounds"), **films}
    for k, d in keys.items():
        d["Kind"] = d["Group"] if d["Group"] != "SFX" else "Loop" if d.get("Looped") else "Hit" if d.get("Break") else "Small" if d.get("Most") else "Action"
        d["Kind"] = next((name for name, kind in kinds.items() if k in kind.get("Keys", {}).values()), d["Kind"])
        if d["Group"] == "SFX" and not d.get("Looped"):
            d["Gain"] = d.get("Gain", 1) * 10 ** (kinds[d["Kind"]]["Level"] / 20)
        d["Long"] = None if d.get("Looped") else kinds[d["Kind"]].get("Long")
    return films, {g: v * (1 if g == "Score" else 10 ** ((loud + kinds.get(g, {}).get("Level", 0)) / 20)) for g, v in groups.items()}, keys


def every():
    """Every key the game has, the ones from before the films too"""
    return config()[2]


def crowded(calls):
    """The places in a list of (second, key, how loud against the key's own volume, its options) whose sound does not start, because of
    its kind's Room or Every (AudioController's play and takeRoom)"""
    text, keys = CONFIG.read_text(encoding="utf-8"), every()
    kinds, new, fresh, last, out = table(text, text.index("{", text.index("AudioConfig.Kinds = ")))[0], number(text, "Fresh"), [], {}, set()
    for i, (t, key, loud, o) in enumerate(calls):
        d = keys.get(key, {})
        if not d or o.get("Stop") or d.get("Looped") or d["Group"] in ("Bed", "Music", "Ambience"):
            continue
        kind = "Big" if o.get("Big") else "Small" if d.get("Kind") == "Hit" and loud < FULL_HIT else d.get("Kind", "Action")
        own = "At" in o or "Land" in o
        at = t + max((o["Land"] if isinstance(o.get("Land"), float | int) else 0) - d.get("Hit", 0), 0)
        busy = len({k for a, k, rank in fresh if abs(at - a) < new and t - a <= new and k != key and rank >= kinds[kind].get("Rank", 0)})
        far = float((re.search(r"@(\d+)$", str(o.get("At", ""))) or [0, 0])[1]) > 40  # (as sound_trace.py writes a part down: its name and how far off)
        if not own and t - last.get(key, -9) < kinds[kind].get("Every", 0) or not far and busy >= kinds[kind].get("Room", 99):
            out.add(i)
            continue
        if "Room" in kinds[kind] and not far:
            fresh = [f for f in fresh if t - f[0] <= new] + [(at, key, kinds[kind]["Rank"])]
        if not own:
            last[key] = t
    return out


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


def heard(d, groups, limit=30.0, speed=1.0):
    """A whole key as it comes out of the speakers with the Settings sliders at their default (speed = PlaySfx's Pitch)"""
    g = groups["Over" if d.get("Over") else "Loop" if d["Kind"] == "Loop" else d["Group"]] * d.get("Gain", 1)
    voices = []
    if d.get("Till"):
        limit = min(limit, (d["Till"] - d.get("From", 0)) / d.get("Pitch", 1))
    for p in parts(d):
        last, out = p["For"] / speed if p.get("For") else None, p.get("FadeOut", TRIM_FADE)  # a part of the recording: played faster, it is over sooner
        if d.get("Group") in ("Bed", "Music") or d.get("Looped"):
            last = min(last or limit, limit)
        most = d.get("Hit", 0) / speed + d["Long"] - p.get("Wait", 0) if d.get("Long") else None  # its kind may not go on longer
        if most is not None and most < 0.15:
            continue
        if most is not None and most < (last or 1e9):
            last, out = most, min(FADING * d["Long"], most)
        y = play(p["Id"], p.get("Volume", 1) * g, p.get("Pitch", 1) * speed, p.get("From", 0), last, p.get("FadeIn", 0), out)
        voices.append((int(p.get("Wait", 0) * SR), y))
    out = np.zeros(max(a + len(y) for a, y in voices))
    for a, y in voices:
        out[a:a + len(y)] += y
    return out


def moment(name, only=None):
    """One of MOMENTS worked out offline, with the held breath: [the effects, the loops, the music]; only = what starts with the hit at that second, alone"""
    films, groups, keys = config()
    seconds, _, given = MOMENTS[name]
    given = sorted(given, key=lambda c: c[0])
    asked = [(at, key, rest[0] if rest else {}) for at, key, *rest in given]
    out = crowded([(at, key, o.get("Volume", 1) / (1 if key in films or "Volume" not in o else keys[key]["Volume"]), o) for at, key, o in asked])
    given = [c for i, c in enumerate(given) if i not in out]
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
    row = sorted((c for c in cues if c[2].get("Group") == "Bed"), key=lambda c: c[0])
    for now, then in zip(row, row[1:]):  # one at a time: the next one ends it
        cues[cues.index(now)] = (*now[:5], {**now[5], "For": then[0] - now[0] + FADE_OUT, "FadeOut": FADE_OUT})
    t = np.arange(n) / SR
    breath = np.ones(n)
    for at, key, *_, o in cues:
        if key == "Hush":
            on = (t >= at) & (t < min([at + o.get("For", 1), *(h for h in hits if h > at)]))
            breath[on] = o.get("To", 0.03) + (1 - o.get("To", 0.03)) * (1 - np.minimum((t[on] - at) / HUSH_DOWN, 1)) ** 2
    out = np.zeros((3, n))
    for at, key, d, loud, speed, o in cues:
        if not d.get("Id") or (only is not None and (d["Group"] == "Bed" or abs(at - only) > 0.12)):
            continue
        if "Land" in o:
            at += o["Land"] - d["Hit"] / speed
        y = heard({**d, **{k: o[k] * (speed if k == "For" else 1) for k in ("For", "FadeIn", "FadeOut") if k in o}}, groups, seconds, speed) * loud
        i = int(at * SR)
        y = y[max(0, -i):]
        i = max(0, i)
        m = min(len(y), n - i)
        if m <= 0:
            continue
        group = "Over" if d.get("Over") or o.get("Over") else "Loop" if d.get("Looped") and d["Group"] == "SFX" else d["Group"]
        row = 2 if group == "Music" else 1 if group in DIRECT else 0
        out[row, i:i + m] += y[:m] * (breath[i:i + m] if group not in ("UI", "Over", "Music") else 1)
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
    """Where the sound drops by itself, however steady the player keeps its volumes: a tune that is over 5 dB under the music round it for 0.6 s after
    the leveller; a loop that dips by 9 dB as it starts over; and a hit whose recording begins with silence, so that it always comes late"""
    keys, groups, found = every(), config()[1], []
    keys = {k: d for k, d in keys.items() if all((sm.CACHE / f"{p['Id']}.npz").exists() for p in parts(d)) or print(f"{k}: its samples are not here, not checked")}
    for k, d in keys.items():
        if d["Group"] == "Music":
            loud = sm.loudness(levelled(heard({**d, "Till": d["Till"] + 1.2}, groups, 600)), SR, 1.0)
            under = np.array([np.median(loud[max(0, i - 160):i + 160]) for i in range(len(loud))]) - loud
            edge = np.flatnonzero(np.diff(np.concatenate([[0], under[:-25] > 5, [0]])))
            found += [f"{k} is up to {under[a:b].max():.0f} dB under the music round it for {(b - a) * 0.05:.1f} s, {a * 0.05 + d['From']:.1f} s into the recording" for a, b in zip(edge[::2], edge[1::2]) if b - a >= 12]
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
    how = table(text, text.index("{", text.index(f"AudioConfig.{name} = ")))[0]
    return {**how, "Threshold": how["Threshold"] + number(text, "Loudness")}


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


MUSIC = -29.0  # LUFS: the music's middle as heard with Loudness -6, the reference
STEPS = (  # the ladder: how far the loudest 400 ms of a key, as heard, may stand over that. The music's own peaks are 3 to 6 over it
    ("the crash, a rare pet, a new section, a purchase", 4.5, ("Big",)),
    ("any other hit or prize, a pet's voice", 1.0, ("Hit", "Star")),
    ("any other effect", 0.0, ("Action",)),
    ("comes many times a second", -1.0, ("Small", "Beat")),
    ("the wind of a movement", -5.0, ("Air",)),
    ("buttons and money", 0.0, ("UI",)),
    ("a loop or a bed", -8.0, ("Loop", "Bed", "Ambience")),
    ("the tunes", 6.0, ("Music",)),
)
WHEN = {  # the keys from before the films; PICKS.md says it of the others
    "UIClick": "every button", "UIOpen": "a window opens", "UIClose": "a window closes", "UIError": "a refused buy or claim", "Purchase": "something is bought", "CoinGain": "money comes in; the training's pay",
    "Notify": "an upgrade can be paid now, an offer", "BannerDrop": "the luck banner falls", "BannerSlam": "its tag slams on", "TimingTick": "ticks: the launch bar, count-ups, sections in a warp",
    "TimingPerfect": "a perfect launch", "TimingGood": "a good launch; a step up in the training", "TimingMiss": "a missed launch", "LaunchThump": "the launch, a jackpot", "LaunchWhoosh": "the launch, a gust, a warp",
    "WindLoop": "the whole flight, louder with speed", "RingChime": "a ring, a Mega Gust", "RingBody": "with every RingChime", "PickupChime": "a star or coin caught, a prize landing", "PickupBody": "with every PickupChime",
    "CloudHit": "into a storm cloud; block clouds close", "CloudShatter": "a cloud bursts harmlessly", "StaminaSputter": "the wings tire", "GateShatter": "through a section's gate", "DiveWhoosh": "a tumble, the end of a warp",
    "LandingBoom": "a landing", "LandingChime": "with every LandingBoom; back in the hub", "WingFlap": "every wing beat", "WingFlapBig": "every beat of big wings", 
    "WingCrystal": "every beat of crystal wings", "FallWind": "the fall, the wind tunnel", "Heartbeat": "tired in flight, held breaths", "BreathIn": "tired in flight, before a jump", "BodyThud": "a body or a card lands",
    "PetGreet": "a pet says hello", "WakeChime": "he wakes up", "RevealPop": "a thing pops up", "RevealLegendary": "a legendary pet", "RevealMythic": "a mythic pet", "RevealSecret": "a secret pet", "EggCrack": "an egg cracks",
    "PowerUp": "a pet's power", "EventStart": "a sky event is there", "Fanfare": "new wings, a finished page, a jackpot", "Charge": "the wing cocoon", "Whirl": "a pull or a spin",
    "StormGust": "a gust: the long way into the training", "WindHiss": "wind of a storm, in films", "CloudCrackle": "lightning in a storm cloud", "WorkshopForge": "an upgrade is forged", "ForgeWhoomph": "with every WorkshopForge",
    "WingGrow": "a Workshop upgrade: bigger wings", "GlideShimmer": "a Workshop upgrade: glide; the glide-out begins", "GlideWind": "the glide-out",
    "FxFeatherTrail": "Workshop effect", "FxFlapBurst": "Workshop effect", "FxWingAura": "Workshop effect", "FxHaloWake": "Workshop effect", "FxMythicPlumage": "Workshop effect",
    "MusicHub": "the hub, its windows and its films, the training", "MusicSky": "a flight and its fall, farthest section 1 to 3", "MusicStars": "the same, 4 to 6", "MusicSpace": "the same, 7 to 10",
    "MusicMyth": "the same, 11 to 16", "MusicReveal": "from the pick to the way home", "MusicRise": "a rare pet or a boss", "AmbienceHub": "the hub's birds",
}


def ffmpeg_level(aid):
    """A recording by ffmpeg's EBU R128 meter: (whole loudness in LUFS or None under 0.4 s, true peak in dBTP)"""
    y, sr, _ = sm.load(aid)
    with tempfile.TemporaryDirectory() as tmp:
        wav = pathlib.Path(tmp) / "a.wav"
        sm.wavfile.write(wav, int(sr), np.float32(y))
        said = subprocess.run([sm.FFMPEG, "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    i, peak = re.search(r"I:\s+(-?[\d.]+) LUFS", said), re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", said)
    return (float(i.group(1)) if i and len(y) / sr >= 0.4 and float(i.group(1)) > -69 else None), float(peak.group(1))


def players():
    """key -> the client's and the server's files that name it"""
    out, root = {}, CONFIG.parents[1]
    for f in sorted(root.rglob("*.luau")):
        if f.stem not in ("AudioConfig", "AudioController"):
            text = f.read_text(encoding="utf-8")
            for k in set(re.findall(r'"(\w+)"', text)):
                out.setdefault(k, []).append(f.stem.replace(".client", ""))
    text = (root / "client" / "AudioController.luau").read_text(encoding="utf-8")
    for k in set(re.findall(r'"(\w+)"', text)):
        out.setdefault(k, []).insert(0, "AudioController")
    return out


def levels():
    """Writes LEVELS.md; the keys that are over their step"""
    keys, groups, who, found, rows, files, missing = every(), config()[1], players(), [], [], {}, []
    picks = CONFIG.parents[2] / "assets" / "audio" / "PICKS.md"
    said = {m[0]: m[1].split(";")[0].strip() for m in re.findall(r"^\| (\w+) \| ([^|]+) \|(?: [^|]+\|){3,}", picks.read_text(encoding="utf-8"), re.M) if not re.match(r"\d", m[1])}
    paired = {d["Pair"]: k for k, d in keys.items() if d.get("Pair")}
    for k, d in keys.items():
        for p in parts(d):
            if (sm.CACHE / f"{p['Id']}.npz").exists():
                files.setdefault(p["Id"], []).append(k)
            elif (k, p["Id"]) not in missing:
                missing.append((k, p["Id"]))
        name = next(n for n, _, kinds in STEPS if d["Kind"] in kinds)
        by = who.get(k) or (["AudioController"] if d["Group"] == "Music" else ["FlightClient"] if k.startswith("Timing") else ["WingMotion"] if k.startswith("Fx") else [f"with {paired[k]}"] if k in paired else ["nobody"])
        text = f"{k} | {', '.join(by[:3])}{f' and {len(by) - 3} more' if len(by) > 3 else ''} | {WHEN.get(k) or said.get(k, '')}"
        if any(m[0] == k for m in missing):
            rows.append((name, 0, f"| {text} | not measured | | | {'1, crossing' if d['Group'] == 'Music' else ''} |"))
            continue
        y = heard(d, groups, 600 if d["Group"] == "Music" else 30)
        loud = sm.loudness(levelled(y) if d["Group"] == "Music" else y, SR)
        top, middle = float(loud.max()), float(np.median(loud))
        limit = MUSIC + next(v for n, v, _ in STEPS if n == name)
        if top > limit:
            found.append(f"{k} is heard at {top:.1f} LUFS, {top - limit:.1f} dB over its step ({name})")
        long = d["Group"] in ("Music", "Bed", "Ambience") or d.get("Looped")
        rows.append((name, -top, f"| {text} | {top:.1f} | {f'{middle:.1f}' if long else ''} | {f'{sm.load(d['Id'])[2]:.0f} s' if long else f'{len(y) / SR:.1f} s'} | "
                     f"{'1, crossing' if d['Group'] in ('Music', 'Bed') else 1 if d.get('Looped') else int(d.get('Most', 6))} |"))
    short = []
    lines = ["# How loud every sound is", "",
             "Written by `python tools/film_mix.py levels` from `src/shared/AudioConfig.luau`, the samples Roblox gives of each file and the calls in `src`: change it there, not here.",
             "Loudness is the loudest 400 ms as the player hears it, in LUFS (closer to 0 = louder), every slider at its default: the file times its volume, its Gain and its SoundGroup, for music after the leveller.",
             f"A call can ask for less or more than the key's own volume. The music's middle is about {MUSIC:g} LUFS; the ladder (AudioConfig.Kinds) stands on that.", ""]
    for name, limit, _ in STEPS:
        mine = sorted(r for r in rows if r[0] == name)
        lines += [f"## {name[0].upper() + name[1:]}: at most {MUSIC + limit:g} LUFS", "", "| Key | Who plays it | When | Loudest | Middle | Length | At once |", "|---|---|---|---|---|---|---|", *(r[2] for r in mine), ""]
    lines += ["## The files themselves", "", "By ffmpeg (EBU R128), before any volume of ours. Studio hands out one channel: a stereo file can be up to 3 dB louder than this.", "",
              "| Asset id | Length | Loudness, LUFS | True peak, dBTP | In |", "|---|---|---|---|---|"]
    for aid, used in files.items():
        whole, peak = ffmpeg_level(aid)
        if whole is None:
            short.append(aid)
        lines.append(f"| {aid} | {sm.load(aid)[2]:.1f} s | {'-' if whole is None else f'{whole:.1f}'} | {peak:.1f} | {', '.join(dict.fromkeys(used))} |")
    lines += ["", f"Not measured, because their samples are not here (`sound_measure.py fetch` in Studio, then this again): {', '.join(f'{k} {i}' for k, i in missing) or 'none'}.",
              f"Too short or too soft for ffmpeg's loudness (it needs 0.4 s), so only their peak and the loudness as heard are known: {', '.join(short) or 'none'}."]
    (picks.parent / "LEVELS.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return found, [k for k in keys if "| nobody |" in next(r[2] for r in rows if r[2].startswith(f"| {k} |"))], missing, len(files)


MIDDLE = -29.9  # LUFS: every tune's middle as heard, the mean of its full sound and a phone speaker's: a tune of low strings alone would sink on a phone


def features(y, sr, hop=256):
    """(onsets, frames a second, chroma, loudness in five bands) of a piece. Studio hands samples out in pieces of 8192, each with a click: masked"""
    f, _, z = signal.stft(y, sr, nperseg=2048, noverlap=2048 - hop)
    s = np.abs(z)
    on, rate = np.maximum(np.diff(np.log1p(2000 * s / s.max()), axis=1, prepend=0), 0).sum(0), sr / hop
    for c in range(8192, len(y), 8192):
        i = round(c / hop)
        on[max(0, i - 5):i + 6] = np.minimum(on[max(0, i - 5):i + 6], np.median(on[max(0, i - 20):i + 20]))
    k = int(rate) | 1
    on = np.maximum(on - np.convolve(np.pad(on, k // 2, "edge"), np.ones(k) / k, "valid"), 0)
    ok, chroma = (f > 80) & (f < 3000), np.zeros((12, s.shape[1]))
    np.add.at(chroma, np.round(12 * np.log2(f[ok] / 440) + 69).astype(int) % 12, np.sqrt(s[ok]))
    return on, rate, chroma, np.log1p([s[(f >= a) & (f < b)].sum(0) for a, b in zip((40, 150, 400, 1000, 2500), (150, 400, 1000, 2500, 8000))])


def tune(key, a=None, b=None):
    """Prints what a tune needs in AudioConfig. a, b = the part of the recording to look for its loop in"""
    d, groups = every()[key], config()[1]
    y, sr, length = sm.load(d["Id"])
    a, b = float(a or 0), float(b or length - 2)
    on, rate, chroma, bands = features(y, sr)
    at = lambda bpm: np.sum(on * np.exp(-2j * np.pi * np.arange(len(on)) / rate * bpm / 60))  # noqa: E731
    grid = np.arange(60, 170, 0.02)
    beat = 60 / grid[np.argmax([abs(at(q)) + 0.5 * abs(at(2 * q)) for q in grid])]
    print(f"{key}: Beat = {{ {beat:.4f}, {-np.angle(at(60 / beat)) / 2 / np.pi % 1 * beat:.3f} }} (a piece without drums has none worth the name)")
    w, found = int(1.6 * rate), []
    chroma /= np.linalg.norm(chroma, axis=0) + 1e-9
    bands = (bands - bands.mean(1, keepdims=True)) / bands.std(1, keepdims=True)
    for start in np.arange(a, a + 0.35 * (b - a), 0.1):
        for end in np.arange(start + 4 * beat, b, 4 * beat):  # whole bars of four
            i, j = int(start * rate), int(end * rate)
            if end - start > 0.55 * (b - a) and j + w < len(on):
                same = (chroma[:, i:i + w] * chroma[:, j:j + w]).sum(0).mean(), np.corrcoef(on[i:i + w], on[j:j + w])[0, 1], np.abs(bands[:, i:i + w] - bands[:, j:j + w]).mean()
                found.append((same[0] + 0.25 * same[1] - 0.12 * same[2] + 0.1 * (end - start) / (b - a), start, end, *same))
    for _, start, end, notes, strokes, _ in sorted(found, reverse=True)[:3]:
        print(f"    From = {start:.2f}, Till = {end:.2f}: the same notes by {notes:.2f}, the same strokes by {strokes:.2f} (1 = all)")
    volume, phone = 1.0, signal.butter(4, 300, "high", fs=SR, output="sos")
    for _ in range(7):
        loud = levelled(play(d["Id"], volume * groups["Music"]))
        full, small = (np.median(sm.loudness(x, SR, 1.0)[int(d["From"] * 20) + 10:int(d["Till"] * 20) - 10]) for x in (loud, signal.sosfilt(phone, loud)))
        volume *= 10 ** ((MIDDLE - (full + small) / 2) * 1.6 / 20)
    print(f"    Volume = {volume:.2f} from {d['From']:g} to {d['Till']:g} s: {full:.1f} LUFS, {small:.1f} on a phone")


def main(a):
    films, groups, _ = config()
    if a[:1] == ["tune"]:
        return tune(*a[1:])
    if a[:1] == ["levels"]:
        found, idle, missing, n = levels()
        print(f"assets/audio/LEVELS.md: {len(every())} keys, {n} files; not measured: {', '.join(k for k, _ in missing) or 'none'}; nobody plays: {', '.join(idle) or 'none'}")
        return print("\n".join(found) or "every key is on its step") or bool(found)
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
            y = heard(d, groups, 600 if d["Group"] == "Music" else 30)
        except FileNotFoundError as e:
            print(f"{key[:34]:34} not in the cache: {pathlib.Path(e.filename).stem}")
            continue
        print(sm.line(key, sm.measure(y, SR)) + (f" Hit {d['Hit']:.2f}" if d.get("Hit") else "") + (steady(y) if d["Group"] == "Music" else ""))
        pics.append((key, y, SR))
    if png and pics:
        sm.sheet(pics, png, cols=4)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
