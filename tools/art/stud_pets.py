"""stud_pets (Day 3 P3): the 24 Constellation pets as stud-blocky multi-part creatures (docs/DAY3_PETS_BLUEPRINT.md).

"C:/Users/kgsat/Documents/Scheduler/build/tools/blender-4.3.2-windows-x64/blender.exe" -b --factory-startup -P tools/art/stud_pets.py -- [Id ...] [noviews] [lineup]

No ids = all 24. Per species: assets/models/StudPets/<Id>.glb + <Id>.json and qa/pets_v4/<Id>_views.png.
"lineup" (alone or after ids) renders qa/pets_v4/lineup_s1..s6.png, lineup_all.jpg and silhouettes.png from the GLBs.

Export contract (installer side):
* GLB = one mesh node per articulated part, named as the blueprint Parts Rig column (Body is the root). Neon pieces are
  <Parent>Glow[n] (white vertex colour, colour in the JSON), untinted face pieces (eyes, shine, teeth) <Parent>Face.
* Pet bottom-centre at the origin, front = Blender -Y = Roblox -Z. Each node's origin = its joint pivot.
* <Id>.json: id, rarity, height, length, width, tris, parts[{name, parent, kind part|glow|face, pivot_roblox,
  bbox_center_roblox, bbox_size_roblox, tris, glow_color (glow only), motion}]. Roblox axes = Blender (-x, z, y).
* COLOR_0 holds sRGB numbers (pre-encoded like voxlib); MeshPart.Color white multiplies them.
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import studlib as S
from studlib import bolt_pts, star_pts

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "models", "StudPets")
QA = os.path.join(ROOT, "qa", "pets_v4")

# Id: (rarity, blueprint size in studs, section, PetsConfig colours P, S, A)
SPEC = {
    "SkyChick": ("Common", 3.2, 1, (255, 226, 92), (255, 250, 235), (255, 150, 40)),
    "WindBunny": ("Uncommon", 3.5, 1, (200, 255, 225), (255, 255, 255), (255, 160, 190)),
    "CloudPuppy": ("Rare", 4.3, 1, (250, 250, 255), (190, 225, 255), (90, 70, 60)),
    "GoldenRobin": ("Epic", 4.9, 1, (255, 170, 40), (255, 220, 90), (255, 90, 40)),
    "CloudSlime": ("Common", 3.3, 2, (255, 170, 220), (150, 210, 255), (255, 255, 255)),
    "PrismFox": ("Uncommon", 3.6, 2, (255, 128, 100), (90, 230, 240), (255, 255, 255)),
    "SkyUnicorn": ("Rare", 4.4, 2, (255, 255, 255), (255, 180, 230), (255, 210, 60)),
    "RainbowPegasus": ("Legendary", 5.2, 2, (255, 255, 255), (160, 220, 255), (255, 120, 200)),
    "SparkWolf": ("Uncommon", 3.7, 3, (60, 150, 255), (200, 230, 255), (255, 230, 40)),
    "ThunderOwl": ("Rare", 4.2, 3, (40, 60, 130), (255, 200, 60), (60, 230, 255)),
    "LightningGriffin": ("Epic", 5.0, 3, (70, 150, 255), (255, 205, 60), (255, 255, 255)),
    "StormDragon": ("Mythic", 5.8, 3, (60, 220, 240), (200, 210, 225), (255, 240, 80)),
    "OrbitDrone": ("Uncommon", 3.4, 4, (245, 248, 255), (60, 230, 255), (40, 50, 70)),
    "StarHamster": ("Rare", 4.2, 4, (255, 160, 70), (255, 240, 215), (170, 230, 255)),
    "MechaDog": ("Epic", 4.9, 4, (245, 248, 255), (40, 90, 220), (60, 230, 255)),
    "AstroCat": ("Mythic", 5.7, 4, (70, 60, 120), (250, 250, 255), (90, 240, 255)),
    "AlienJelly": ("Rare", 4.3, 5, (140, 255, 80), (60, 230, 255), (255, 255, 255)),
    "MoonRabbit": ("Epic", 4.8, 5, (235, 240, 255), (160, 200, 255), (255, 220, 90)),
    "CraterGolem": ("Legendary", 5.4, 5, (150, 150, 165), (60, 160, 255), (140, 230, 255)),
    "LunarWolf": ("Mythic", 5.9, 5, (200, 205, 235), (70, 60, 150), (255, 230, 120)),
    "GalaxyShark": ("Epic", 5.0, 6, (110, 60, 200), (255, 90, 200), (255, 255, 255)),
    "CosmicLion": ("Legendary", 5.4, 6, (255, 195, 60), (120, 60, 200), (255, 120, 230)),
    "StarlightPhoenix": ("Mythic", 6.0, 6, (255, 70, 190), (255, 200, 60), (255, 255, 255)),
    "NebulaDragon": ("Secret", 6.8, 6, (100, 50, 180), (255, 200, 70), (255, 110, 240)),
    # Day 16: sections 7 to 9 (sculpted in tools/art/pets11/s7.py, s8.py, s9.py; no Day 3 builder here)
    "MagmaHound": ("Epic", 5.1, 7, (60, 40, 45), (255, 120, 40), (255, 220, 80)),
    "LavaTortoise": ("Legendary", 5.5, 7, (90, 60, 50), (255, 100, 30), (255, 200, 60)),
    "PlasmaRex": ("Mythic", 6.1, 7, (200, 50, 40), (255, 170, 60), (255, 240, 120)),
    "EmberWyrm": ("Secret", 6.9, 7, (40, 20, 30), (255, 90, 30), (255, 230, 90)),
    "SnowPenguin": ("Epic", 5.2, 8, (40, 60, 110), (245, 250, 255), (255, 200, 60)),
    "FrostYeti": ("Legendary", 5.6, 8, (235, 245, 255), (120, 200, 255), (70, 90, 160)),
    "CrystalWhale": ("Mythic", 6.2, 8, (120, 210, 255), (230, 250, 255), (255, 215, 90)),
    "AuroraStag": ("Secret", 7.0, 8, (200, 230, 255), (90, 255, 220), (200, 120, 255)),
    "HoverBot": ("Epic", 5.3, 9, (230, 235, 245), (60, 255, 140), (150, 80, 255)),
    "CyberAlien": ("Legendary", 5.7, 9, (120, 240, 140), (60, 40, 120), (60, 255, 200)),
    "LaserPanther": ("Mythic", 6.3, 9, (30, 30, 50), (170, 80, 255), (60, 255, 150)),
    "SaucerSquid": ("Secret", 7.1, 9, (90, 70, 180), (60, 255, 160), (255, 255, 255)),
    # Day 17 wave 1 (docs/DAY17_SECTIONS_PETS_DESIGN.md 2.2): four more pets in each of sections 1-9, eight a section
    "CloverLadybug": ("Common", 3.3, 1, (232, 58, 52), (40, 34, 44), (120, 230, 70)),
    "BalloonPiglet": ("Legendary", 5.3, 1, (255, 170, 196), (255, 236, 240), (90, 200, 255)),
    "ZephyrDragonfly": ("Mythic", 5.8, 1, (60, 215, 170), (215, 250, 255), (255, 235, 120)),
    "SunrisePeacock": ("Secret", 6.7, 1, (255, 196, 70), (250, 248, 240), (60, 215, 230)),
    "GumdropFrog": ("Common", 3.3, 2, (130, 240, 190), (255, 170, 210), (255, 240, 130)),
    "SherbetMacaw": ("Epic", 5.0, 2, (255, 96, 84), (255, 214, 70), (70, 190, 255)),
    "KaleidoChameleon": ("Mythic", 5.8, 2, (120, 225, 110), (70, 200, 235), (255, 226, 90)),
    "SpectrumGlider": ("Secret", 6.7, 2, (190, 170, 255), (255, 120, 200), (110, 230, 255)),
    "StaticHedgehog": ("Common", 3.3, 3, (246, 226, 184), (72, 68, 100), (255, 230, 40)),
    "CoilSnail": ("Common", 3.3, 3, (255, 196, 120), (190, 120, 70), (60, 230, 255)),
    "TempestRhino": ("Legendary", 5.3, 3, (104, 128, 184), (216, 230, 250), (70, 230, 255)),
    "TeslaEel": ("Secret", 6.7, 3, (255, 232, 70), (44, 52, 120), (90, 240, 255)),
    "RadarBat": ("Common", 3.3, 4, (176, 160, 255), (240, 244, 255), (60, 230, 255)),
    "CometTadpole": ("Common", 3.3, 4, (140, 230, 255), (255, 255, 255), (255, 226, 90)),
    "PlanetOtter": ("Legendary", 5.3, 4, (64, 128, 178), (240, 232, 214), (60, 230, 255)),
    "VoyagerAlbatross": ("Secret", 6.7, 4, (255, 204, 84), (250, 250, 255), (60, 200, 255)),
    "DustArmadillo": ("Uncommon", 3.6, 5, (232, 200, 170), (150, 130, 150), (140, 230, 255)),
    "SlumberKoala": ("Uncommon", 3.6, 5, (176, 160, 214), (240, 240, 250), (255, 226, 120)),
    "LunaMoth": ("Rare", 4.3, 5, (190, 245, 170), (255, 250, 225), (255, 150, 200)),
    "SeleneSwan": ("Secret", 6.8, 5, (248, 250, 255), (150, 190, 255), (255, 226, 130)),
    "TwinkleSeahorse": ("Uncommon", 3.6, 6, (255, 124, 150), (150, 90, 220), (255, 214, 90)),
    "DipperPelican": ("Uncommon", 3.6, 6, (250, 240, 246), (255, 176, 70), (150, 90, 230)),
    "NovaCaterpillar": ("Rare", 4.3, 6, (255, 150, 80), (255, 90, 190), (255, 250, 230)),
    "MeteorManta": ("Rare", 4.3, 6, (110, 240, 200), (255, 250, 240), (255, 120, 90)),
    "CinderSalamander": ("Uncommon", 3.6, 7, (255, 186, 40), (44, 34, 40), (255, 96, 30)),
    "AshVulture": ("Uncommon", 3.6, 7, (206, 196, 190), (70, 56, 60), (255, 90, 50)),
    "BlazePanda": ("Rare", 4.3, 7, (236, 110, 50), (255, 240, 220), (255, 214, 80)),
    "DuneCamel": ("Rare", 4.3, 7, (236, 180, 112), (150, 84, 60), (255, 130, 40)),
    "RingletSeal": ("Uncommon", 3.6, 8, (255, 240, 196), (236, 214, 160), (255, 210, 90)),
    "HollyCardinal": ("Uncommon", 3.6, 8, (228, 44, 52), (44, 36, 48), (240, 250, 255)),
    "GlacierOx": ("Rare", 4.3, 8, (184, 118, 72), (250, 236, 214), (150, 230, 255)),
    "IcefallKoi": ("Rare", 4.3, 8, (255, 112, 50), (252, 252, 255), (255, 214, 90)),
    "NeonAxolotl": ("Epic", 5.3, 9, (255, 150, 200), (120, 255, 170), (255, 255, 255)),
    "CircuitCobra": ("Sacred", 6.4, 9, (44, 34, 92), (90, 255, 150), (176, 96, 255)),
    "PhotonMantis": ("Divine", 6.5, 9, (150, 255, 96), (226, 232, 244), (90, 230, 255)),
    "BeamCow": ("Celestial", 6.6, 9, (250, 250, 252), (40, 38, 60), (90, 255, 150)),
    # Day 17 wave 2: sections 10-12, eight a section
    "LureAngler": ("Epic", 5.3, 10, (236, 120, 56), (60, 34, 60), (255, 226, 110)),
    "GravitonHippo": ("Epic", 5.3, 10, (176, 186, 214), (255, 196, 214), (255, 184, 64)),
    "VortexOctopus": ("Legendary", 5.7, 10, (124, 76, 232), (255, 120, 210), (255, 236, 150)),
    "SingularitySerpent": ("Mythic", 6.3, 10, (255, 222, 120), (26, 20, 40), (150, 90, 255)),
    "UmbraRaven": ("Sacred", 6.4, 10, (34, 28, 58), (110, 70, 220), (255, 190, 70)),
    "QuasarPangolin": ("Divine", 6.5, 10, (64, 84, 206), (150, 200, 255), (255, 236, 150)),
    "SpiralNautilus": ("Celestial", 6.6, 10, (255, 168, 110), (250, 240, 226), (255, 226, 120)),
    "VoidKitsune": ("Secret", 7.2, 10, (246, 242, 255), (150, 90, 255), (255, 200, 80)),
    "AmbrosiaBee": ("Epic", 5.3, 11, (255, 206, 60), (60, 44, 40), (255, 250, 235)),
    "HeraldRooster": ("Epic", 5.3, 11, (226, 88, 58), (255, 214, 90), (250, 250, 245)),
    "HalcyonKingfisher": ("Legendary", 5.7, 11, (40, 196, 230), (255, 150, 70), (250, 250, 255)),
    "HerculesBeetle": ("Mythic", 6.3, 11, (206, 196, 84), (44, 40, 50), (255, 240, 200)),
    "HopliteBoar": ("Sacred", 6.4, 11, (52, 40, 46), (214, 112, 62), (70, 160, 255)),
    "ZeusEagle": ("Divine", 6.5, 11, (70, 120, 225), (250, 250, 255), (255, 236, 110)),
    "OracleDolphin": ("Celestial", 6.6, 11, (255, 214, 224), (255, 250, 245), (255, 206, 70)),
    "MarbleCerberus": ("Secret", 7.2, 11, (246, 242, 234), (80, 170, 255), (255, 206, 70)),
    "PiscesTwins": ("Epic", 5.3, 12, (120, 230, 220), (255, 170, 190), (255, 240, 170)),
    "StarclawCrab": ("Epic", 5.3, 12, (255, 108, 86), (255, 226, 200), (120, 240, 255)),
    "ScorpioScorpion": ("Legendary", 5.7, 12, (96, 76, 214), (40, 36, 90), (255, 70, 64)),
    "TaurusBull": ("Mythic", 6.3, 12, (246, 246, 252), (44, 64, 156), (255, 206, 80)),
    "PolarisBear": ("Sacred", 6.4, 12, (32, 46, 112), (120, 170, 255), (255, 240, 170)),
    "CapricornSeagoat": ("Divine", 6.5, 12, (40, 196, 176), (240, 250, 248), (170, 120, 255)),
    "AriesRam": ("Celestial", 6.6, 12, (255, 206, 70), (255, 240, 212), (255, 110, 120)),
    "ZenithGiraffe": ("Secret", 7.2, 12, (255, 168, 104), (250, 250, 255), (120, 230, 255)),
    # Day 18 wave 3: sections 13-16, nine a section
    "ClockworkCuckoo": ("Legendary", 5.8, 13, (60, 190, 200), (250, 244, 230), (255, 236, 170)),
    "BygoneDodo": ("Mythic", 6.3, 13, (150, 172, 206), (250, 240, 220), (255, 206, 90)),
    "PendulumAnkylo": ("Sacred", 6.4, 13, (22, 108, 118), (200, 140, 70), (64, 224, 200)),
    "DialTriceratops": ("Divine", 6.5, 13, (110, 228, 170), (250, 246, 230), (60, 150, 255)),
    "SabreCub": ("Celestial", 6.6, 13, (255, 214, 140), (255, 250, 240), (64, 224, 200)),
    "MillenniumCrane": ("Eternal", 6.7, 13, (250, 250, 252), (36, 36, 52), (255, 214, 110)),
    "ParadoxPtero": ("Cosmic", 6.8, 13, (255, 160, 70), (250, 240, 214), (160, 255, 110)),
    "EpochMammoth": ("Supreme", 7.0, 13, (44, 36, 52), (255, 206, 90), (64, 224, 200)),
    "RelicPlesio": ("Secret", 7.4, 13, (90, 230, 210), (255, 226, 130), (255, 255, 240)),
    "SapdropGecko": ("Legendary", 5.8, 14, (40, 150, 235), (255, 236, 200), (255, 196, 70)),
    "DewdropCapybara": ("Mythic", 6.3, 14, (206, 164, 110), (250, 236, 200), (120, 230, 255)),
    "FruitbeakToucan": ("Sacred", 6.4, 14, (30, 34, 60), (255, 170, 40), (120, 220, 90)),
    "BlossomSloth": ("Divine", 6.5, 14, (130, 200, 124), (240, 232, 206), (255, 150, 200)),
    "SunfurMonkey": ("Celestial", 6.6, 14, (255, 190, 70), (120, 180, 255), (255, 250, 200)),
    "LanternFirefly": ("Eternal", 6.7, 14, (190, 255, 90), (50, 60, 70), (255, 240, 150)),
    "LeafsailAnt": ("Cosmic", 6.8, 14, (236, 72, 60), (160, 255, 90), (255, 230, 120)),
    "CrownQuetzal": ("Supreme", 7.0, 14, (246, 250, 244), (40, 200, 130), (255, 206, 90)),
    "RunetailSquirrel": ("Secret", 7.4, 14, (255, 160, 60), (255, 244, 220), (140, 255, 170)),
    "BubblePuffer": ("Legendary", 5.8, 15, (124, 232, 222), (250, 250, 245), (170, 120, 255)),
    "TidepoolPlatypus": ("Mythic", 6.3, 15, (60, 150, 196), (255, 176, 70), (255, 240, 170)),
    "DeepjawCroc": ("Sacred", 6.4, 15, (20, 110, 82), (200, 230, 150), (90, 240, 255)),
    "LanceSwordfish": ("Divine", 6.5, 15, (70, 130, 255), (236, 244, 255), (255, 240, 150)),
    "CoralFlamingo": ("Celestial", 6.6, 15, (255, 130, 160), (255, 236, 230), (255, 214, 110)),
    "WishingStarfish": ("Eternal", 6.7, 15, (255, 236, 170), (255, 255, 245), (90, 240, 255)),
    "HarlequinShrimp": ("Cosmic", 6.8, 15, (150, 240, 96), (255, 140, 50), (255, 255, 255)),
    "SunrayLionfish": ("Supreme", 7.0, 15, (250, 246, 238), (255, 206, 90), (255, 120, 110)),
    "SirenManatee": ("Secret", 7.4, 15, (190, 240, 255), (255, 170, 200), (255, 236, 150)),
    "DaybreakSunfish": ("Legendary", 5.8, 16, (190, 214, 244), (250, 250, 255), (120, 160, 255)),
    "EarthdiverBeaver": ("Mythic", 6.3, 16, (186, 128, 82), (250, 224, 180), (130, 230, 110)),
    "LoomSpider": ("Sacred", 6.4, 16, (40, 34, 92), (120, 100, 220), (255, 206, 90)),
    "NectarHummingbird": ("Divine", 6.5, 16, (30, 200, 150), (236, 250, 246), (190, 80, 255)),
    "DawnFalcon": ("Celestial", 6.6, 16, (255, 150, 110), (250, 246, 236), (255, 226, 120)),
    "StarhopKangaroo": ("Eternal", 6.7, 16, (160, 240, 225), (255, 246, 226), (255, 214, 110)),
    "SunbaskIguana": ("Cosmic", 6.8, 16, (170, 250, 90), (255, 170, 50), (255, 246, 190)),
    "RadiantLlama": ("Supreme", 7.0, 16, (252, 250, 246), (255, 206, 90), (255, 120, 200)),
    "SunScarab": ("Secret", 7.4, 16, (255, 196, 50), (40, 30, 60), (255, 250, 200)),
    # 2026-12-23: the limited pet of the Release Bundle, in no section's pool (tools/art/pets11/bundle.py)
    "AngelCapybara": ("Divine", 6.5, 1, (178, 120, 76), (244, 216, 176), (250, 196, 62)),
    # 2026-12-24: the pet of Frostfall, bought with Snowflakes, in no section's pool (tools/art/pets11/frost.py)
    "FrostMammoth": ("Divine", 6.5, 1, (226, 238, 255), (255, 236, 208), (120, 196, 255)),
    "SnowLeopard": ("Sacred", 6.4, 1, (236, 234, 244), (92, 94, 136), (150, 136, 255)),
}
ORDER = list(SPEC)
BUILDERS = {}


def species(fn):
    BUILDERS[fn.__name__] = fn
    return fn


def new_pet(pid, **extra):
    rar, size, _, P, Sc, A = SPEC[pid]
    pal = {"P": P, "S": Sc, "A": A}
    pal.update(extra)
    return S.Pet(pid, rar, size, pal)


def wings_pair(p, fn):
    """call fn(W, s) for WingL (+X, the pet's left) and WingR (mirrored)"""
    for s in p.sides():
        fn("WingL" if s > 0 else "WingR", s)


def blade(p, part, L, w, t, at, rot, pal, tip=None, tpal=None, tipfrac=0.3, taper=0.45, bev=0.0):
    """feather / armour blade from `at` along the frame's local -Z (after rot): body block + tapered tip piece
    (tip = another part, e.g. a glow part)"""
    with p.at(at, rot):
        a = L * (1 - tipfrac)
        h = part.blk((w, t, a), (0, 0, -a / 2), pal=pal, bev=bev, uvflat=True)        # StudUV: thin blades flat
        (tip or part).blk((w * 0.96, t * 0.9, L * tipfrac), (0, 0, -a - L * tipfrac / 2 + 0.02), pal=tpal or pal,
                          bot=(taper, 1), bev=min(bev, 0.02), uvflat=True)
    return h


def feather_wing(p, nm, root, rot, arm=1.6, cov=0.56, blades=(), bw=0.4, step=0.38, splay=(10, 10), glow=None,
                 tips=True, edge=False, pal_arm="P", pal_cov="S", tpal="A", bt=0.14, tipfrac=0.3):
    """stepped blocky wing in a frame at `root` (rot raises / sweeps it): arm bar, covert row (texture studs on its back),
    then primary blades hanging from the coverts and splaying outward. blades = [(length, palette)]. glow = sRGB
    puts the blade tips (tips) and / or a leading-edge trim (edge) into <nm>Glow."""
    W = p.part(nm, motion="flap", pivot=root)
    G = p.glowp(nm, glow) if glow else None
    with p.at(root, rot):
        W.blk((arm, 0.3, 0.36), (arm / 2, 0, 0), pal=pal_arm, bev=0.06)
        if G is not None and edge:
            G.blk((arm * 0.86, 0.12, 0.1), (arm / 2 + 0.05, -0.12, 0.2), pal="A")
        c = W.blk((arm * 0.9, 0.22, cov), (arm * 0.45 + 0.05, 0.05, -cov / 2 - 0.1), pal=pal_cov, bev=0.05)
        for i, (L, pal) in enumerate(blades):
            blade(p, W, L, bw, bt, (0.25 + i * step, 0.1, -cov + 0.05), (0, -(splay[0] + splay[1] * i), 0), pal=pal,
                  tip=G if (G is not None and tips) else None, tpal=tpal if (G is not None and tips) else pal,
                  tipfrac=tipfrac)
    return W


def dragon_wing(p, nm, root, rot, arm=1.6, fingers=((6, 1.9), (30, 2.0), (54, 1.9), (78, 1.6)), drop=1.3,
                mem=("P", "P2"), bone="S", glow=None, thick=0.09, stars=False):
    """faceted dragon wing in a frame at `root`: arm bone, finger spars fanning down from the wrist, one membrane
    facet per finger gap with a jagged notch, an inner facet back to the body; neon veins (glow) on the front side"""
    W = p.part(nm, motion="flap", pivot=root)
    G = p.glowp(nm, glow) if glow else None
    with p.at(root, rot):
        wr = (arm, 0.0)
        tips = [(arm + L * math.cos(math.radians(a)), -L * math.sin(math.radians(a))) for a, L in fingers]
        ab = W.blk((arm + 0.2, 0.28, 0.3), (arm / 2, 0.04, 0), pal=bone, bev=0.05)
        W.spike((arm + 0.02, 0.0, 0.12), (arm + 0.12, 0.0, 0.62), 0.2, pal=bone)
        for i in range(len(tips) - 1):
            t0, t1 = tips[i], tips[i + 1]
            mid = ((t0[0] + t1[0]) / 2, (t0[1] + t1[1]) / 2)
            notch = (wr[0] + (mid[0] - wr[0]) * 0.68, wr[1] + (mid[1] - wr[1]) * 0.68)
            W.prism([wr, t0, notch, t1], thick, (0, 0, 0), pal=mem[i % 2], axis="y")
            if stars and G is not None:                                                              # constellation star
                cu = (wr[0] + t0[0] + notch[0] + t1[0]) / 4 * 1.08
                cv = (wr[1] + t0[1] + notch[1] + t1[1]) / 4 * 1.08
                G.prism(star_pts(4, 0.2, 0.07), 0.05, (cu, -thick / 2 - 0.02, cv), pal="A", axis="y")
        last, bp = tips[-1], (0.1, -drop)
        mid = ((last[0] + bp[0]) / 2, (last[1] + bp[1]) / 2)
        notch = (mid[0] * 0.75 + wr[0] * 0.25, mid[1] * 0.75 + wr[1] * 0.25)
        W.prism([(0.0, 0.0), wr, last, notch, bp], thick, (0, 0, 0), pal=mem[(len(tips) - 1) % 2], axis="y")
        for (ang, L), t in zip(fingers, tips):
            cx, cz = (wr[0] + t[0]) / 2, (wr[1] + t[1]) / 2
            W.blk((L, 0.16, 0.12), (cx, 0.07, cz), rot=(0, ang, 0), pal=bone)
            if G is not None:
                G.blk((L * 0.9, 0.06, 0.07), (cx, -0.07, cz), rot=(0, ang, 0), pal="A")
    return W


def crescent(R, r, off, a0=58.0, n=9, rot=0.0):
    """crescent outline: outer arc radius R round the back (through 180 deg), inner arc radius r centred off along +u;
    opens toward +u, then turned by rot degrees (rot 90 = horns up)"""
    out = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in
           [a0 + (360 - 2 * a0) * i / n for i in range(n + 1)]]
    inn = [(off + r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in
           [360 - a0 - (360 - 2 * a0) * i / n for i in range(n + 1)]]
    c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(u * c - v * s_, u * s_ + v * c) for u, v in out + inn]


