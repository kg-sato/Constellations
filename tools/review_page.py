"""The owner's review page: every film, screen and animation of the game, each with "Good", "Change" and a note (no Studio).
    python tools/review_page.py list      what is missing or older than the newest change of its source
    python tools/review_page.py build     qa/review/page/: small copies of the newest clips and pictures; qa/rp/: the page as it is published,
                                          every file under a number that stays its own (qa/review/numbers.json); prints what changed.
                                          Two pages, because one may hold 256 MiB: qa/rp/page1 (wings, windows, flying, pets) and page2 (PAGE2)
Films come from qa/lab (tools/film_lab.py): the newest clip of a case; pictures from the folders named in STILLS. The page keeps the
answers in its database ("notes"), or in the browser when there is none. Nothing in qa/ is ever committed."""
import base64, concurrent.futures as cf, hashlib, io, json, pathlib, re, subprocess, sys  # noqa: E401
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
LAB, OUT, PUB, NUMBERS = ROOT / "qa" / "lab", ROOT / "qa" / "review" / "page", ROOT / "qa" / "rp", ROOT / "qa" / "review" / "numbers.json"
PAGE2 = ("landing", "reveal", "sections", "hub", "events")  # the sections of page 2
LINKS = ("https://claude.ai/artifact/8DgpfAop61Us9iGLvCVYta", "https://claude.ai/artifact/UejTfAeepzK7UJLWghcVZs")  # where the two pages are
WINGS = re.findall(r'Tier = (\d+), Id = "\w+", Name = "([^"]+)"', (ROOT / "src/shared/Config/WingsConfig.luau").read_text(encoding="utf-8"))
RARITY = ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme", "Secret", "Ascended", "Primordial"]
PETS = re.findall(r'\{ Id = "(\w+)", Name = "([^"]+)", Rarity = "(\w+)", Section = (\d+)', (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8"))
SECTION = dict(re.findall(r'Id = (\d+), Name = "([^"]+)"', (ROOT / "src/shared/Config/ZonesConfig.luau").read_text(encoding="utf-8")))


def C(name, *variants, text=""):
    """a card: its name and [label, case, dev] or [label, "file:<glob>"] in the order of its buttons"""
    return {"name": name, "text": text, "v": [(v[0], v[1], v[2] if len(v) > 2 else "pc_16x9") for v in variants]}


FILMS = [
    ("wings", "Wings", "All 16 pairs as they are now: on the player's back from every side, in flight, and the film when they are bought.", [
        C(n, ("From every side", f"file:progress/wings/*_Wings-{t}-*.mp4"), ("In flight", f"file:review/flight/{int(t):02d}_flight.mp4"),
          *([("Bought", t), ("Bought, Reduced Motion", f"{t}_r")] if t != "1" else [])) for t, n in WINGS]),
    ("landing", "Landing and the pick", "Being changed right now: no button press in the fall, the real pet never shows in the cages, a glow round the rarer ones. These clips are from before.", [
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
        C("Index page full", ("Section 1", "index"), ("Section 6", "index6"), ("Section 12", "index12"), ("Reduced Motion", "index_r"), text="One film; its statues are the pets of the page he has filled."),
        C("Sky Tree", ("First visit", "visit0"), ("Short", "visit1")),
        C("Training: all three upgraded", ("Whole", "ws_set")),
        C("Training gate grows", *[(f"Look {i}", f"ws_grow{i}") for i in range(2, 6)]),
        C("Presents", ("Playtime", "pop"), ("Day", "popday"), ("Chest", "popchest")),
        C("Pet from a gift", ("One", "giftpet"), ("More", "giftpets")), C("Day 7", ("Whole", "daily7")),
        C("Pet into the bag", ("One", "bag"), ("Three", "bag3")),
        C("Streak saved", ("Whole", "freeze")), C("Bundle", ("Starter", "bundle"), ("Release", "bundle2"), ("A second one", "bundle2_s"), ("Reduced Motion", "bundle2_r"))]),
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
    ("start", "Loading screen", "Being changed right now: only the capybara stays. This clip is from before.", [("Loading screen", {"PC": "loading_1227/capybara_loading_screen.mp4", "Phone": "review/load/phone.mp4", "Reduced Motion": "review/load/calm.mp4"})]),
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
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", "scale=-2:480,fps=30", "-c:v", "libx264", "-preset", "medium", "-crf", "31",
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
    # published: { number: [file, hash] } so that only what changed has to be sent again; the small pictures all in one script
    PUB.mkdir(exist_ok=True)
    known = json.loads(NUMBERS.read_text()) if NUMBERS.exists() else {}
    thumbs, changed, big = {}, [], {}
    for v in (v for s in page for c in s["c"] for v in c["v"]):
        src = OUT / v["f"]
        n, was = known.get(v["f"], [max([k[0] for k in known.values()], default=0) + 1, ""])
        sha = hashlib.sha1(src.read_bytes()).hexdigest()
        dst = PUB / f"{n}{src.suffix}"
        if sha != was or not dst.exists():
            dst.write_bytes(src.read_bytes())
            changed.append(dst.name)
        known[v["f"]] = [n, sha]
        im, b = Image.open(src.with_suffix(".jpg")).convert("RGB"), io.BytesIO()
        im.thumbnail((360, 180))
        im.save(b, "JPEG", quality=66)
        big[n] = dst.stat().st_size
        v["f"], thumbs[n] = dst.name, "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    NUMBERS.write_text(json.dumps(known))
    tpl = (ROOT / "tools" / "review_page.html").read_text(encoding="utf-8")
    order = ["wings", "windows", "signs", "start"]
    page.sort(key=lambda s: order.index(s["id"]) if s["id"] in order else 9)
    for k, words in enumerate(("Films: the landing, pet reveals, sections, hub", "Wings, windows, flying, pets")):
        part = [s for s in page if (s["id"] in PAGE2) == (k == 1)]
        used = [int(v["f"].split(".")[0]) for s in part for c in s["c"] for v in c["v"]]
        to = PUB / f"page{k + 1}"
        to.mkdir(exist_ok=True)
        (to / "thumbs.js").write_text("window.THUMBS=" + json.dumps({n: thumbs[n] for n in used}), encoding="utf-8")
        link = f'<a href="{LINKS[1 - k]}" target="_blank" rel="noopener">{words}</a>' if LINKS[1 - k] else ""
        (to / "index.html").write_text(tpl.replace("/*DATA*/[]", json.dumps(part, ensure_ascii=False).replace("<", "\\u003c")).replace("<!--OTHER-->", link)
                                       .replace("Fly &amp; Save Pets review", ("Fly &amp; Save Pets review", "Fly &amp; Save Pets films")[k]), encoding="utf-8")
        print(f"page{k + 1}: {len(used)} files, {sum(big[n] for n in used) / 2**20:.0f} of 256 MiB")
    print(f"{len(changed)} changed: {' '.join(changed)}")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("list", "build"):
        sys.exit(__doc__)
    main(sys.argv[1] == "build")
