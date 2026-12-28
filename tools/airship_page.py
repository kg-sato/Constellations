"""The airship's page of grading (the owner, 2026-12-28: "do a full design / report for me to grade the ship / new section that is unlocked in endgame"): the code
of the review page (tools/review_page.py, .html) with its own cards. The numbers in the tables come from src/shared/Config/AirshipConfig.luau;
the measured ones (WORTH, SHARE) from the simulated players of tools/pace.py, 48 of them, 2026-12-28.
    python tools/airship_page.py        builds qa/rp/airship/: index.html and beside it every clip and picture
Pictures and clips: tools/airship_shots.py (the window), tools/airship_card_test.py (the card), qa/progress (the ships)."""
import hashlib, json, re, sys, pathlib, time  # noqa: E401

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import review_page as R  # noqa: E402

TO = R.QA / "rp" / "airship"
NO_SHIP = time.mktime((2026, 12, 28, 5, 50, 0, 0, 0, -1))  # the first recordings at the pier showed a new player's first flight instead of the ship
CFG = R.read("src/shared/Config/AirshipConfig.luau")
ZONE = {int(k): v for k, v in R.SECTION.items()}


def numbers(field):
    return [float(x) for x in re.search(rf"\b{field} = \{{ ([^}}]+) \}}", CFG).group(1).split(",")]


def cost(key):
    return [float(x) for x in re.search(rf"\n\t{key} = \{{ Name.*?Cost = \{{ ([^}}]+) \}}", CFG).group(1).split(",")]


def money(x):
    return "free" if x == 0 else f"${x / 1e12:g}T"


def table(head, rows):
    return '<div class="wide"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table></div>"


TRIPS = re.findall(r'\{ Key = "(\w+)", Zone = (\d+), Name = "([^"]+)", Words = "([^"]+)"', CFG)
# minutes of the pen's money in one crate of each trip, with the ship and the crew the simulated players have in that section
WORTH = {"Money": (13, 19, 34), "Luck": (None, 12, 20), "Power": (None, 12, 20), "Pet": (None, 10, 17), "Treasure": (None, None, 20), "Gold": (None, None, 42), "Rainbow": (None, None, 44)}
# section: (minutes there with the ship, without it, the ship's part of all money in percent)
SHARE = {10: (4.7, 4.8, 11), 11: (5.9, 7.2, 52), 12: (6.2, 6.7, 62), 13: (7.9, 8.9, 65), 14: (7.7, 10.7, 79), 15: (8.5, 16.7, 83), 16: (11.3, 30.0, 88)}
CHANCE, BONUS = float(re.search(r"TreasureChance = ([\d.]+)", CFG)[1]), float(re.search(r"TreasureBonus = ([\d.]+)", CFG)[1])
TREASURES = re.findall(r'\{ Id = "\w+", Zone = (\d+), Name = "([^"]+)" \}', CFG)
GOLD, RAINBOW = [(float(m), float(c)) for m, c in re.findall(r'Key = "(?:Gold|Rainbow)", Name = "[^"]+ Crate".*?Mult = (\d+), Chance = (\d+)', CFG)]