def spiral_horn(p, part, at, rot, L, r0, pal, n=4):
    """faceted spiral horn: square frustum segments, each turned 30 degrees"""
    with p.at(at, rot):
        h = L / n
        for i in range(n):
            ra = r0 * (1 - 0.8 * i / n)
            rb = r0 * (1 - 0.8 * (i + 1) / n) if i < n - 1 else 0.0
            part.cyl(ra, h, (0, 0, h * (i + 0.5)), (0, 0, 30 * i), pal=pal, sides=4, r2=rb, bottom=(i == 0))


# ================================================================================================ Section 1

@species
def SkyChick():
    p = new_pet("SkyChick", P2=(255, 198, 60), beak=(255, 150, 40), cheek=(255, 150, 160))
    B = p.part("Body", motion="breathe")
    # feet: stubby legs + webbed wedge feet
    for s in p.sides():
        B.blk((0.22, 0.22, 0.34), (0.42, 0.0, 0.32), pal="beak")
        B.blk((0.5, 0.72, 0.2), (0.44, -0.16, 0.1), pal="beak", bev=0.04, front=(1.35, 1.0), top=(0.85, 1))
    # boxy egg torso
    B.blk((2.2, 1.9, 0.78), (0, 0.05, 0.78), pal="P", bev=0.14, bot=(0.84, 0.8))       # wide belly step
    b = B.blk((1.96, 1.7, 0.8), (0, 0.08, 1.5), pal="P", bev=0.12, top=(0.92, 0.9))
    # stepped cream bib
    for i, (w, z) in enumerate(((1.5, 1.52), (1.18, 1.17), (0.82, 0.84))):
        B.blk((w, 0.14, 0.34), (0, -0.84 - 0.02 * i, z), pal="S", bev=0.04)
    # head
    H = p.part("Head", motion="nod", pivot=(0, -0.05, 1.8))
    h = H.blk((1.9, 1.56, 1.22), (0, -0.02, 2.4), pal="P", bev=0.13)
    H.blk((1.84, 0.22, 0.26), (0, -0.81, 2.86), pal="P", bev=0.05)             # brow slab (eye overhang)
    H.blk((1.84, 0.22, 0.38), (0, -0.81, 2.0), pal="P", bev=0.05)             # cheek / beak band
    for s in p.sides():
        H.blk((0.24, 0.2, 0.5), (0.82, -0.8, 2.48), pal="P", bev=0.03)       # side frame of the eye window
        H.blk((0.28, 0.06, 0.18), (0.6, -0.92, 2.02), pal="cheek", flat=True)
    p.eyes("Head", 0.38, 2.45, -0.78, w=0.34, h=0.44)
    H.blk((0.6, 0.46, 0.2), (0, -1.02, 2.12), pal="beak", bev=0.03, front=(0.5, 0.6))   # upper beak wedge
    H.blk((0.44, 0.3, 0.12), (0, -0.96, 1.96), pal="beak", front=(0.6, 0.7))            # lower beak
    # 3-tuft stepped crest
    H.blk((0.3, 0.36, 0.95), (0, -0.05, 3.36), rot=(-18, 0, 0), pal="P2", bev=0.04, top=(0.5, 0.5), shift=(0, 0.1))
    for s in p.sides():
        H.blk((0.24, 0.32, 0.7), (0.32, 0.02, 3.22), rot=(-12, 26, 0), pal="P2", bev=0.03, top=(0.45, 0.5))
    # stubby stud wings
    def wing(nm, s):
        W = p.part(nm, motion="flap", pivot=(0.98, 0.05, 1.5))
        w = W.blk((0.26, 1.1, 0.96), (1.14, 0.12, 1.24), rot=(8, -34, 0), pal="P", bev=0.05, bot=(1, 0.7))
        W.blk((0.2, 0.56, 0.36), (1.44, 0.44, 0.84), rot=(25, -40, 0), pal="P2", bev=0.03)                # tip feather
    wings_pair(p, wing)
    # flared 3-wedge tail
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.85, 1.05))
    feather = [(-0.17, 0), (0.17, 0), (0.22, 0.48), (0, 0.72), (-0.22, 0.48)]
    for yaw, ln in ((-30, 0.9), (0, 1.0), (30, 0.9)):
        with p.at((0, 0.82, 1.0), (58, 0, yaw)):
            with p.at(scale=ln * 1.25):
                T_.prism(feather, 0.16, (0, 0, 0), pal="P2", axis="z")
    return p




@species
def WindBunny():
    p = new_pet("WindBunny", W=(250, 252, 255), rune=(90, 200, 215))
    B = p.part("Body", motion="breathe")
    F = p.part("Feet", motion="hop", pivot=(0, -0.1, 0.3))
    for s in p.sides():
        F.blk((0.56, 1.12, 0.3), (0.56, -0.38, 0.15), pal="P", bev=0.07, front=(0.9, 0.8))
        F.blk((0.5, 0.2, 0.2), (0.56, -0.92, 0.12), pal="W", bev=0.04)                     # white toe cap
        B.blk((0.56, 1.2, 0.86), (0.86, 0.22, 0.66), pal="P", bev=0.12, top=(0.9, 0.85))     # haunch pads
        B.blk((0.3, 0.36, 0.44), (0.3, -0.74, 1.12), pal="W", bev=0.06)                     # front paws
    b0 = B.blk((1.9, 1.7, 0.92), (0, 0.15, 0.68), pal="P", bev=0.14, bot=(0.9, 0.9))
    b1 = B.blk((1.5, 1.28, 0.92), (0, 0.02, 1.5), pal="P", bev=0.12, top=(0.88, 0.88))
    B.blk((1.0, 0.12, 1.16), (0, -0.64, 1.36), pal="W", bev=0.05, top=(0.86, 1))                # white belly
    # wind-swirl rune badge
    B.blk((0.42, 0.08, 0.42), (0, -0.72, 1.56), pal="A", bev=0.03)
    for dx, dz, w in ((-0.04, 0.09, 0.24), (0.05, -0.0, 0.26), (-0.02, -0.09, 0.18)):
        B.blk((w, 0.06, 0.05), (dx, -0.77, 1.56 + dz), pal="W", flat=True)
    # head
    H = p.part("Head", motion="nod", pivot=(0, -0.1, 1.95))
    H.blk((1.5, 1.3, 1.12), (0, -0.12, 2.42), pal="P", bev=0.13)
    H.blk((1.44, 0.2, 0.22), (0, -0.8, 2.85), pal="P", bev=0.05)                               # brow
    for s in p.sides():
        H.blk((0.26, 0.2, 0.56), (0.62, -0.8, 2.5), pal="P")                                   # cheek frame
        H.blk((0.3, 0.6, 0.5), (0.74, -0.2, 2.18), pal="P", bev=0.08)                          # fluffy cheek
    H.blk((0.86, 0.3, 0.46), (0, -0.86, 2.04), pal="W", bev=0.07)                              # white muzzle
    H.blk((0.24, 0.12, 0.16), (0, -1.02, 2.2), pal="A", bev=0.03)                              # coral nose
    p.eyes("Head", 0.3, 2.5, -0.78, w=0.3, h=0.4)
    Fc = p.face("Head")
    Fc.blk((0.06, 0.06, 0.16), (0, -1.02, 1.98), pal="mouth", flat=True)
    for s in p.sides():
        Fc.blk((0.16, 0.06, 0.06), (0.08, -1.02, 1.89), pal="mouth", flat=True)
    # tall ears with recessed coral inner plates
    for s in p.sides():
        E = p.part("EarL" if s > 0 else "EarR", parent="Head", motion="twitch", pivot=(0.36, -0.05, 2.9))
        with p.at((0.38, -0.02, 2.88), (-14, 12, 0)):
            E.blk((0.46, 0.16, 1.4), (0, 0.06, 0.68), pal="P", bev=0.06, top=(0.8, 1))
            for sx in (-1, 1):
                E.blk((0.09, 0.14, 1.24), (sx * 0.185, -0.06, 0.64), pal="P", bev=0.02, top=(0.9, 1))
            E.blk((0.44, 0.14, 0.1), (0, -0.06, 1.3), pal="P", bev=0.02)
            E.blk((0.28, 0.06, 1.1), (0, -0.04, 0.62), pal="A", top=(0.8, 1))
    # boxy cottonball tail
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.95, 0.62))
    T_.blk((0.62, 0.56, 0.6), (0, 1.15, 0.66), pal="W", bev=0.12)
    T_.blk((0.4, 0.36, 0.4), (0.16, 1.3, 0.86), pal="W", bev=0.08)
    T_.blk((0.38, 0.34, 0.36), (-0.16, 1.28, 0.46), pal="W", bev=0.08)
    return p


@species
def CloudPuppy():
    p = new_pet("CloudPuppy", ear=(176, 214, 250), tongue=(255, 130, 150), nose=(56, 44, 40))
    L = p.part("Legs", motion="trot", pivot=(0, 0.02, 0.66))
    for s in p.sides():
        for y in (-0.7, 0.76):
            L.blk((0.5, 0.54, 0.6), (0.5, y, 0.42), pal="P", bev=0.08)
            L.blk((0.58, 0.68, 0.22), (0.5, y - 0.06, 0.11), pal="A", bev=0.05)
    B = p.part("Body", motion="breathe")
    B.blk((1.56, 2.1, 1.0), (0, 0.08, 1.06), pal="P", bev=0.16)
    B.blk((1.46, 0.5, 1.06), (0, -0.88, 1.12), pal="P", bev=0.14)                              # deep chest
    sd = B.blk((1.2, 1.12, 0.1), (0, 0.42, 1.59), pal="S", bev=0.03)                            # saddle patch
    # layered cloud ruff collar (two stepped rings)
    B.blk((1.9, 0.9, 0.56), (0, -0.84, 1.66), pal="S", bev=0.15)
    B.blk((1.6, 0.62, 0.46), (0, -1.02, 1.28), pal="S", bev=0.13)
    B.blk((0.3, 0.1, 0.3), (0, -1.36, 1.3), pal="gold", bev=0.04)                               # collar tag
    # head
    H = p.part("Head", motion="nod", pivot=(0, -0.9, 1.8))
    H.blk((1.42, 1.2, 1.04), (0, -1.12, 2.3), pal="P", bev=0.14)
    H.blk((1.36, 0.2, 0.22), (0, -1.76, 2.69), pal="P", bev=0.05)                               # brow
    for s in p.sides():
        H.blk((0.26, 0.2, 0.5), (0.57, -1.76, 2.38), pal="P")
    H.blk((0.9, 0.6, 0.46), (0, -1.94, 1.95), pal="P", bev=0.1)                                 # muzzle
    p.eyes("Head", 0.3, 2.38, -1.74, w=0.3, h=0.38)
    Fc = p.face("Head")
    Fc.blk((0.32, 0.26, 0.22), (0, -2.22, 2.14), pal="nose", bev=0.04)                           # dark nose cube
    Fc.blk((0.52, 0.06, 0.2), (0, -2.25, 1.82), pal="mouth", flat=True)                          # open smile
    Fc.blk((0.28, 0.07, 0.11), (0, -2.27, 1.77), pal="tongue", flat=True)
    for s in p.sides():
        E = p.part("EarL" if s > 0 else "EarR", parent="Head", motion="flop", pivot=(0.66, -1.0, 2.72))
        with p.at((0.68, -1.0, 2.72), (0, -48, 0)):
            E.blk((0.32, 0.62, 0.92), (0.08, 0, -0.38), pal="ear", bev=0.08, bot=(0.9, 0.85))
    # curled cloud-puff tail
    T_ = p.part("Tail", motion="wag", pivot=(0, 1.08, 1.45))
    T_.blk((0.52, 0.5, 0.5), (0, 1.25, 1.62), pal="P", bev=0.12)
    T_.blk((0.46, 0.44, 0.46), (0, 1.38, 2.04), pal="P", bev=0.11)
    T_.blk((0.4, 0.4, 0.38), (0, 1.16, 2.34), pal="S", bev=0.1)
    return p


@species
def GoldenRobin():
    p = new_pet("GoldenRobin", beak=(150, 92, 44), gold=(255, 214, 90), talon=(120, 80, 50), D=(226, 132, 26))
    A = SPEC["GoldenRobin"][5]
    B = p.part("Body", motion="hover")
    with p.at((0, 0, 1.45), (4, 0, 0)):                                                          # upright, round
        b = B.blk((1.6, 1.5, 1.6), (0, 0.1, 0), pal="P", bev=0.3, top=(0.84, 0.86), bot=(0.78, 0.7))
        B.blk((1.24, 0.42, 1.2), (0, -0.66, -0.08), pal="S", bev=0.12, bot=(0.76, 1))                # puffed chest
        B.blk((1.36, 0.16, 0.34), (0, -0.9, 0.42), pal="gold", bev=0.04)                            # stepped gorget
        B.blk((0.9, 0.16, 0.28), (0, -0.92, 0.13), pal="gold", bev=0.04)
        p.glowp("Body", A).blk((0.24, 0.1, 0.24), (0, -1.0, 0.14), rot=(0, 45, 0), pal="A")
    for s in p.sides():
        B.blk((0.2, 0.3, 0.36), (0.3, -0.05, 0.42), pal="talon")
        B.blk((0.22, 0.34, 0.1), (0.3, -0.24, 0.27), pal="talon", front=(0.6, 0.6))
    # head
    H = p.part("Head", motion="nod", pivot=(0, -0.45, 2.2))
    H.blk((1.12, 1.1, 0.96), (0, -0.55, 2.68), pal="P", bev=0.12)
    for s in p.sides():
        H.blk((0.54, 0.24, 0.2), (0.27, -1.14, 2.98), rot=(0, -20, 0), pal="P", bev=0.05)          # fierce arched brow
        H.blk((0.2, 0.2, 0.42), (0.48, -1.1, 2.66), pal="P")
    H.blk((1.06, 0.2, 0.24), (0, -1.1, 2.3), pal="S", bev=0.05)
    H.blk((0.42, 0.74, 0.32), (0, -1.46, 2.54), pal="beak", bev=0.03, front=(0.2, 0.35, -0.06))   # sharp wedge beak
    p.eyes("Head", 0.25, 2.68, -1.1, w=0.26, h=0.28, top=(0.8, 1), shift=(-0.03, 0), glow=A)
    HG = p.glowp("Head", A)
    for dx, ln, rx in ((0, 1.25, 128), (0.2, 1.0, 140), (-0.2, 1.0, 140)):                         # ember crest
        blade(p, H, ln, 0.22, 0.16, (dx, -0.5, 3.1), (rx, 0, 0), pal="P", tip=HG, tpal="A", tipfrac=0.34)
    # broad 2-row stepped wings with ember-tipped primaries
    for s in p.sides():
        feather_wing(p, "WingL" if s > 0 else "WingR", (0.7, 0.3, 2.0), (0, -12, 48), arm=0.95, cov=0.5,
                     blades=[(0.7 + 0.12 * i, "P") for i in range(3)], bw=0.4, step=0.3, splay=(8, 10),
                     glow=A)                                                                      # short, half-open
    # spread tail fan (back and a little down)
    T_ = p.part("Tail", motion="fan", pivot=(0, 0.8, 0.85))
    TG = p.glowp("Tail", A)
    for a in (-60, -40, -20, 0, 20, 40, 60):                                                   # big upright fan tail
        with p.at((0, 0.85, 1.4), (0, a, 0)):
            blade(p, T_, 2.1 - abs(a) / 140, 0.36, 0.12, (0, 0, 0), (138, 0, 0), pal="P" if a % 40 == 0 else "D",
                  tip=TG, tpal="A")
    return p



# ================================================================================================ Section 2

@species
def CloudSlime():
    p = new_pet("CloudSlime", L=(214, 180, 255), S2=(196, 228, 255), star=(255, 224, 96), cheek=(255, 120, 170))
    B = p.part("Body", motion="squish")
    B.blk((2.7, 2.4, 0.42), (0, 0, 0.21), pal="S", bev=0.14)                                       # stepped cloud base
    B.blk((2.4, 2.1, 0.34), (0, 0, 0.56), pal="S2", bev=0.12)
    for x, y in ((1.2, -0.8), (-1.25, -0.7), (1.1, 0.95), (-1.15, 0.9), (0.2, -1.15), (-0.5, 1.18)):
        B.blk((0.6, 0.56, 0.5), (x, y, 0.42), pal="S2", bev=0.13)                                  # cloud lumps
    b = B.blk((2.1, 1.9, 1.62), (0, 0, 1.52), pal="P", bev=0.26, top=(0.92, 0.92))                  # slime cube
    cap = B.blk((1.86, 1.66, 0.3), (0, 0, 2.38), pal="L", bev=0.12)                                # lavender top
    for x, y, h in ((0.62, -0.92, 0.42), (-0.35, -0.92, 0.3), (0.95, 0.4, 0.36), (-0.95, -0.3, 0.46)):
        B.blk((0.3 if abs(y) > 0.5 else 0.12, 0.12 if abs(y) > 0.5 else 0.3, h), (x, y, 2.3 - h / 2), pal="L",
              bev=0.05)                                                                             # drips
    p.eyes("Body", 0.42, 1.72, -0.97, w=0.38, h=0.46, depth=0.1)
    F = p.face("Body")
    F.blk((0.64, 0.08, 0.12), (0, -0.99, 1.26), pal="mouth", flat=True)                             # pixel smile
    for s in p.sides():
        F.blk((0.12, 0.08, 0.12), (0.38, -0.99, 1.36), pal="mouth", flat=True)
        F.blk((0.3, 0.06, 0.16), (0.72, -0.98, 1.36), pal="cheek", flat=True)
    F.blk((0.3, 0.08, 0.08), (0, -1.0, 1.2), pal="cheek", flat=True)
    C = p.part("Crown", motion="bob", pivot=(0.35, 0.0, 2.55))
    C.prism(star_pts(5, 0.42, 0.19), 0.16, (0.42, 0.0, 2.9), rot=(0, 14, 0), pal="star", axis="y", bev=0.03)
    C.blk((0.12, 0.12, 0.3), (0.38, 0.0, 2.6), pal="star")
    for s in p.sides():
        Pf = p.part("PuffL" if s > 0 else "PuffR", motion="orbit", pivot=(1.75, 0.0, 1.75))
        Pf.blk((0.56, 0.52, 0.48), (1.75, 0.0, 1.72), pal="A", bev=0.13)
        Pf.blk((0.38, 0.36, 0.34), (1.98, 0.12, 2.0), pal="A", bev=0.09)
        Pf.blk((0.34, 0.34, 0.3), (1.5, -0.1, 1.98), pal="A", bev=0.08)
    return p


