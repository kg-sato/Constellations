"""The owner's review page: every film, screen and animation of the game, each with "Good", "Change" and a note (no Studio).
    python tools/review_page.py list      what is missing or older than the newest change of its source
    python tools/review_page.py build     qa/review/page/: index.html, small copies of the newest clips and pictures
Films come from qa/lab (tools/film_lab.py): the newest clip of a case; pictures from the folders named in STILLS. The page keeps the
answers in its database ("notes"), or in the browser when there is none. Nothing in qa/ is ever committed."""
import concurrent.futures as cf, html, json, pathlib, re, subprocess, sys  # noqa: E401
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
LAB, OUT = ROOT / "qa" / "lab", ROOT / "qa" / "review" / "page"
WINGS = re.findall(r'Tier = (\d+), Id = "\w+", Name = "([^"]+)"', (ROOT / "src/shared/Config/WingsConfig.luau").read_text(encoding="utf-8"))
RARITY = ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme", "Secret", "Ascended", "Primordial"]
PETS = re.findall(r'\{ Id = "(\w+)", Name = "([^"]+)", Rarity = "(\w+)", Section = (\d+)', (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8"))
SECTION = dict(re.findall(r'Id = (\d+), Name = "([^"]+)"', (ROOT / "src/shared/Config/ZonesConfig.luau").read_text(encoding="utf-8")))


def C(name, *variants, text=""):
    """a card: its name and [label, case, dev] or [label, "file:<glob>"] in the order of its buttons"""
    return {"name": name, "text": text, "v": [(v[0], v[1], v[2] if len(v) > 2 else "pc_16x9") for v in variants]}


FILMS = [
    ("landing", "Landing and the pick", "New: the cloud giant is gone. You fall as a burning comet with the pets, then pick one of three clouds.", [
        C("Landing, way in 1", ("Whole", "open1"), ("Phone", "open1", "phone_20x9")),
        C("Landing, way in 2", ("Whole", "open2")),
        C("Crash and pick, ending 1", ("Whole", "end1"), ("Reduced Motion", "end1_r")),
        C("Crash and pick, ending 2", ("Whole", "end2")),
        C("Crash and pick, ending 3", ("Whole", "end3")),
        C("Everyday landing", ("Whole", "fall_s"), ("Phone", "fall_s", "phone_20x9"), text="What players see most of the time."),
        C("Pick with travelling colours", ("PC", "file:review/pick/pc.mp4"), ("Phone, Reduced Motion", "file:review/pick/phone_calm.mp4"), text="The rarity colours go from cage to cage."),
        C("Into a storm cloud", ("1", "hit_v1"), ("2", "hit_v2"), ("3", "hit_v3"))]),
    ("reveal", "Pet reveals", "One for every rarity.", [
        C(r, ("Whole", f"rv_{r}"), ("Last pictures", f"rv_{r}_end"), ("Reduced Motion", f"rv_{r}_r")) for r in RARITY]),
    ("wings", "New wings", "Plays when the pair is bought.", [
        C(n, ("Whole", t), ("Reduced Motion", f"{t}_r")) for t, n in WINGS if t != "1"]),
    ("sections", "A new section, first time", "Three seconds at most.", [
        C(SECTION[str(i)], ("First time", f"land{i}"), ("Later", f"known{i}")) for i in range(2, 17)]),
    ("fly", "Take-off and way home", "", [
        C("Take-off, first time", ("Whole", "up0")), *[C(f"Take-off, short {i}", ("Whole", f"up{i}")) for i in range(1, 5)],
        *[C(f"Way home {i}", ("Whole", f"home{i}")) for i in range(1, 5)],
        C("From the reveal to the hub", ("One pet", "greet"), ("All three", "greet_all"))]),
    ("hub", "Films in the hub", "", [
        C("CALL THEM BACK!", ("First time", "callback"), ("Later", "callback_s"), ("One pet", "callback1"), ("Reduced Motion", "callback_r"), ("Phone", "callback", "phone_20x9"), text="New: after Save All 3 in the hub."),
        C("Merge three pets", ("First time", "merge_v1"), ("Short 2", "merge_s_v2"), ("Short 3", "merge_s_v3"), ("Reduced Motion", "merge_v1_r")),
        C("Pet gift", ("First time", "unbox_v1"), ("Short 2", "unbox_s_v2"), ("Short 3", "unbox_s_v3")),
        C("Index page full", ("First time", "index_v1"), ("Short 2", "index_s_v2"), ("Short 3", "index_s_v3")),
        C("Sky Tree", ("First visit", "visit0"), ("Short 1", "visit1"), ("Short 2", "visit2"), ("Short 3", "visit3")),
        C("Training: all three upgraded", ("1", "ws_set_v1"), ("2", "ws_set_v2"), ("3", "ws_set_v3")),
        C("Training gate grows", *[(f"Look {i}", f"ws_grow{i}") for i in range(2, 6)]),
        C("Presents", ("Playtime", "pop"), ("Day", "popday"), ("Chest", "popchest")),
        C("Pet from a gift", ("One", "giftpet"), ("More", "giftpets")), C("Day 7", ("Whole", "daily7")),
        C("Pet into the bag", ("One", "bag"), ("Three", "bag3")),
        C("Streak saved", ("Whole", "freeze")), C("Bundle", ("Whole", "bundle"))]),
    ("events", "Sky events and the potion", "", [
        C("Solar", ("Whole", "event_Solar")), C("Storm", ("Whole", "event_Storm"), ("Phone", "event_Storm", "phone_20x9")),
        C("Eclipse", ("Whole", "event_Eclipse")), C("Boreas", ("Whole", "event_Frost")),
        C("Frostfall begins", ("Whole", "frostintro")), C("Olympus Potion", ("Whole", "potion"))]),
    ("covers", "Clouds that cover the screen", "", [C(f"Cover {i}", ("Whole", f"cover_v{i}")) for i in range(1, 5)]),
]
# every pet: round it, a few steps, its trick (tools/pet_book.py); the ones without a section of their own come last
EXTRA = ("AngelCapybara", "FrostMammoth", "SnowLeopard")
FILMS += [(f"pets{s}", f"Pets of {SECTION[str(s)]}", "", [C(n, ("Model", f"file:review/pets/{i}.mp4"), text=r) for i, n, r, z in PETS if int(z) == s and i not in EXTRA]) for s in range(1, 17)]
FILMS += [("petsx", "Pets from bundles and events", "", [C(n, ("Model", f"file:review/pets/{i}.mp4"), text=r) for i, n, r, _ in PETS if i in EXTRA])]
# every window and sign, from tools/text_shots.py qa/review/ui (views: UI_VIEWS below, pc,phone)
def two(view, *more):  # a picture on PC and phone, then clips of it in motion
    return {"PC": f"review/ui/pc_{view}.png", "Phone": f"review/ui/phone_{view}.png", **{k: f"review/ui/{v}.mp4" for k, v in more}}


def window(name):  # opened, scrolled to its end, and 7 s of it moving
    return {**two(name), "PC, end of the list": f"review/ui/pc_{name}_end.png", "Phone, end of the list": f"review/ui/phone_{name}_end.png",
            "Moving": f"review/ui/pc_film_{name}.mp4", "Moving, phone": f"review/ui/phone_film_{name}.mp4"}


WINDOWS = {"Shop": "Shop", "Wings": "Wing Shop", "Pets": "Pets", "Index": "Pet Index", "SkyTree": "Sky Tree", "Daily": "Daily Rewards", "Gifts": "Playtime Gifts", "Offline": "Welcome Back",
           "Frost": "Frostfall", "Airship": "Airship", "AutoDelete": "Auto Delete", "Settings": "Settings"}
UI_VIEWS = ["hud", *WINDOWS, *[f"film:{w}" for w in WINDOWS], "launch", "train", "offer", "toasts", "luck", "section", "pet"]
O = "overlap/odds/{}_odds_{}.png"
STILLS = [
    ("windows", "Windows", "", [(n, window(w)) for w, n in WINDOWS.items()]),
    ("signs", "On the screen while playing", "", [
        ("Hub", two("hud")), ("Launch screen", two("launch")), ("Training", two("train")), ("Flight", {"Phone": "overlap/after2/phone_20x9_flight_09_Flying.png"}),
        ("Offer: new wings", two("offer_Wing")), ("Offer: train", two("offer_Train")),
        ("Notices", two("toasts1", ("Moving", "pc_toasts"), ("Moving, phone", "phone_toasts"))), ("Rare pet news", two("toasts3")),
        ("Lucky find", two("luck1", ("Moving", "pc_luck"), ("Moving, phone", "phone_luck"))),
        ("Section unlocked, 2", two("section_2")), ("Section unlocked, 6", two("section_6")), ("Section unlocked, 10", two("section_10")), ("Pet rescued", two("pet_one")),
        ("CALL THEM BACK!, the button", {"PC": "overlap/callback/pc_16x9_back_first_0.png", "Phone": "overlap/callback/phone_20x9_back_first_0.png"}),
        ("CALL THEM BACK!, the three pets", {"PC": "overlap/callback/pc_16x9_back_first_4.png", "Phone": "overlap/callback/phone_20x9_back_first_4.png",
                                              "Rare ones": "overlap/callback/pc_16x9_back_rare_4.png", "Rare ones, phone": "overlap/callback/phone_20x9_back_rare_4.png"})]),
    ("odds", "ODDS lists", "Roblox asks for these before luck is sold.", [
        (n, {"PC": O.format("pc_16x9", k), "Phone": O.format("phone_20x9", k)}) for n, k in (
            ("Shop, first page", "Featured"), ("Shop, boosts", "Boosts"), ("Shop, passes", "Passes"), ("Sky Tree, Lucky Charm", "tree_list"), ("CALL THEM BACK!", "back_list"))]),
    ("flights", "Wings in flight", "", [(n, {"Flying": f"review/flight/{int(t):02d}_flight.mp4"}) for t, n in WINGS]),
    ("start", "Loading screen", "", [("Loading screen", {"PC": "review/load/pc.mp4", "Phone": "review/load/phone.mp4", "Reduced Motion": "review/load/calm.mp4"})]),
]


def newest(case, dev):
    if case.startswith("file:"):
        L = [p for p in (ROOT / "qa").glob(case[5:])]
    else:
        L = [p for p in LAB.glob(f"*_{dev}_{case}.mp4") if re.fullmatch(rf"[a-z0-9]+_{dev}_{re.escape(case)}", p.stem)]
    return max(L, key=lambda p: p.stat().st_mtime) if L else None


def cards():
    for sid, title, text, L in FILMS:
        yield sid, title, text, L
    for sid, title, text, L in STILLS:
        yield sid, title, text, [C(n, *[(k, "file:" + f) for k, f in v.items()]) for n, v in L]


def small(job):
    src, dst = job
    if dst.exists() and dst.stat().st_mtime > src.stat().st_mtime:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.suffix == ".mp4":
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", "scale=-2:480,fps=30", "-c:v", "libx264", "-preset", "medium", "-crf", "30",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-ac", "2", "-movflags", "+faststart", str(dst)], capture_output=True, text=True, creationflags=0x4000)  # below Studio
        assert r.returncode == 0, (src, r.stderr[-300:])
        png = dst.with_suffix(".png")
        secs = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout or 2)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{secs * 0.55:.2f}", "-i", str(src), "-frames:v", "1", "-vf", "scale=-2:270", str(png)], check=True)
        Image.open(png).convert("RGB").save(dst.with_suffix(".jpg"), quality=78)
        png.unlink()
    else:
        im = Image.open(src).convert("RGB")
        im.thumbnail((1280, 900))
        im.save(dst, quality=82)


