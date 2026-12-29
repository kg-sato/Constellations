"""The owner's review page: everything that is new for him first, then every other film and screen of the game, each with "Good", "Change" and a
note (no Studio).
    python tools/review_page.py list      every card with the age of its clips, and what is missing
    python tools/review_page.py build     qa/review/page/: small copies of the newest clips and pictures; qa/rp/: the two pages as they are published
                                          (one may hold 256 MiB), every file under a number that stays its own (qa/review/numbers.json)
A later build takes the newest file of every card by itself: films from qa/lab (tools/film_lab.py) by their case, whatever creature they were
filmed with; the rest from the places named here. The page keeps the answers in its database ("notes"), or in the browser when there is none.
An answer belongs to the clips he saw: when a card's files change, the card asks again and shows his old note. qa/rp/owner_notes.json = his
answers as they were last read from the database; they are built in, for a card may have moved to the other page. Nothing in qa/ is ever committed."""
import base64, concurrent.futures as cf, hashlib, io, json, pathlib, re, subprocess, sys, time  # noqa: E401
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
QA = ROOT / "qa"
LAB, OUT, PUB, NUMBERS = QA / "lab", QA / "review" / "page", QA / "rp", QA / "review" / "numbers.json"
LINKS = ("https://claude.ai/artifact/8DgpfAop61Us9iGLvCVYta", "https://claude.ai/artifact/UejTfAeepzK7UJLWghcVZs")  # where the two pages are
TITLES = ("New for you", "The rest")
NEW_LOOK = time.mktime((2026, 12, 27, 10, 49, 0, 0, 0, -1))  # the new creatures and wings came into the game: older clips still show the old ones

RECIPE = time.mktime((2026, 12, 27, 13, 43, 0, 0, 0, -1))  # small copies from before this were made another way: change it with small()


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


WINGS = re.findall(r'Tier = (\d+), Id = "\w+", Name = "([^"]+)"', read("src/shared/Config/WingsConfig.luau"))
RARITY = ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme", "Secret", "Ascended", "Primordial"]
PETS = re.findall(r'\{ Id = "(\w+)", Name = "([^"]+)", Rarity = "(\w+)", Section = (\d+)(.*)', read("src/shared/Config/PetsConfig.luau"))
SECTION = dict(re.findall(r'Id = (\d+), Name = "([^"]+)"', read("src/shared/Config/ZonesConfig.luau")))
EGG = re.findall(r'Id = "(\w+)", Parts', read("src/shared/Config/EventsConfig.luau"))
STYLE = {int(t): s for f in (ROOT / "tools" / "art").glob("fold_*.py") for t, s in re.findall(r'@pair\("\w+", tier=(\d+), style="(\w+)"', f.read_text(encoding="utf-8"))}
FLIES = {"hummingbird": "Flies like a hummingbird: small, very fast beats.", "moth": "Flies like a moth: soft, fluttering beats.", "falcon": "Flies like a falcon: a few quick beats, then a long fast glide.",
         "jet": "Flies like a jet: almost no beats, it pushes.", "owl": "Flies like an owl: slow, quiet, deep beats.", "glider": "Glides: long and calm, a beat now and then.", "dragon": "Flies like a dragon: big, heavy beats.",
         "phoenix": "Flies like a phoenix: slow beats, the long blades follow after.", "thrust": "Flies in short pushes and holds each one.", "third": "Glides, with one strong beat after every two small ones.",
         "manta": "Flies like a manta ray: a wave runs out to the tips.", "seraph": "Three wings a side beat one after another."}