def html():
    """the cards that are words and tables: id -> (what stands on its tile, html)"""
    sec, share, slots, hold = numbers("Seconds"), numbers("Share"), numbers("Slots"), numbers("Hold")
    speed, cargo, cabin = cost("Speed"), cost("Cargo"), cost("Cabin")
    out = {}
    out["what"] = ("What it is", f"""<p><b>At section 10 you get your own flying ship.</b> You put pets on it that you do not use. Every five minutes it comes back with a crate, even when you are not playing.</p>
<p><b>Why a player wants it:</b> before, the last sections were one long wait. In our test runs section 15 took {SHARE[15][1]:.0f} minutes and section 16 took {SHARE[16][1]:.0f}. With the ship it is {SHARE[15][0] + .01:.0f} and {SHARE[16][0]:.0f}.</p>
<p>And there was nothing to do with the many pets in the bag. Now they have a job.</p>""")
    low, high = min(SHARE[z][2] for z in (14, 15, 16)), max(SHARE[z][2] for z in (14, 15, 16))
    out["question"] = ("Too much money?", f"""<p><b>From section 14 on, {low} to {high} of 100 coins come from the ship. Is that what you want?</b></p>
<p>It means that the ship pays for the last wings, and what your pen and your flights earn hardly counts there any more.</p>
<p>Good means: leave it. Change means: the ship should bring less, and flying and the pen more. Write how much if you like: half of the money would be my number. Measured with 48 made-up players; nothing is changed yet.</p>""")
    out["trips"] = ("Seven trips", "<p>The three numbers say how much money is in one crate: as much as your pen earns in so many minutes, when you are in section 10, 13 or 16. They are averages.</p>"
        + table(("Trip", "What it brings", "10", "13", "16"), [(f"{n}<small>from section {z}</small>", w, *["" if x is None else str(x) for x in WORTH[k]]) for k, z, n, w in TRIPS]))
    clock = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
    rows = []
    for i in range(6):
        rows.append((str(i + 1), f"{clock(sec[i])}<br>{money(speed[i])}", f"{share[i] / share[0]:.0%}<br>{money(cargo[i])}", f"{slots[i]:g} pets, {hold[i]:g} crates<br>{money(cabin[i])}" if i < len(slots) else ""))
    out["upgrades"] = ("Three upgrades", table(("", "Faster Trips: time for a crate", "Bigger Crates: money in a crate", "More Crew: places, and crates it can hold"), rows)
        + "<p style='margin-top:12px'>In our test runs a player has bought all of them by section 15.</p>")
    plain = 100 - GOLD[1] - RAINBOW[1]
    out["crates"] = ("Crates", table(("Crate", "Chance", "What is in it"), [("Wooden", f"{plain:g} in 100", "Money"), ("Golden", f"{GOLD[1]:g} in 100", f"{GOLD[0]:g} times as much"), ("Rainbow", f"{RAINBOW[1]:g} in 100", f"{RAINBOW[0]:g} times as much")])
        + f"<p style='margin-top:12px'>On the Golden Tide golden ones come 3 times as often. On the Rainbow Voyage rainbow ones come 4 times as often.</p><p>A crate can also hold a pet, 2x Luck or Wing Power.</p>")
    byzone = {}
    for z, n in TREASURES:
        byzone.setdefault(int(z), []).append(n)
    names = {int(z): n for _, z, n, _ in TRIPS}
    out["treasures"] = (f"{len(TREASURES)} treasures", table(("Trip", "Its two treasures"), [(names[z], ", ".join(L)) for z, L in byzone.items()])
        + f"<p style='margin-top:12px'>{CHANCE:g} of 100 crates hold one, on the Treasure Hunt 40 of 100. Every treasure makes all crates {BONUS:.0%} bigger for good.</p>"
        "<p>In our test runs a player has one or two of them when he buys the last wings. The rest is for afterwards.</p>")
    out["share"] = ("How much it earns", table(("Section", "The ship's part of all your money", "Minutes there", "Without a ship"), [(f"{z}<small>{ZONE[z]}</small>", f"{s}%", f"{a + .01:.0f}", f"{b + .01:.0f}") for z, (a, b, s) in SHARE.items()])
        + "<p style='margin-top:12px'>Measured with 48 made-up players of average skill. To the last wings they need 90 minutes with the ship and 123 without.</p>")
    out["strong"] = ("What is strong", """<ul><li>Spare pets have a job. More rare pets in the bag means more in the crates.</li><li>It works while you are away. That is a good reason to come back.</li>
<li>Every new section also brings a new trip, up to the last one.</li><li>It takes the long wait out of the last sections.</li><li>Opening many crates at once feels like a present.</li></ul>""")
    out["weak"] = ("What is weak", f"""<ul><li><b>It earns too much.</b> From section 14 on, 8 of 10 coins come from the ship. Flying itself pays little there, and flying is the game.</li>
<li>While it sails there is nothing to do with it.</li><li>The trips differ only in what they pay. You pick the best one and never change it.</li>
<li>Nobody else sees your ship.</li><li>When it gets bigger, nothing happens. It just looks different.</li><li>You find only one or two treasures before the end, so the collection feels far away.</li></ul>""")
    ideas = [("Make flying worth more", "The ship brings about half of the money in the last sections, not 8 of 10. What it loses goes to your flights. The time you need stays the same.", "Half ship, half flying"),
             ("Meet your ship in the air", "While it is on a trip you can see it on your flight. Fly close and your pets throw you a crate. So it gives you something to do, and it makes you fly.", "Meet it in the air"),
             ("Trips that feel different", "Each trip likes other pets: the Treasure Hunt likes dark ones, the Golden Tide golden ones. You change your crew, not only the trip.", "Pets that fit the trip"),
             ("Everybody sees your ship", "The ships of all players lie at their own piers and fly over the hub. A big one with rare pets on deck is something to show.", "Show your ship"),
             ("A moment when it grows", "When your ship reaches its second and its third size, you see it: a short scene at the pier, 5 seconds, new sails and a bell.", "A scene when it grows")]
    for i, (name, words, tile) in enumerate(ideas):
        out[f"idea{i + 1}"] = (tile, f"<p><b>{name}.</b> {words}</p><p>Not built. Good means: build it. Change means: no, or not like this.</p>")
    return out, [i[0] for i in ideas]