@species
def PrismFox():
    A = SPEC["PrismFox"][4]
    p = new_pet("PrismFox", C=(255, 238, 222), D=(220, 92, 76), nose=(60, 40, 44), inner=(255, 205, 190))
    B = p.part("Body", motion="breathe")
    B.blk((1.5, 1.5, 0.9), (0, 0.3, 0.45), pal="P", bev=0.15)                                        # haunches
    for s in p.sides():
        B.blk((0.46, 0.9, 0.26), (0.58, -0.25, 0.13), pal="P", bev=0.06)                           # hind feet
        B.blk((0.34, 0.38, 1.0), (0.3, -0.62, 0.52), pal="P", bev=0.06)                             # front legs
        B.blk((0.38, 0.44, 0.2), (0.3, -0.66, 0.1), pal="C", bev=0.05)
    t = B.blk((1.2, 1.0, 1.3), (0, -0.12, 1.3), rot=(-8, 0, 0), pal="P", bev=0.14, top=(0.9, 0.9))
    B.blk((0.86, 0.14, 1.0), (0, -0.66, 1.3), rot=(-8, 0, 0), pal="C", bev=0.05)                     # cream chest
    st = B.blk((0.46, 0.12, 1.1), (0, 0.42, 1.22), rot=(-8, 0, 0), pal="D", bev=0.03)               # back armour strip
    H = p.part("Head", motion="nod", pivot=(0, -0.2, 1.95))
    H.blk((1.22, 1.0, 0.9), (0, -0.3, 2.4), pal="P", bev=0.12)
    H.blk((1.16, 0.18, 0.2), (0, -0.82, 2.74), pal="P", bev=0.04)                                   # brow
    with p.at((0, -0.98, 2.18)):
        H.blk((0.72, 0.66, 0.5), (0, -0.12, 0), pal="P", bev=0.03, front=(0.3, 0.45, -0.06))        # diamond snout
        H.blk((0.7, 0.62, 0.2), (0, -0.1, -0.22), pal="C", front=(0.3, 0.6))
    p.face("Head").blk((0.16, 0.14, 0.13), (0, -1.48, 2.15), pal="nose", bev=0.03)
    for s in p.sides():
        H.blk((0.22, 0.18, 0.4), (0.5, -0.82, 2.44), pal="P")
        H.blk((0.34, 0.5, 0.36), (0.6, -0.6, 2.14), rot=(0, -18, 0), pal="C", bev=0.05, bot=(1, 0.7))  # layered ruffs
        H.blk((0.3, 0.4, 0.3), (0.68, -0.5, 1.9), rot=(0, -30, 0), pal="C", bot=(0.5, 0.6))
    p.eyes("Head", 0.27, 2.47, -0.8, w=0.28, h=0.32, top=(0.85, 1), shift=(-0.03, 0))
    for s in p.sides():
        E = p.part("EarL" if s > 0 else "EarR", parent="Head", motion="twitch", pivot=(0.36, -0.25, 2.84))
        with p.at((0.36, -0.25, 2.8), (-6, 10, 0)):
            E.prism([(-0.3, 0), (0.3, 0), (0.04, 1.0)], 0.24, (0, 0, 0), pal="P", axis="y")
            E.prism([(-0.17, 0.08), (0.17, 0.08), (0.03, 0.62)], 0.06, (0, -0.13, 0), pal="inner", axis="y")
            p.glowp("Ear" + ("L" if s > 0 else "R"), A).spike((0.03, 0, 0.72), (0.045, 0, 1.18), 0.24, 0.2, pal="S")
    T_ = p.part("Tail", motion="wag", pivot=(0, 0.95, 0.5))
    T_.blk((0.66, 0.9, 0.66), (0, 1.25, 0.55), rot=(-28, 0, 0), pal="P", bev=0.12)
    T_.blk((0.92, 0.82, 1.06), (0, 1.62, 1.22), rot=(-12, 0, 0), pal="P", bev=0.15, top=(0.9, 0.9))
    T_.blk((0.78, 0.7, 0.62), (0, 1.66, 1.98), rot=(-4, 0, 0), pal="C", bev=0.12, top=(0.7, 0.7))
    tg = p.glowp("Tail", A)
    tg.spike((0, 1.66, 2.22), (0, 1.7, 2.92), 0.46, 0.4, pal="S")
    return p


RAINBOW = [(255, 120, 150), (255, 176, 90), (255, 228, 100), (130, 230, 150), (110, 196, 255), (186, 146, 255)]


@species
def SkyUnicorn():
    p = new_pet("SkyUnicorn", sky=(180, 220, 255), lav=(214, 192, 255), nostril=(140, 110, 130), gold=(255, 210, 60))
    L = p.part("Legs", motion="trot", pivot=(0, 0.1, 1.2))
    for s in p.sides():
        for y in (-0.72, 0.9):
            raised = (s > 0 and y < 0)
            with p.at((0.42, y, 1.2), (24 if raised else 0, 0, 0)):
                L.blk((0.38, 0.42, 1.0), (0, 0, -0.5), pal="P", bev=0.06)
                L.blk((0.44, 0.48, 0.24), (0, -0.02, -1.08), pal="gold", bev=0.05)
    B = p.part("Body", motion="breathe")
    B.blk((1.32, 2.3, 1.06), (0, 0.12, 1.66), pal="P", bev=0.16)
    B.blk((1.2, 0.5, 1.0), (0, -0.92, 1.74), pal="P", bev=0.13)
    sb = B.blk((1.4, 0.92, 0.08), (0, 0.24, 2.22), pal="S", bev=0.03)                               # saddle blanket
    for s in p.sides():
        B.blk((0.08, 0.88, 0.5), (0.7, 0.24, 1.98), pal="S", bev=0.0)
        B.blk((0.09, 0.9, 0.08), (0.71, 0.24, 1.72), pal="gold")
    H = p.part("Head", motion="nod", pivot=(0, -0.85, 2.1))
    H.blk((0.72, 0.72, 1.2), (0, -0.98, 2.62), rot=(22, 0, 0), pal="P", bev=0.1)                    # neck
    H.blk((0.92, 1.0, 0.86), (0, -1.36, 3.22), pal="P", bev=0.12)                                   # head core
    H.blk((0.78, 0.66, 0.52), (0, -1.98, 2.98), pal="P", bev=0.1)                                   # stepped snout
    H.blk((0.88, 0.16, 0.18), (0, -1.88, 3.56), pal="P", bev=0.04)                                  # brow
    F = p.face("Head")
    for s in p.sides():
        F.blk((0.1, 0.06, 0.1), (0.2, -2.32, 3.02), pal="nostril", flat=True)
        H.blk((0.2, 0.14, 0.34), (0.3, -1.14, 3.78), rot=(-12, 0, 0), pal="P", top=(0.4, 0.6))     # ears
    F.blk((0.3, 0.06, 0.06), (0, -2.32, 2.86), pal="mouth", flat=True)
    p.eyes("Head", 0.23, 3.3, -1.86, w=0.24, h=0.3)
    spiral_horn(p, H, (0, -1.6, 3.6), (28, 0, 0), 1.05, 0.17, pal="gold", n=4)
    M = p.part("Mane", parent="Head", motion="sway", pivot=(0, -1.0, 3.5))
    for i, (y, z, h) in enumerate(((-1.05, 3.6, 0.5), (-0.86, 3.22, 0.56), (-0.66, 2.82, 0.56), (-0.46, 2.42, 0.5))):
        M.blk((0.5, 0.36, h), (0, y + 0.22, z), rot=(22, 0, 0), pal=["S", "sky", "lav", "S"][i], bev=0.06)
        M.blk((0.62, 0.22, h * 0.7), (0, y + 0.4, z - 0.1), rot=(22, 0, 0), pal=["sky", "lav", "S", "sky"][i])
    M.blk((0.44, 0.2, 0.3), (0, -1.86, 3.62), pal="S", bev=0.05)                                    # forelock
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.3, 2.0))
    for i, (y, z, w) in enumerate(((1.42, 1.92, 0.46), (1.62, 1.52, 0.52), (1.72, 1.08, 0.48), (1.76, 0.68, 0.36))):
        T_.blk((w, 0.42, 0.46), (0, y, z), rot=(-15, 0, 0), pal=["S", "sky", "lav", "S"][i], bev=0.07)
    return p


@species
def RainbowPegasus():
    A = SPEC["RainbowPegasus"][5]
    p = new_pet("RainbowPegasus", gold=(255, 206, 70), r0=RAINBOW[0], r1=RAINBOW[1], r2=RAINBOW[2], r3=RAINBOW[3],
                r4=RAINBOW[4], r5=RAINBOW[5], nostril=(140, 110, 130))
    L = p.part("Legs", motion="tuck", pivot=(0, 0.1, 1.6))
    for s in p.sides():
        with p.at((0.46, -0.8, 1.7), (-70, 0, 0)):                                                 # front legs tucked
            L.blk((0.4, 0.44, 0.7), (0, 0, -0.35), pal="P")
            with p.at((0, 0, -0.66), (100, 0, 0)):
                L.blk((0.38, 0.42, 0.62), (0, 0, -0.3), pal="P")
                L.blk((0.46, 0.5, 0.26), (0, 0, -0.66), pal="gold")
        with p.at((0.46, 1.0, 1.4), (30, 0, 0)):                                                    # hind legs trail
            L.blk((0.42, 0.48, 1.0), (0, 0, -0.5), pal="P", bev=0.06)
            L.blk((0.48, 0.52, 0.28), (0, 0, -1.08), pal="gold")
    B = p.part("Body", motion="hover")
    with p.at((0, 0, 1.8), (-12, 0, 0)):
        B.blk((1.5, 2.5, 1.2), (0, 0.15, 0), pal="P", bev=0.17)
        B.blk((1.36, 0.6, 1.2), (0, -1.0, 0.12), pal="P", bev=0.15)
        bp = B.blk((1.3, 0.16, 0.86), (0, -1.33, 0.12), pal="gold", bev=0.05)                       # breastplate
        B.blk((0.9, 0.16, 0.3), (0, -1.42, -0.36), pal="gold")
        B.blk((1.44, 0.14, 0.12), (0, -1.36, 0.6), pal="S")
        B.prism(star_pts(5, 0.3, 0.13), 0.1, (0, -1.46, 0.16), pal="gold", axis="y")               # star medallion
        p.glowp("Body", A).blk((0.14, 0.08, 0.14), (0, -1.52, 0.16), rot=(0, 45, 0), pal="A")
        sb = B.blk((1.3, 0.9, 0.08), (0, 0.4, 0.62), pal="S", bev=0.03)
    H = p.part("Head", motion="nod", pivot=(0, -1.15, 2.4))
    H.blk((0.76, 0.76, 1.3), (0, -1.3, 2.95), rot=(18, 0, 0), pal="P")
    H.blk((0.96, 1.04, 0.9), (0, -1.66, 3.62), pal="P", bev=0.12)
    H.blk((0.8, 0.7, 0.54), (0, -2.3, 3.36), pal="P")
    H.blk((0.92, 0.16, 0.18), (0, -2.2, 3.98), pal="gold", bev=0.04)                               # armoured brow band
    for s in p.sides():
        p.face("Head").blk((0.1, 0.06, 0.1), (0.2, -2.66, 3.4), pal="nostril", flat=True)
        H.blk((0.2, 0.14, 0.36), (0.3, -1.44, 4.2), rot=(-12, 0, 0), pal="P", top=(0.4, 0.6))
        H.blk((0.14, 0.2, 0.36), (0.42, -2.12, 4.1), rot=(0, 14, 0), pal="gold", top=(0.4, 1))     # crown points
    p.eyes("Head", 0.24, 3.7, -2.18, w=0.25, h=0.3)
    H.blk((0.3, 0.2, 0.42), (0, -2.14, 4.18), pal="gold", top=(0.4, 1))
    spiral_horn(p, H, (0, -1.96, 4.05), (30, 0, 0), 1.0, 0.16, pal="gold", n=4)
    for i, (y, z) in enumerate(((-1.42, 4.06), (-1.2, 3.62), (-1.0, 3.18), (-0.82, 2.76))):
        H.blk((0.5, 0.4, 0.52), (0, y + 0.26, z), rot=(18, 0, 0), pal="r%d" % (i + 1))             # rainbow crest
    for s in p.sides():
        feather_wing(p, "WingL" if s > 0 else "WingR", (0.62, 0.1, 2.35), (0, -48, 26), arm=2.0, cov=0.66,
                     blades=[(1.36 + 0.22 * i, "r%d" % (i + (i > 2))) for i in range(5)], bw=0.44, step=0.36, splay=(2, 7),
                     glow=A, tips=False, edge=True, pal_cov="S")
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.35, 1.95))
    for i, (y, z) in enumerate(((1.5, 1.9), (1.82, 1.56), (2.06, 1.14))):
        T_.blk((0.52 - 0.04 * i, 0.5, 0.52), (0, y, z), rot=(-30, 0, 0), pal="r%d" % (i + 1), bev=0.07 if i < 2 else 0)
    return p



# ================================================================================================ Section 3

def zig(w, h):
    """jagged stepped tuft pointing out along +u (cheek tufts)"""
    return [(0, 0.22 * h), (0.84 * w, 0.12 * h), (0.52 * w, 0.02 * h), (w, -0.14 * h), (0.48 * w, -0.12 * h),
            (0.66 * w, -0.32 * h), (0, -0.2 * h)]


@species
def SparkWolf():
    A = SPEC["SparkWolf"][5]
    p = new_pet("SparkWolf", D=(34, 96, 204), nose=(30, 34, 60), gum=(110, 40, 74))
    L = p.part("Legs", motion="trot", pivot=(0, 0.05, 0.9))
    for s in p.sides():
        L.blk((0.4, 0.46, 0.86), (0.5, -0.72, 0.5), pal="P", bev=0.06)
        L.blk((0.46, 0.6, 0.2), (0.5, -0.8, 0.1), pal="S")
        L.blk((0.5, 0.74, 0.62), (0.52, 0.82, 0.95), rot=(-12, 0, 0), pal="P", bev=0.08)
        L.blk((0.36, 0.42, 0.7), (0.52, 0.94, 0.42), pal="P")
        L.blk((0.44, 0.58, 0.2), (0.52, 0.84, 0.1), pal="S")
    B = p.part("Body", motion="breathe")
    with p.at((0, 0.15, 1.28), (5, 0, 0)):
        B.blk((1.3, 2.0, 0.84), (0, 0, 0), pal="P", bev=0.14)
        B.blk((0.86, 1.5, 0.12), (0, 0.0, -0.44), pal="S")                                       # ice underbelly
        r = B.blk((0.44, 1.7, 0.12), (0, 0.05, 0.46), pal="D")                                     # back ridge
    B.blk((1.46, 0.86, 1.04), (0, -0.78, 1.24), pal="P", bev=0.15)                                 # lowered shoulders
    B.blk((1.1, 0.3, 0.72), (0, -1.2, 1.18), pal="S", bev=0.05, bot=(0.5, 1))                       # ice ruff
    BG = p.glowp("Body", A)
    for s in p.sides():
        BG.prism(bolt_pts(0.44, 0.64), 0.06, (0.68, 0.72, 1.28), pal="A", axis="x")                # hip bolt plates
    H = p.part("Head", motion="nod", pivot=(0, -1.0, 1.6))
    H.blk((1.1, 0.96, 0.86), (0, -1.45, 1.84), pal="P", bev=0.12)
    H.blk((0.64, 0.78, 0.3), (0, -2.14, 1.74), pal="P", bev=0.04, front=(0.75, 0.8, -0.02))       # upper snout
    for s in p.sides():
        H.blk((0.5, 0.24, 0.18), (0.27, -1.96, 2.16), rot=(0, -20, 0), pal="D", bev=0.03)          # angled brow
        H.prism([(-0.2, 0), (0.2, 0), (0.06, 0.55)], 0.2, (0.33, -1.25, 2.2), rot=(-8, 0, -8), pal="P",
                axis="y")                                                                          # pointed ears
        H.prism([(-0.11, 0.05), (0.11, 0.05), (0.04, 0.36)], 0.05, (0.33, -1.37, 2.2), rot=(-8, 0, -8),
                pal="S", axis="y")
        H.prism(zig(0.62, 1.1), 0.5, (0.5, -1.5, 1.68), pal="S", axis="y")                         # bolt cheek tufts
    p.eyes("Head", 0.34, 2.0, -1.92, w=0.24, h=0.2, top=(0.7, 1), shift=(-0.03, 0), glow=A)
    Fc = p.face("Head")
    Fc.blk((0.22, 0.14, 0.14), (0, -2.52, 1.84), pal="nose", bev=0.03)
    Fc.blk((0.5, 0.56, 0.18), (0, -2.05, 1.52), pal="gum", flat=True)                              # mouth
    p.teeth(Fc, -0.27, 0.27, 4, -2.38, 1.6, 0.18)
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.62, 1.56))
    with p.at((0, -1.62, 1.56), (12, 0, 0)):
        J.blk((0.58, 0.86, 0.2), (0, -0.48, -0.08), pal="P", front=(0.8, 1))
        p.teeth(p.face("Jaw"), -0.2, 0.2, 3, -0.82, 0.02, 0.14, down=False)
    T_ = p.part("Tail", motion="wag", pivot=(0, 1.1, 1.45))
    with p.at((0, 1.1, 1.45), (28, 0, 0)):
        T_.blk((0.52, 1.0, 0.5), (0, 0.45, 0), pal="P", bev=0.1)
        T_.blk((0.44, 0.6, 0.42), (0, 1.1, 0.02), pal="S", top=(0.7, 0.8))
        TG = p.glowp("Tail", A)
        for s in p.sides():
            TG.prism(bolt_pts(0.3, 0.42), 0.05, (0.27, 0.45, 0), pal="A", axis="x")
    return p


@species
def ThunderOwl():
    A = SPEC["ThunderOwl"][5]
    p = new_pet("ThunderOwl", gold=(255, 200, 60), P2=(74, 100, 182), talon=(230, 170, 50))
    B = p.part("Body", motion="hover")
    b = B.blk((1.8, 1.5, 1.6), (0, 0.05, 1.2), pal="P", bev=0.18, top=(0.92, 0.9), bot=(0.8, 0.8))
    for w, z, t in ((1.24, 1.62, 0.8), (0.96, 1.22, 0.7), (0.62, 0.86, 0.4)):                      # carved shield
        B.blk((w, 0.14, 0.38), (0, -0.74, z), pal="gold", bev=0.04, bot=(t, 1))
    p.glowp("Body", A).blk((0.2, 0.08, 0.2), (0, -0.83, 1.64), rot=(0, 45, 0), pal="A")
    for s in p.sides():
        B.blk((0.32, 0.42, 0.34), (0.4, -0.2, 0.24), pal="talon")
        B.blk((0.3, 0.2, 0.12), (0.4, -0.48, 0.08), pal="talon", front=(0.6, 0.6))
    H = p.part("Head", motion="nod", pivot=(0, 0, 1.98))
    H.blk((1.96, 1.5, 1.2), (0, -0.02, 2.58), pal="P", bev=0.15)
    H.blk((1.62, 0.12, 0.9), (0, -0.78, 2.52), pal="P2", bev=0.03)                                 # facial disc
    p.eyes("Head", 0.4, 2.58, -0.84, w=0.4, h=0.38, glow=A)
    for s in p.sides():                                                                             # gold spectacles
        H.blk((0.7, 0.16, 0.18), (0.4, -0.92, 2.88), rot=(0, -16, 0), pal="gold", bev=0.03)
        H.blk((0.56, 0.14, 0.1), (0.4, -0.9, 2.32), pal="gold")
        H.blk((0.1, 0.14, 0.52), (0.72, -0.9, 2.6), pal="gold")
        H.prism(bolt_pts(0.6, -1.15), 0.24, (0.68, 0.0, 3.55), rot=(0, 16, 0), pal="P", axis="y")  # bolt ear tufts
        p.glowp("Head", A).prism(bolt_pts(0.32, -0.7), 0.05, (0.68, -0.14, 3.55), rot=(0, 16, 0), pal="A",
                                  axis="y")
    H.blk((0.28, 0.34, 0.46), (0, -0.98, 2.34), pal="gold", bot=(0.3, 0.5))                       # hooked beak
    for s in p.sides():
        feather_wing(p, "WingL" if s > 0 else "WingR", (0.86, 0.2, 1.95), (0, -12, 34), arm=1.2, cov=0.6,
                     blades=[(0.95 + 0.15 * i, "P") for i in range(4)], bw=0.4, step=0.3, splay=(8, 8),
                     glow=A, pal_arm="P2", pal_cov="P2")
    T_ = p.part("Tail", motion="fan", pivot=(0, 0.7, 0.62))
    TG = p.glowp("Tail", A)
    for yaw in (-26, 0, 26):
        with p.at((0, 0.66, 0.62), (0, 0, yaw)):
            blade(p, T_, 1.0, 0.32, 0.12, (0, 0, 0), (62, 0, 0), pal="P", tip=TG, tpal="A")
    return p


@species
def LightningGriffin():
    A = (200, 244, 255)  # crackling white-cyan neon (PetsConfig Accent is white)
    p = new_pet("LightningGriffin", head=(232, 240, 255), gold=(255, 205, 60), sky=(140, 205, 255),
                claw=(240, 240, 232), D=(40, 100, 210))
    L = p.part("Legs", motion="trot", pivot=(0, 0.1, 1.0))
    for s in p.sides():
        L.blk((0.32, 0.36, 0.9), (0.44, -0.8, 0.55), pal="gold")                                   # eagle forelegs
        L.blk((0.46, 0.5, 0.16), (0.44, -0.88, 0.08), pal="gold")
        for dx in (-0.13, 0.0, 0.13):
            L.blk((0.08, 0.24, 0.08), (0.44 + dx, -1.18, 0.05), pal="claw", front=(0.5, 0.5))
        L.blk((0.54, 0.8, 0.72), (0.52, 0.9, 1.0), rot=(-10, 0, 0), pal="P", bev=0.1)              # lion haunch
        L.blk((0.4, 0.46, 0.72), (0.52, 1.0, 0.42), pal="P")
        L.blk((0.52, 0.64, 0.22), (0.52, 0.9, 0.11), pal="P", bev=0.05)
        for dx in (-0.14, 0.0, 0.14):
            L.blk((0.09, 0.14, 0.08), (0.52 + dx, 0.53, 0.06), pal="claw")
    B = p.part("Body", motion="breathe")
    with p.at((0, 0.15, 1.45), (-8, 0, 0)):
        b = B.blk((1.36, 2.2, 0.96), (0, 0, 0), pal="P", bev=0.15)
    B.blk((1.3, 0.62, 1.12), (0, -1.0, 1.7), pal="head", bev=0.14)                                  # eagle chest
    B.blk((0.92, 0.14, 0.62), (0, -1.34, 1.7), pal="gold", bev=0.04, bot=(0.55, 1))                 # gold chest crest
    p.glowp("Body", A).blk((0.18, 0.08, 0.18), (0, -1.43, 1.78), rot=(0, 45, 0), pal="A")
    H = p.part("Head", motion="nod", pivot=(0, -1.1, 2.25))
    H.blk((0.98, 1.0, 0.92), (0, -1.45, 2.66), pal="head", bev=0.12)
    for s in p.sides():
        H.blk((0.48, 0.22, 0.16), (0.24, -1.98, 2.92), rot=(0, -22, 0), pal="P", bev=0.03)        # fierce brow
    H.blk((0.42, 0.66, 0.34), (0, -2.14, 2.56), pal="gold", front=(0.4, 0.6, -0.08))               # hooked beak
    H.blk((0.16, 0.16, 0.26), (0, -2.44, 2.4), pal="gold", bot=(0.4, 0.4))
    p.eyes("Head", 0.26, 2.76, -1.96, w=0.22, h=0.22, top=(0.7, 1), shift=(-0.03, 0), glow=A)
    for dx, ln, rx in ((0, 1.0, 132), (0.2, 0.8, 142), (-0.2, 0.8, 142)):
        blade(p, H, ln, 0.22, 0.14, (dx, -1.2, 3.02), (rx, 0, 0), pal="P")                          # feathered crest
    for s in p.sides():
        feather_wing(p, "WingL" if s > 0 else "WingR", (0.62, -0.35, 2.0), (0, -66, 30), arm=1.7, cov=0.62,
                     blades=[(1.15 + 0.2 * i, "sky") for i in range(5)], bw=0.4, step=0.32, splay=(4, 8),
                     glow=A, edge=True, pal_arm="gold", pal_cov="P")
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.25, 1.55))
    with p.at((0, 1.25, 1.55), (-40, 0, 0)):                                                     # lion tail: droop, curl up
        T_.blk((0.26, 0.9, 0.26), (0, 0.42, 0), pal="P")
        with p.at((0, 0.85, 0), (62, 0, 0)):
            T_.blk((0.24, 0.8, 0.24), (0, 0.38, 0), pal="P")
            T_.blk((0.5, 0.5, 0.5), (0, 0.9, 0), pal="D", bev=0.08)                                # tuft
            for dx, up in ((0.0, 0.5), (0.2, 0.3), (-0.2, 0.3)):
                T_.spike((dx * 0.6, 1.05, 0.1), (dx * 1.6, 1.25 + up * 0.4, 0.2 + up), 0.22, pal="D")
            p.glowp("Tail", A).prism(bolt_pts(0.36, -0.6), 0.08, (0, 0.9, 0.55), rot=(0, 0, 90), pal="A", axis="y")
    return p


