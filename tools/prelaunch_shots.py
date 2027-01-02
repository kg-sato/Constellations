"""Coordinator only, Studio in EDIT mode: the >= 50 pre-launch photos of tech spec M4 (qa/prelaunch/NN_name.png).
Stages avatars / pets / lighting with tools/gates/prelaunch_stage.luau, shoots with screen_capture from fixed cameras,
then clears the stage (call before save_place; nothing staged is meant to be saved).
    python tools/prelaunch_shots.py [prefix ...]     e.g. "hub" "zone" "hero" (default: all)"""
import json, math, os, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
import studio_win  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = pathlib.Path(os.environ.get("SHOTS_OUT") or ROOT / "qa" / "prelaunch")  # SHOTS_OUT: write a fresh set elsewhere
STAGE = (ROOT / "tools" / "gates" / "prelaunch_stage.luau").read_text(encoding="utf-8")
ORIGIN = (0.0, 12.0, -90.0)
A = math.radians(20)
ZONE_MID = [450, 1425, 2525, 3700, 4875, 5900]  # Day 3: 1.5x sections (0-900-1950-3100-4300-5450-6350)
WINGS = ["FeatherStarter", "PrismFeathers", "ThunderWings", "AeroJets", "LunarShards", "GalaxyWings"]
ZONE_PETS = [["SkyChick", "WindBunny", "CloudPuppy", "GoldenRobin"], ["CloudSlime", "PrismFox", "SkyUnicorn", "RainbowPegasus"],
             ["SparkWolf", "ThunderOwl", "LightningGriffin", "StormDragon"], ["OrbitDrone", "StarHamster", "MechaDog", "AstroCat"],
             ["AlienJelly", "MoonRabbit", "CraterGolem", "LunarWolf"], ["GalaxyShark", "CosmicLion", "StarlightPhoenix", "NebulaDragon"]]
HUB_Y = 2.0
AV_Y = HUB_Y + 3.0  # R15 root centre above the floor top


def wp(s, ox=0.0, oy=0.0):
    return [ORIGIN[0] + ox, ORIGIN[1] + math.sin(A) * s + oy, ORIGIN[2] - math.cos(A) * s]


def stage(spec):
    return studio.run(STAGE.replace("__SPEC__", json.dumps(spec)), "Edit").strip()[-60:]


SHOTS = []  # (name, stage spec or None = keep, camera, look)
ZONES_SRC = (ROOT / "src" / "shared" / "Config" / "ZonesConfig.luau").read_text(encoding="utf-8")


# Day 4: each section has its own painted sky, clock and colour grade (EventSky.luau SECTIONS), staged with the lighting
SECTION_SKY = re.findall(r"Clock = ([\d.]+), Look = \{ TintColor = Color3\.fromRGB\((\d+), (\d+), (\d+)\), Brightness = ([-\d.]+), "
                         r"Contrast = ([-\d.]+), Saturation = ([-\d.]+) \},\s*Sky = \{ ((?:\"\d+\",? ?)+)\}",
                         (ROOT / "src" / "client" / "Flight" / "EventSky.luau").read_text(encoding="utf-8"))
assert len(SECTION_SKY) == 6, len(SECTION_SKY)


def zone_light(i, spec=None):
    """Day 2 P7: stage zone i's real ZonesConfig Lighting (what LightingFx tweens to in flight) on top of spec, so the
    section photos show S4-6 at dusk / night / space instead of the edit-mode daytime."""
    body = re.findall(r"Lighting = \{([^}]*)\}", ZONES_SRC)[i - 1]
    vals = {}
    for k, v in re.findall(r"(\w+) = (c\([\d, ]+\)|[\d.]+)", body):
        vals[k] = [int(x) for x in re.findall(r"\d+", v)] if v.startswith("c(") else float(v)
    out = dict(spec or {"avatars": [], "pets": []})
    out["lighting"] = {k: vals[k] for k in ("ClockTime", "Ambient", "OutdoorAmbient", "FogEnd", "Brightness") if k in vals}
    out["atmo"] = [vals["AtmosphereColor"], vals["AtmosphereDecay"], vals["AtmosphereDensity"]]
    c = SECTION_SKY[i - 1]
    out["lighting"]["ClockTime"] = float(c[0])  # the section holds an afternoon clock: the engine darkens a custom sky at night
    out["tint"] = [[int(c[1]), int(c[2]), int(c[3])], float(c[4]), float(c[5]), float(c[6])]
    out["sky"] = re.findall(r"\d+", c[7])
    return out


