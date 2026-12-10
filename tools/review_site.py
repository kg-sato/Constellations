"""Build qa/review/site/img/<name>.jpg (1600 px wide, JPEG q82) from the QA captures for the review kit.
    python tools/review_site.py            rebuilds every image in MAP; prints missing sources; removes img/*.jpg not in MAP
MAP is name -> source image relative to the project root. Stills cut from the review clips are in qa/day6_stills
(tools/review_cut.py); the Day 4 pictures kept for the Day 5 before / after pairs are in qa/day5_before and the Day 5
pictures kept for the Day 6 pairs in qa/day6_before."""
import pathlib, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
IMG = ROOT / "qa" / "review" / "site" / "img"
P = "qa/prelaunch/"
MAP = {}
for n in ["01_hub_wide", "04_hub_from_runway", "05_hub_low", "06_pad_close", "08_wingshop", "10_shrine", "14_plots_left",
          "16_plot_close", "17_zone1_ahead", "19_zone2_gate", "21_zone3_gate", "22_zone4_ahead", "25_zone5_gate", "27_zone6_gate",
          "28_sky1", "29_sky2", "30_sky3", "31_sky4", "32_sky5", "33_sky6", "62_frame_z1", "64_frame_z3", "66_frame_z5",
          "56_event_storm_gate", "57_event_storm_fly", "58_event_eclipse_hub", "59_event_solar_hub", "60_event_eclipse_ahead",
          "61_event_eclipse_spawn", "52_colossal_secret", "54_giant_pegasus", "55_mythic_row"]:
    MAP[n] = P + n + ".png"
for t in range(1, 7):
    MAP[f"{33 + t}_hero_hub_t{t}"] = P + f"{33 + t}_hero_hub_t{t}.png"
    MAP[f"{39 + t}_hero_fly_z{t}"] = P + f"{39 + t}_hero_fly_z{t}.png"
    MAP[f"wing_charge_t{t}"] = f"qa/day3_wings/t{t}_pad_charge.png"
    MAP[f"pets_s{t}"] = f"qa/day3_pets/lineup_s{t}.png"
S4 = "qa/day6_stills/"  # frames cut from the recorded clips (tools/review_play.py, tools/review_cut.py), JPEG
for i, n in enumerate(["BreezeValley", "RainbowCloudlands", "ThunderSpire", "StarlightOrbit", "LunarCrater", "ZodiacNebula"], 1):
    MAP[f"fly_z{i}"] = S4 + f"fly_z{i}.jpg"
    MAP[f"sky_z{i}"] = f"qa/day4_sky/{n}_view_pc.png"