@species
def StormDragon():
    A = SPEC["StormDragon"][5]
    p = new_pet("StormDragon", P2=(36, 176, 204), slate=(62, 72, 92), claw=(240, 242, 236), gum=(90, 30, 60))
    B = p.part("Body", motion="breathe")
    for s in p.sides():                                                                             # hind legs
        B.blk((0.72, 1.0, 1.0), (0.82, 0.5, 1.12), rot=(-15, 0, 0), pal="P", bev=0.12)
        B.blk((0.46, 0.5, 0.8), (0.86, 0.72, 0.48), pal="P2")
        B.blk((0.62, 0.92, 0.22), (0.86, 0.4, 0.11), pal="slate", front=(0.8, 1))
        for dx in (-0.18, 0.0, 0.18):
            B.spike((0.86 + dx, -0.02, 0.08), (0.86 + dx, -0.3, 0.04), 0.12, pal="claw")
        with p.at((0.9, -0.92, 2.25), (40, 0, 0)):                                                 # little arms
            B.blk((0.36, 0.36, 0.72), (0, 0, -0.3), pal="P2")
            B.blk((0.4, 0.3, 0.24), (0, -0.05, -0.72), pal="slate")
    B.blk((1.72, 1.6, 1.2), (0, 0.5, 1.5), pal="P", bev=0.16)                                       # hips / belly
    with p.at((0, -0.35, 2.55), (-14, 0, 0)):
        B.blk((2.0, 1.56, 1.62), (0, 0, 0), pal="P", bev=0.18)                                      # broad chest
        for i, (w, z) in enumerate(((1.5, 0.45), (1.3, 0.05), (1.1, -0.35), (0.86, -0.72))):
            B.blk((w, 0.14, 0.34), (0, -0.82 - 0.01 * i, z), pal="slate", bev=0.04)                 # dark slate belly plates
        for s in p.sides():
            pd = B.blk((0.86, 1.06, 0.46), (0.86, 0.0, 0.82), rot=(0, -14, 0), pal="slate", bev=0.08)  # pauldrons
            B.blk((0.08, 1.0, 0.1), (1.28, 0.0, 0.62), rot=(0, -14, 0), pal="P")
    BG = p.glowp("Body", A)
    for y, z, h in ((-0.1, 3.32, 0.5), (0.35, 3.08, 0.5), (0.75, 2.2, 0.42), (1.1, 2.12, 0.36)):
        BG.spike((0, y, z - 0.1), (0, y + 0.22, z + h), 0.24, 0.34, pal="A")                       # lightning spines
    H = p.part("Head", motion="nod", pivot=(0, -0.75, 3.3))
    H.blk((0.84, 0.84, 1.2), (0, -1.02, 3.62), rot=(38, 0, 0), pal="P", bev=0.1)                   # long neck
    with p.at((0, -0.32, 0.26)):                                                                    # head pushed forward / up (wyrm)
        H.blk((0.92, 0.9, 1.0), (0, -0.95, 3.55), rot=(25, 0, 0), pal="P", bev=0.1)                    # neck
        H.blk((1.24, 1.3, 0.92), (0, -1.3, 4.16), pal="P", bev=0.14)
        H.blk((0.92, 0.96, 0.44), (0, -2.2, 4.02), pal="P", bev=0.06, front=(0.85, 0.85))              # upper snout
        for s in p.sides():
            H.blk((0.6, 0.3, 0.22), (0.33, -1.96, 4.5), rot=(0, -20, 0), pal="S", bev=0.04)            # brow plates
            H.blk((0.12, 0.08, 0.1), (0.24, -2.68, 4.12), pal="slate")
        Fc = p.face("Head")
        Fc.blk((0.74, 0.6, 0.2), (0, -2.1, 3.72), pal="gum", flat=True)
        p.teeth(Fc, -0.4, 0.4, 5, -2.6, 3.82, 0.2)
        p.eyes("Head", 0.36, 4.3, -1.96, w=0.3, h=0.22, top=(0.7, 1), shift=(-0.04, 0), glow=A)
        HG = p.glowp("Head", A)
        horn = [(0, 0), (0.28, 0), (0.62, 0.34), (0.48, 0.38), (0.98, 0.78), (0.74, 0.76), (1.36, 1.24),
                (0.42, 0.6), (0.08, 0.32)]
        for s in p.sides():
            HG.prism(horn, 0.18, (0.48, -1.2, 4.5), rot=(0, 10, 0), pal="A", axis="x")                # swept bolt horns
        HG.ring(0.4, 0.52, 0.08, (0, -1.1, 5.25), pal="A", sides=10)                                    # floating crown
        for i in range(5):
            a = math.radians(90 + 72 * i)
            HG.spike((0.46 * math.cos(a), -1.1 + 0.46 * math.sin(a), 5.25), (0.5 * math.cos(a), -1.1 + 0.5 * math.sin(a),
                     5.75), 0.16, pal="A")
        J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.55, 3.86))
        with p.at((0, -1.55, 3.86), (14, 0, 0)):
            J.blk((0.86, 1.1, 0.26), (0, -0.56, -0.1), pal="P", front=(0.85, 1))
            J.blk((0.7, 0.9, 0.08), (0, -0.52, -0.25), pal="S")
            p.teeth(p.face("Jaw"), -0.32, 0.32, 4, -1.0, 0.03, 0.16, down=False)
    for s in p.sides():
        dragon_wing(p, "WingL" if s > 0 else "WingR", (0.82, 0.0, 3.15), (0, -36, 24), arm=1.5,
                    fingers=((4, 1.8), (28, 1.95), (52, 1.85), (76, 1.6)), drop=1.4, mem=("P", "P2"), bone="S",
                    glow=A)
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.2, 1.35))
    TG = p.glowp("Tail", A)
    with p.at((0, 1.2, 1.35), (-14, 0, 0)):
        T_.blk((0.86, 1.2, 0.74), (0, 0.5, 0), pal="P", bev=0.12)
        TG.spike((0, 0.5, 0.3), (0, 0.72, 0.72), 0.22, 0.3, pal="A")
        with p.at((0, 1.05, 0), (24, 0, 0)):
            T_.blk((0.62, 1.1, 0.52), (0, 0.5, 0), pal="P")
            TG.spike((0, 0.5, 0.22), (0, 0.68, 0.6), 0.2, 0.26, pal="A")
            with p.at((0, 1.0, 0), (24, 0, 0)):
                T_.blk((0.44, 0.9, 0.38), (0, 0.4, 0), pal="P2")
                T_.spike((0, 0.72, 0), (0, 1.75, 0.18), 0.5, 0.26, pal="S")                                  # spear tip
    return p



# ================================================================================================ Section 4

@species
def OrbitDrone():
    Sc = SPEC["OrbitDrone"][4]
    p = new_pet("OrbitDrone", panel=(214, 222, 240), eyepx=(24, 40, 70))
    B = p.part("Body", motion="hover")
    B.cyl(0.95, 1.5, (0, 0, 1.75), pal="P", sides=8, bev=0.07, start=22.5)                         # octagonal core
    B.cyl(0.9, 0.46, (0, 0, 0.78), pal="A", sides=8, r2=0.55, start=22.5)                          # lower hull
    tp = B.blk((1.16, 1.16, 0.16), (0, 0, 2.56), pal="panel", bev=0.04)                            # stud top plate
    for s in p.sides():
        B.blk((0.12, 0.8, 1.0), (0.9, 0.0, 1.75), pal="panel", bev=0.03)                            # armour side panels
    B.blk((1.36, 0.16, 0.5), (0, -0.92, 1.86), pal="A", bev=0.04)                                   # visor frame
    BG = p.glowp("Body", Sc)
    BG.blk((1.16, 0.08, 0.32), (0, -1.0, 1.86), pal="S")                                            # glowing visor bar
    BG.cyl(0.32, 0.14, (0, 0, 0.5), pal="S", sides=8)                                               # under-jet
    BG.blk((0.2, 0.2, 0.2), (0, 0, 3.32), rot=(45, 35, 0), pal="S")                                 # antenna beacon
    B.blk((0.08, 0.08, 0.62), (0, 0, 2.94), pal="A")                                                # antenna mast
    F = p.face("Body")
    for s in p.sides():
        F.blk((0.2, 0.06, 0.2), (0.26, -1.05, 1.86), pal="eyepx", flat=True)                        # pixel eyes
        F.blk((0.07, 0.06, 0.07), (0.32, -1.07, 1.92), pal="shine", flat=True)
    R_ = p.part("Ring", motion="spin", pivot=(0, 0, 1.45))
    R_.ring(1.28, 1.42, 0.16, (0, 0, 1.45), rot=(14, -8, 0), pal="A", sides=16)
    p.glowp("Ring", Sc).ring(1.42, 1.52, 0.08, (0, 0, 1.45), rot=(14, -8, 0), pal="S", sides=16)
    for s in p.sides():
        nm = "ThrusterL" if s > 0 else "ThrusterR"
        T_ = p.part(nm, motion="swivel", pivot=(0.9, 0, 2.05))
        T_.blk((0.9, 0.18, 0.18), (1.3, 0, 2.05), pal="A")                                          # arm
        T_.cyl(0.3, 0.78, (1.8, 0, 2.0), pal="P", sides=8, bev=0.04, start=22.5)                     # pod
        T_.cyl(0.24, 0.2, (1.8, 0, 1.52), pal="A", sides=8, r2=0.3)
        p.glowp(nm, Sc).cyl(0.18, 0.1, (1.8, 0, 1.38), pal="S", sides=8)
    return p


@species
def StarHamster():
    A = SPEC["StarHamster"][5]
    p = new_pet("StarHamster", suit=(236, 240, 250), stripe=(90, 150, 230), titan=(70, 80, 104), pink=(255, 150, 170),
                inner=(255, 170, 180))
    B = p.part("Body", motion="hover")
    b = B.blk((1.7, 1.4, 1.2), (0, 0.05, 0.78), pal="suit", bev=0.2, bot=(0.86, 0.86))
    B.blk((1.0, 0.1, 0.7), (0, -0.67, 0.74), pal="S", bev=0.03)                                     # cream belly window
    B.blk((1.74, 1.44, 0.14), (0, 0.05, 0.5), pal="stripe")                                         # suit stripe
    for s in p.sides():
        B.blk((0.5, 0.66, 0.26), (0.48, -0.12, 0.13), pal="P", bev=0.06)                             # feet
        B.blk((0.36, 0.4, 0.62), (0.96, -0.15, 0.92), rot=(0, -18, 0), pal="suit", bev=0.06)         # arms
        B.blk((0.34, 0.36, 0.26), (1.06, -0.2, 0.56), pal="P", bev=0.05)
    B.blk((1.62, 1.3, 0.22), (0, 0.05, 1.46), pal="stripe", bev=0.05)                               # stepped collar
    B.blk((1.42, 1.14, 0.2), (0, 0.05, 1.66), pal="suit", bev=0.05)
    H = p.part("Head", motion="nod", pivot=(0, 0.05, 1.7))
    H.blk((1.82, 1.5, 1.34), (0, 0.0, 2.4), pal="P", bev=0.2)
    for s in p.sides():
        H.blk((0.58, 0.86, 0.66), (0.84, -0.24, 2.0), pal="S", bev=0.16)                            # puffed cheeks
        H.cyl(0.3, 0.18, (0.6, 0.05, 3.12), rot=(90, 0, 0), pal="P", sides=8, start=22.5)         # round ears
        H.cyl(0.18, 0.06, (0.6, -0.06, 3.12), rot=(90, 0, 0), pal="inner", sides=8, start=22.5, bottom=False)
    H.blk((0.66, 0.24, 0.4), (0, -0.82, 2.02), pal="S", bev=0.07)                                   # muzzle
    F = p.face("Head")
    F.blk((0.2, 0.1, 0.12), (0, -0.96, 2.16), pal="pink", bev=0.0)
    F.blk((0.2, 0.06, 0.16), (0, -0.95, 1.85), pal="tooth", flat=True)
    p.eyes("Head", 0.36, 2.5, -0.76, w=0.24, h=0.3)
    R_ = p.part("Ring", parent="Head", motion="spin", pivot=(0, 0.05, 1.7))
    R_.ring(0.98, 1.08, 0.1, (0, -0.86, 2.3), rot=(90, 0, 0), pal="titan", sides=8, a0=22.5)        # open holo rim
    p.glowp("Ring", A).ring(1.08, 1.15, 0.06, (0, -0.86, 2.3), rot=(90, 0, 0), pal="A", sides=8, a0=22.5)
    J = p.part("Jetpack", motion="thrust", pivot=(0, 0.75, 1.1))
    j = J.blk((1.12, 0.6, 1.04), (0, 1.0, 1.12), pal="suit", bev=0.1)
    J.blk((1.16, 0.64, 0.14), (0, 1.0, 1.32), pal="stripe")
    JG = p.glowp("Jetpack", A)
    JG2 = p.glowp("Jetpack", (255, 220, 90), "2")
    for s in p.sides():
        J.cyl(0.2, 0.36, (0.3, 1.05, 0.46), pal="titan", sides=8, r2=0.16)
        JG.cyl(0.13, 0.36, (0.3, 1.05, 0.14), pal="A", sides=8, r2=0.02)
    for i, (y, z, r) in enumerate(((1.62, 0.5, 0.2), (2.0, 0.85, 0.15), (2.3, 0.4, 0.11))):
        JG2.prism(star_pts(5, r, r * 0.45), 0.08, (0.0, y, z), rot=(0, 0, 90), pal="A", axis="y")  # star trail
    return p


@species
def MechaDog():
    A = SPEC["MechaDog"][5]
    p = new_pet("MechaDog", titan=(70, 80, 104), chrome=(186, 196, 214), grille=(30, 40, 70))
    L = p.part("Legs", motion="trot", pivot=(0, 0.1, 1.15))
    for s in p.sides():
        for y in (-0.86, 1.0):
            L.blk((0.66, 0.74, 0.66), (0.8, y, 1.0), pal="P", bev=0.09)                             # armoured thigh
            L.blk((0.1, 0.1, 0.7), (0.8, y - 0.24, 0.55), pal="chrome")                              # hydraulic piston
            L.blk((0.17, 0.17, 0.36), (0.8, y - 0.24, 0.72), pal="titan")
            L.blk((0.44, 0.44, 0.62), (0.8, y + 0.06, 0.48), pal="S")                                 # cobalt shin
            L.blk((0.66, 0.84, 0.26), (0.8, y - 0.06, 0.13), pal="S", bev=0.05, front=(0.9, 0.8))   # foot
    B = p.part("Body", motion="breathe")
    b = B.blk((1.96, 2.7, 1.1), (0, 0.1, 1.7), pal="P", bev=0.16)
    B.blk((1.76, 2.5, 0.36), (0, 0.1, 1.06), pal="S", bev=0.06)                                     # cobalt frame
    for s in p.sides():
        B.blk((0.08, 1.8, 0.26), (0.99, 0.2, 1.64), pal="S")                                        # side stripe
    dp = B.blk((1.0, 1.0, 0.12), (0, 0.6, 2.2), pal="S", bev=0.03)
    BG = p.glowp("Body", A)
    for s in p.sides():                                                                              # twin dorsal vents
        B.blk((0.42, 0.6, 0.36), (0.46, -0.4, 2.36), pal="titan", bev=0.04, back=(1, 0.7))
        BG.blk((0.28, 0.08, 0.22), (0.46, -0.11, 2.34), pal="A")
    B.blk((1.5, 0.3, 0.86), (0, -1.3, 1.64), pal="S", bev=0.06)                                    # chest plate
    BG.blk((0.32, 0.1, 0.32), (0, -1.46, 1.66), rot=(0, 45, 0), pal="A")                           # core
    H = p.part("Head", motion="nod", pivot=(0, -1.2, 2.1))
    H.blk((1.56, 1.3, 1.02), (0, -1.6, 2.62), pal="P", bev=0.14)
    H.blk((1.0, 0.66, 0.54), (0, -2.4, 2.36), pal="S", bev=0.06, front=(0.9, 0.9))                 # snout
    H.blk((1.5, 0.32, 0.22), (0, -2.26, 2.98), pal="titan", bev=0.04, back=(1, 0.7))               # heavy visor brow
    p.eyes("Head", 0.42, 2.74, -2.24, w=0.5, h=0.26, top=(0.8, 1), shift=(-0.05, 0), glow=A, pupil=False,
           shine=0.26)
    F = p.face("Head")
    for z in (2.24, 2.36):
        F.blk((0.5, 0.06, 0.05), (0, -2.71, z), pal="grille", flat=True)
    F.blk((0.24, 0.12, 0.14), (0, -2.71, 2.5), pal="grille")
    for s in p.sides():
        E = p.part("EarL" if s > 0 else "EarR", parent="Head", motion="radar", pivot=(0.58, -1.4, 3.1))
        with p.at((0.58, -1.4, 3.1), (0, 14, 0)):
            E.prism([(0.46, 0), (-0.3, 0), (-0.24, 0.82)], 0.16, (0, 0, 0), pal="S", axis="x")      # radar fin
            p.glowp("Ear" + ("L" if s > 0 else "R"), A).blk((0.16, 0.08, 0.5), (0, -0.2, 0.36), rot=(-20, 0, 0),
                                                              pal="A")
    T_ = p.part("Tail", motion="wag", pivot=(0, 1.42, 1.9))
    with p.at((0, 1.42, 1.9), (40, 0, 0)):
        for i in range(3):
            T_.blk((0.3 - 0.04 * i, 0.34, 0.3 - 0.04 * i), (0, 0.18 + 0.36 * i, 0), pal="titan" if i % 2 else "S")
        p.glowp("Tail", A).prism([(-0.13, 0), (0.13, 0), (0.08, 1.2), (0, 1.38), (-0.08, 1.2)], 0.08,
                                 (0, 1.0, 0), rot=(-90, 0, 0), pal="A", axis="y")                  # laser blade
    return p


@species
def AstroCat():
    A = SPEC["AstroCat"][5]
    p = new_pet("AstroCat", fur=(118, 106, 178), gold=(255, 206, 80), boot=(236, 238, 250), pink=(255, 150, 190),
                inner=(255, 170, 200))
    B = p.part("Body", motion="hover")
    b = B.blk((1.6, 1.3, 1.7), (0, 0.05, 1.95), pal="P", bev=0.16, top=(0.9, 0.9), bot=(0.86, 0.9))
    B.blk((1.12, 0.12, 1.0), (0, -0.63, 2.1), pal="S", bev=0.04)                                    # white chest plate
    for x, z, r in ((-0.26, 2.36, 0.14), (0.24, 2.18, 0.11), (-0.06, 1.86, 0.1)):
        B.prism(star_pts(5, r, r * 0.45), 0.06, (x, -0.7, z), pal="gold", axis="y")                 # star pattern
    B.blk((1.66, 1.36, 0.14), (0, 0.05, 1.3), pal="gold")                                           # gold belt
    B.blk((1.18, 0.14, 0.08), (0, -0.66, 2.62), pal="gold")                                         # plate trim
    for s in p.sides():
        B.blk((0.46, 0.5, 0.9), (0.42, 0.0, 0.62), pal="P", bev=0.06)                               # floating legs
        B.blk((0.52, 0.66, 0.36), (0.42, -0.08, 0.18), pal="boot", bev=0.07)
        B.blk((0.36, 0.4, 0.84), (0.98, 0.0, 2.1), rot=(0, -16, 0), pal="P", bev=0.06)              # arms
        B.blk((0.4, 0.44, 0.28), (1.06, -0.02, 1.62), pal="boot", bev=0.06)
    B.blk((1.3, 1.1, 0.2), (0, 0.05, 2.86), pal="gold", bev=0.05)                                   # collar
    H = p.part("Head", motion="nod", pivot=(0, 0.05, 2.9))
    H.blk((1.84, 1.42, 1.32), (0, -0.05, 3.62), pal="fur", bev=0.18)
    H.blk((0.84, 0.26, 0.44), (0, -0.82, 3.2), pal="S", bev=0.06)                                   # white muzzle
    for s in p.sides():
        H.blk((0.4, 0.5, 0.36), (0.88, -0.25, 3.26), rot=(0, -20, 0), pal="fur", bot=(0.6, 1))     # cheek tufts
        H.blk((0.5, 0.2, 0.18), (0.42, -0.84, 4.02), rot=(0, -12, 0), pal="P", bev=0.03)          # brow
        with p.at((0.56, -0.05, 4.18), (-4, 8, 0)):
            H.prism([(-0.34, 0), (0.34, 0), (0.08, 0.86)], 0.26, (0, 0, 0), pal="fur", axis="y")    # pointed ears
            H.prism([(-0.2, 0.06), (0.2, 0.06), (0.06, 0.5)], 0.06, (0, -0.15, 0), pal="inner", axis="y")
            p.glowp("Head", A).spike((0.06, 0, 0.58), (0.085, 0, 1.02), 0.22, 0.2, pal="A")
    p.eyes("Head", 0.42, 3.68, -0.77, w=0.44, h=0.36, top=(0.85, 1), shift=(0.02, 0), glow=A, pupil=True)
    F = p.face("Head")
    F.blk((0.2, 0.1, 0.12), (0, -0.98, 3.36), pal="pink")
    for s in p.sides():
        F.blk((0.16, 0.06, 0.06), (0.09, -0.96, 3.12), pal="mouth", flat=True)
        for dz in (0.06, -0.08):
            F.blk((0.5, 0.04, 0.04), (0.72, -0.82, 3.2 + dz), rot=(0, 8 * (1 if dz > 0 else -1), 0), pal="white",
                  flat=True)                                                                         # whiskers
    R_ = p.part("Ring", parent="Head", motion="orbit", pivot=(0, -0.1, 4.2))
    R_.ring(1.3, 1.4, 0.08, (0, -0.1, 4.2), rot=(-18, 0, 0), pal="gold", sides=14)                 # energy helm ring
    p.glowp("Ring", A).ring(1.4, 1.56, 0.05, (0, -0.1, 4.2), rot=(-18, 0, 0), pal="A", sides=14)
    for s in p.sides():
        nm = "WingL" if s > 0 else "WingR"
        W = p.part(nm, motion="hover_fin", pivot=(0.8, 0.6, 2.5))
        with p.at((1.15, 0.78, 2.4), (0, -12, 20)):
            W.prism([(-0.1, -0.5), (0.3, -0.7), (1.5, 0.6), (1.2, 1.0), (0.0, 0.5)], 0.14, (0, 0, 0), pal="P",
                    axis="y")                                                                        # holo fin frame
            p.glowp(nm, A).prism([(0.12, -0.32), (0.32, -0.44), (1.2, 0.56), (1.02, 0.76), (0.12, 0.36)], 0.08,
                                 (0, -0.06, 0), pal="A", axis="y")
            W.cyl(0.22, 0.4, (0.1, 0.1, -0.62), pal="gold", sides=8, r2=0.14)                        # thruster
    T_ = p.part("Tail", motion="swish", pivot=(0, 0.7, 1.4))
    with p.at((0, 0.7, 1.4), (20, 0, 0)):
        T_.blk((0.32, 0.9, 0.32), (0, 0.4, 0), pal="P")
        with p.at((0, 0.85, 0), (40, 0, 0)):
            T_.blk((0.3, 0.8, 0.3), (0, 0.36, 0), pal="P")
            with p.at((0, 0.75, 0), (40, 0, 0)):
                T_.blk((0.28, 0.7, 0.28), (0, 0.32, 0), pal="fur")
                p.glowp("Tail", A).blk((0.34, 0.34, 0.34), (0, 0.78, 0), rot=(45, 0, 45), pal="A")
    return p