def sharpness(path):
    """Mean edge strength of the frame's centre, where the staged avatar and wings sit."""
    from PIL import Image, ImageFilter, ImageStat
    im = Image.open(path).convert("L")
    w, h = im.size
    return ImageStat.Stat(im.crop((w * 0.3, h * 0.2, w * 0.7, h * 0.8)).filter(ImageFilter.FIND_EDGES)).mean[0]



def add(name, cam, look, spec=None):
    SHOTS.append((name, spec, cam, look))


# hub, no stage
EMPTY = {"avatars": [], "pets": []}
add("hub_wide", [0, 80, 120], [0, 0, -40], EMPTY)
add("hub_wide_left", [-110, 60, 70], [0, 0, -30])
add("hub_wide_right", [110, 60, 70], [0, 0, -30])
add("hub_from_runway", [0, 45, -150], [0, 0, 0])
add("hub_low", [0, 11, -5], [0, 14, -60])
add("pad_close", [22, 14, -45], [0, 2, -80])
add("pad_top", [0, 40, -55], [0, 0, -80])
# Wing Shop at (28, 2, -26) beside the spawn (WorldConfig.Hub, Day 9); the shrine across from it went on Day 15
add("wingshop", [0, 16, 2], [28, 10, -26])
add("wingshop_front", [8, 12, -13], [28, 9, -26])
add("train_rig", [-36, 11, -56], [-47.8, 6, -69.5])  # Day 15: plot 1's training pinwheel, ring and fence sign, from the gate
add("eggs_left", [-20, 14, -20], [-30, 3, -70])
add("eggs_right", [20, 14, -20], [30, 3, -70])
add("plots_left", [-5, 45, 5], [-66, 2, -35])
add("plots_right", [5, 45, 5], [66, 2, -35])
add("plots_south", [0, 45, -25], [0, 2, 38])
add("plot_close", [-34, 18, -58], [-66, 3, -58])
# corridor sections, and mid-air views down past the tunnel (Day 3: no ground slabs)
GATE_S = [900, 1950, 3100, 4300, 5450]  # arch gates at the start of sections 2..6 (path distance)
for i, s in enumerate(ZONE_MID, 1):
    add(f"zone{i}_ahead", wp(s - (60 if i == 5 else 90), 0, 18 if i == 5 else 22), wp(s + 120), zone_light(i))  # zone 5: a storm cloud sits at -90
    if i > 1:  # side views were empty sky; frame the section's arch gate instead
        g = GATE_S[i - 2]
        add(f"zone{i}_gate", wp(g - 32, 12, 16), wp(g, 0, 12), zone_light(i))
for i, s in enumerate(ZONE_MID, 1):  # replaces the old ground{i} slab stills: open sky / cloud sea under the corridor
    add(f"sky{i}", wp(s - 60, 30, -10), wp(s + 160, 0, -160), zone_light(i))
# hero: avatar with each wing tier on the pad, then flying through its section
for t, w in enumerate(WINGS, 1):  # back 3/4 on the open floor, facing the runway and gate (the pad glow hid the body)
    # 14 studs back and above the shoulders: the baked shells are bigger than the old wings, which a 11-stud camera cropped
    add(f"hero_hub_t{t}", [4, AV_Y + 5, -22], [0, AV_Y + 3, -35], {"avatars": [{"pos": [0, AV_Y, -35], "yaw": 0, "wing": w}], "pets": []})
