"""Build qa/review/site/img/<name>.jpg (1600 px wide, JPEG q82) from the QA captures for the review kit.
    python tools/review_site.py            rebuilds every image in MAP; prints missing sources; removes img/*.jpg not in MAP
MAP is name -> source image relative to the project root. Stills cut from the review clips are in qa/day9_stills
(tools/review_cut.py); the older pictures kept for the Day 9 before / after pairs are in qa/day9_before."""
import pathlib, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
IMG = ROOT / "qa" / "review" / "site" / "img"
MAP = {}
PRE = ["hub_wide", "hub_wide_left", "hub_low", "hub_from_runway", "pad_close", "wingshop_front", "shrine_front", "plots_left",
       "plots_south", "plot_close", "colossal_secret", "giant_pegasus", "mythic_row", "event_storm_gate", "event_storm_fly",
       "event_eclipse_hub", "event_eclipse_spawn"]
PRE += [f"zone{i}_ahead" for i in (1, 3, 6)] + [f"zone{i}_gate" for i in range(2, 7)]
PRE += [f"hero_hub_t{t}" for t in range(1, 7)] + [f"hero_fly_z{t}" for t in (1, 3, 6)] + [f"pets_zone{i}" for i in range(1, 7)]
for n in PRE:  # the photos are numbered in shooting order, so a new camera moves the numbers: match the name only
    hit = [f for f in (ROOT / "qa" / "prelaunch").glob("*.png") if f.stem.split("_", 1)[1] == n]
    MAP[n] = str(hit[0].relative_to(ROOT)) if hit else f"qa/prelaunch/{n}.png"
for n in ["hub_wide", "plot_close", "gate3", "gate6"] + [f"fly_z{i}" for i in range(1, 7)] + ["rv_legendary", "rv_secret"]:
    MAP["old_" + n] = f"qa/day9_before/{n}.jpg"  # Day 5 to 8 pictures, for the Day 9 pairs
S9 = "qa/day9_stills/"  # frames cut from the recorded clips (tools/review_play.py, reveal_clip.py, review_cut.py), JPEG
for n in ["fly_z1", "fly_z2", "fly_z3", "fly_z4", "fly_z5", "fly_z6", "ftue_spawn", "ftue_launch", "ftue_fly", "ftue_pet", "hub_play", "sky_hub",
          "offer_card", "offer_shop", "rv_fall", "rv_impact", "rv_shadow", "rv_gold", "rv_walk", "rv_legendary", "rv_common",
          "rv_mythic", "rv_mythic_shadow", "rv_secret_shadow", "rv_secret", "rv_three", "rv_summary"]:
    MAP[n] = S9 + n + ".jpg"
MAP.update({
    "ped_plot": S9 + "ped_plot.jpg", "ped_fill": "qa/pedestals/front.png", "offer_wing_phone": "qa/offer/phone_20x9_wing.png", "offer_shrine": "qa/offer/pc_16x9_shrine.png", "offer_wings": "qa/offer/pc_16x9_wings.png",
    "pad_scene": "qa/ui_sweep/pad/pc_16x9.png",
    "pets_all": "qa/pets_v5/lineup_all.jpg", "wings_all": "qa/wings_v5/tiers_back.jpg",
    "mid_pc_Pets_card": "qa/screens_mid/pc_16x9/Pets_card.png", "mid_pc_Index": "qa/screens_mid/pc_16x9/Index_1.png",
    "mid_pc_Wings": "qa/screens_mid/pc_16x9/Wings.png", "phone_mid_Pets_card": "qa/screens_mid/phone_20x9/Pets_card.png",
})
for s in ["Shop", "Wings", "Pets", "Index", "Daily", "Odds", "Settings"]:
    MAP["pc_" + s] = f"qa/screens/pc_16x9/{s}.png"
    MAP["phone_" + s] = f"qa/screens/phone_20x9/{s}.png"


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