# ================================================================================================ Section 5

@species
def AlienJelly():
    Sc = SPEC["AlienJelly"][4]
    P = SPEC["AlienJelly"][3]
    p = new_pet("AlienJelly", L2=(186, 255, 140), D=(70, 170, 40), spot=(244, 252, 236))
    B = p.part("Body", motion="pulse")
    BG = p.glowp("Body", P)
    BG.cyl(1.42, 0.22, (0, 0, 2.2), pal="P", sides=8, r2=1.36, start=22.5)                          # glowing dome rim
    B.cyl(1.32, 0.3, (0, 0, 2.46), pal="L2", sides=8, r2=1.26, start=22.5)                         # stepped tiers
    B.cyl(1.22, 0.62, (0, 0, 2.92), pal="P", sides=8, r2=1.08, start=22.5, bev=0.05)
    B.cyl(1.0, 0.42, (0, 0, 3.44), pal="P", sides=8, r2=0.74, start=22.5, bev=0.04)
    top = B.blk((0.9, 0.9, 0.2), (0, 0, 3.72), rot=(0, 0, 0), pal="L2", bev=0.05)
    for a, z, sz in ((45, 3.0, 0.22), (135, 2.82, 0.26), (180, 3.04, 0.2), (225, 2.86, 0.22), (315, 2.8, 0.2)):
        ap = 0.924 * (1.22 - (z - 2.61) / 0.62 * 0.14) + 0.01                                       # mid-tier face apothem
        with p.at((0, 0, z), (0, 0, a)):
            B.blk((sz, 0.06, sz), (0, -ap, 0), rot=(-13, 0, 0), pal="spot", flat=True)             # white spots
    p.eyes("Body", 0.38, 2.92, -1.16, w=0.36, h=0.4, glow=Sc, pupil=True)
    F = p.face("Body")
    F.blk((0.48, 0.2, 0.12), (-0.36, -1.2, 3.32), rot=(0, 14, 0), pal="D", bev=0.0)                # mischievous brows
    F.blk((0.48, 0.2, 0.12), (0.4, -1.2, 3.42), rot=(0, 26, 0), pal="D")
    F.blk((0.6, 0.08, 0.1), (0.05, -1.22, 2.46), rot=(0, -10, 0), pal="mouth", flat=True)          # smirk
    F.blk((0.1, 0.08, 0.12), (0.36, -1.22, 2.55), pal="mouth", flat=True)
    C = p.part("Core", motion="spin", pivot=(0, 0, 1.86))
    C.ring(0.42, 0.5, 0.1, (0, 0, 1.86), rot=(90, 0, 0), pal="D", sides=8, a0=22.5)
    p.glowp("Core", Sc).blk((0.5, 0.5, 0.5), (0, 0, 1.86), rot=(35, 45, 0), pal="S")
    for k in range(6):
        a = math.radians(30 + 60 * k)
        x, y = 0.9 * math.cos(a), 0.9 * math.sin(a)
        T_ = p.part("Tentacle%d" % (k + 1), motion="wave", pivot=(x, y, 2.1))
        out = math.degrees(a) - 90
        ln = 1.0 if k % 2 else 0.86                                                                 # alternate lengths
        with p.at((x, y, 2.1), (0, 0, out)):
            with p.at((0, 0, 0), (22, 0, 0)):                                                       # flare out, then hang
                T_.blk((0.34, 0.34, 0.6), (0, 0, -0.3), pal="P")
                T_.blk((0.38, 0.38, 0.1), (0, 0, -0.42), pal="D")                                  # ring band
                with p.at((0, 0, -0.56), (-16, 0, 0)):
                    T_.blk((0.28, 0.28, 0.56 * ln), (0, 0, -0.28 * ln), pal="L2")
                    with p.at((0, 0, -0.52 * ln), (-14, 0, 0)):
                        T_.blk((0.24, 0.24, 0.5), (0, 0, -0.25), pal="P")
                        T_.blk((0.28, 0.28, 0.08), (0, 0, -0.2), pal="D")                          # ring band
                        T_.blk((0.26, 0.26, 0.3), (0, 0, -0.62), rot=(0, 0, 45), pal="S", bot=(0.3, 0.3))
    return p


@species
def MoonRabbit():
    A = SPEC["MoonRabbit"][5]
    p = new_pet("MoonRabbit", gold=(255, 214, 96), trim=(130, 170, 240), orb=(226, 236, 255), inner=(200, 216, 255))
    B = p.part("Body", motion="breathe")
    for s in p.sides():
        B.blk((0.62, 1.3, 0.96), (0.92, 0.24, 0.48), pal="P", bev=0.13, top=(0.9, 0.85))             # haunches
        B.blk((0.6, 1.2, 0.3), (0.7, -0.38, 0.15), pal="P", bev=0.07, front=(0.9, 0.8))             # long feet
        B.blk((0.34, 0.4, 0.9), (0.32, -0.66, 0.62), pal="P", bev=0.06)                             # front legs
        sh = B.blk((0.7, 1.06, 0.42), (0.86, -0.02, 2.32), rot=(0, -22, 0), pal="S", bev=0.07)     # crescent pauldron
        B.blk((0.6, 0.12, 0.1), (0.92, -0.56, 2.18), rot=(0, -22, 0), pal="gold")
    B.blk((1.9, 1.7, 0.9), (0, 0.2, 0.58), pal="P", bev=0.15)
    t = B.blk((1.5, 1.24, 1.5), (0, 0.02, 1.72), pal="P", bev=0.14, top=(0.86, 0.86))
    B.blk((1.3, 0.16, 1.7), (0, 0.7, 1.4), rot=(-8, 0, 0), pal="S", bev=0.04, bot=(1.2, 1))       # cape
    B.blk((0.9, 0.12, 1.1), (0, -0.62, 1.62), pal="inner", bev=0.04)                               # chest
    br = B.blk((0.44, 0.1, 0.44), (0, -0.72, 2.12), pal="gold", bev=0.03)                          # studded brooch
    H = p.part("Head", motion="nod", pivot=(0, -0.05, 2.5))
    H.blk((1.56, 1.36, 1.18), (0, -0.1, 3.06), pal="P", bev=0.14)
    H.blk((1.5, 0.2, 0.22), (0, -0.82, 3.5), pal="P", bev=0.05)
    for s in p.sides():
        H.blk((0.26, 0.2, 0.56), (0.64, -0.82, 3.14), pal="P")
        H.blk((0.32, 0.6, 0.5), (0.78, -0.24, 2.8), pal="P", bev=0.08)
    H.blk((0.84, 0.3, 0.44), (0, -0.88, 2.68), pal="inner", bev=0.07)
    p.face("Head").blk((0.22, 0.12, 0.14), (0, -1.04, 2.84), pal="pink", bev=0.03)
    p.eyes("Head", 0.32, 3.12, -0.8, w=0.3, h=0.36, glow=A, pupil=True)
    for s in p.sides():
        E = p.part("EarL" if s > 0 else "EarR", parent="Head", motion="twitch", pivot=(0.42, -0.05, 3.6))
        with p.at((0.44, -0.02, 3.58), (-8, 14, 0)):
            E.prism([(-0.26, 0), (0.26, 0), (0.3, 1.1), (0.12, 1.66), (-0.14, 1.66), (-0.3, 1.1)], 0.22,
                    (0, 0.04, 0), pal="P", axis="y", bev=0.04)                                      # tall faceted ear
            E.prism([(-0.14, 0.1), (0.14, 0.1), (0.17, 1.06), (0.06, 1.46), (-0.08, 1.46), (-0.17, 1.06)], 0.06,
                    (0, -0.1, 0), pal="trim", axis="y")
    Hl = p.part("Halo", motion="float", pivot=(0, -0.05, 4.85))
    Hl.prism(crescent(0.78, 0.66, 0.3, rot=-90 + 180), 0.16, (0, -0.05, 4.85), pal="gold", axis="y")
    p.glowp("Halo", A).prism(crescent(0.6, 0.5, 0.24, rot=90), 0.08, (0, -0.15, 4.85), pal="A", axis="y")
    T_ = p.part("Tail", motion="wag", pivot=(0, 1.0, 0.7))
    T_.blk((0.5, 0.4, 0.5), (0, 1.12, 0.7), pal="P", bev=0.1)
    p.glowp("Tail", (226, 236, 255)).blk((0.46, 0.46, 0.46), (0, 1.38, 0.76), rot=(35, 45, 0), pal="orb")
    return p


@species
def CraterGolem():
    A = SPEC["CraterGolem"][5]
    p = new_pet("CraterGolem", P2=(124, 124, 142), dark=(46, 52, 76), ice=(206, 236, 255))
    B = p.part("Body", motion="breathe")
    for s in p.sides():
        B.blk((0.86, 0.96, 1.1), (0.64, 0.1, 0.55), pal="P2", bev=0.12)                            # stumpy legs
        B.blk((0.96, 1.16, 0.3), (0.64, 0.0, 0.15), pal="dark", bev=0.06)
    B.blk((2.0, 1.4, 0.76), (0, 0.15, 1.42), pal="P2", bev=0.14)                                   # hips
    t = B.blk((3.0, 1.9, 1.96), (0, 0.05, 2.7), pal="P", bev=0.22, top=(1.0, 0.95), bot=(0.7, 0.8))  # massive torso
    for s in p.sides():
        B.blk((0.9, 0.2, 0.86), (0.82, -0.94, 2.92), rot=(0, 0, -8), pal="S", bev=0.05)             # basalt chest plates
        B.blk((0.66, 0.2, 0.5), (0.62, -0.86, 2.1), rot=(0, 0, 12), pal="P2", bev=0.04)
    B.blk((1.0, 0.24, 1.1), (0, -0.88, 2.6), pal="dark")                                           # chest crack
    for x, z, r in ((-0.34, 3.12, 25), (0.36, 2.06, -30), (0.42, 3.0, -15)):
        B.blk((0.36, 0.26, 0.14), (x, -0.98, z), rot=(0, r, 0), pal="P")                            # jagged crack edges
    BG = p.glowp("Body", A)
    for s in p.sides():                                                                             # floating boulders
        B.blk((0.9, 0.9, 0.76), (1.5, 0.15, 4.0), rot=(8, 12, 18), pal="P2", bev=0.14)
        BG.blk((0.96, 0.96, 0.12), (1.5, 0.15, 3.96), rot=(8, 12, 18), pal="A")                     # cyan rune band
        BG.spike((1.18, -0.05, 4.2), (1.0, -0.15, 4.75), 0.22, pal="A")                             # shoulder shard
    C = p.part("Core", motion="pulse", pivot=(0, -0.95, 2.6))
    C.blk((0.86, 0.14, 0.9), (0, -1.02, 2.6), pal="S", bev=0.03)
    p.glowp("Core", A).spike((0, -1.1, 2.12), (0, -1.12, 3.12), 0.62, 0.34, pal="A", sides=4)
    H = p.part("Head", motion="nod", pivot=(0, -0.45, 3.5))
    H.blk((1.18, 1.0, 0.92), (0, -0.62, 3.86), pal="P", bev=0.12)
    H.blk((1.26, 0.32, 0.26), (0, -1.16, 4.12), pal="P2", bev=0.06, back=(1, 0.7))                 # heavy brow
    H.blk((0.9, 0.3, 0.3), (0, -1.12, 3.54), pal="P2", bev=0.05)                                    # jaw block
    for x0 in (-0.34, 0.2):                                                                       # two underbite fangs (1,500-tri cap)
        p.teeth(p.face("Head"), x0, x0 + 0.14, 1, -1.29, 3.6, 0.2, down=False)
    p.eyes("Head", 0.26, 3.86, -1.12, w=0.26, h=0.18, top=(0.8, 1), shift=(-0.03, 0), glow=A)
    Cr = p.part("Crown", parent="Head", motion="float", pivot=(0, -0.62, 4.32))
    for x, y, h, w in ((0, -0.62, 0.95, 0.3), (0.34, -0.66, 0.66, 0.24), (-0.34, -0.66, 0.66, 0.24),
                       (0.18, -0.4, 0.5, 0.2), (-0.18, -0.4, 0.5, 0.2)):
        Cr.spike((x, y, 4.28), (x * 1.3, y - 0.02, 4.28 + h), w, pal="ice")                         # ice spire crown
    for s in p.sides():
        nm = "ArmL" if s > 0 else "ArmR"
        big = 1.0 if s > 0 else 1.22                                                                  # asymmetric fists
        Ar = p.part(nm, motion="pound", pivot=(1.4, 0.05, 3.3))
        with p.at((1.62, 0.05, 3.25), (0, 0, 0)):
            Ar.blk((0.86, 0.96, 1.2), (0.12, 0, -0.42), pal="P", bev=0.12)
            Ar.blk((0.92, 1.0, 0.24), (0.14, 0, 0.12), pal="S", bev=0.04)
            Ar.blk((0.76, 0.84, 1.1), (0.22, -0.06, -1.36), pal="P2", bev=0.1)
            f = Ar.blk((1.02 * big, 1.1 * big, 0.92 * big), (0.26, -0.12, -2.18 - 0.16 * (big - 1)), pal="P",
                       bev=0.14)
            Ar.blk((0.7 * big, 0.16, 0.3 * big), (0.26, -0.12 - 0.58 * big, -2.0), pal="S", bev=0.03)    # knuckle plate
    return p


@species
def LunarWolf():
    A = SPEC["LunarWolf"][5]
    p = new_pet("LunarWolf", gold=(255, 216, 100), D=(150, 156, 196), gum=(96, 30, 70), mist=(200, 190, 255),
                nose=(40, 40, 70))
    B = p.part("Body", motion="breathe")
    for s in p.sides():
        B.blk((0.56, 0.62, 1.5), (0.66, -0.9, 0.78), pal="P", bev=0.08)                             # forelegs
        B.blk((0.62, 0.8, 0.28), (0.66, -1.0, 0.14), pal="D", bev=0.05)
        B.blk((0.7, 1.1, 0.9), (0.7, 1.0, 1.48), rot=(-12, 0, 0), pal="P", bev=0.12)                # hind thigh
        B.blk((0.46, 0.56, 1.0), (0.72, 1.18, 0.55), pal="P")
        B.blk((0.6, 0.78, 0.26), (0.72, 1.04, 0.13), pal="D", bev=0.05)
        for dx in (-0.16, 0.0, 0.16):
            B.spike((0.66 + dx, -1.3, 0.1), (0.66 + dx, -1.52, 0.04), 0.12, pal="white")
    with p.at((0, 0.1, 1.95), (-8, 0, 0)):
        B.blk((1.6, 2.6, 1.14), (0, 0.1, 0), pal="P", bev=0.16)
        ar = B.blk((1.3, 1.6, 0.2), (0, 0.3, 0.64), pal="S", bev=0.05)                              # violet back armour
        B.blk((1.34, 0.12, 0.1), (0, -0.52, 0.7), pal="gold")
    B.blk((1.76, 1.0, 1.5), (0, -1.05, 2.16), pal="P", bev=0.18)                                    # deep chest
    B.blk((2.0, 1.0, 0.5), (0, -1.12, 2.92), pal="S", bev=0.12)                                     # heavy collar
    for x in (-0.6, 0.0, 0.6):
        B.blk((0.3, 0.14, 0.3), (x, -1.65, 2.92), rot=(0, 45, 0), pal="gold")                       # gold collar studs
    B.blk((1.2, 0.2, 0.8), (0, -1.58, 2.06), pal="D", bev=0.05, bot=(0.5, 1))                       # chest ruff
    H = p.part("Head", motion="nod", pivot=(0, -1.25, 3.1))
    H.blk((1.4, 1.2, 1.08), (0, -1.55, 3.5), pal="P", bev=0.15)
    H.blk((0.84, 1.0, 0.42), (0, -2.46, 3.36), pal="P", bev=0.05, front=(0.75, 0.8, -0.02))       # upper snout
    for s in p.sides():
        H.blk((0.62, 0.28, 0.22), (0.34, -2.2, 3.9), rot=(0, -20, 0), pal="S", bev=0.04)          # brow plates
        H.prism([(-0.28, 0), (0.28, 0), (0.08, 0.8)], 0.26, (0.44, -1.36, 3.96), rot=(-10, 0, -8), pal="P",
                axis="y")
        H.prism([(-0.16, 0.06), (0.16, 0.06), (0.05, 0.52)], 0.06, (0.44, -1.5, 3.96), rot=(-10, 0, -8), pal="S",
                axis="y")
        H.prism(zig(0.6, 1.1), 0.5, (0.64, -1.6, 3.2), pal="D", axis="y")                          # cheek ruff
    p.eyes("Head", 0.4, 3.66, -2.14, w=0.3, h=0.24, top=(0.7, 1), shift=(-0.04, 0), glow=A)
    Fc = p.face("Head")
    Fc.blk((0.28, 0.18, 0.18), (0, -2.98, 3.5), pal="nose", bev=0.03)
    Fc.blk((0.66, 0.7, 0.2), (0, -2.38, 3.06), pal="gum", flat=True)
    p.teeth(Fc, -0.36, 0.36, 5, -2.88, 3.16, 0.22)
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.9, 3.1))
    with p.at((0, -1.9, 3.1), (14, 0, 0)):
        J.blk((0.76, 1.08, 0.26), (0, -0.56, -0.1), pal="P", front=(0.8, 1))
        p.teeth(p.face("Jaw"), -0.28, 0.28, 4, -1.02, 0.03, 0.18, down=False)
    Cs = p.part("Crescent", parent="Head", motion="glow_pulse", pivot=(0, -1.0, 4.1))
    Cs.prism(crescent(1.5, 1.24, 0.42, a0=50, n=11, rot=-90), 0.24, (0, -0.95, 4.42), pal="gold", axis="y")
    p.glowp("Crescent", A).prism(crescent(1.28, 1.18, 0.2, a0=58, n=11, rot=-90), 0.08, (0, -1.1, 4.42),
                                 pal="A", axis="y")
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.3, 2.3))
    TG = p.glowp("Tail", (210, 200, 255))
    for side in (-1, 1):
        with p.at((0.18 * side, 1.3, 2.3), (34, 0, 16 * side)):
            T_.blk((0.5, 1.0, 0.5), (0, 0.45, 0), pal="P", bev=0.1)
            with p.at((0, 0.9, 0), (-20, 0, 0)):
                T_.blk((0.56, 0.9, 0.56), (0, 0.4, 0), pal="mist", bev=0.1)
                TG.blk((0.42, 0.6, 0.42), (0, 1.02, 0.02), pal="A", top=(0.6, 0.6))
    return p



# ================================================================================================ Section 6

@species
def GalaxyShark():
    """v4: deep barrel mount shark (about 3 studs tall at 5 long): saddle hump behind the head, tall dorsal,
    pectoral fins angled down like wings, lighter belly band, gill slits, tooth rows, crescent tail"""
    Sc = SPEC["GalaxyShark"][4]
    p = new_pet("GalaxyShark", belly=(226, 214, 250), D=(70, 36, 140), gum=(120, 30, 90), star=(255, 255, 255),
                plate=(150, 100, 230))
    B = p.part("Body", motion="swim")
    B.blk((1.7, 2.4, 2.1), (0, 0.2, 2.0), pal="P", bev=0.22, top=(0.9, 0.95))                    # deep barrel
    B.blk((1.76, 2.3, 0.6), (0, 0.2, 1.24), pal="belly")                                          # light belly band
    B.blk((1.3, 1.3, 1.5), (0, 1.95, 2.1), pal="P", bev=0.14, back=(0.6, 0.62))                   # tail stock
    B.blk((1.34, 1.3, 0.3), (0, 1.95, 1.5), pal="belly", back=(0.6, 1))
    B.blk((1.5, 1.2, 0.42), (0, -0.45, 3.2), pal="D", bev=0.08)                                   # saddle hump
    B.blk((1.3, 1.0, 0.12), (0, -0.45, 3.46), pal="plate")                                        # seat
    B.blk((1.4, 0.14, 0.22), (0, -1.02, 3.5), pal="S")                                            # seat lips
    B.blk((1.4, 0.14, 0.22), (0, 0.12, 3.5), pal="S")
    B.prism([(-0.7, 0), (-0.2, 0.8), (0.4, 1.7), (1.05, 2.15), (0.7, 1.0), (0.6, 0)], 0.11, (0, 0.75, 2.95),
            pal="P", axis="x")                                                                     # tall dorsal
    B.prism([(-0.2, 0), (0.15, 0), (0.3, 0.4)], 0.06, (0, 2.0, 2.66), pal="P", axis="x")         # second dorsal
    BG = p.glowp("Body", Sc)
    BG.prism([(-0.45, 0.35), (0.58, 0.35), (0.6, 0.55), (-0.3, 0.55)], 0.14, (0, 0.75, 2.95), pal="A", axis="x")
    BG.prism([(-0.05, 0.95), (0.66, 0.95), (0.72, 1.15), (0.1, 1.15)], 0.14, (0, 0.75, 2.95), pal="A", axis="x")
    for s in p.sides():
        for y in (-0.7, -0.5, -0.3):
            BG.blk((0.06, 0.08, 0.7), (0.86, y, 2.05), rot=(10, 0, 0), pal="A")                    # gill slits
        for y in (0.2, 0.8):
            B.blk((0.04, 0.14, 0.7), (0.86, y, 2.15), rot=(18, 0, 0), pal="D")                     # tiger stripes
        B.prism(star_pts(5, 0.17, 0.07), 0.06, (0.86, 0.5, 2.62), pal="star", axis="x")           # nebula stars
        B.prism(star_pts(5, 0.12, 0.05), 0.06, (0.86, 1.08, 2.3), pal="star", axis="x")
        B.prism([(0, 0), (0.5, 0), (0.7, -0.45)], 0.04, (0.55, 1.2, 1.1), pal="P", axis="x")       # pelvic fins
    H = p.part("Head", motion="nod", pivot=(0, -0.95, 2.0))
    H.blk((1.6, 1.2, 1.8), (0, -1.55, 2.0), pal="P", bev=0.18, front=(0.94, 0.94))
    H.blk((1.0, 1.0, 0.85), (0, -2.5, 2.3), pal="P", bev=0.06, front=(0.8, 0.7), uvflat="f")     # pointed snout
    H.blk((0.96, 0.9, 0.12), (0, -2.45, 1.84), pal="belly")                                       # pale chin
    H.blk((1.2, 0.9, 0.12), (0, -1.5, 2.95), pal="D")                                             # head armour plate
    for s in p.sides():
        H.blk((0.5, 0.24, 0.18), (0.58, -2.12, 2.72), rot=(0, -18, 0), pal="D")                   # fierce brows
    p.eyes("Head", 0.63, 2.45, -2.12, w=0.2, h=0.2, top=(0.7, 1), shift=(-0.03, 0), glow=Sc)
    Fc = p.face("Head")
    Fc.blk((0.9, 0.9, 0.22), (0, -2.4, 1.78), pal="gum", flat=True)
    p.teeth(Fc, -0.45, 0.45, 7, -2.8, 1.98, 0.22)                                                 # upper tooth row
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.95, 1.6))
    with p.at((0, -1.95, 1.6), (10, 0, 0)):
        J.blk((1.1, 1.0, 0.34), (0, -0.48, -0.1), pal="P", front=(0.8, 1))
        J.blk((0.92, 0.86, 0.1), (0, -0.45, -0.3), pal="belly")
        p.teeth(p.face("Jaw"), -0.36, 0.36, 6, -0.9, 0.07, 0.18, down=False)
    for s in p.sides():
        nm = "FinL" if s > 0 else "FinR"
        F = p.part(nm, motion="flap", pivot=(0.82, -0.55, 1.7))
        with p.at((0.82, -0.55, 1.7), (0, 40, 0)):                                                 # wing-like, tips down
            F.prism([(0, -0.65), (0, 0.55), (1.9, 0.95), (2.15, 0.45)], 0.18, (0, 0, 0), pal="P", axis="z")
            F.blk((0.6, 0.9, 0.28), (0.25, 0, 0.04), pal="D")                                     # armour plate
            for y in (-0.28, 0.28):
                F.blk((0.08, 0.08, 0.08), (0.25, y, 0.2), pal="S", uvflat=True)
            p.glowp(nm, Sc).prism([(2.15, 0.45), (1.9, 0.95), (2.35, 1.45), (2.75, 1.2)], 0.2, (0, 0, 0), pal="A",
                                  axis="z")                                                         # neon fin tip
    T_ = p.part("Tail", motion="swish", pivot=(0, 2.55, 2.15))
    T_.blk((0.7, 1.0, 0.8), (0, 3.0, 2.2), pal="P", back=(0.7, 0.7))
    T_.prism(crescent(1.4, 1.15, 0.62, a0=55, n=9, rot=12), 0.22, (0, 4.3, 2.25), pal="S", axis="x")  # crescent fin
    return p


