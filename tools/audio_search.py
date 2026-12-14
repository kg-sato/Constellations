"""Coordinator only: search the Creator Store (Studio MCP search_asset) for every AudioConfig key and keep candidates from
licence-safe creators only (Roblox's own library, Pro Sound Effects, APM and DistroKid partner music). Writes assets/audio/candidates.json.
    python tools/audio_search.py [Key ...]      (with keys: search only those and keep the rest of the file)"""
import json, math, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "audio" / "candidates.json"
TRUSTED = {"Roblox", "ProSoundEffects", "APMOfficial", "DistrokidOfficial"}  # licensed partner libraries + Roblox
# key: (max seconds, [queries])
WANT = {
    "UIClick": (1, ["ui click", "button click", "pop click"]),
    "UIOpen": (1.5, ["ui open", "menu open swoosh", "pop up"]),
    "UIClose": (1.5, ["ui close", "menu close"]),
    "UIError": (1.5, ["ui error", "negative buzz", "denied"]),
    "Purchase": (2.5, ["purchase", "cash register", "coins reward"]),
    "CoinGain": (1.5, ["coin", "coin pickup", "collect coin"]),
    "Notify": (2, ["notification", "alert chime", "ding"]),
    "TimingTick": (0.6, ["tick", "clock tick", "click short"]),
    "TimingPerfect": (2, ["success chime", "perfect", "magic sparkle"]),
    "TimingGood": (1.5, ["positive blip", "success short"]),
    "TimingMiss": (1.5, ["fail", "negative", "wrong"]),
    "LaunchThump": (2, ["impact thump", "boom low", "cannon"]),
    "LaunchWhoosh": (3, ["whoosh", "swoosh fast", "rocket launch"]),
    "WindLoop": (30, ["wind loop", "wind", "air rushing"]),
    "RingChime": (2, ["chime", "bell ring", "magic chime"]),
    "RingBody": (1.5, ["whoosh short", "air pass"]),
    "PickupChime": (2, ["sparkle", "magic pickup", "twinkle"]),
    "PickupBody": (1.5, ["pickup", "collect"]),
    "CloudHit": (2, ["thunder hit", "electric zap", "impact"]),
    "CloudShatter": (2.5, ["shatter", "glass break", "puff"]),
    "StaminaSputter": (2.5, ["sputter", "engine sputter", "power down"]),
    "GateShatter": (3, ["glass shatter", "crystal break", "shatter"]),
    "DiveWhoosh": (3, ["dive whoosh", "falling whoosh", "whoosh down"]),
    "LandingBoom": (3, ["ground impact", "explosion low", "boom"]),
    "LandingChime": (3, ["magic shimmer", "chime", "sparkle"]),
    "RevealPop": (1.5, ["pop", "bubble pop", "cartoon pop"]),
    "RevealLegendary": (5, ["fanfare", "magic reveal", "angelic"]),
    "RevealMythic": (6, ["dark magic", "mystic reveal", "power up"]),
    "RevealSecret": (8, ["epic reveal", "cosmic", "riser"]),
    "EggCrack": (2, ["egg crack", "crack", "shell break"]),
    "SaluteClink": (2, ["clink", "glass clink", "metal ting"]),
    "OverdriveStart": (3, ["power up", "charge up", "energy"]),
    "EventStart": (4, ["horn", "fanfare short", "event alert"]),
    "MusicHub": (240, ["happy upbeat", "cheerful", "adventure"]),
    "MusicFlight": (240, ["energetic", "uplifting", "action upbeat"]),
    "AmbienceHub": (60, ["birds ambience", "meadow ambience", "outdoor ambience"]),
    # Day 10: wing beats and the fall / wake-up cutscene
    "WingFlap": (0.9, ["wing flap", "bird wing flap", "feather whoosh", "cloth whoosh short", "flag flap"]),
    "WingFlapBig": (1.3, ["large wing flap", "dragon wing flap", "heavy whoosh", "cape whoosh"]),
    "WingJet": (0.9, ["thruster burst", "air burst short", "jet puff", "steam burst short"]),
    "WingCrystal": (1.3, ["crystal chime", "glass shimmer", "magic twinkle short", "glass ting"]),
    "FallWind": (25, ["wind rushing loop", "falling wind", "air rush loop", "skydiving wind"]),
    "Heartbeat": (1.8, ["heartbeat single", "heart beat", "heartbeat slow"]),
    "BreathIn": (2.0, ["gasp", "breath in", "inhale", "wake up gasp"]),
    "BodyThud": (1.0, ["body fall soft", "soft thud", "cloth impact", "pillow thud"]),
    "WakeChime": (2.8, ["soft shimmer", "dream chime", "rising sparkle", "magic wake"]),
    "PetGreet": (2, ["bird chirp single", "creature chirp cute", "squeak toy", "puppy whimper", "small animal squeak", "cartoon creature voice"]),
    "FootSoft": (1, ["footstep", "foot grass", "footsteps dirt single", "paw"]),
}


def dur(desc):
    m = re.search(r"Duration:\s*([\d.]+)\s*seconds", desc or "")
    return float(m.group(1)) if m else None


def main():
    only = sys.argv[1:]
    res = json.loads(OUT.read_text(encoding="utf-8")) if only and OUT.exists() else {}
    for key, (mx, queries) in WANT.items():
        if only and key not in only:
            continue
        seen, cands = set(), []
        # partner libraries name files descriptively ("... (SFX)"); APM/DistroKid tracks surface with "music"/"APM"
        extra = [f"APM {q}" for q in queries] if mx > 60 else [f"{q} SFX" for q in queries]
        for q in queries + extra:
            args = {"query": q, "assetType": "Audio", "audioMaxDuration": math.ceil(mx), "maxResults": 25}
            try:
                r = json.loads(studio.call("search_asset", args))
            except Exception as e:
                print(key, q, "search failed", e)
                continue
            for x in r.get("results", []):
                if x.get("creatorName") in TRUSTED and x.get("isFree") and x["assetId"] not in seen and (dur(x.get("description")) or 0) <= mx:
                    seen.add(x["assetId"])
                    cands.append({"id": x["assetId"], "name": x["name"], "creator": x["creatorName"], "duration": dur(x.get("description")),
                                  "desc": (x.get("description") or "")[:160].replace("\n", " "), "query": q})
        res[key] = cands[:12]
        print(key, len(cands))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