# his notes, by their number in docs/REVIEW_NOTES.md: what was done, in plain words
DONE = {
    1: "All new. Two folded paper wings that close like a paper fan when you stand and only open in the air.", 2: "All new. Two round, shiny wings a side like a fairy butterfly, no loose feathers, and light for the game.",
    3: "All new. Thunderbolt only in the shape and the colours; no real lightning any more.", 4: "All new. Long, wide wings with cloth between steel bars, like a glider plane.",
    5: "The film is simpler: one hall, six clear pictures. It takes 13.9 seconds (it was more than 16). The wings are new too.", 6: "All new. Two giant leaves on real branches, the widest and heaviest pair.",
    7: "All new. A manta ray: one long sweep, a wavy edge and a second thin wing behind it.", 8: "All new. Three wings a side in white and gold, with blades of light.",
    9: "The pet is there after about 3 seconds. The whole film takes 7.", 10: "The eye and the drums are gone. Now bells, leaves and light.", 11: "It takes 6.9 seconds now (it was 27).",
    12: "The wings bend joint by joint now and hang clear of the ground.", 13: "The eye is gone. The sun that still looked like one is drawn again too.", 14: "The northern lights go from one edge of the picture to the other, in several layers.",
    15: "The eye is gone. A window of lit clouds is there instead.", 16: "Shorter: 2.4 seconds (it was 3.6).", 17: "New: one strong wing beat and off he goes. No running, no tripping.",
    18: "One movement now: the pet lands on his back while he is still in the air, and both go down together.", 19: "A new place with a big bell over evening clouds, fewer things happen, and at a natural speed.",
    20: "The third short film is new and serious: he raises the pets and they become one.", 21: "The ribbon is solid now and its bow opens from the knot. The pictures of the prizes are right.",
    22: "Yes: the statues are the pets of the page you filled. Only the main film is left.", 23: "New wings on the tree. One film for the first visit and one very short one after that.",
    24: "One film of 3 seconds that shows all three together.", 25: "The worm and the cracks are gone. The ground is real grass and earth, and all five gates are built again.",
    26: "Money shows as cash now. No stars left.", 27: "The daily reward is the first film of every new day.", 28: "The bundle has its own golden hall with its own light.",
    29: "Shorter: 6.8 seconds (it was 9).", 30: "Shorter: 6 seconds (it was 9).", 31: "Boreas is built again in the style of the pets: a big bearded wind spirit.",
    32: "After the potion, its sign jumps into the pill at the top and opens by itself.", 33: "Wider, as tall as the Pets window, nothing overlaps, and the odds are gone."}


def C(name, *variants, text="", id=None, **more):
    """a card: its name and [label, case, dev] or [label, "file:<glob>|<glob>"] in the order of its buttons. more: look=False = neither he nor a
    creature is in it, so an older clip is as good; fresh=True = pictures from before the new creatures go as soon as there is a newer one;
    ask=[...] = these answers in place of Good and Change; first=n = only the first n variants that exist; since=True = no
    clip at all from before the new wings; cut={label: (from, seconds)} = only this much of a clip"""
    return {"name": name, "text": text, "id": id, "v": [(v[0], v[1], v[2] if len(v) > 2 else "pc_16x9") for v in variants], **more}


def creature(i, name, rarity, more=""):
    return C(name, ("Its move, then walking", f"file:beasts/game/reel_{i}.mp4"), ("Its move", f"file:beasts/game/move_{i}.mp4"), ("Picture", f"file:beasts/voxel/{i}.jpg"), text=(rarity + ". " + more).strip(), first=1)


def screen(name, new, old=None, *more):  # PC and phone, the newest of the overlap runs or of tools/text_shots.py
    old = old or name
    return [("PC", f"file:overlap/*/pc_16x9_{new}.png|review/ui/pc_{old}.png"), ("Phone", f"file:overlap/*/phone_20x9_{new}.png|review/ui/phone_{old}.png"), *more]


def window(name, words, **more):  # and scrolled to its end, and 7 seconds of it moving
    return C(words, *screen(name, f"win_{name}", name), ("PC, end of the list", f"file:review/ui/pc_{name}_end.png"), ("Phone, end of the list", f"file:review/ui/phone_{name}_end.png"),
             ("Moving", f"file:review/ui/pc_film_{name}.mp4"), ("Moving, phone", f"file:review/ui/phone_film_{name}.mp4"), **more)


# tools/text_shots.py films these windows
WINDOWS = {"Shop": "Shop", "Wings": "Wing Shop", "Pets": "Pets", "Index": "Pet Index", "SkyTree": "Sky Tree", "Daily": "Daily Rewards", "Gifts": "Playtime Gifts", "Offline": "Welcome Back",
           "Frost": "Frostfall", "Airship": "Airship", "AutoDelete": "Auto Delete", "Settings": "Settings"}
UI_VIEWS = ["hud", *WINDOWS, *[f"film:{w}" for w in WINDOWS], "launch", "train", "offer", "toasts", "luck", "section", "pet"]