@species
def CosmicLion():
    A = SPEC["CosmicLion"][5]
    p = new_pet("CosmicLion", cream=(255, 228, 150), plum=(70, 30, 110), S2=(160, 90, 230), mag=(220, 90, 210),
                gum=(110, 30, 80), claw=(250, 248, 240), D=(206, 136, 30))
    B = p.part("Body", motion="breathe")
    for s in p.sides():
        B.blk((0.74, 0.8, 1.5), (0.78, -1.0, 0.9), pal="S", bev=0.08)                               # forelegs
        B.blk((0.84, 0.88, 0.32), (0.78, -1.0, 0.95), pal="P")                                       # gold bracer
        B.blk((0.86, 1.04, 0.42), (0.78, -1.1, 0.21), pal="P")                                       # gold paw armour
        for dx in (-0.2, 0.0, 0.2):
            B.spike((0.78 + dx, -1.55, 0.12), (0.78 + dx, -1.82, 0.06), 0.13, pal="claw")
        B.blk((0.86, 1.3, 1.2), (0.82, 1.15, 1.6), rot=(-12, 0, 0), pal="S", bev=0.12)               # hind thigh
        B.blk((0.58, 0.66, 1.0), (0.84, 1.35, 0.62), pal="S")
        B.blk((0.82, 0.98, 0.36), (0.84, 1.2, 0.18), pal="P")
        pd = B.blk((0.9, 1.1, 0.4), (1.05, -0.75, 3.15), rot=(0, -16, 0), pal="P", bev=0.08)         # gold pauldrons
    t = B.blk((1.9, 2.6, 1.3), (0, 0.4, 2.05), pal="S", bev=0.16)
    B.blk((2.4, 1.3, 1.8), (0, -0.75, 2.3), pal="S", bev=0.2)                                       # power shoulders
    B.blk((1.7, 0.2, 1.2), (0, -1.45, 2.1), pal="P", bot=(0.6, 1))                        # gold chest armour
    p.glowp("Body", A).prism(star_pts(5, 0.3, 0.13), 0.08, (0, -1.59, 2.18), pal="A", axis="y")     # star core
    H = p.part("Head", motion="nod", pivot=(0, -1.35, 3.0))
    H.blk((1.36, 1.1, 1.24), (0, -1.75, 3.35), pal="P", bev=0.14)                                   # carved gold face
    H.blk((0.92, 0.55, 0.56), (0, -2.45, 3.05), pal="cream", bev=0.07, front=(0.9, 0.9))            # muzzle
    for s in p.sides():
        H.blk((0.58, 0.26, 0.22), (0.32, -2.32, 3.74), rot=(0, -20, 0), pal="D")          # fierce brows
    p.eyes("Head", 0.36, 3.5, -2.3, w=0.28, h=0.22, top=(0.7, 1), shift=(-0.03, 0), glow=A)
    H.cyl(0.38, 0.22, (0, -1.85, 4.08), pal="P", sides=8, start=22.5, bottom=False)                                # small crown
    for i in range(5):
        a = math.radians(90 + 72 * i)
        H.spike((0.32 * math.cos(a), -1.85 + 0.32 * math.sin(a), 4.16),
                (0.36 * math.cos(a), -1.85 + 0.36 * math.sin(a), 4.52), 0.14, pal="P")
    p.glowp("Head", A).blk((0.16, 0.1, 0.16), (0, -2.24, 4.08), rot=(0, 45, 0), pal="A")
    Fc = p.face("Head")
    Fc.blk((0.36, 0.16, 0.22), (0, -2.75, 3.28), pal="plum", bev=0.03)
    Fc.blk((0.7, 0.5, 0.2), (0, -2.4, 2.7), pal="gum", flat=True)
    p.teeth(Fc, -0.36, 0.36, 4, -2.62, 2.78, 0.22)
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -2.0, 2.72))
    with p.at((0, -2.0, 2.72), (12, 0, 0)):
        J.blk((0.8, 0.8, 0.26), (0, -0.42, -0.1), pal="cream", front=(0.8, 1))
        p.teeth(p.face("Jaw"), -0.28, 0.28, 4, -0.76, 0.03, 0.16, down=False)
    Mn = p.part("Mane", parent="Head", motion="ruffle", pivot=(0, -1.3, 3.35))
    MG = p.glowp("Mane", A)
    Mn.cyl(1.0, 0.5, (0, -1.15, 3.35), rot=(90, 0, 0), pal="S", sides=8, start=22.5)                # mane backing
    for n, r0, L, w, d, y, pal, a0, tip in ((12, 0.75, 1.05, 0.62, 0.4, -1.05, "S", 0, True),
                                            (10, 0.7, 0.8, 0.56, 0.34, -1.35, "S2", 18, False),
                                            (8, 0.7, 0.5, 0.46, 0.3, -1.62, "mag", 0, False)):
        for i in range(n):
            a = math.radians(a0 + 360.0 * i / n)
            if math.sin(a) < -0.8:
                continue                                                                           # hidden in chest
            c, sn = math.cos(a), math.sin(a)
            Mn.spike((r0 * c, y, 3.35 + r0 * sn), ((r0 + L) * c, y, 3.35 + (r0 + L) * sn), w, d, pal=pal)
            if tip:
                MG.spike(((r0 + L * 0.62) * c, y, 3.35 + (r0 + L * 0.62) * sn),
                         ((r0 + L + 0.24) * c, y, 3.35 + (r0 + L + 0.24) * sn), w * 0.5, d * 0.62, pal="A")
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.65, 2.4))
    with p.at((0, 1.65, 2.4), (30, 0, 0)):
        T_.blk((0.36, 0.9, 0.36), (0, 0.42, 0), pal="S")
        with p.at((0, 0.85, 0), (30, 0, 0)):
            T_.blk((0.32, 0.8, 0.32), (0, 0.38, 0), pal="S")
            with p.at((0, 0.75, 0), (25, 0, 0)):
                T_.blk((0.56, 0.56, 0.56), (0, 0.3, 0), pal="S2", bev=0.08)
                p.glowp("Tail", A).prism(star_pts(5, 0.38, 0.16), 0.66, (0, 0.32, 0), pal="A", axis="x")
    return p


@species
def StarlightPhoenix():
    W_ = (255, 255, 255)
    p = new_pet("StarlightPhoenix", gold=(255, 200, 60), S2=(255, 226, 120), crim=(220, 40, 80), crim2=(240, 70, 60),
                orng=(255, 136, 50), m2=(240, 50, 150))
    B = p.part("Body", motion="hover")
    with p.at((0, 0.1, 2.3), (-14, 0, 0)):
        b = B.blk((1.4, 1.3, 1.7), (0, 0, 0), pal="P", bev=0.18, top=(0.9, 0.9), bot=(0.8, 0.85))
        for w, z, t in ((1.1, 0.45, 0.85), (0.86, 0.08, 0.7), (0.56, -0.3, 0.4)):
            B.blk((w, 0.14, 0.36), (0, -0.67, z), pal="gold", bev=0.04, bot=(t, 1))                # gold chest shield
        p.glowp("Body", W_).prism(star_pts(4, 0.24, 0.09), 0.08, (0, -0.77, 0.26), pal="A", axis="y")  # star core
    B.blk((1.0, 1.0, 0.8), (0, 0.55, 1.5), pal="P", bev=0.1, bot=(0.7, 0.7))
    for s in p.sides():                                                                              # tucked talons
        B.blk((0.26, 0.3, 0.4), (0.32, 0.1, 1.28), pal="gold")
        B.blk((0.3, 0.38, 0.12), (0.32, 0.0, 1.06), pal="gold", front=(0.6, 0.6))
    H = p.part("Head", motion="nod", pivot=(0, -0.35, 3.15))
    H.blk((1.0, 1.0, 0.92), (0, -0.5, 3.6), pal="P", bev=0.12)
    H.blk((0.4, 0.6, 0.32), (0, -1.25, 3.5), pal="gold", front=(0.4, 0.6, -0.08))                  # beak
    H.blk((0.18, 0.18, 0.24), (0, -1.52, 3.36), pal="gold", bot=(0.4, 0.4))
    for s in p.sides():
        H.blk((0.46, 0.2, 0.16), (0.24, -1.02, 3.88), rot=(0, -22, 0), pal="crim", bev=0.03)
    p.eyes("Head", 0.27, 3.68, -1.0, w=0.24, h=0.24, top=(0.7, 1), shift=(-0.03, 0), glow=W_)
    for dx, ln, rx in ((0, 1.6, 138), (0.26, 1.25, 150), (-0.26, 1.25, 150)):
        blade(p, H, ln, 0.26, 0.14, (dx, -0.55, 3.98), (rx, 0, 0), pal="gold", tpal="S2")          # triple plume crest
    for s in p.sides():
        feather_wing(p, "WingL" if s > 0 else "WingR", (0.62, 0.0, 2.9), (0, -50, 22), arm=2.1, cov=0.66,
                     blades=[(1.3, "m2"), (1.5, "crim"), (1.7, "crim2"), (1.95, "orng"), (2.2, "orng")], bw=0.44,
                     step=0.38, splay=(4, 7), glow=(255, 200, 60), edge=True, pal_arm="P", pal_cov="P")
    T_ = p.part("Tail", motion="stream", pivot=(0, 0.8, 1.45))
    TG = p.glowp("Tail", W_)
    for yaw, rx in ((-24, -30), (0, -46), (24, -30)):
        with p.at((0, 0.8, 1.45), (0, 0, yaw)):
            with p.at((0, 0, 0), (rx, 0, 0)):
                T_.blk((0.5, 0.9, 0.2), (0, 0.42, 0), pal="P")
                with p.at((0, 0.85, 0), (12, 0, 0)):
                    T_.blk((0.44, 0.85, 0.18), (0, 0.4, 0), pal="crim")
                    with p.at((0, 0.8, 0), (14, 0, 0)):
                        T_.blk((0.38, 0.8, 0.16), (0, 0.38, 0), pal="orng")
                        with p.at((0, 0.75, 0), (10, 0, 0)):
                            T_.blk((0.3, 0.6, 0.14), (0, 0.28, 0), pal="gold")
                            TG.spike((0, 0.95, 0), (0, 0.95, 0.32), 0.3, pal="A")                 # diamond star tip
                            TG.spike((0, 0.95, 0), (0, 0.95, -0.32), 0.3, pal="A")
    return p


@species
def NebulaDragon():
    A = SPEC["NebulaDragon"][5]
    CY = (110, 240, 255)
    p = new_pet("NebulaDragon", P2=(70, 36, 140), S2=(255, 226, 130), claw=(246, 244, 236), gum=(90, 20, 70))
    B = p.part("Body", motion="breathe")
    for s in p.sides():                                                                              # hind legs
        B.blk((0.76, 1.04, 1.04), (0.84, 0.5, 1.14), rot=(-15, 0, 0), pal="P", bev=0.12)
        B.blk((0.48, 0.52, 0.82), (0.88, 0.72, 0.48), pal="P2")
        B.blk((0.66, 0.96, 0.24), (0.88, 0.4, 0.12), pal="S", front=(0.8, 1))
        for dx in (-0.18, 0.0, 0.18):
            B.spike((0.88 + dx, -0.04, 0.08), (0.88 + dx, -0.32, 0.04), 0.12, pal="claw")
        with p.at((0.92, -0.95, 2.3), (40, 0, 0)):                                                  # little arms
            B.blk((0.38, 0.38, 0.74), (0, 0, -0.3), pal="P2")
            B.blk((0.42, 0.32, 0.26), (0, -0.05, -0.74), pal="S")
    B.blk((1.76, 1.6, 1.2), (0, 0.5, 1.5), pal="P", bev=0.16)                                       # hips
    with p.at((0, -0.35, 2.6), (-14, 0, 0)):
        B.blk((2.06, 1.6, 1.7), (0, 0, 0), pal="P", bev=0.18)                                       # broad chest
        for i, (w, z) in enumerate(((1.5, 0.45), (1.3, 0.05), (1.1, -0.35), (0.86, -0.72))):
            B.blk((w, 0.14, 0.34), (0, -0.84 - 0.01 * i, z), pal="S", bev=0.04)                    # gold belly plates
        for s in p.sides():
            pd = B.blk((0.9, 1.1, 0.48), (0.9, 0.0, 0.86), rot=(0, -14, 0), pal="S", bev=0.08)    # gold pauldrons
            B.blk((0.08, 1.04, 0.1), (1.34, 0.0, 0.66), rot=(0, -14, 0), pal="P2")
        BG = p.glowp("Body", A)
        BG.spike((0, -1.0, 0.82), (0, -1.0, 1.2), 0.46, 0.2, pal="A")                               # cosmic heart core
        BG.spike((0, -1.0, 0.82), (0, -1.0, 0.44), 0.46, 0.2, pal="A")
    for y, z, h in ((-0.1, 3.4, 0.5), (0.35, 3.14, 0.46), (0.75, 2.2, 0.4), (1.1, 2.12, 0.34)):
        B.spike((0, y, z - 0.1), (0, y + 0.22, z + h), 0.24, 0.32, pal="S")                         # gold spines
    H = p.part("Head", motion="nod", pivot=(0, -0.8, 3.4))
    H.blk((0.96, 0.9, 1.3), (0, -0.95, 3.8), rot=(20, 0, 0), pal="P", bev=0.1)                    # neck
    H.blk((1.3, 1.36, 0.96), (0, -1.3, 4.5), pal="P", bev=0.14)
    H.blk((0.96, 1.0, 0.46), (0, -2.24, 4.36), pal="P", bev=0.06, front=(0.85, 0.85))              # upper snout
    for s in p.sides():
        H.blk((0.62, 0.3, 0.22), (0.34, -2.02, 4.9), rot=(0, -20, 0), pal="S")          # gold brows
        H.blk((0.12, 0.08, 0.1), (0.24, -2.74, 4.46), pal="P2")
    p.eyes("Head", 0.38, 4.7, -1.98, w=0.3, h=0.22, top=(0.7, 1), shift=(-0.04, 0), glow=CY)
    HG = p.glowp("Head", CY)
    for s in p.sides():                                                                              # swept horns
        with p.at((0.44, -1.1, 4.92), (30, 0, -14)):
            H.blk((0.34, 0.9, 0.34), (0, 0.4, 0), pal="S", bev=0.05)
            with p.at((0, 0.8, 0), (18, 0, 0)):
                H.blk((0.26, 0.8, 0.26), (0, 0.36, 0), pal="S")
                with p.at((0, 0.72, 0), (18, 0, 0)):
                    H.spike((0, 0, 0), (0, 0.9, 0.1), 0.2, pal="S")
    Fc = p.face("Head")
    Fc.blk((0.76, 0.6, 0.2), (0, -2.14, 4.06), pal="gum", flat=True)
    p.teeth(Fc, -0.4, 0.4, 5, -2.64, 4.14, 0.2)
    J = p.part("Jaw", parent="Head", motion="snap", pivot=(0, -1.6, 4.18))
    with p.at((0, -1.6, 4.18), (14, 0, 0)):
        J.blk((0.88, 1.1, 0.26), (0, -0.56, -0.1), pal="P", front=(0.85, 1))
        J.blk((0.72, 0.9, 0.08), (0, -0.52, -0.25), pal="S")
        p.teeth(p.face("Jaw"), -0.32, 0.32, 4, -1.0, 0.03, 0.16, down=False)
    Cr = p.part("Crown", parent="Head", motion="float", pivot=(0, -1.3, 5.0))
    Cr.cyl(0.56, 0.22, (0, -1.3, 5.1), pal="S", sides=8, start=22.5)                                 # stepped gold crown
    Cr.cyl(0.46, 0.18, (0, -1.3, 5.3), pal="S2", sides=8, start=22.5)
    for i in range(8):
        a = math.radians(90 + 45 * i)
        h = 0.55 if i % 2 == 0 else 0.34
        Cr.spike((0.44 * math.cos(a), -1.3 + 0.44 * math.sin(a), 5.36),
                 (0.5 * math.cos(a), -1.3 + 0.5 * math.sin(a), 5.36 + h), 0.16, pal="S")
    CG = p.glowp("Crown", A)
    for a in (270, 0, 180):
        r = math.radians(a)
        CG.blk((0.16, 0.16, 0.16), (0.57 * math.cos(r), -1.3 + 0.57 * math.sin(r), 5.1), rot=(0, 45, a), pal="A")
    for s in p.sides():
        dragon_wing(p, "WingL" if s > 0 else "WingR", (0.86, 0.1, 3.45), (0, -44, 22), arm=1.8,
                    fingers=((0, 2.1), (22, 2.3), (44, 2.25), (66, 2.0), (86, 1.6)), drop=1.6, mem=("P", "P2"),
                    bone="S", glow=A, stars=True)
    T_ = p.part("Tail", motion="swish", pivot=(0, 1.2, 1.35))
    with p.at((0, 1.2, 1.35), (-14, 0, 0)):
        T_.blk((0.86, 1.2, 0.74), (0, 0.5, 0), pal="P", bev=0.12)
        T_.spike((0, 0.5, 0.3), (0, 0.72, 0.7), 0.22, 0.3, pal="S")
        with p.at((0, 1.05, 0), (24, 0, 0)):
            T_.blk((0.62, 1.1, 0.52), (0, 0.5, 0), pal="P")
            T_.spike((0, 0.5, 0.22), (0, 0.68, 0.58), 0.2, 0.26, pal="S")
            with p.at((0, 1.0, 0), (24, 0, 0)):
                T_.blk((0.44, 0.9, 0.38), (0, 0.4, 0), pal="P2")
                T_.blk((0.66, 0.66, 0.66), (0, 1.1, 0), pal="S", bev=0.1)                           # spiked mace
                for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0)):
                    c = (0.3 * v[0], 1.1 + 0.3 * v[1], 0.3 * v[2])
                    T_.spike(c, (0.66 * v[0], 1.1 + 0.66 * v[1], 0.66 * v[2]), 0.24, pal="S2")
    return p


# ================================================================================================ v4 detail pass
# Day 4 (owner: "too generic, not enough detail"): species-only features added on top of each base build. Same parts,
# pivots and motions; at most 2 new <Parent>Glow / <Parent>Face pieces per pet. StudUV: head fronts (eyes) flat.

DETAILS = {}


def detail(fn):
    DETAILS[fn.__name__[2:]] = fn
    return fn


def claws(part, x, y, z, n=3, sp=0.14, L=0.18, w=0.09, pal="claw"):
    """n wedge claws pointing forward (-Y) from a toe line at y"""
    for i in range(n):
        dx = (i - (n - 1) / 2) * sp
        part.spike((x + dx, y + 0.03, z), (x + dx, y - L, z - 0.03), w, pal=pal)


def rivets(part, pts, s=0.09, pal="gold"):
    for pt in pts:
        part.blk((s, s, s), pt, pal=pal, uvflat=True)


def tier(p, W, root, rot, n, x0, step, L, w, z, pal, y=-0.05, splay=(4, 7), t=0.1):
    """secondary feather row in a wing frame (in front of the primaries): layered wing tiers"""
    with p.at(root, rot):
        for i in range(n):
            blade(p, W, L, w, t, (x0 + i * step, y, z), (0, -(splay[0] + splay[1] * i), 0), pal=pal, tipfrac=0.35)


def widen(p, f, names=("Body", "BodyGlow", "BodyFace"), out=None):
    """Day 4 round 3: scale the main body across (x) by f so a rider has a real back; out = {part: dx} pushes
    side parts (legs, wings, fins) outward by dx on their own side so they stay on the new flanks"""
    p.warp(lambda v: S.Vector((v.x * f, v.y, v.z)), [n for n in names if n in p.parts])
    for n, d in (out or {}).items():
        if n == "Legs":                                                  # one part holding both sides
            p.warp(lambda v, d=d: S.Vector((v.x + math.copysign(d, v.x), v.y, v.z)), ["Legs"])
        else:
            sgn = -1 if n.endswith("R") else 1
            p.warp(S.shift((sgn * d, 0, 0)), p.family(n))


