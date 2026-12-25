"""limb_contract (Day 10): the pets with separate legs against the Day 9 pets. Read-only, plain Python, no Blender.

    python tools/art/limb_contract.py [Id ...]

A pet passes when its leg parts are exactly those of docs/DAY10_PLAN.md F.1, every hinge lies on its part and the
triangle caps hold. Exit code 1 when a pet fails. Day 11 made every pet fatter on purpose, so size and seat are printed
against Day 9 but only checked with --same-size (a rebuild that must keep the shape)."""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = "assets/models/SculptPets/"
BASE = "35ec11d"     # the commit with the Day 9 pets, not HEAD: HEAD holds the new pets once they are committed
CAP = {"Common": 6000, "Uncommon": 6000, "Rare": 8000, "Epic": 8000, "Legendary": 9500, "Mythic": 12000, "Sacred": 12000, "Divine": 12000,
       "Celestial": 12000, "Eternal": 12000, "Cosmic": 12000, "Supreme": 12000, "Secret": 12000}  # Day 17: 13 rarities
FOUR = ["LegFL", "LegFR", "LegHL", "LegHR"]
WALKER = FOUR + ["ShinFL", "ShinFR", "ShinHL", "ShinHR"]
TWO = ["LegL", "LegR"]
LIMBS = {"SkyChick": TWO, "WindBunny": FOUR, "CloudPuppy": WALKER, "GoldenRobin": TWO, "CloudSlime": [], "PrismFox": WALKER,
         "SkyUnicorn": WALKER, "RainbowPegasus": WALKER, "SparkWolf": WALKER, "ThunderOwl": TWO, "LightningGriffin": WALKER,
         "StormDragon": WALKER, "StarHamster": FOUR, "MechaDog": WALKER, "AstroCat": WALKER, "OrbitDrone": [],
         "AlienJelly": [], "MoonRabbit": FOUR, "CraterGolem": TWO, "LunarWolf": WALKER, "CosmicLion": WALKER,
         "GalaxyShark": [], "StarlightPhoenix": TWO, "NebulaDragon": WALKER,
         "MagmaHound": WALKER, "LavaTortoise": FOUR, "PlasmaRex": TWO, "EmberWyrm": WALKER, "SnowPenguin": TWO,
         "FrostYeti": TWO, "CrystalWhale": [], "AuroraStag": WALKER, "HoverBot": [], "CyberAlien": TWO,
         "LaserPanther": WALKER, "SaucerSquid": [],
         # Day 17 wave 1
         "CloverLadybug": [], "BalloonPiglet": FOUR, "ZephyrDragonfly": [], "SunrisePeacock": TWO, "GumdropFrog": FOUR, "SherbetMacaw": TWO, "KaleidoChameleon": FOUR, "SpectrumGlider": WALKER, "StaticHedgehog": FOUR, "CoilSnail": [], "TempestRhino": FOUR, "TeslaEel": [], "RadarBat": TWO, "CometTadpole": [], "PlanetOtter": [], "VoyagerAlbatross": TWO, "DustArmadillo": FOUR, "SlumberKoala": FOUR, "LunaMoth": [], "SeleneSwan": TWO, "TwinkleSeahorse": [], "DipperPelican": TWO, "NovaCaterpillar": [], "MeteorManta": [], "CinderSalamander": FOUR, "AshVulture": TWO, "BlazePanda": WALKER, "DuneCamel": WALKER, "RingletSeal": FOUR, "HollyCardinal": TWO, "GlacierOx": WALKER, "IcefallKoi": [], "NeonAxolotl": FOUR, "CircuitCobra": [], "PhotonMantis": FOUR, "BeamCow": WALKER,
         # Day 17 wave 2 (scuttlers: only the front and hind leg pairs move, the middle legs are sculpted on the body)
         "LureAngler": [], "GravitonHippo": FOUR, "VortexOctopus": [], "SingularitySerpent": [], "UmbraRaven": TWO, "QuasarPangolin": FOUR, "SpiralNautilus": [], "VoidKitsune": WALKER, "AmbrosiaBee": [], "HeraldRooster": TWO, "HalcyonKingfisher": TWO, "HerculesBeetle": FOUR, "HopliteBoar": WALKER, "ZeusEagle": TWO, "OracleDolphin": [], "MarbleCerberus": WALKER, "PiscesTwins": [], "StarclawCrab": FOUR, "ScorpioScorpion": FOUR, "TaurusBull": WALKER, "PolarisBear": TWO, "CapricornSeagoat": [], "AriesRam": WALKER, "ZenithGiraffe": WALKER,
         # Day 18 wave 3 (scuttlers as in wave 2: front and hind leg pairs only)
         "ClockworkCuckoo": TWO, "BygoneDodo": TWO, "PendulumAnkylo": FOUR, "DialTriceratops": WALKER, "SabreCub": WALKER, "MillenniumCrane": TWO, "ParadoxPtero": TWO, "EpochMammoth": FOUR, "RelicPlesio": [], "SapdropGecko": FOUR, "DewdropCapybara": FOUR, "FruitbeakToucan": TWO, "BlossomSloth": [], "SunfurMonkey": TWO, "LanternFirefly": [], "LeafsailAnt": FOUR, "CrownQuetzal": TWO, "RunetailSquirrel": WALKER, "BubblePuffer": [], "TidepoolPlatypus": FOUR, "DeepjawCroc": FOUR, "LanceSwordfish": [], "CoralFlamingo": TWO, "WishingStarfish": [], "HarlequinShrimp": FOUR, "SunrayLionfish": [], "SirenManatee": [], "DaybreakSunfish": [], "EarthdiverBeaver": FOUR, "LoomSpider": FOUR, "NectarHummingbird": [], "DawnFalcon": TWO, "StarhopKangaroo": TWO, "SunbaskIguana": FOUR, "RadiantLlama": WALKER, "SunScarab": FOUR,
         # the limited pet of the Release Bundle (2026-12-23)
         "AngelCapybara": WALKER,
         # the pets of Frostfall (2026-12-24)
         "FrostMammoth": WALKER, "SnowLeopard": WALKER}