# (id, title, text, cards, group). An id and a card's name together are the card's own id in his answers: never rename them
NEW = [
    ("wings", "The 16 wings", "All new. They are folded when you stand or walk and only open in the air. Every pair has its own shape and its own way to fly.", [
        C(n, ("Standing and walking", f"file:progress/fold*/*_T{int(t):02d}-ground.mp4"), ("Flying", f"file:progress/fold*/*_T{int(t):02d}-flight.mp4"),
          *([("The film when you buy them", t)] if n == "Sandglass Wings" else []), text=FLIES.get(STYLE.get(int(t)), ""), cut={"Flying": (1, 14)}) for t, n in WINGS], "The 16 wings"),
    *[(f"pets{s}", f"Creatures of {SECTION[str(s)]}", "", [creature(i, n, r) for i, n, r, z, more in PETS if int(z) == s and "Exclusive = true" not in more], f"The {len(PETS)} creatures") for s in range(1, 17)],
    ("petsx", "Creatures you cannot find in the sky", "", [creature(i, n, r, "Hatches from the Winter Egg." if i in EGG else "From the shop or from Frostfall.") for i, n, r, _, more in PETS if "Exclusive = true" in more], f"The {len(PETS)} creatures"),
    ("look", "The new look of the creatures", "", [C("All 141 creatures", ("The lion beside your video", "file:progress/show/lion_v6_measured.jpg"), ("The fierce ones", "file:progress/show/fierce_faces.jpg"), *[(f"Faces {i}", f"file:progress/show/pets_brow_{i}.jpg") for i in range(1, 4)], *[(f"Creatures {i}", f"file:progress/show/pets_lean_{i}.jpg") for i in range(1, 4)],
        text="The eyes lie in sockets now, with one slim angry brow over each. The lion has a tall mane and its crown floats. Eleven cats, dogs and foxes have the lion's kind of face. Write which creatures you still want changed. Tap a picture to make it large.")], "The new look"),
    ("egg", "The Winter Egg", "For sale with Robux while Frostfall runs. Six creatures hatch only from it.", [
        C("The card in the shop", ("PC", "file:egg_card/egg_pc_16x9.mp4"), ("Phone", "file:egg_card/egg_phone_20x9.mp4"), ("In the Frostfall window", "file:review/ui/pc_Frost.png"), ("Frostfall window, phone", "file:review/ui/phone_Frost.png")),
        C("One egg", ("Rime Wolf", "egg1"), ("Aurora Wyrm", "egg1_AuroraWyrm"), ("Phone", "egg1_BlizzardTitan", "phone_20x9")),
        C("Three eggs", ("PC", "egg3"), ("Phone", "egg3", "phone_20x9")), C("Ten eggs", ("PC", "egg10"), ("Phone", "egg10", "phone_20x9"))], "Winter Egg"),
    ("pens", "The pens", "", [C("Pens full of the new creatures", ("Ten pets, PC", "file:beasts/game/roam_10_pc_16x9.mp4"), ("Ten pets, phone", "file:beasts/game/roam_10_phone_20x9.mp4"),
        text="They wander over the whole pen.")], "Pens"),
    ("start", "Loading screen", "", [C("Loading screen", ("PC", "file:loading27b/*pc*.mp4|loading27/loading_pc.mp4"), ("Phone", "file:loading27b/*phone*.mp4|review/load/loading_phone.mp4"), text="Only the capybara is left. It flies round the name and jumps at you.")], "Loading screen"),
]
REST = [
    ("landing", "Landing and the pick", "", [
        C("Landing, way in 1", ("PC", "open1"), ("Phone", "open1", "phone_20x9")), C("Landing, way in 2", ("PC", "open2")),
        C("Crash and pick, ending 1", ("PC", "end1")), C("Crash and pick, ending 2", ("PC", "end2")), C("Crash and pick, ending 3", ("PC", "end3")),
        C("Everyday landing", ("PC", "fall_s"), ("Phone", "fall_s", "phone_20x9"), text="What players see most of the time."),
        C("Pick with travelling colours", ("PC", "file:review/pick/pc.mp4"), ("Phone", "file:review/pick/phone_calm.mp4"), text="The colours go from cage to cage."),
        C("Into a storm cloud", ("1", "hit_v1"), ("2", "hit_v2"), ("3", "hit_v3"))], "Landing"),
    ("reveal", "Pet reveals", "One for every rarity.", [C(r, ("Short, with a new creature", f"rv_{r}_s"), ("Whole", f"rv_{r}"), ("Last pictures", f"rv_{r}_end"), fresh=2) for r in RARITY], "Pet reveals"),
    ("buy", "Buying new wings", "The film that plays when you buy a pair.", [C(n, ("Whole", t), ("The next one soon after", f"{t}_s"), since=True) for t, n in WINGS if t != "1"], "Buying wings"),
    ("sections", "A new section, first time", "Three seconds at most.", [C(SECTION[str(i)], ("First time", f"land{i}"), ("Later", f"known{i}")) for i in range(2, 17)], "New sections"),
    ("fly", "Take-off and way home", "", [
        C("Take-off, first time", ("PC", "up0")), *[C(f"Take-off, short {i}", ("PC", f"up{i}")) for i in range(1, 5)], *[C(f"Way home {i}", ("PC", f"home{i}")) for i in range(1, 5)],
        C("From the reveal to the hub", ("One pet", "greet"), ("All three", "greet_all"))], "Take-off, way home"),
    ("hub", "Films in the hub", "", [
        C("CALL THEM BACK!", ("First time", "callback"), ("Later", "callback_s"), ("Phone", "callback", "phone_20x9"), text="After Save All 3 in the hub."),
        C("Merge three pets", ("First time", "merge|merge_v1"), ("Short 2", "merge_s_v2"), ("Short 3", "merge_s_v3")),
        C("Pet gift", ("First time", "unbox|unbox_v1"), ("Short 2", "unbox_s_v2"), ("Short 3", "unbox_s_v3")),
        C("Index page full", ("Section 1", "index"), ("Section 9", "index9"), ("Section 14", "index14")),
        C("Sky Tree", ("First visit", "visit0"), ("Later", "visit1")), C("Training: all three upgraded", ("PC", "ws_set"), ("Phone", "ws_set", "phone_20x9")),
        C("Training gate grows", *[(f"Gate {i}", f"ws_grow{i}") for i in range(2, 6)]),
        C("Presents", ("Playtime", "pop"), ("Day", "popday"), ("Chest", "popchest")),
        C("Pet from a gift", ("One", "giftpet"), ("More", "giftpets")), C("Day 7", ("The first film of the day", "file:lab/daily_first.mp4"), ("Day 7", "daily7")),
        C("Streak saved", ("PC", "freeze"), look=False), C("Bundle", ("Starter", "bundle"), ("Release", "bundle2"), ("A second one", "bundle2_s"))], "Films in the hub"),
    ("events", "Sky events and the potion", "", [
        C("Solar", ("PC", "event_Solar")), C("Storm", ("PC", "event_Storm"), ("Phone", "event_Storm|event_Storm_v1", "phone_20x9")), C("Eclipse", ("PC", "event_Eclipse")), C("Boreas", ("PC", "event_Frost")),
        C("Frostfall begins", ("PC", "frostintro")), C("Olympus Potion", ("The film", "potion"), ("The sign opens", "file:overlap/*/pc_16x9_potion_drinks.png"), ("In the pill", "file:overlap/*/pc_16x9_potion_in_pill.png"))], "Sky events"),
    ("covers", "Clouds that cover the screen", "", [C(f"Cover {i}", ("PC", f"cover_v{i}"), look=False) for i in range(1, 5)], "Cloud covers"),
    ("windows", "Windows", "", [C(n, ("Crates opened", "file:airship_page/pc_open_many.mp4"), ("Crates opened, phone", "file:airship_page/phone_open_many.mp4"), ("What waits, in the pill", "file:warp_ship/6_pill.png"), ("Trips", "file:warp_ship/2_window.png"), ("Upgrades", "file:warp_ship/6_upgraded.png"), ("Phone", "file:warp_ship/10_phone_window.png"))
        if w == "Airship" else C(n, ("The clock at the bottom, PC", "file:review/ui/pc_hud.png"), ("The clock, phone", "file:review/ui/phone_hud.png"), *window(w, n)["v"]) if w == "Frost"
        else window(w, n, **({"look": False} if w in ("Settings", "AutoDelete", "SkyTree") else {"fresh": 1})) for w, n in WINDOWS.items()], "Windows"),
    ("signs", "On the screen while playing", "", [
        C("Hub", *screen("hud", "hub"), fresh=1), C("Launch screen", *screen("launch", "launch")), C("Training", *screen("train", "train")), C("Offer: new wings", *screen("offer_Wing", "offer_Wing"), fresh=1),
        C("Offer: train", *screen("offer_Train", "offer_Train"), fresh=1), C("Offer: an upgrade", *screen("offer_Level", "offer_Level"), fresh=1),
        C("Notices", *screen("toasts1", "toasts", None, ("Moving", "file:review/ui/pc_toasts.mp4"), ("Moving, phone", "file:review/ui/phone_toasts.mp4")), look=False),
        C("Rare pet news", *screen("toasts3", "none")), C("An event begins", *screen("event", "event_banner"), look=False),
        C("Lucky find", *screen("luck1", "banner_toasts", None, ("Moving", "file:review/ui/pc_luck.mp4"), ("Moving, phone", "file:review/ui/phone_luck.mp4")), look=False),
        *[C(f"Section unlocked, {s}", ("PC", f"file:d22_pets/pc_16x9_section_{s}.png|review/ui/pc_section_{s}.png"), ("Phone", f"file:d22_pets/phone_20x9_section_{s}.png|review/ui/phone_section_{s}.png"), look=False) for s in (2, 6, 10)],
        C("Pet rescued", ("PC", "file:d22_pets/pc_16x9_pet_one.png|review/ui/pc_pet_one.png"), ("Phone", "file:d22_pets/phone_20x9_pet_one.png|review/ui/phone_pet_one.png"), fresh=1),
        C("CALL THEM BACK!, the button", ("PC", "file:overlap/*/pc_16x9_back_first_0.png"), ("Phone", "file:overlap/*/phone_20x9_back_first_0.png")),
        C("CALL THEM BACK!, the three pets", ("PC", "file:overlap/*/pc_16x9_back_first_4.png"), ("Phone", "file:overlap/*/phone_20x9_back_first_4.png"), ("Rare ones", "file:overlap/*/pc_16x9_back_rare_4.png"), ("Rare ones, phone", "file:overlap/*/phone_20x9_back_rare_4.png"))], "Signs while playing"),
]
# what he is asked to look at first stands on the first page (one page may hold 256 MiB)
FIRST = {"windows", "buy"}
NEW, REST = [s for s in REST if s[0] == "windows"] + NEW + [s for s in REST if s[0] == "buy"], [s for s in REST if s[0] not in FIRST]