@detail
def d_SkyChick(p):
    p.pal.update(toe=(220, 110, 30), fluff=(255, 238, 150))
    B, H, T_ = p.parts["Body"], p.parts["Head"], p.parts["Tail"]
    for s in p.sides():
        claws(B, 0.44, -0.5, 0.07, sp=0.17, L=0.13, w=0.09, pal="toe")                      # webbed toe claws
        H.prism(zig(0.34, 0.56), 0.34, (0.9, -0.25, 2.22), pal="P2", axis="y")               # cheek feather tufts
        with p.at((1.14, 0.12, 1.24), (8, -34, 0)):
            W = p.parts["WingL" if s > 0 else "WingR"]
            W.blk((0.32, 1.0, 0.16), (0, 0.0, 0.38), pal="S")                                # cream covert band
            W.blk((0.3, 0.42, 0.34), (0.0, -0.3, -0.56), pal="P2", bot=(1, 0.5))          # second feather tier
        for z in (1.78, 1.42):                                                               # back feather chevrons
            B.blk((0.62, 0.1, 0.12), (0.24, 0.97 - (1.78 - z) * 0.08, z), rot=(0, 24, 0), pal="P2")
    for dx in (-0.26, 0.0, 0.26):                                                            # fluffy hairline
        H.blk((0.3, 0.34, 0.2), (dx, -0.62, 3.06), pal="fluff", top=(0.6, 0.6))
    for yaw, ln in ((-30, 0.9), (0, 1.0), (30, 0.9)):                                        # cream tail tips
        with p.at((0, 0.82, 1.0), (58, 0, yaw)):
            with p.at(scale=ln * 1.25):
                T_.blk((0.3, 0.22, 0.22), (0, 0.6, 0), pal="S")
    p.face("Head").blk((0.36, 0.05, 0.12), (0, -0.93, 1.88), pal="mouth", flat=True)   # beak gape line
    p.flatten_front("Head", 2.1, 2.9)


@detail
def d_WindBunny(p):
    p.pal.update(scarf=(90, 200, 215), scarf2=(60, 160, 190))
    B, H, F = p.parts["Body"], p.parts["Head"], p.parts["Feet"]
    Fc = p.face("Head")
    B.blk((1.58, 1.36, 0.2), (0, 0.02, 1.8), pal="scarf")                                     # wind scarf
    B.blk((0.34, 0.16, 0.3), (0.36, -0.72, 1.7), pal="scarf2")                                # scarf knot
    B.blk((0.2, 0.08, 0.52), (0.3, -0.76, 1.36), rot=(0, -12, 0), pal="scarf", bot=(1.3, 1))   # hanging scarf ends
    B.blk((0.18, 0.08, 0.42), (0.5, -0.72, 1.42), rot=(0, -30, 0), pal="scarf2", bot=(1.3, 1))
    for s in p.sides():
        Fc.blk((0.1, 0.05, 0.13), (0.055, -1.035, 1.83), pal="tooth", flat=True)              # buck teeth
        Fc.blk((0.2, 0.05, 0.12), (0.62, -0.92, 2.3), pal="cheek", flat=True)               # blush
        for dx in (-0.1, 0.1):
            F.blk((0.04, 0.05, 0.12), (0.56 + dx, -1.035, 0.13), pal="A", uvflat=True)        # toe lines
        B.blk((0.04, 0.6, 0.1), (1.125, 0.22, 0.84), rot=(-10, 0, 0), pal="scarf")           # wind swirl stripes (flush)
        B.blk((0.04, 0.36, 0.09), (1.13, 0.36, 0.62), rot=(8, 0, 0), pal="scarf")
        E = p.parts["EarL" if s > 0 else "EarR"]
        with p.at((0.38, -0.02, 2.88), (-14, 12, 0)):
            with p.at((0, 0.06, 1.34), (-38, 0, 0)):                                          # wind-swept ear tips
                E.blk((0.44, 0.16, 0.46), (0, 0, 0.2), pal="P", top=(0.62, 1))
                E.blk((0.24, 0.06, 0.32), (0, -0.09, 0.16), pal="A", top=(0.6, 1))
    H.blk((0.34, 0.34, 0.18), (0, -0.5, 3.02), pal="W", top=(0.6, 0.6))                      # forehead tuft
    p.flatten_front("Head", 1.8, 2.9)


@detail
def d_CloudPuppy(p):
    B, H, L = p.parts["Body"], p.parts["Head"], p.parts["Legs"]
    B.blk((1.56, 1.5, 0.14), (0, 0.32, 1.63), pal="S")                                        # broad flat saddle
    B.blk((1.6, 0.1, 0.12), (0, -0.44, 1.66), pal="gold")                                     # saddle trims
    B.blk((1.6, 0.1, 0.12), (0, 1.08, 1.66), pal="gold")
    for s in p.sides():
        B.blk((0.08, 1.5, 0.12), (0.8, 0.32, 1.66), pal="gold")
        B.blk((0.08, 0.86, 0.38), (0.82, 0.32, 1.38), pal="S")                                # side flaps
        rivets(B, [(0.86, 0.0, 1.42), (0.86, 0.64, 1.42)], pal="gold")
        for y in (-0.7, 0.76):
            L.blk((0.6, 0.62, 0.16), (0.5, y, 0.3), pal="S")                                  # cloud cuffs
            for dx in (-0.1, 0.1):
                L.blk((0.04, 0.05, 0.14), (0.5 + dx, y - 0.405, 0.13), pal="nose", uvflat=True)  # toe lines
        H.blk((0.3, 0.16, 0.12), (0.3, -1.86, 2.86), pal="S")                                 # brow tufts
        H.blk((0.22, 0.52, 0.42), (0.78, -1.4, 2.06), pal="P", top=(0.6, 1))                  # cheek fluff
    H.blk((0.56, 0.04, 0.6), (0.3, -1.735, 2.36), pal="A", uvflat=True)                       # cocoa eye patch
    H.blk((0.6, 0.86, 0.05), (0.34, -1.26, 2.84), pal="A")                                    # ... over the crown
    p.glowp("Body", (120, 200, 255)).blk((0.14, 0.06, 0.14), (0, -1.43, 1.3), rot=(0, 45, 0), pal="A")  # tag gem
    p.flatten_front("Head", 1.7, 2.9)


@detail
def d_GoldenRobin(p):
    p.pal.update(D=(226, 132, 26), claw=(90, 60, 40), mask=(150, 92, 44))
    B, H, T_ = p.parts["Body"], p.parts["Head"], p.parts["Tail"]
    with p.at((0, 0, 1.45), (4, 0, 0)):
        for z, xs in ((-0.24, (-0.32, 0.0, 0.32)), (-0.5, (-0.16, 0.16))):                    # chest feather scallops
            for x in xs:
                B.blk((0.3, 0.08, 0.24), (x, -0.86, z), pal="D", bot=(0.45, 1))
        B.blk((1.1, 1.0, 0.12), (0, 0.12, 0.85), pal="gold")                                  # back saddle plate
        B.blk((0.8, 0.7, 0.08), (0, 0.12, 0.93), pal="S")
        rivets(B, [(x, y, 0.92) for x in (-0.46, 0.46) for y in (-0.3, 0.54)], pal="D")
    for s in p.sides():
        claws(B, 0.3, -0.36, 0.24, sp=0.08, L=0.14, w=0.06)
        H.blk((0.05, 0.5, 0.14), (0.565, -0.74, 2.66), pal="mask")                           # eye-stripe
        W = p.parts["WingL" if s > 0 else "WingR"]
        tier(p, W, (0.7, 0.3, 2.0), (0, -12, 48), 3, 0.24, 0.28, 0.5, 0.34, -0.38, "S")      # covert tier
    p.parts["HeadGlow"].blk((0.18, 0.06, 0.18), (0, -1.1, 3.12), rot=(0, 45, 0), pal="A")    # forehead gem
    p.flatten_front("Head", 2.3, 3.2)
    widen(p, 1.15, out={"WingL": 0.12, "WingR": 0.12})


@detail
def d_CloudSlime(p):
    B, C = p.parts["Body"], p.parts["Crown"]
    Fc = p.face("Body")
    B.blk((0.3, 0.05, 0.1), (-0.58, -0.965, 2.0), pal="A", uvflat=True)                       # glossy shine
    B.blk((0.1, 0.05, 0.26), (-0.69, -0.965, 1.86), pal="A", uvflat=True)
    for s in p.sides():
        Fc.prism(star_pts(4, 0.1, 0.04), 0.04, (0.52, -1.045, 1.6), pal="star", axis="y")    # star sparkle in eyes
        for y, z, k in ((-0.35, 1.95, 0.2), (0.15, 1.45, 0.16), (0.5, 2.0, 0.12)):
            B.blk((k, k, k), (1.08, y, z), rot=(0, 0, 45), pal="L")                           # jelly bubbles
        for y in (-0.85, 0.85):
            B.blk((0.42, 0.38, 0.26), (1.02, y, 0.84), pal="A")                               # cloud corner puffs
        Pf = p.parts["PuffL" if s > 0 else "PuffR"]
        Pf.blk((0.1, 0.1, 0.18), (1.75, 0.0, 1.36), pal="S")                                  # raindrops
        Pf.blk((0.08, 0.08, 0.14), (1.88, -0.06, 1.18), pal="S")
    C.prism([(0, 0), (0.26, 0.13), (0.26, -0.13)], 0.1, (0.4, -0.12, 2.56), pal="cheek", axis="y")   # ribbon bow
    C.prism([(0, 0), (-0.26, -0.13), (-0.26, 0.13)], 0.1, (0.36, -0.12, 2.56), pal="cheek", axis="y")
    C.blk((0.1, 0.12, 0.1), (0.38, -0.12, 2.56), pal="cheek")
    p.flatten_front("Body", 1.0, 2.1)


@detail
def d_PrismFox(p):
    A = SPEC["PrismFox"][4]
    B, H, T_ = p.parts["Body"], p.parts["Head"], p.parts["Tail"]
    BG = p.glowp("Body", A)
    for z, h in ((1.0, 0.3), (1.35, 0.4), (1.7, 0.32)):                                       # crystal back shards
        BG.spike((0, 0.5 - (z - 1.3) * 0.14, z), (0, 0.82 - (z - 1.3) * 0.14, z + h), 0.2, 0.16, pal="A", sides=4)
    for s in p.sides():
        B.blk((0.36, 0.4, 0.36), (0.3, -0.62, 0.38), pal="D")                                 # dark socks
        B.blk((0.48, 0.5, 0.06), (0.58, -0.46, 0.27), pal="D")
        claws(B, 0.3, -0.88, 0.05, sp=0.11, L=0.1, w=0.07)
        p.face("Head").blk((0.06, 0.04, 0.22), (0.4, -0.825, 2.24), rot=(0, -18, 0), pal="D", flat=True)  # tear marks
        E = p.parts["EarL" if s > 0 else "EarR"]
        with p.at((0.36, -0.25, 2.8), (-6, 10, 0)):
            E.blk((0.16, 0.08, 0.3), (0, -0.17, 0.2), pal="C")                                # inner ear tufts
    B.blk((0.64, 0.12, 0.26), (0, -0.7, 0.8), pal="C", bot=(0.3, 1))                        # chest fluff wedge
    T_.blk((0.96, 0.86, 0.16), (0, 1.62, 1.58), rot=(-12, 0, 0), pal="D")                    # tail ring bands
    T_.blk((0.7, 0.94, 0.14), (0, 1.25, 0.6), rot=(-28, 0, 0), pal="D")
    p.flatten_front("Head", 2.0, 2.9)


@detail
def d_SkyUnicorn(p):
    B, H, L, M = p.parts["Body"], p.parts["Head"], p.parts["Legs"], p.parts["Mane"]
    B.blk((1.36, 1.2, 0.14), (0, 0.24, 2.3), pal="lav")                                       # broad saddle seat
    B.blk((0.6, 0.14, 0.22), (0, -0.36, 2.42), pal="gold")                                     # pommel
    B.blk((1.0, 0.14, 0.2), (0, 0.84, 2.42), pal="gold")                                       # cantle
    for s in p.sides():
        B.blk((0.06, 0.06, 0.46), (0.75, 0.24, 1.5), pal="gold")                              # stirrups
        B.blk((0.22, 0.24, 0.06), (0.77, 0.24, 1.27), pal="gold")
        B.prism(star_pts(5, 0.2, 0.09), 0.04, (0.67, 0.9, 1.62), pal="gold", axis="x")       # flank star mark
        for y in (-0.72, 0.9):
            raised = (s > 0 and y < 0)
            with p.at((0.42, y, 1.2), (24 if raised else 0, 0, 0)):
                L.blk((0.48, 0.52, 0.16), (0, 0, -0.88), pal="sky", bot=(1.1, 1.1))          # fetlock feathering
        p.face("Head").blk((0.05, 0.04, 0.12), (0.38, -1.9, 3.48), rot=(0, -30, 0), pal="eye", flat=True)  # lashes
        M.prism(star_pts(4, 0.14, 0.06), 0.04, (0.33, -0.62, 3.0), pal="gold", axis="x")    # mane star clips
    H.blk((0.82, 0.7, 0.14), (0, -1.98, 2.8), pal="S")                                          # rose muzzle band
    H.cyl(0.22, 0.1, (0, -1.6, 3.6), rot=(28, 0, 0), pal="gold", sides=6)                      # horn ring
    p.flatten_front("Head", 3.0, 3.7)
    widen(p, 1.14, out={"Legs": 0.07})


@detail
def d_RainbowPegasus(p):
    A = SPEC["RainbowPegasus"][5]
    B, L, T_ = p.parts["Body"], p.parts["Legs"], p.parts["Tail"]
    with p.at((0, 0, 1.8), (-12, 0, 0)):
        B.blk((1.12, 0.74, 0.1), (0, 0.4, 0.7), pal="gold")                                    # stepped saddle armour
        B.blk((0.74, 0.44, 0.08), (0, 0.4, 0.78), pal="S")
        rivets(B, [(x, -1.43, z) for x in (-0.5, 0.5) for z in (-0.2, 0.42)], pal="S")      # breastplate rivets
    for s in p.sides():
        W = p.parts["WingL" if s > 0 else "WingR"]
        tier(p, W, (0.62, 0.1, 2.35), (0, -48, 26), 3, 0.4, 0.5, 0.7, 0.44, -0.5, "P")        # white covert tier
        with p.at((0.62, 0.1, 2.35), (0, -48, 26)):
            W.blk((0.5, 0.38, 0.42), (0.3, 0, 0.02), pal="gold")                               # shoulder cap
        with p.at((0.46, 1.0, 1.4), (30, 0, 0)):
            L.prism([(0, 0), (0.32, 0.1), (0.46, 0.34), (0.12, 0.14)], 0.04, (0.23, 0.05, -0.85), pal="gold",
                    axis="x")                                                                 # hoof winglets
        with p.at((0.46, -0.8, 1.7), (-70, 0, 0)):
            with p.at((0, 0, -0.66), (100, 0, 0)):
                L.prism([(0, 0), (0.28, 0.1), (0.4, 0.3), (0.1, 0.12)], 0.04, (0.22, 0.05, -0.5), pal="gold",
                        axis="x")
    for i, (y, z) in enumerate(((2.24, 0.72), (2.34, 0.32))):                                 # longer rainbow tail
        T_.blk((0.42 - 0.06 * i, 0.44, 0.48), (0, y, z), rot=(-40, 0, 0), pal="r%d" % (i + 4))
    p.glowp("Head", A).blk((0.14, 0.06, 0.14), (0, -2.26, 4.12), rot=(0, 45, 0), pal="A")    # crown gem
    p.flatten_front("Head", 3.4, 4.0)
    widen(p, 1.3, out={"Legs": 0.2, "WingL": 0.22, "WingR": 0.22})


@detail
def d_SparkWolf(p):
    B, L, H, T_ = p.parts["Body"], p.parts["Legs"], p.parts["Head"], p.parts["Tail"]
    for y, z, h in ((-1.0, 1.74, 0.4), (-0.62, 1.74, 0.44), (-0.15, 1.72, 0.36), (0.3, 1.76, 0.32),
                    (0.72, 1.8, 0.26)):
        B.spike((0, y, z - 0.04), (0, y + 0.22, z + h), 0.3, 0.22, pal="D")                   # spiky fur crest
    for s in p.sides():
        B.prism(bolt_pts(0.36, 0.56), 0.04, (0.66, 0.0, 1.3), pal="S", axis="x")              # flank bolt stripe
        B.prism(zig(0.36, 0.7), 0.36, (0.72, -0.8, 1.42), pal="P", axis="y")                  # shoulder fur tufts
        claws(L, 0.5, -1.1, 0.07, sp=0.13, L=0.12, w=0.08)
        claws(L, 0.52, 0.55, 0.07, sp=0.13, L=0.1, w=0.08)
        L.blk((0.44, 0.5, 0.08), (0.5, -0.72, 0.42), pal="A")                                 # bolt bracelets
    with p.at((0, 1.1, 1.45), (28, 0, 0)):
        T_.spike((0, 0.3, 0.22), (0, 0.5, 0.56), 0.24, 0.18, pal="D")                          # tail spikes
        T_.spike((0, 0.72, 0.22), (0, 0.92, 0.5), 0.2, 0.16, pal="D")
    p.flatten_front("Head", 1.7, 2.3)
    p.warp(S.zstretch(0.25, 0.8, 0.85))                                                       # long legs, deep chest


@detail
def d_ThunderOwl(p):
    A = SPEC["ThunderOwl"][5]
    B, H = p.parts["Body"], p.parts["Head"]
    HG = p.parts["HeadGlow"]
    for s in p.sides():
        claws(B, 0.4, -0.55, 0.05, sp=0.1, L=0.14, w=0.07)
        HG.spike((0.6, -0.88, 2.98), (0.84, -0.84, 3.34), 0.12, pal="A")                       # crackling brow feathers
        H.prism(zig(0.3, 0.6), 0.5, (0.97, -0.2, 2.45), pal="P2", axis="y")                    # cheek ruffs
        W = p.parts["WingL" if s > 0 else "WingR"]
        with p.at((0.86, 0.2, 1.95), (0, -12, 34)):
            W.blk((1.05, 0.06, 0.1), (0.58, -0.08, -0.36), pal="gold")                        # gold covert bar
        tier(p, W, (0.86, 0.2, 1.95), (0, -12, 34), 3, 0.3, 0.32, 0.55, 0.34, -0.46, "P2")
        for z in (1.7, 1.3):                                                                    # back chevrons
            B.blk((0.6, 0.1, 0.12), (0.24, 0.86, z), rot=(0, 24, 0), pal="P2")
    H.blk((0.2, 0.08, 0.2), (0, -0.84, 3.05), rot=(0, 45, 0), pal="gold")                    # crest gem
    B.blk((1.3, 0.06, 0.07), (0, -0.73, 0.6), pal="P2")                                       # belly bars
    p.flatten_front("Head", 2.0, 3.0)
    widen(p, 1.15, out={"WingL": 0.14, "WingR": 0.14})


@detail
def d_LightningGriffin(p):
    B, L, H, T_ = p.parts["Body"], p.parts["Legs"], p.parts["Head"], p.parts["Tail"]
    with p.at((0, 0.15, 1.45), (-8, 0, 0)):
        B.blk((1.4, 1.3, 0.12), (0, 0.25, 0.53), pal="gold")                                   # saddle
        B.blk((1.04, 0.96, 0.1), (0, 0.25, 0.62), pal="D")
        rivets(B, [(x, 0.25, 0.6) for x in (-0.6, 0.6)], pal="claw")
    B.blk((1.46, 0.34, 0.86), (0, -0.62, 1.86), pal="head", bot=(0.7, 1))                     # feather ruff collar
    for x in (-0.48, 0.0, 0.48):
        B.blk((0.36, 0.12, 0.34), (x, -0.44, 2.05), rot=(-30, 0, 0), pal="head", bot=(0.4, 1))
    for s in p.sides():
        L.prism(bolt_pts(0.36, 0.5), 0.04, (0.8, 0.9, 1.0), pal="D", axis="x")                # haunch bolt stripes
        L.blk((0.42, 0.32, 0.2), (0.44, -0.8, 0.92), pal="head", bot=(0.6, 1))                # knee feather tufts
        W = p.parts["WingL" if s > 0 else "WingR"]
        tier(p, W, (0.62, -0.35, 2.0), (0, -66, 30), 3, 0.34, 0.46, 0.66, 0.4, -0.46, "P")
    with p.at((0, 1.25, 1.55), (-40, 0, 0)):
        T_.blk((0.32, 0.14, 0.32), (0, 0.1, 0), pal="gold")                                   # tail band
    wings = p.family("WingL") + p.family("WingR")

    def torso(v):                                                                             # deep chest, broad back
        t = min(1.0, max(0.0, (v.y + 0.5) / 1.0))                                            # 0 chest .. 1 hindquarters
        return S.Vector((v.x * 2.0, v.y, 2.0 + (v.z - 2.0) * (1.75 - 0.45 * t)))
    p.warp(torso, ["Body", "BodyGlow"])
    hp = S.Vector(p.parts["Head"].pivot)
    p.warp(lambda v: hp + (v - hp) * 1.3, p.family("Head"))                                   # bigger eagle head
    widen(p, 1.0, names=(), out={"Legs": 0.55, "WingL": 0.7, "WingR": 0.7})                 # legs at the corners
    body_y = S.ystretch(-0.6, 0.6, 0.7)                                                       # longer lion body

    def head_fwd(v):                                                                          # eagle head pushed forward
        v = body_y(v)
        if v.y < -0.9:
            v.y -= 0.35 * min(1.0, (-0.9 - v.y) / 0.35)
        return v
    p.warp(head_fwd, [n for n in p.parts if n not in wings])
    p.warp(S.zstretch(0.2, 0.9, 0.5), [n for n in p.parts if n not in wings])                 # taller legs
    p.warp(S.shift((0, 0.15, 0.5)), wings)
    p.flatten_front("Head", 2.3, 3.1)


@detail
def d_StormDragon(p):
    B, H, J, T_ = p.parts["Body"], p.parts["Head"], p.parts["Jaw"], p.parts["Tail"]
    with p.at((0, -0.35, 2.55), (-14, 0, 0)):
        B.blk((1.3, 0.92, 0.12), (0, 0.22, 0.86), pal="slate")                                 # back armour (rider)
        rivets(B, [(x, y, 0.94) for x in (-0.56, 0.56) for y in (-0.14, 0.58)], pal="P2")
        for z in (0.25, -0.15, -0.53):
            B.blk((0.6, 0.06, 0.06), (0, -0.9, z), pal="P2")                                  # cyan seams on the belly
    for s in p.sides():
        with p.at((0.9, -0.92, 2.25), (40, 0, 0)):
            for dx in (-0.12, 0.0, 0.12):
                B.spike((dx, -0.1, -0.82), (dx, -0.22, -1.04), 0.08, pal="claw")               # hand claws
        with p.at((0, -0.32, 0.26)):
            H.prism(zig(0.56, 0.9), 0.08, (0.63, -1.1, 4.05), pal="P2", axis="x")             # jagged cheek frills
            H.spike((0.44, -1.55, 3.82), (0.66, -1.1, 3.5), 0.14, pal="S")                    # chin spikes
    with p.at((0, 1.2, 1.35), (-14, 0, 0)):
        T_.blk((0.9, 0.2, 0.78), (0, 1.02, 0), pal="slate")                                    # tail rings
        with p.at((0, 1.05, 0), (24, 0, 0)):
            T_.blk((0.66, 0.18, 0.56), (0, 1.0, 0), pal="slate")
    p.flatten_front("Head", 4.0, 4.9)


