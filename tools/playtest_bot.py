"""Coordinator only (starts and stops Play; a new save every time). A bot plays the real game like a person and writes the
same kind of log the owner keeps by hand: when each wing, section, pet and upgrade came, how long every part took, and
every roadblock it met (stuck walking, refused actions, missing 1 in N numbers, script errors, slow frames, dead time).
    python tools/playtest_bot.py [minutes=15] [seed=1] [--name base]
Writes qa/playtest/<name>.json and .md and prints the .md. tools/playtest_sim.py is the fast one for balance questions."""
import argparse, json, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from playtest_sim import SKILLS, lua, mmss  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
WALL, RUSH = 240, 25  # seconds without anything new = a wall; big steps closer than this = the player skips content
SCRUB = lambda s: re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", s)


def play(minutes, seed):
    ev = []
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
    try:
        for _ in range(30):
            if studio.run("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        sk = SKILLS["average"]
        code = (ROOT / "tools" / "gates" / "playtest_bot.luau").read_text(encoding="utf-8")
        print(studio.run(code.replace("= OPTIONS --", "= " + lua(dict(minutes=minutes, seed=seed, perfect=sk["perfect"], miss=sk["miss"])) + " --", 1), "Client")[-200:], flush=True)
        if "BotLog" not in studio.run("return tostring(game:GetService('ReplicatedStorage'):FindFirstChild('BotLog'))", "Client"):
            sys.exit("the bot did not start")
        t0, done = time.time(), False
        while not done and time.time() - t0 < minutes * 60 + 120:
            time.sleep(20)
            out = studio.run(f"local b = game:GetService('ReplicatedStorage').BotLog local o, i = {{}}, {len(ev)} while #o < 400 do i += 1 local v = b:FindFirstChild(tostring(i)) if not v then break end table.insert(o, v.Value) end return 'LOG [' .. table.concat(o, ',') .. ']'", "Client")
            m = re.search(r"LOG (\[.*\])", out, re.S)
            new = json.loads(m.group(1)) if m else []
            ev += new
            done = any(e["k"] == "end" for e in new)
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if re.search(r"error|Stack Begin|attempt to|infinite yield", x, re.I) and "TeamCreate" not in x]
        ev += [{"t": 0, "k": "console", "x": SCRUB(x)[:240]} for x in errs[-12:]]
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
    return ev


def report(ev, minutes):
    out, seen, big = [f"# Playtest log ({minutes} minutes, new save)", ""], set(), []
    first = lambda key, e, text: key not in seen and (seen.add(key) or out.append(f"- {mmss(e['t'])} {text}") or True)
    for e in ev:
        k, x, d = e["k"], e["x"], e.get("d") or {}
        if k == "flight" and x == "1":
            first("f1", e, "first flight done")
        elif k in ("buy", "section", "free", "goal"):
            out.append(f"- {mmss(e['t'])} {'bought ' if k == 'buy' else 'reached section ' if k == 'section' else ''}{x}" + (f" ({d['cost']:,} Stardust)" if "cost" in d else f" (+{d['Stardust']:,} Stardust)" if d.get("Stardust") else ""))
            if k in ("buy", "section"):
                big.append((e["t"], x))
        elif k == "pet":
            if d["new"]:
                out.append(f"- {mmss(e['t'])} new pet: {x} ({d['rarity']}, 1 in {d['oneIn']:,.0f})")
            for key, text in ((d["rarity"], f"first {d['rarity']}"), (d["size"], f"first {d['size']}"), ("mut" + str(d["mut"] != "None"), f"first modifier: {d['mut']}")):
                if key not in ("Common", "Uncommon", "Normal", "mutFalse"):
                    first(key, e, text)
            for n in (100, 1000, 10000):
                if d["oneIn"] >= n:
                    first(n, e, f"first 1 in {n:,}+ roll")
    fl = [e for e in ev if e["k"] == "flight"]
    mins = [e for e in ev if e["k"] == "minute"]
    out += ["", "## Every minute", "", "| minute | Stardust | a second | Wing Power | wings | section | flights | pets | luck | slow frames | worst frame | memory |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    out += [f"| {e['x']} | {e['d']['dust']:,} | {e['d']['income']:g} | {e['d']['wp']:,} | {e['d']['wing']} | {e['d']['zone']} | {e['d']['flights']} | {e['d']['pets']} | {e['d']['luck']:.2f} | {e['d']['slow']} % | {e['d']['worst']} ms | {e['d']['mem']} MB |" for e in mins]
    if fl:
        mean = lambda key: sum(e["d"][key] or 0 for e in fl) / len(fl)
        out += ["", f"One flight on average: aim {mean('aim'):.1f} s, fly {mean('fly'):.1f} s, cutscene {mean('reveal'):.1f} s, odds on screen after {mean('odds'):.1f} s. {len(fl)} flights."]
    end = [e for e in ev if e["k"] == "end"]
    if end:
        tot = sum(end[0]["d"].values())
        out.append("Time: " + ", ".join(f"{k} {v / tot * 100:.0f} %" for k, v in sorted(end[0]["d"].items(), key=lambda kv: -kv[1])) + ".")
    out += ["", "## Roadblocks", ""]
    n0 = len(out)
    count = {}
    for e in ev:
        if e["k"] in ("fault", "refused", "error", "console", "note"):
            key = re.sub(r"-?\d+(\.\d+)?", "#", e["x"]) if e["k"] != "refused" else e["x"]
            count.setdefault((e["k"], key), []).append(e)
    for (k, _), es in sorted(count.items(), key=lambda kv: -len(kv[1])):
        out.append(f"- {k}: {es[0]['x']}" + (f" (and {len(es) - 1} more)" if len(es) > 1 else "") + f", first at {mmss(es[0]['t'])}")
    for a, b in zip([(0, "joining")] + big, big + [(minutes * 60, "the end of the test")]):
        if b[0] - a[0] >= WALL:
            out.append(f"- wall: nothing new to buy or reach for {mmss(b[0] - a[0])}, from {a[1]} ({mmss(a[0])}) to {b[1]}")
    rush = [(a, b) for a, b in zip(big, big[1:]) if b[0] - a[0] < RUSH]
    if len(rush) >= 3:
        out.append(f"- too fast: {len(rush)} big steps came within {RUSH} s of the one before, for example {rush[0][0][1]} and {rush[0][1][1]} at {mmss(rush[0][1][0])}")
    if len(out) == n0:
        out.append("- none")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("minutes", nargs="?", type=float, default=15)
    ap.add_argument("seed", nargs="?", type=int, default=1)
    ap.add_argument("--name", default="base")
    a = ap.parse_args()
    ev = play(a.minutes, a.seed)
    o = ROOT / "qa" / "playtest"
    o.mkdir(parents=True, exist_ok=True)
    (o / f"{a.name}.json").write_text(json.dumps(ev), encoding="utf-8")
    md = report(ev, a.minutes)
    (o / f"{a.name}.md").write_text(md, encoding="utf-8")
    print(md)