def slug(text):
    return re.sub(r"[^A-Za-z0-9]+", "-", text).lower().strip("-")


def newest(spec, dev):
    if spec.startswith("file:"):
        L = [p for g in spec[5:].split("|") for p in QA.glob(g)]
    else:  # a case of the lab, with whatever creature it was filmed
        L = [p for case in spec.split("|") for p in LAB.glob(f"*_{dev}_{case}*.mp4") if re.fullmatch(rf"[a-z0-9]+_{dev}_{re.escape(case)}(_[A-Z][A-Za-z-]+)?", p.stem)]
    L = [p for p in L if p.stat().st_size > 60000]  # a recording that broke off after a frame
    return max(L, key=lambda p: p.stat().st_mtime) if L else None


def choice():
    """the comparison of the two looks in four parts that can be seen on a phone: three creatures each, A over B"""
    src, to = QA / "beasts" / "hybrid" / "choice.jpg", QA / "review" / "ab"
    if not src.exists() or (to / "4.jpg").exists() and (to / "4.jpg").stat().st_mtime > src.stat().st_mtime:
        return
    to.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGB")
    k, font = im.width / 1500, ImageFont.truetype("arialbd.ttf", 90)
    for i in range(4):
        x, y = (34 + 733 * (i % 2)) * k, (58 if i < 2 else 518) * k
        part = im.crop((int(x), int(y), int(x + 733 * k), int(y + 440 * k)))
        d = ImageDraw.Draw(part)
        for n, word in enumerate("AB"):
            d.text((14, part.height // 2 * n + 8), word, font=font, fill="white", stroke_width=8, stroke_fill="black")
        part.save(to / f"{i + 1}.jpg", quality=90)


def small(job):
    src, dst, cut = job
    if dst.exists() and dst.with_suffix(".jpg").exists() and dst.stat().st_mtime > max(src.stat().st_mtime, RECIPE):
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.suffix == ".mp4":
        half = dst.with_suffix(".part.mp4")  # a build that is cut off leaves no broken clip
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-ss", str(cut[0]), "-t", str(cut[1])] if cut else []), "-i", str(src), "-vf", "scale=-2:'min(720,ih)',fps=30", "-c:v", "libx264", "-preset", "slow", "-crf", "32", "-maxrate", "1000k", "-bufsize", "2500k",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-ac", "2", "-movflags", "+faststart", str(half)], capture_output=True, text=True, creationflags=0x4000)  # below Studio
        assert r.returncode == 0, (src, r.stderr[-300:])
        png = dst.with_suffix(".png")
        secs = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(half)], capture_output=True, text=True).stdout or 2)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{secs * 0.55:.2f}", "-i", str(half), "-frames:v", "1", "-vf", "scale=-2:360", str(png)], check=True)
        Image.open(png).convert("RGB").save(dst.with_suffix(".jpg"), quality=80)
        png.unlink()
        half.replace(dst)
    else:
        im = Image.open(src).convert("RGB")
        im.thumbnail((1600, 1100))
        im.save(dst, quality=80)