@detail
def d_OrbitDrone(p):
    B, R_ = p.parts["Body"], p.parts["Ring"]
    BG = p.parts["BodyGlow"]
    for z in (1.28, 2.24):
        B.cyl(0.99, 0.08, (0, 0, z), pal="A", sides=8, start=22.5)                               # panel seam bands
    for s in p.sides():
        rivets(B, [(0.97, y, z) for y in (-0.3, 0.3) for z in (1.4, 2.1)], s=0.07, pal="A")      # bolts
        T_ = p.parts["ThrusterL" if s > 0 else "ThrusterR"]
        T_.blk((0.06, 0.44, 0.4), (2.12, 0, 2.12), pal="A", top=(1, 0.4))                        # pod fins
        T_.blk((0.44, 0.06, 0.4), (1.8, 0.32, 2.12), pal="A", top=(0.4, 1))
    B.cyl(0.16, 0.05, (0.4, 0.3, 2.68), pal="A", sides=6)                                        # dish antenna
    B.cyl(0.22, 0.06, (0.4, 0.3, 2.86), pal="panel", sides=6, r2=0.12)
    B.blk((0.05, 0.05, 0.2), (0.4, 0.3, 2.74), pal="A")
    for x, z in ((-0.16, 1.44), (0.0, 1.4), (0.16, 1.44)):
        BG.blk((0.12, 0.05, 0.06), (x, -0.885, z), pal="S")                                     # LED smile
    with p.at((0, 0, 1.45), (14, -8, 0)):
        for a in (45, 135, 225, 315):
            r = math.radians(a)
            R_.blk((0.2, 0.2, 0.28), (1.35 * math.cos(r), 1.35 * math.sin(r), 0), rot=(0, 0, a), pal="P")  # ring nodes
    p.flatten_front("Body", 1.5, 2.2)


@detail
def d_StarHamster(p):
    p.pal.update(D=(222, 120, 40))
    B, H, J, R_ = p.parts["Body"], p.parts["Head"], p.parts["Jetpack"], p.parts["Ring"]
    B.blk((0.52, 0.06, 0.28), (0, -0.735, 0.88), pal="titan")                                 # chest control panel
    for x, c in ((-0.14, "pink"), (0.0, "gold"), (0.14, "stripe")):
        B.blk((0.08, 0.05, 0.08), (x, -0.77, 0.88), pal=c, uvflat=True)
    B.prism(star_pts(5, 0.14, 0.06), 0.05, (0, -0.74, 0.5), pal="gold", axis="y")             # belt star badge
    for s in p.sides():
        with p.at((0.96, -0.15, 0.92), (0, -18, 0)):
            B.blk((0.4, 0.44, 0.1), (0, 0, -0.24), pal="stripe")                              # glove cuffs
        B.blk((0.52, 0.1, 0.1), (0.48, -0.45, 0.14), pal="stripe")                            # boot toe caps
        J.blk((0.08, 0.42, 0.5), (0.6, 1.12, 1.3), pal="stripe", top=(1, 0.4))               # jetpack fins
        J.cyl(0.21, 0.08, (0.3, 1.05, 0.68), pal="stripe", sides=8)                          # tank caps
        for dz in (0.05, -0.06):
            p.face("Head").blk((0.3, 0.04, 0.03), (0.86, -0.69, 2.02 + dz), pal="white", flat=True)  # whiskers
    H.blk((0.3, 0.06, 0.52), (0, -0.76, 2.84), pal="D")                                       # forehead stripe
    H.blk((0.3, 0.7, 0.06), (0, -0.36, 3.08), pal="D")
    R_.blk((0.06, 0.06, 0.42), (0.5, -0.86, 3.42), pal="titan")                               # helmet antenna
    p.parts["RingGlow"].blk((0.14, 0.14, 0.14), (0.5, -0.86, 3.68), rot=(45, 0, 45), pal="A")
    p.flatten_front("Head", 1.8, 2.9)


@detail
def d_MechaDog(p):
    B, H, L = p.parts["Body"], p.parts["Head"], p.parts["Legs"]
    B.blk((1.6, 1.3, 0.1), (0, 0.6, 2.29), pal="S")                                           # flat back deck (rider)
    rivets(B, [(x, y, 2.36) for x in (-0.7, 0.7) for y in (0.05, 1.15)], pal="chrome")
    for s in p.sides():
        rivets(B, [(1.0, y, z) for y in (-0.9, 1.1) for z in (1.36, 2.0)], s=0.08, pal="titan")  # side bolts
        for y in (-0.4, 0.6):
            B.blk((0.04, 0.05, 0.8), (1.0, y, 1.66), pal="titan")                             # panel lines
        B.blk((0.22, 0.96, 0.28), (1.04, -0.86, 1.72), pal="S")                                # stepped shoulder plates
        B.blk((0.3, 0.8, 0.26), (1.08, -0.86, 1.42), pal="P")                                   # (seam between them)
        rivets(B, [(1.24, -0.86 + d, 1.42) for d in (-0.25, 0.25)], s=0.08, pal="chrome")
        rivets(B, [(1.16, -0.86 + d, 1.76) for d in (-0.3, 0.3)], s=0.07, pal="titan")
        for y in (-0.86, 1.0):
            claws(L, 0.8, y - 0.44, 0.08, sp=0.18, L=0.14, w=0.1, pal="chrome")              # chrome toe claws
        B.blk((0.1, 0.62, 0.1), (0.45, -1.2, 2.3), rot=(30, 0, 0), pal="chrome")             # neck hydraulics
    H.blk((0.92, 0.5, 0.1), (0, -2.4, 2.06), pal="titan")                                      # chin plate
    p.flatten_front("Head", 2.1, 3.1)
    p.warp(S.shift((0, -0.55, 0.15)), p.family("Head"))                                          # head forward on a neck
    B.cyl(0.34, 0.55, (0, -1.42, 2.32), rot=(90, 0, 0), pal="titan", sides=8, start=22.5)       # neck joint
    B.cyl(0.4, 0.1, (0, -1.42, 2.32), rot=(90, 0, 0), pal="chrome", sides=8, start=22.5)
    with p.at((0, 1.42, 1.9), (40, 0, 0)):                                                        # tail antenna collars
        for y in (0.36, 0.72, 1.06):
            p.parts["Tail"].blk((0.32, 0.07, 0.32), (0, y, 0), pal="chrome")
    p.warp(S.zstretch(0.28, 0.85, 1.0))                                                         # raised stance


@detail
def d_AstroCat(p):
    A = SPEC["AstroCat"][5]
    B, H, T_ = p.parts["Body"], p.parts["Head"], p.parts["Tail"]
    BG = p.glowp("Body", A)
    B.blk((0.9, 0.4, 0.9), (0, 0.86, 2.0), pal="boot")                                         # backpack
    B.blk((0.94, 0.1, 0.12), (0, 0.86, 2.3), pal="gold")
    for s in p.sides():
        B.blk((0.52, 0.9, 0.3), (0.82, 0.05, 2.72), rot=(0, -15, 0), pal="gold")                # shoulder pads
        rivets(B, [(0.82, -0.3, 2.86), (0.82, 0.4, 2.86)], s=0.08, pal="boot")
        B.cyl(0.14, 0.24, (0.25, 0.92, 1.44), pal="gold", sides=6, r2=0.18)                   # pack nozzles
        BG.blk((0.4, 0.04, 0.1), (0.42, -0.425, 0.12), pal="A")                                # boot glow strips
        with p.at((0.56, -0.05, 4.18), (-4, 8, 0)):
            H.blk((0.62, 0.3, 0.12), (0.02, 0, 0.12), pal="gold")                              # ear cuffs
    B.blk((0.32, 0.06, 0.22), (0, -0.7, 1.3), pal="boot")                                      # belt badge
    BG.blk((0.12, 0.05, 0.1), (0, -0.735, 1.3), pal="A")
    H.prism([(-0.32, 0), (0.32, 0), (0.32, 0.16), (0.16, 0.08), (0, 0.28), (-0.16, 0.08), (-0.32, 0.16)], 0.1,
            (0, -0.62, 4.24), pal="gold", axis="y")                                            # tiara
    p.parts["HeadGlow"].blk((0.12, 0.05, 0.12), (0, -0.68, 4.34), rot=(0, 45, 0), pal="A")
    with p.at((0, 0.7, 1.4), (20, 0, 0)):                                                       # tail rings
        T_.blk((0.38, 0.14, 0.38), (0, 0.6, 0), pal="gold")
        with p.at((0, 0.85, 0), (40, 0, 0)):
            T_.blk((0.36, 0.14, 0.36), (0, 0.55, 0), pal="gold")
    p.flatten_front("Head", 3.0, 4.1)


@detail
def d_AlienJelly(p):
    B = p.parts["Body"]
    BG = p.parts["BodyGlow"]
    Fc = p.face("Body")
    BG.blk((0.28, 0.12, 0.3), (0, -1.06, 3.2), pal="eye")                                      # third eye
    Fc.blk((0.08, 0.12, 0.18), (0, -1.08, 3.18), pal="eye", flat=True)
    Fc.blk((0.08, 0.12, 0.08), (0.07, -1.1, 3.28), pal="shine", flat=True)
    for s in p.sides():
        B.blk((0.08, 0.08, 0.5), (0.3, 0, 4.04), rot=(0, 15, 0), pal="D")                       # antennae
        BG.blk((0.2, 0.2, 0.2), (0.37, 0, 4.32), rot=(45, 0, 45), pal="S")
    for a in (22.5, 67.5, 112.5, 157.5, 202.5, 337.5):                                         # bell ridges
        with p.at((0, 0, 2.92), (0, 0, a)):
            B.blk((0.1, 0.1, 0.62), (1.16, 0, 0), rot=(0, -12.7, 0), pal="D")
    for k in range(8):                                                                          # frill skirt
        with p.at((0, 0, 1.98), (0, 0, 22.5 + 45 * k)):
            B.blk((0.42, 0.08, 0.3), (0, -1.24, 0), pal="L2", bot=(0.5, 1))
    p.flatten_front("Body", 2.6, 3.5)


@detail
def d_MoonRabbit(p):
    B, H = p.parts["Body"], p.parts["Head"]
    B.blk((1.6, 0.9, 0.26), (0, 0.98, 2.3), pal="S")                                            # stepped seat platform
    B.blk((1.76, 0.5, 0.14), (0, 1.12, 2.1), pal="trim")                                        # lower step
    B.blk((1.4, 0.72, 0.14), (0, 0.98, 2.5), pal="inner")                                       # padded cushion
    B.blk((1.64, 0.08, 0.1), (0, 1.45, 2.46), pal="gold")                                       # gold rail
    B.blk((1.54, 1.28, 0.14), (0, 0.02, 1.1), pal="trim")                                       # belt
    for dz in (0.5, 0.0, -0.5):                                                                 # moon-phase discs
        B.cyl(0.18 - 0.06 * abs(dz), 0.08, (0, 0.81 + dz * 0.139, 1.4 + dz), rot=(-98, 0, 0), pal="gold",
              sides=8)
    for s in p.sides():
        for dx in (-0.12, 0.12):
            B.blk((0.05, 0.05, 0.14), (0.7 + dx, -0.98, 0.15), pal="pink", uvflat=True)         # toe lines
        E = p.parts["EarL" if s > 0 else "EarR"]
        with p.at((0.44, -0.02, 3.58), (-8, 14, 0)):
            E.blk((0.58, 0.28, 0.1), (0, 0.04, 0.3), pal="gold")                                # gold ear rings
    p.parts["HeadGlow"].prism(crescent(0.16, 0.13, 0.07, rot=90), 0.04, (0, -0.94, 3.5), pal="A", axis="y")  # brow moon
    p.flatten_front("Head", 2.5, 3.5)


@detail
def d_CraterGolem(p):
    B = p.parts["Body"]
    BG = p.parts["BodyGlow"]
    for x, z, r in ((-0.6, 3.1, 0.28), (0.55, 2.4, 0.22), (0.1, 3.3, 0.18)):                     # back craters
        B.ring(r * 0.62, r, 0.08, (x, 1.0, z), rot=(90, 0, 0), pal="P2", sides=6)
        B.cyl(r * 0.62, 0.04, (x, 0.99, z), rot=(90, 0, 0), pal="dark", sides=6)
    for x, y, h in ((0.7, 0.4, 0.6), (0.95, 0.55, 0.4), (-0.75, 0.5, 0.5)):                     # crystal clusters
        BG.spike((x, y, 3.6), (x * 1.15, y + 0.15, 3.6 + h), 0.2, pal="A")
    B.blk((2.06, 1.46, 0.2), (0, 0.15, 1.7), pal="gold")                                         # stepped gold belt
    B.blk((0.5, 0.1, 0.34), (0, -0.6, 1.7), pal="gold")
    for s in p.sides():
        for dx in (-0.28, 0.0, 0.28):
            B.blk((0.22, 0.14, 0.2), (0.64 + dx, -0.62, 0.12), pal="P2")                         # stone toes
        Ar = p.parts["ArmL" if s > 0 else "ArmR"]
        big = 1.0 if s > 0 else 1.22
        with p.at((1.62, 0.05, 3.25)):
            Ar.blk((0.8, 0.88, 0.12), (0.22, -0.06, -1.2), pal="S")                                # forearm rune band
            for dx in (-0.24, 0.0, 0.24):
                Ar.spike((0.26 + dx * big, -0.12 - 0.62 * big, -2.0), (0.26 + dx * big, -0.12 - 0.9 * big, -2.0),
                         0.14, pal="ice")                                                        # knuckle spikes
    p.flatten_front("Head", 3.5, 4.3)


@detail
def d_LunarWolf(p):
    A = SPEC["LunarWolf"][5]
    B, T_ = p.parts["Body"], p.parts["Tail"]
    with p.at((0, 0.1, 1.95), (-8, 0, 0)):
        rivets(B, [(x, y, 0.75) for x in (-0.56, 0.56) for y in (-0.38, 0.98)], pal="gold")     # armour rivets
        B.blk((1.34, 0.12, 0.1), (0, 1.1, 0.7), pal="gold")
    for s in p.sides():
        B.blk((0.6, 0.66, 0.3), (0.66, -0.9, 0.62), pal="gold")                                  # greaves
        B.blk((0.5, 0.6, 0.26), (0.72, 1.18, 0.62), pal="gold")
        B.blk((0.3, 1.0, 0.6), (0.95, -1.05, 2.5), pal="S")                                      # pauldrons
        B.blk((0.32, 1.02, 0.08), (0.96, -1.05, 2.2), pal="gold")
    for y in (-0.72, -0.42):
        B.spike((0, y, 3.12), (0, y + 0.3, 3.5), 0.3, 0.2, pal="D")                             # neck ruff spikes
    p.parts["HeadGlow"].prism(star_pts(4, 0.14, 0.06), 0.04, (0, -2.17, 3.84), pal="A", axis="y")  # star mark
    p.glowp("Body", A).prism(crescent(0.22, 0.18, 0.1, rot=90), 0.04, (0, -1.7, 2.1), pal="A", axis="y")  # chest moon
    for side in (-1, 1):                                                                         # gold plume rings
        with p.at((0.18 * side, 1.3, 2.3), (34, 0, 16 * side)):
            T_.blk((0.54, 0.14, 0.54), (0, 0.8, 0), pal="gold")
    p.flatten_front("Head", 3.2, 4.0)


@detail
def d_GalaxyShark(p):
    B = p.parts["Body"]
    rivets(B, [(x, y, 3.43) for x in (-0.66, 0.66) for y in (-0.92, 0.02)], pal="S")
    rivets(p.parts["Head"], [(x, y, 3.02) for x in (-0.48, 0.48) for y in (-1.85, -1.15)], pal="S")
    p.flatten_front("Head", 1.5, 2.9)
    prof = ((-3.0, 1.5), (-2.1, 2.0), (-1.2, 2.4), (1.4, 2.4), (2.6, 1.9), (3.3, 1.0))         # width factor along y

    def barrel(v):
        y = v.y
        f = prof[0][1] if y <= prof[0][0] else prof[-1][1]
        for (y0, f0), (y1, f1) in zip(prof, prof[1:]):
            if y0 <= y <= y1:
                f = f0 + (f1 - f0) * (y - y0) / (y1 - y0)
        return S.Vector((v.x * f, v.y, v.z))
    p.warp(barrel, [n for n in p.parts if not n.startswith("Fin")])
    widen(p, 1.0, names=(), out={"FinL": 1.18, "FinR": 1.18})


@detail
def d_CosmicLion(p):
    B, T_ = p.parts["Body"], p.parts["Tail"]
    BG = p.parts["BodyGlow"]
    B.blk((1.6, 1.4, 0.12), (0, 0.6, 2.76), pal="P")                                              # stepped gold saddle
    B.blk((1.2, 1.0, 0.1), (0, 0.6, 2.86), pal="D")
    rivets(B, [(x, 0.6, 2.84) for x in (-0.7, 0.7)], pal="cream")
    for s in p.sides():
        for (y0, z0), (y1, z1) in (((0.0, 2.3), (0.5, 2.0)), ((0.5, 2.0), (1.1, 2.25)), ((1.1, 2.25), (1.4, 1.75))):
            cy, cz = (y0 + y1) / 2, (z0 + z1) / 2
            ang = math.degrees(math.atan2(z1 - z0, y1 - y0))
            B.blk((0.04, math.hypot(y1 - y0, z1 - z0), 0.05), (0.96, cy, cz), rot=(ang, 0, 0), pal="P")  # constellation
        for y, z in ((0.0, 2.3), (0.5, 2.0), (1.1, 2.25)):
            BG.blk((0.06, 0.13, 0.13), (0.97, y, z), rot=(45, 0, 0), pal="A")
        BG.blk((0.12, 0.05, 0.12), (0.78, -1.46, 0.95), rot=(0, 45, 0), pal="A")                 # bracer gems
        claws(B, 0.84, 0.7, 0.1, sp=0.2, L=0.16, w=0.12)                                         # hind claws
    with p.at((0, 1.65, 2.4), (30, 0, 0)):
        T_.blk((0.4, 0.14, 0.4), (0, 0.8, 0), pal="P")                                            # tail rings
        with p.at((0, 0.85, 0), (30, 0, 0)):
            T_.blk((0.36, 0.14, 0.36), (0, 0.7, 0), pal="P")
    p.flatten_front("Head", 2.9, 3.9)


@detail
def d_StarlightPhoenix(p):
    B = p.parts["Body"]
    HG = p.parts["HeadGlow"]
    HG.ring(0.86, 0.98, 0.06, (0, 0.12, 3.62), rot=(90, 0, 0), pal="A", sides=12)              # star halo
    HG.blk((0.14, 0.06, 0.14), (0, -1.02, 4.0), rot=(0, 45, 0), pal="A")                          # crest gem
    with p.at((0, 0.1, 2.3), (-14, 0, 0)):
        B.blk((1.2, 1.1, 0.2), (0, -0.05, 0.86), pal="gold", bot=(1.05, 1.05))                   # gold neck collar
        for x in (-0.4, 0.0, 0.4):
            B.blk((0.28, 0.1, 0.34), (x, -0.62, 0.7), pal="S2", bot=(0.3, 1))
        for s in p.sides():
            for y, z, x in ((-0.2, 0.2, 0.65), (0.2, 0.2, 0.65), (0.0, -0.25, 0.6), (0.35, -0.25, 0.6)):
                B.blk((0.1, 0.3, 0.32), (x, y, z), pal="crim", bot=(1, 0.3))                   # flame scallops (flush)
    for s in p.sides():
        claws(B, 0.32, -0.16, 1.02, sp=0.09, L=0.14, w=0.07)
        W = p.parts["WingL" if s > 0 else "WingR"]
        tier(p, W, (0.62, 0.0, 2.9), (0, -50, 22), 5, 0.3, 0.4, 0.8, 0.42, -0.52, "m2")
    p.flatten_front("Head", 3.2, 4.0)
    widen(p, 1.25, out={"WingL": 0.18, "WingR": 0.18})


@detail
def d_NebulaDragon(p):
    B, H, T_ = p.parts["Body"], p.parts["Head"], p.parts["Tail"]
    BG = p.parts["BodyGlow"]
    with p.at((0, -0.35, 2.6), (-14, 0, 0)):
        B.blk((1.4, 1.0, 0.12), (0, 0.2, 0.9), pal="S")                                           # stepped gold back armour
        B.blk((1.0, 0.7, 0.1), (0, 0.2, 0.99), pal="S2")
        rivets(B, [(x, y, 0.98) for x in (-0.6, 0.6) for y in (-0.2, 0.6)], pal="P2")
        for z in (0.25, -0.15, -0.53):
            BG.blk((0.5, 0.05, 0.05), (0, -0.92, z), pal="A")                                    # glowing belly seams
    p.parts["CrownGlow"].ring(0.6, 0.68, 0.05, (0, -1.3, 6.12), rot=(8, 0, 0), pal="A", sides=10)  # constellation halo
    for s in p.sides():
        H.prism(zig(0.5, 0.8), 0.08, (0.66, -1.3, 4.3), pal="S", axis="x")                     # gold cheek fins
        B.blk((0.8, 0.9, 0.2), (0.84, 0.36, 1.66), rot=(-15, 0, 0), pal="S")                      # knee greaves
    with p.at((0, 1.2, 1.35), (-14, 0, 0)):
        T_.blk((0.9, 0.18, 0.78), (0, 1.02, 0), pal="S")                                          # gold tail rings
        with p.at((0, 1.05, 0), (24, 0, 0)):
            T_.blk((0.66, 0.16, 0.56), (0, 1.0, 0), pal="S")
    p.flatten_front("Head", 4.3, 5.1)


# ================================================================================================ main

def build(pid, views=True):
    S.new_scene()
    p = BUILDERS[pid]()
    if pid in DETAILS:
        DETAILS[pid](p)
    data = p.finish(OUT)
    print("PET %s tris %d h %.2f len %.2f w %.2f parts %s" % (pid, data["tris"], data["height"], data["length"],
                                                              data["width"], [e["name"] for e in data["parts"]]))
    if views:
        os.makedirs(QA, exist_ok=True)
        S.views_sheet(OUT, pid, os.path.join(QA, pid + "_views.png"))
    return data


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ids = [a for a in argv if a in SPEC]
    if not ids and "lineup" not in argv:
        ids = [i for i in ORDER if i in BUILDERS]
    for pid in ids:
        if pid not in BUILDERS:
            print("SKIP %s (no builder yet)" % pid)
            continue
        build(pid, "noviews" not in argv)
    if "lineup" in argv:
        import stud_lineup
        stud_lineup.run(OUT, QA, ORDER, SPEC)


if __name__ == "__main__":
    main()
