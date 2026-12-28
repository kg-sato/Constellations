"""Clips and pictures of the airship's window in every state, with made-up data (QAAirship, src/client/UI/AirshipScreen.luau), for its page of grading
(tools/airship_page.py). Refuses while Studio is in Play.
    python tools/studio_lock.py <name> -- python tools/airship_shots.py [state ...]     into qa/airship_page/<pc|phone>_<state>.png or .mp4"""
import json, os, pathlib, re, shutil, sys, time  # noqa: E401

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
ARGS, sys.argv = sys.argv, [sys.argv[0], "shots"]  # a module it brings along wants a word there
import airship_card_test as T  # noqa: E402  (begin and end of a Play, real clicks)
sys.argv = ARGS
import studio, ui_sweep  # noqa: E401,E402

OUT = ROOT / "qa" / "airship_page"
BASE = {"Zone": 16, "Trip": "Rainbow", "Speed": 3, "Cargo": 2, "Cabin": 2, "Crew": 4, "Crates": 0, "NextIn": 95, "Treasures": 5}
# state: what is different from BASE; seconds of a clip (0 = a picture); what is clicked in it: { second: words of the button's path }
STATES = {
    "trips": ({"Tab": "Trips"}, 7, {2: ".trips.list.gold.", 4.5: ".trips.list.luck."}),
    "trips_first": ({"Tab": "Trips", "Zone": 10, "Trip": "Money", "Speed": 1, "Cargo": 1, "Cabin": 1, "Crew": 0, "Treasures": 0}, 0, {}),
    "crew": ({"Tab": "Crew", "Crew": 0}, 8, {2: ".best ", 5: ".place1.tile "}),
    "upgrade": ({"Tab": "Upgrade"}, 7, {2.2: ".cargo."}),
    "upgrade_done": ({"Tab": "Upgrade", "Speed": 6, "Cargo": 6, "Cabin": 5}, 0, {}),
    "treasures": ({"Tab": "Treasures", "Treasures": 9}, 0, {}),
    "open_one": ({"Tab": "Trips", "Crates": 1}, 8, {1.5: ".open "}),
    "open_many": ({"Tab": "Trips", "Crates": 6}, 13, {1.5: ".open "}),
    "full": ({"Tab": "Trips", "Crates": 6, "NextIn": None}, 0, {}),
    "locked": ({"Zone": 9}, 0, {}),
}


def main():
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    OUT.mkdir(parents=True, exist_ok=True)
    T.OUT = T.E.F.OUT = OUT
    want = sys.argv[1:] or list(STATES)
    T.begin(dict(T.E.SAVE, Airship={"Trip": "Money", "Crew": [], "Since": 0, "Hold": [], "Speed": 1, "Cargo": 1, "Cabin": 1, "Treasures": {}, "Seen": True}))
    try:
        time.sleep(3)
        for tag, label in (("pc", "pc_16x9"), ("phone", "phone_20x9")):
            ui_sweep.set_device(*next(d for d in ui_sweep.DEVICES if d[0] == label)[1:4], "Client")
            time.sleep(2.5)
            for name in want:
                more, seconds, clicks = STATES[name]
                data = {k: v for k, v in {**BASE, **more}.items() if v is not None}
                T.client(f"p:SetAttribute('QAOpenScreen', 'x') p:SetAttribute('QAOpenScreen', '') task.wait(0.6) p:SetAttribute('QAAirship', {studio.lstr(json.dumps(data))}) return 1")
                if seconds:
                    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
                T.client("p:SetAttribute('QAOpenScreen', 'Airship') return 1")
                t0 = time.time()
                for at, words in clicks.items():
                    time.sleep(max(0, t0 + at - time.time()))
                    print(tag, name, words, T.E.press(words)[-70:], flush=True)
                time.sleep(max(0, t0 + (seconds or 2.5) - time.time()))
                if seconds:
                    r = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
                    if r:
                        shutil.copy(r[1].replace("\\\\", "/"), OUT / f"{tag}_{name}.mp4")
                T.shot(f"{tag}_{name}")
        T.client("p:SetAttribute('QAAirship', nil) p:SetAttribute('QAOpenScreen', 'x') p:SetAttribute('QAOpenScreen', '') return 1")
    finally:
        T.end()
    print("SHOTS", len(list(OUT.glob("*.png"))), "pictures,", len(list(OUT.glob("*.mp4"))), "clips")


if __name__ == "__main__":
    main()