for t, w in enumerate(WINGS, 1):
    s = ZONE_MID[t - 1]
    av = wp(s, 0, 5)
    # high chase camera: the wings' top faces and the section's corridor ahead (from straight above it saw only fog;
    # level behind it saw mostly the legs)
    add(f"hero_fly_z{t}", wp(s - 9, 3, 12), wp(s + 18, 0, 4), zone_light(t, {"avatars": [{"pos": av, "yaw": 0, "wing": w, "tilt": 70}], "pets": []}))
# pets: section lineups on the hub floor, then the REF-197 size shot and the rarity showcase
for i, pets in enumerate(ZONE_PETS, 1):
    # 6.5 studs apart and a 14-stud camera: at 9 apart from 19 studs the row read small, with half the frame empty floor
    spec = {"avatars": [], "pets": [{"id": p, "pos": [(k - 1.5) * 6.5, HUB_Y, -25], "yaw": 180} for k, p in enumerate(pets)]}
    add(f"pets_zone{i}", [0, 7, -5], [0, 4, -25], spec)  # the daily chest stands at z 3 (Day 9)
# REF-197: the avatar stands beside (not in front of) the pet, camera low and far enough that the 2.5x pet towers
add("colossal_secret", [12, 6, -4], [-3, 8, -30], {"avatars": [{"pos": [2, AV_Y, -33], "yaw": 110, "wing": "FeatherStarter"}],
                                                   "pets": [{"id": "NebulaDragon", "pos": [-7, HUB_Y, -31], "yaw": 200, "scale": 2.5}]})
add("colossal_secret_low", [9, 4, -12], [-3, 9.5, -31])
add("giant_pegasus", [12, 7, -6], [0, 6, -26], {"avatars": [{"pos": [7, AV_Y, -33], "yaw": 200, "wing": "PrismFeathers"}],
                                                "pets": [{"id": "RainbowPegasus", "pos": [-4, HUB_Y, -28], "yaw": 160, "scale": 1.75}]})
# Day 6: closer together, turned to a three-quarter view and shot from further back: the real animals are slim
# head-on, and the Storm Dragon and the Phoenix were cut by the frame's edges
add("mythic_row", [0, 9, -6], [0, 5, -38], {"avatars": [], "pets": [{"id": p, "pos": [(k - 1.5) * 10.5, HUB_Y, -38], "yaw": 150, "scale": 1.3}
                                                                     for k, p in enumerate(["StormDragon", "AstroCat", "LunarWolf", "StarlightPhoenix"])]})
# REF-196 event contrast: the real Major Sky Event look (EventSky.luau: LOOKS grade, SKYBOX faces, ATMO haze, 14:00 clock hold,
# Zeus Storm bolts) on shots that also exist without the event
EVENT_SRC = (ROOT / "src" / "client" / "Flight" / "EventSky.luau").read_text(encoding="utf-8")


def event(ev, extra=None):
    m = re.search(ev + r" = \{ TintColor = Color3\.fromRGB\((\d+), (\d+), (\d+)\), Brightness = ([-\d.]+), "
                       r"Contrast = ([-\d.]+), Saturation = ([-\d.]+) \}", EVENT_SRC)
    ids = re.findall(r"\d+", re.search(ev + r" = \{ ((?:\"\d+\",? ?)+)\}", EVENT_SRC).group(1))
    h = re.search(ev + r" = \{ AtmosphereColor = Color3\.fromRGB\((\d+), (\d+), (\d+)\), "
                       r"AtmosphereDecay = Color3\.fromRGB\((\d+), (\d+), (\d+)\)(?:, AtmosphereDensity = ([\d.]+))? \}", EVENT_SRC)
    spec = {"avatars": [], "pets": [], "tint": [[int(m[1]), int(m[2]), int(m[3])], float(m[4]), float(m[5]), float(m[6])],
            "sky": ids, "lighting": {"ClockTime": 14}, "atmo": [[int(h[1]), int(h[2]), int(h[3])], [int(h[4]), int(h[5]), int(h[6])]] + ([float(h[7])] if h[7] else [])}
    spec.update(extra or {})
    return spec