def pages():
    """the two pages: [{ id, n, t, g, c: [card] }], the files to copy, what is missing"""
    jobs, missing, known = {}, [], {}

    def section(sid, title, text, L, group):
        out = []
        for c in L:
            vs, files = [], []
            for label, spec, dev in c["v"]:
                p = newest(spec, dev)
                if p and c.get("since") and p.stat().st_mtime < NEW_LOOK - 600:  # a film with the wings that are gone
                    p = None
                if not p:
                    if not c.get("first") or label == c["v"][0][0]:
                        missing.append(f"{title}: {c['name']} / {label}")
                    continue
                vs.append([label, p, p.stat().st_mtime])
            if c.get("first"):
                vs = vs[:c["first"]]
            if c.get("fresh") and any(m > NEW_LOOK for _, _, m in vs):
                vs = [v for v in vs if v[2] > NEW_LOOK or c["fresh"] == 2 and v[0] == "Whole"]  # a whole reveal stays: his note is about it
            if not vs:
                continue
            cid, made = c["id"] or slug(f"{sid}-{c['name']}"), []
            for label, p, m in vs:
                film = p.suffix == ".mp4"
                dst = OUT / ("v" if film else "p") / f"{sid}-{slug(c['name'] + '-' + label)}{'.mp4' if film else '.jpg'}"
                jobs[dst] = (p, (c.get("cut") or {}).get(label))
                files.append(f"{p.name}:{p.stat().st_size}")
                made.append({"l": label, "f": dst.relative_to(OUT).as_posix(), **({"o": 1} if m < NEW_LOOK and c.get("look", True) else {})})
            out.append({"id": cid, "n": c["name"], "t": c["text"], "v": made, "h": hashlib.md5("|".join(files).encode()).hexdigest()[:8], "m": int(max(m for _, _, m in vs) * 1000), **({"ask": c["ask"]} if c.get("ask") else {})})
            known[cid] = out[-1]
        return {"id": sid, "n": title, "t": text, "g": group, "c": out}

    new, rest = [section(*s) for s in NEW], [section(*s) for s in REST]
    titles = {s[1]: s[0] for s in NEW + REST} | {"Wings": "wings"}
    notes = []
    rows = re.findall(r"^\| (\d+) \| (.+?) \| (.+?) \| (.+?) \|$", read("docs/REVIEW_NOTES_5.md"), re.M)  # only the last round: he has judged the ones before it
    for n, what, words, state in rows:
        if what in {q["w"] for q in notes}:
            continue
        if ": " not in what:  # from the chat, no card
            continue
        title, name = what.split(": ", 1)
        card = known.get(slug(f"{titles[title]}-{name}"))
        if not card:
            missing.append(f"note {n}: no card for {what}")
            continue
        v = card["v"]
        about = {"12": "First visit"}.get(n, "Whole")  # what his note is about comes first
        v = sorted(v, key=lambda q: q["l"] != about)
        notes.append({**card, "v": v, "n": f"{title}: {name}" if title in ("Wings", "Pet reveals") else name, "q": words.strip(), "w": what, "d": state})
    new.insert(0, {"id": "notes", "n": f"Your {len(notes)} notes", "t": "What you wrote, what was done about it, and how it looks now.", "g": f"Your {len(notes)} notes", "c": notes})
    mine = {c["id"] for c in notes}
    for s in rest:  # a card with a note of his is on the first page
        gone = len(s["c"])
        s["c"] = [c for c in s["c"] if c["id"] not in mine]
        if gone > len(s["c"]):
            s["t"] = (s["t"] + " The ones you wrote a note on are on the other page.").strip()
    used = {v["f"] for p in (new, rest) for s in p for c in s["c"] for v in c["v"]}
    return [[s for s in p if s["c"]] for p in (new, rest)], [(p, d, cut) for d, (p, cut) in jobs.items() if d.relative_to(OUT).as_posix() in used], missing