MAP.update({
    "pad_scene": "qa/ui_sweep/pad/pc_16x9.png", "pad_scene_phone": "qa/ui_sweep/pad/phone_20x9.png",
    "size_nebula": "qa/day3_pets/size_NebulaDragon.png", "size_lion": "qa/day3_pets/size_CosmicLion.png",
    "pet_tints": "qa/day3_pets/tint_golden_rainbow_cosmic.png",
    # frames from the recorded reveal clips (MCP screenshot timing drifts by seconds)
    **{k: S4 + k + ".jpg" for k in ("rv_ladder", "rv_ladder_gold", "rv_common", "rv_close", "rv_legendary", "rv_mythic_shift", "rv_mythic",
                                    "rv_secret_orb", "rv_secret", "ftue_spawn", "ftue_launch", "ftue_fly", "ftue_pet", "hub_ambience")},
    "rv_ladder_phone": "qa/ui_sweep/reveal_ladder/phone_20x9.png",
    "pad_first": "qa/ui_sweep/pad_first/pc_16x9.png", "pad_first_phone": "qa/ui_sweep/pad_first/phone_20x9.png",
    "pets_all": "qa/pets_v5/lineup_all.jpg", "wings_all": "qa/wings_v5/tiers_back.jpg",
    # Day 6 before / after pairs
    "d5_pets_all": "qa/day6_before/pets_v4_lineup_all.jpg", "pets_first_try": "qa/pets_v5a/lineup_all.jpg",
    "d5_pets_s1": "qa/day6_before/day3_pets_lineup_s1.jpg", "d5_pets_s3": "qa/day6_before/day3_pets_lineup_s3.jpg",
    "d5_pets_s6": "qa/day6_before/day3_pets_lineup_s6.jpg",
    "d5_icons": "qa/day6_before/icons_before.jpg", "icons_new": "qa/ui_art/icons_after.jpg",
    "d5_hub": "qa/day6_before/ui_sweep_hub_pc_16x9.jpg", "hub_pc": "qa/ui_sweep/hub/pc_16x9.png",
    "d5_Pets_card": "qa/day6_before/screens_mid_pc_16x9_Pets_card.jpg", "d5_Shop": "qa/day6_before/screens_pc_16x9_Shop.jpg",
    "d5_Wings": "qa/day6_before/screens_mid_pc_16x9_Wings.jpg", "d5_Index": "qa/day6_before/screens_mid_pc_16x9_Index_1.jpg",
    # Day 5 before / after pairs
    "d4_Pets": "qa/day5_before/mid_pc_Pets_card.jpg", "d4_Settings": "qa/day5_before/pc_Settings.jpg", "d4_pad": "qa/day5_before/pad_scene.jpg",
    "d4_hub_wide": "qa/day5_before/01_hub_wide.jpg", "d4_wingshop": "qa/day5_before/08_wingshop.jpg", "d4_shrine": "qa/day5_before/10_shrine.jpg",
    "d4_plot": "qa/day5_before/16_plot_close.jpg", "wings_ba": "qa/wings_v5/before_after.jpg",
    "d4_cov": "qa/day4_coverage/after_pc_16x9/z1_b_scene.png", "d5_cov": "qa/day4_coverage/d5b_pc_16x9/z1_b_scene.png",
    "swoop_escort": "qa/day5_stills/swoop_escort.jpg", "swoop_hero": "qa/day5_stills/swoop_hero.jpg", "shop_front": "qa/d5_hub/shop_front.png",
    "land_summary": "qa/ui_sweep/aerial_summary/pc_16x9.png", "land_summary_phone": "qa/ui_sweep/aerial_summary/phone_20x9.png",
    "land_milestone": "qa/ui_sweep/aerial_milestone/pc_16x9.png", "land_milestone_phone": "qa/ui_sweep/aerial_milestone/phone_20x9.png",
    "hub_phone": "qa/ui_sweep/hub/phone_20x9.png", "hub_ultrawide": "qa/ui_sweep/hub/ultrawide_21x9.png",
    "hub_ipad": "qa/ui_sweep/hub/ipad_4x3.png",
    "mid_pc_Pets_card": "qa/screens_mid/pc_16x9/Pets_card.png", "mid_pc_Index": "qa/screens_mid/pc_16x9/Index_1.png",
    "mid_pc_Wings": "qa/screens_mid/pc_16x9/Wings.png", "phone_mid_Pets": "qa/screens_mid/phone_20x9/Pets.png",
    "phone_mid_Pets_card": "qa/screens_mid/phone_20x9/Pets_card.png", "phone_mid_Pets_merge": "qa/screens_mid/phone_20x9/Pets_merge.png",
})
for s in ["Shop", "Wings", "Pets", "Index", "Daily", "Odds", "Settings"]:
    MAP["pc_" + s] = f"qa/screens/pc_16x9/{s}.png"
    MAP["phone_" + s] = f"qa/screens/phone_20x9/{s}.png"


# name -> (left, top, right, bottom) as fractions of the source: the Day 6 lineups are turned to a three-quarter view,
# which makes the row wider and the pets small in the full frame
CROP = {f"pets_s{t}": (0.1, 0.3, 0.92, 0.7) for t in range(1, 7)}


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    missing = []
    for name, src in MAP.items():
        p = ROOT / src
        if not p.exists():
            missing.append(src)
            continue
        im = Image.open(p).convert("RGB")
        if name in CROP:
            a, b, c, d = CROP[name]
            im = im.crop((round(a * im.width), round(b * im.height), round(c * im.width), round(d * im.height)))
        if im.width > 1600:
            im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
        im.save(IMG / f"{name}.jpg", quality=82, optimize=True)
    stale = [f for f in IMG.glob("*.jpg") if f.stem not in MAP]
    for f in stale:
        f.unlink()
    total = sum(f.stat().st_size for f in IMG.glob("*.jpg"))
    print(f"{len(MAP) - len(missing)} images, {total / 1e6:.1f} MB, removed {len(stale)} stale")
    if missing:
        print("MISSING", missing)
        sys.exit(1)


if __name__ == "__main__":
    main()