s, g = ZONE_MID[2], GATE_S[1]
add("event_storm_gate", wp(g - 32, 12, 16), wp(g, 0, 12), event("Storm", {"bolts": [{"from": wp(g + 150, -60, 240), "seed": 3}]}))  # = zone3_gate
av = wp(s, 0, 5)
add("event_storm_fly", wp(s - 14, 4, 10), wp(s + 60, 0, 12), event("Storm", {  # chase cam: avatar close, bolts ahead
    "avatars": [{"pos": av, "yaw": 0, "wing": "ThunderWings", "tilt": 70}],
    "bolts": [{"from": wp(s + 110, -45, 95), "seed": 7}, {"from": wp(s + 150, 55, 110), "seed": 11}]}))
add("event_eclipse_hub", [-30, 38, 125], [20, 62, -60], event("Eclipse"))  # pitched up enough to hold the black sun (32 deg right, 18 deg up; aim 8 deg up so the whole disc fits)
add("event_solar_hub", [0, 80, 120], [0, 0, -40], event("Solar"))
add("event_eclipse_ahead", [0, 30, 40], [0, 160, -300], event("Eclipse"))
add("event_eclipse_spawn", [0, 9, 26], [0, 16, -60], event("Eclipse"))  # Day 2 P6: what a player sees at spawn
# Day 2 P7: one framing beat per section (Corridor.buildBeats spacing), from 70 studs before it, under zone lighting
ZONE_S = [0, 900, 1950, 3100, 4300, 5450, 6350]
for i, beat in enumerate([1, 1, 2, 1, 2, 1], 1):
    s0 = max(ZONE_S[i - 1], 70)
    span = ZONE_S[i] - s0
    b = s0 + span * (beat - 0.5) / max(2, span // 100)
    add(f"frame_z{i}", wp(b - 120, 0, 14), wp(b + 20, 0, 8), zone_light(i, {"avatars": [], "pets": [], "flash": True}))


def main():
    want = sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    studio_win.run("show")
    # 1920x1080 device so every photo is 16:9 whatever the Studio panel layout is
    print("device", studio.run('local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("hd_1080") '
                               'task.wait(1.5) return tostring(s:GetResolutionAsync())', "Edit")[-40:])
    last = None
    try:
        for i, (name, spec, cam, look) in enumerate(SHOTS, 1):
            if spec is not None:
                last = spec
            if want and not any(name.startswith(w) for w in want):
                continue
            print(name, stage(last or EMPTY))
            out = OUT / f"{i:02d}_{name}.png"
            os.environ["STUDIO_SHOT"] = str(out)
            r = studio.call("screen_capture", {"capture_id": name, "camera_position": cam, "look_at_position": look})
            print("  ", r[-60:].replace("\n", " "))
            if name.startswith("hero_") and out.exists():
                # the wing texture sometimes still renders at a blurry low mip after the preload (37_hero_hub_t4):
                # shoot again and keep the sharper frame
                retry = out.with_name(out.stem + "_b.png")
                os.environ["STUDIO_SHOT"] = str(retry)
                studio.call("screen_capture", {"capture_id": name + "_b", "camera_position": cam, "look_at_position": look})
                if retry.exists():
                    a, b = sharpness(out), sharpness(retry)
                    print("   sharpness", round(a, 2), round(b, 2))
                    if b > a:
                        retry.replace(out)
                    else:
                        retry.unlink()
    finally:
        print("clear", stage({"clear": True}))


if __name__ == "__main__":
    main()