def main(build):
    choice()
    both, jobs, missing = pages()
    print(f"{len(jobs)} files; missing {len(missing)}")
    print("\n".join(missing))
    if not build:
        for p in both:
            for s in p:
                for c in s["c"]:
                    print(s["id"], "|", c["n"], "|", time.strftime("%d %H:%M", time.localtime(c["m"] / 1000)), "|", ", ".join(v["l"] + (" (old look)" if v.get("o") else "") for v in c["v"]))
        return
    with cf.ThreadPoolExecutor(4) as ex:
        list(ex.map(small, jobs))
    keep = {d for _, d, _ in jobs} | {d.with_suffix(".jpg") for _, d, _ in jobs}
    for p in [*OUT.glob("v/*"), *OUT.glob("p/*")]:
        if p not in keep:
            p.unlink()  # this tool's own copies only
    PUB.mkdir(exist_ok=True)
    known = json.loads(NUMBERS.read_text()) if NUMBERS.exists() else {}
    number, changed = {}, 0  # file of ours -> its name on the page
    for _, src, _ in jobs:
        path = src.relative_to(OUT).as_posix()
        n, was = known.get(path, [max([x[0] for x in known.values()], default=0) + 1, ""])
        sha, dst = hashlib.sha1(src.read_bytes()).hexdigest(), PUB / f"{n}{src.suffix}"
        if sha != was or not dst.exists():
            dst.write_bytes(src.read_bytes())
            changed += 1
        known[path], number[path] = [n, sha], dst.name
    NUMBERS.write_text(json.dumps(known))
    answers = json.loads((PUB / "owner_notes.json").read_text(encoding="utf-8")) if (PUB / "owner_notes.json").exists() else {}
    there = set()
    for k, part in enumerate(both):
        to = PUB / f"page{k + 1}"
        to.mkdir(exist_ok=True)
        for p in to.glob("*.js"):
            p.unlink()
        for s in part:
            paths = {v["f"] for c in s["c"] for v in c["v"]}
            (to / f"t-{s['id']}.js").write_text(f"Object.assign(window.THUMBS=window.THUMBS||{{}},{json.dumps({number[q]: thumb(OUT / q) for q in sorted(paths)})})", encoding="utf-8")
        ids, files = {c["id"] for s in part for c in s["c"]}, {number[v["f"]] for s in part for c in s["c"] for v in c["v"]}
        there |= ids
        shown = [{**s, "c": [{**c, "v": [{**v, "f": number[v["f"]]} for v in c["v"]]} for c in s["c"]]} for s in part]
        text = read("tools/review_page.html").replace("<!--TITLE-->", TITLES[k]).replace("<!--OTHER-->", f'<a href="{LINKS[1 - k]}" target="_blank" rel="noopener">{TITLES[1 - k]}</a>')
        for mark, what in (("/*DATA*/[]", shown), ("/*OLD*/{}", {i: a for i, a in answers.items() if i in ids})):
            text = text.replace(mark, json.dumps(what, ensure_ascii=False).replace("<", "\\u003c"))
        (to / "index.html").write_text(text, encoding="utf-8")
        size = sum((PUB / f).stat().st_size for f in files) + sum(p.stat().st_size for p in to.iterdir())
        print(f"page{k + 1}: {len(ids)} cards, {len(files)} clips and pictures, {size / 2**20:.0f} of 256 MiB; the page itself {(to / 'index.html').stat().st_size / 1024:.0f} KiB")
    gone = [p for p in PUB.iterdir() if re.fullmatch(r"\d+\.(mp4|jpg)|index\.html|thumbs\.js", p.name) and p.name not in number.values()]
    for p in gone:
        p.unlink()
    print(f"{changed} files new or changed, {len(gone)} taken out; his answers to cards that are gone: {', '.join(i for i in answers if i not in there) or 'none'}")


def thumb(src):
    im, b = Image.open(src.with_suffix(".jpg")).convert("RGB"), io.BytesIO()
    im.thumbnail((480, 270))
    im.save(b, "JPEG", quality=62)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("list", "build"):
        sys.exit(__doc__)
    main(sys.argv[1] == "build")
