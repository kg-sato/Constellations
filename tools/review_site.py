"""Build qa/review/site/img/<name>.jpg (1280 px wide, JPEG q80) from the QA captures for the review kit.
    python tools/review_site.py            rebuilds every image in MAP; prints missing sources; removes img/*.jpg not in MAP
MAP is name -> source image relative to the project root. Stills cut from the review clips are in qa/day12_stills
(tools/review_cut.py). Day 12 page: 1280 px keeps the images, the 720p video and the page under the artifact host's 64 MiB per publish."""
import pathlib, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
IMG = ROOT / "qa" / "review" / "site" / "img"
WIDTH, QUALITY = 1280, 80
S12 = "qa/day13_stills/"  # frames cut from the recorded clips (tools/review_play.py, reveal_clip.py, cine_clip.py, review_cut.py)
MAP = {n: S12 + n + ".jpg" for n in [
    "ftue_spawn", "ftue_launch", "ftue_wake", "ftue_pet", "hub_play", "hub_pens", "wingshop", "shrine", "pad_power", "pen_walk", "pen_walk2",
    "fly_z1", "fly_z2", "fly_z3", "fly_z4", "fly_z5", "fly_z6", "rv_fall", "rv_odds", "rv_wide", "rv_legendary", "rv_summary", "rv_mythic",
    "rv_secret_dark", "rv_secret", "rv_secret_star", "rv_three", "fall_gate", "odds_secret", "cine_wings", "cine_unbox", "cine_merge", "cine_index", "cine_grand", "cine_pop"]}