def main(build):
    jobs, page, missing = [], [], []
    for sid, title, text, L in cards():
        out = []
        for c in L:
            vs = []
            for label, case, dev in c["v"]:
                p = newest(case, dev)
                if not p:
                    missing.append(f"{sid}: {c['name']} / {label} ({case} {dev})")
                    continue
                film = p.suffix == ".mp4"
                name = re.sub(r"[^A-Za-z0-9]+", "-", f"{c['name']}-{label}").strip("-").lower()
                dst = OUT / ("v" if film else "p") / f"{sid}-{name}{'.mp4' if film else '.jpg'}"
                jobs.append((p, dst))
                vs.append({"l": label, "f": dst.relative_to(OUT).as_posix()})
            if vs:
                out.append({"id": re.sub(r"[^A-Za-z0-9]+", "-", f"{sid}-{c['name']}").lower().strip("-"), "n": c["name"], "t": c["text"], "v": vs})
        if out:
            page.append({"id": sid, "n": title, "t": text, "c": out})
    print(f"{sum(len(s['c']) for s in page)} cards, {len(jobs)} files; missing {len(missing)}")
    print("\n".join(missing))
    if not build:
        return
    with cf.ThreadPoolExecutor(3) as ex:
        list(ex.map(small, jobs))
    keep = {d for _, d in jobs} | {d.with_suffix(".jpg") for _, d in jobs}
    for p in [*OUT.glob("v/*"), *OUT.glob("p/*")]:
        if p not in keep:
            p.unlink()  # this tool's own copies only
    tpl = (ROOT / "tools" / "review_page.html").read_text(encoding="utf-8")
    (OUT / "index.html").write_text(tpl.replace("/*DATA*/[]", json.dumps(page, ensure_ascii=False).replace("<", "\\u003c")), encoding="utf-8")
    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"{total / 1e6:.0f} MB in {OUT}")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("list", "build"):
        sys.exit(__doc__)
    main(sys.argv[1] == "build")