def check(pid, folder=os.path.join(ROOT, DIR)):
    """prints the pet's line; True when it passes"""
    with open(os.path.join(folder, pid + ".json")) as f:
        new = json.load(f)
    got = subprocess.run(["git", "show", BASE + ":" + DIR + pid + ".json"], cwd=ROOT, capture_output=True)
    old = json.loads(got.stdout) if got.returncode == 0 else new     # a pet newer than Day 9 is its own reference
    bad = []
    for k, tol in (("height", 0.08), ("length", 0.08), ("width", 0.08), ("seat_y", 0.1)):
        if new.get(k) is None:
            bad.append("no " + k)
        elif "--same-size" in sys.argv and abs(new[k] - old[k]) > tol:
            bad.append("%s %.3f, was %.3f" % (k, new[k], old[k]))
    limbs = [e for e in new["parts"] if re.match("Leg|Shin|Feet", e["name"])]
    if sorted(e["name"] for e in limbs) != sorted(LIMBS[pid]):
        bad.append("limbs " + " ".join(e["name"] for e in limbs))
    for e in limbs:
        if any(abs(p - c) > s / 2 + 0.3 for p, c, s in zip(e["pivot_roblox"], e["bbox_center_roblox"], e["bbox_size_roblox"])):
            bad.append("%s hinge is off its part" % e["name"])
    if new["tris"] > CAP[new["rarity"]]:
        bad.append("%d triangles, cap %d" % (new["tris"], CAP[new["rarity"]]))
    bad += ["%s has %d triangles" % (e["name"], e["tris"]) for e in new["parts"] if e["tris"] >= 20000]
    print("%-17s %2d limbs  tris %5d (was %5d) / %5d  seat %.3f (was %.3f)  %s" % (
        pid, len(limbs), new["tris"], old["tris"], CAP[new["rarity"]], new.get("seat_y") or 0, old["seat_y"],
        "LIMBS OK" if not bad else "FAIL: " + "; ".join(bad)))
    return not bad


if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if not a.startswith("--")] or list(LIMBS)
    ok = sum([check(i) for i in ids])
    print("LIMB CONTRACT %d of %d pets pass" % (ok, len(ids)))
    sys.exit(ok != len(ids))