MAP.update({
    # Day 17: the Roman hub, the first minute, the longer reveal, sections 7-12 and the 60 new pets
    # (qa/d17_site = composites, made by a scratch script from qa/pets_v5 views, assets/sky_sections and qa/compare)
    "d17_hub_pc": "qa/ship_1216/pc_16x9.png", "d17_hub_phone": "qa/ship_1216/phone_20x9.png",
    "d17_hub_top": "qa/compare/d17_hub/top.png", "d17_hub_front": "qa/compare/d17_hub/front.png", "d17_train": "qa/compare/d17_hub/plot1.png",
    "d17_intro": "qa/d17_site/intro_strip.jpg",
    "d17_rv_climb": "qa/compare/d17_reveal/mythic_004.0.png", "d17_rv_mythic": "qa/compare/d17_reveal/mythic_007.0.png",
    "d17_rv_summary": "qa/compare/d17_reveal/mythic_009.5.png", "d17_rv_secret": "qa/compare/d17_reveal/secret_cerberus_010.0.png",
    "d17_rv_secret_sum": "qa/compare/d17_reveal/secret_cerberus_012.0.png",
    "d17_z7_9": "qa/d17_site/sections_7_9.jpg", "d17_z10": "qa/compare/d17_sections/z10_8500.png", "d17_z11": "qa/compare/d17_sections/z11_9200.png",
    "d17_z12": "qa/compare/d17_sections/z12_10700.png", "d17_z12b": "qa/compare/d17_sections/z12_11400.png",
    "d17_skies": "qa/d17_site/skies_10_12.jpg", "d17_pets_a": "qa/d17_site/pets_new_1_9.jpg", "d17_pets_b": "qa/d17_site/pets_new_10_12.jpg",
    "d17_menu_pets": "qa/screens/pc_16x9/Pets.png", "d17_menu_index": "qa/screens/pc_16x9/Index.png",
    "d17_menu_pets_phone": "qa/screens/phone_20x9/Pets.png",
    "d17_poster": "qa/d17_site/poster.jpg",  # a frame of the Day 18 video (qa/review/clips_d17, cut with ffmpeg)
})
MAP.update({
    # Day 14: HUD, rewards card, pop-ups, the press-E prompt, the icons and Flap Training
    "d14_hud_pc": "qa/d14_ev/pc_16x9_01_hud.png", "d14_hud_phone": "qa/d14_ev/phone_20x9_01_hud.png",
    "d14_rewards": "qa/d14_sum/pc_16x9_00_summary.png", "d14_rewards_break": "qa/d14_sum/pc_16x9_01_summary.png",
    "d14_rewards_phone": "qa/d14_sum/phone_20x9_00_summary.png", "d14_toasts": "qa/d14_ui/pc_16x9_07_hud.png",
    "d14_prompt": "qa/d14_pr/pc_16x9_02_hud.png", "d14_icons": "qa/d14_icons/before_after.png",
    "d14_train_pc": "qa/d14_train/pc_16x9_03_hud.png", "d14_train_phone": "qa/d14_train/phone_20x9_02_hud.png",
})
MAP.update({
    # Day 13: three pets at once on a phone, the six gem modifiers, the Diamond banner and the new wing card
    "cards_phone": "qa/d13_stills/cards_phone.jpg", "mods_grid": "qa/d13_stills/mods_grid.jpg",
    "mods_banner": "qa/d13_mods/pc_16x9_02_banner.png", "offer_wings": "qa/d13_pop/pc_16x9_00_offer.png", "offer_level": "qa/d13_pop/pc_16x9_01_offer.png",
    "offer_phone": "qa/d13_pop/phone_20x9_01_offer.png", "banner_phone": "qa/d13_pop/phone_20x9_03_banner.png",
    # Day 12: gifts, island, colours and impact (qa/d12_stills = frames cut by hand from the d12d/d12f/d12g films), softer wings
    "gifts_pc": "qa/d12a/pc_16x9_02_Gifts.png", "gifts_phone": "qa/d12a/phone_20x9_02_Gifts.png",
    "hud_pc": "qa/d12_ui2/pc_16x9.png", "hud_phone": "qa/d12_ui2/phone_20x9.png",
    "island_overview": "qa/d12_island/edge_overview.png", "island_south": "qa/d12_island/edge_south.png",
    "island_launch": "qa/d12_island/edge_launch.png", "island_west": "qa/d12_island/edge_west.png",
    "card_hit": "qa/d12_stills/card_hit.jpg", "epic_slam": "qa/d12_stills/epic_slam.jpg", "rewards_card": "qa/d12_stills/rewards.jpg",
    "wings_flare": "qa/d12_stills/wings_flare.jpg", "vfx_sheet": "qa/vfx_day12/sheet.png", "rv_bursts": "qa/day4_reveal/d12_bursts.jpg",
    "wings_before_after": "qa/wings_v6/before_after.jpg", "wings_all": "qa/wings_v6/tiers_back.jpg",
    # Day 11: fat pets, banners and cards; Day 10: the six wake-up places
    "pets_all": "qa/pets_v5/lineup_all.jpg", "banner_found": "qa/d11b/pc_16x9_00_banner.png", "banner_someone": "qa/d11b/pc_16x9_01_banner.png",
    "card_wings": "qa/d11b/pc_16x9_02_offer.png", "card_level": "qa/d11b/pc_16x9_03_offer.png", "toast": "qa/d11b/pc_16x9_06_hud.png",
    "wake_sets": "qa/d10/sets.jpg",
})
MAP.update({f"pets_zone{i}": f"qa/pets_v5/lineup_s{i}.png" for i in range(1, 7)})
for s in ["Shop", "Wings", "Pets", "Index", "Daily", "Settings"]:  # Day 18: the Drop Odds page is gone
    MAP["pc_" + s] = f"qa/screens/pc_16x9/{s}.png"
    MAP["phone_" + s] = f"qa/screens/phone_20x9/{s}.png"
MAP["pc_Pets"] = "qa/d13_ui/pc_16x9_00_Pets.png"  # Day 13: the sweep kept the morning's Pets picture on PC

# name -> (left, top, right, bottom) as fractions of the source: the Day 6 lineups are turned to a three-quarter view,
# which makes the row wider and the pets small in the full frame
CROP = {}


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
        if im.width > WIDTH:
            im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
        im.save(IMG / f"{name}.jpg", quality=QUALITY, optimize=True)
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