def compare():
    """the ship builder's large sheet (old and new, four rows of four) in parts that can be seen on a phone: before and now"""
    src, to = R.QA / "progress" / "airship_new.jpg", R.QA / "airship_page"
    if not src.exists():
        return
    im = R.Image.open(src).convert("RGB")
    w, h, font = im.width / 4, im.height / 4, R.ImageFont.truetype("arialbd.ttf", 54)
    for name, row, col in (("size1", 0, 0), ("size2", 1, 0), ("size3", 2, 0), ("crate", 3, 0), ("pier", 3, 2)):
        part = im.crop((round(col * w) + 8, round(row * h) + 44, round((col + 2) * w) - 8, round((row + 1) * h) - 6))
        if name == "pier":                                       # from the wide picture: on the sheet an offer lay over it
            half = part.width // 2
            now = R.Image.open(R.QA / "airship" / "game_pc_1_wide.png").convert("RGB").crop((620, 190, 1420, 190 + round(800 * part.height / half)))
            part.paste(now.resize((half, part.height), R.Image.LANCZOS), (part.width - half, 0))
        d = R.ImageDraw.Draw(part)
        for k, word in enumerate(("Before", "Now")):
            d.text((k * part.width // 2 + 22, 14), word, font=font, fill="white", stroke_width=6, stroke_fill="#14224d")
        part.save(to / f"new_{name}.jpg", quality=92)


def shots(name, *more):
    def kind(tag):                                               # the clip where there is one: its last picture is always newer
        clip = f"airship_page/{tag}_{name}.mp4"
        return "file:" + (clip if (R.QA / clip).exists() else f"airship_page/{tag}_{name}.png")
    return [("PC", kind("pc")), ("Phone", kind("phone")), *more]


def main():
    compare()
    words, ideas = html()
    C = R.C
    T = lambda key, name: {"name": name, "r": words[key], "id": key}
    steps = [("section_card", "Reach section 10", "file:airship_card/land_card.png|airship_card/card_pc_16x9.png"), ("trip", "Choose a trip", "file:airship_page/pc_trips.png"), ("crew", "Put pets on board", "file:airship_page/pc_crew.png"),
             ("sail", "It sails for five minutes", "file:airship/game_pc*_1_out.png"), ("open", "Open the crates", "file:airship_page/pc_open_many.png"), ("up", "Make it better", "file:airship_page/pc_upgrade.png"), ("tre", "Find treasures", "file:airship_page/pc_treasures.png")]
    parts = [
        ("ship", "The ship", "Built again in the block style of the rest of the game. The animal heads and the wings have the smooth look of the new pets.", [
            C("The three ships, before and now", *[(f"Size {n}", f"file:airship_page/new_size{n}.jpg") for n in (1, 2, 3)]), C("The crate and the pier, before and now", ("Crate", "file:airship_page/new_crate.jpg"), ("Pier", "file:airship_page/new_pier.jpg")), C("The new ship at its pier", *[(f"Size {n}", f"file:airship/game_pc*_{n}_wide.png") for n in (1, 2, 3)], ("From the air", "file:airship/game_pc*_3_out.png"), ("Phone", "file:airship/game_phone*_1_walk.png")),
            C("It leaves and comes home with crates", *[(f"Size {n}", f"file:airship/sail_{n}.mp4") for n in (1, 2, 3)]), C("On deck, with your pets", ("Size 1", "file:airship/game_pc*_1_deck.png"), ("Size 3", "file:airship/game_pc*_3_deck.png"))]),
        ("question", "A question for you", "", [T("question", "Does the ship earn too much?")]),
        ("banner", "The banner", "It comes once, the first time you are back at the hub with section 10 reached.", [
            C("Airship Unlocked!", ("PC", "file:airship_card/card_pc_16x9.mp4"), ("Phone", "file:airship_card/card_phone_20x9.mp4"), ("Picture", "file:airship_card/card_pc_16x9.png"), ("Tablet", "file:airship_card/card_ipad_4x3.png")),
            C("Beside the card of a new section", ("Both, moment by moment", "file:progress/airship_card.jpg"))]),
        ("idea", "The idea", "", [T("what", "What it is"), {"name": "How it runs", "id": "runs", "steps": steps}]),
        ("window", "The window", "Every tab and every state.", [
            C("Trips", *shots("trips"), ("The first visit", "file:airship_page/pc_trips_first.png"), ("First visit, phone", "file:airship_page/phone_trips_first.png")), C("Crew", *shots("crew")),
            C("Upgrade", *shots("upgrade"), ("All bought", "file:airship_page/pc_upgrade_done.png")), C("Treasures", *shots("treasures")),
            C("Opening one crate", *shots("open_one")), C("Opening six, with a golden and a rainbow one", *shots("open_many")),
            C("The ship is full", *shots("full")), C("Before section 10", *shots("locked"))]),
        ("numbers", "The numbers", "", [T("trips", "The seven trips"), T("upgrades", "The upgrades and their prices"), T("crates", "The crates"), T("treasures", "The treasures"), T("share", "How much of the money it makes")]),
        ("view", "My honest view", "What I think of it. The ideas are only for you to judge, none is built.", [T("strong", "What is strong"), T("weak", "What is weak"), *[T(f"idea{i + 1}", f"Idea {i + 1}: {n}") for i, n in enumerate(ideas)]]),
    ]
    TO.mkdir(parents=True, exist_ok=True)
    jobs, missing, data, used = [], [], [], {"index.html"}

    def copy(spec, name):
        p = R.newest(spec, "")
        if not p or p.parent.name == "airship" and p.stat().st_mtime < NO_SHIP:
            return None, None
        dst = TO / f"{name}{'.mp4' if p.suffix == '.mp4' else '.jpg'}"
        jobs.append((p, dst, (.9, 60) if p.parent.name == "airship_page" else None))  # (while the window opens, its icons are still loading)
        used.update({dst.name, dst.with_suffix(".jpg").name})
        return p, dst

    for sid, title, text, L in parts:
        cards = []
        for c in L:
            cid = c.get("id") or R.slug(f"{sid}-{c['name']}")
            if c.get("steps"):
                figs = []
                for key, cap, spec in c["steps"]:
                    p, dst = copy(spec, f"step-{key}")
                    if p:
                        figs.append(f'<figure><img src="{dst.name}" alt=""><figcaption>{cap}</figcaption></figure>')
                    else:
                        missing.append(f"{title}: {c['name']} / {cap}")
                c = {**c, "r": ("Seven steps", '<div class="steps">' + "".join(figs) + "</div>")}
            if c.get("r"):
                k, r = c["r"]
                cards.append({"id": cid, "n": c["name"], "t": "", "k": k, "r": r, "v": [], "h": hashlib.md5(r.encode()).hexdigest()[:8], "m": 0})
                continue
            made, files, when = [], [], 0
            for label, spec, _ in c["v"]:
                p, dst = copy(spec, R.slug(f"{sid}-{c['name']}-{label}"))
                if not p:
                    missing.append(f"{title}: {c['name']} / {label}")
                    continue
                made.append({"l": label, "f": dst.name})
                files.append(f"{p.name}:{p.stat().st_size}")
                when = max(when, p.stat().st_mtime)
            if made:
                cards.append({"id": cid, "n": c["name"], "t": c["text"], "v": made, "h": hashlib.md5("|".join(files).encode()).hexdigest()[:8], "m": int(when * 1000)})
        if cards:
            data.append({"id": sid, "n": title, "t": text, "g": title, "c": cards})
    with R.cf.ThreadPoolExecutor(4) as ex:
        list(ex.map(R.small, jobs))
    for s in data:
        stills = {v["f"]: R.thumb(TO / v["f"]) for c in s["c"] for v in c["v"]}
        used.add(f"t-{s['id']}.js")
        (TO / f"t-{s['id']}.js").write_text(f"Object.assign(window.THUMBS=window.THUMBS||{{}},{json.dumps(stills)})", encoding="utf-8")
    page = R.read("tools/review_page.html")
    for was, now in (("<!--TITLE-->", "The airship"), ("<!--OTHER-->", ""), ("'fsp-review'", "'fsp-airship'"), ("? '../' : ''", "? '' : ''"), ("/*DATA*/[]", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")),
                     ("every cutscene, every screen, every creature and every pair of wings as a short clip or picture", "the pet airship of section 10, its banner, its window, its numbers and ideas for it")):
        assert was in page, was
        page = page.replace(was, now)
    (TO / "index.html").write_text(page, encoding="utf-8")
    for p in TO.iterdir():
        if p.name not in used:
            p.unlink()
    print(f"{sum(len(s['c']) for s in data)} cards, {sum(p.stat().st_size for p in TO.iterdir()) / 2**20:.0f} MiB of 256; missing {len(missing)}")
    print("\n".join(missing))


if __name__ == "__main__":
    main()
