"""Coordinator only (starts and stops Play, new save): films a whole session of a first-time player and measures how it is spent, to see
where the game is boring. The bot of tools/gates/playtest_bot.luau walks, launches, buys and trains; a child's hand (CHILD of
tools/flight_wind.py) steers its flights. Nothing is skipped.
    python tools/studio_lock.py main -- python tools/session_watch.py [minutes=10] [name=session] [seed=1]
Writes to qa/playtest/: <name>.json (what the bot saw), <name>.md (its log and the share of time he plays and watches) and
<name>_<n>.jpg (a picture every two seconds with its time, 40 a sheet)."""
import json, pathlib, re, subprocess, sys, tempfile, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import playtest_bot as B, studio, studio_win  # noqa: E401,E402
from PIL import Image, ImageDraw  # noqa: E402

FF = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
A = sys.argv[1:] + [None] * 3
MIN, NAME, SEED = float(A[0] or 10), A[1] or "session", int(A[2] or 1)
OUT = B.ROOT / "qa" / "playtest"
W, H, COLS, PER = 320, 180, 8, 40
PLAYS = {"aim", "fly", "train", "walk", "shop"}  # the hands do something; "reveal" is every film


def log_since(n):
    out = studio.run(f"local b = game:GetService('ReplicatedStorage').BotLog local o, i = {{}}, {n} while #o < 300 do i += 1 local v = b:FindFirstChild(tostring(i)) if not v then break end "
                     "table.insert(o, v.Value) end return 'LOG [' .. table.concat(o, ',') .. ']'", "Client")
    m = re.search(r"LOG (\[.*\])", out, re.S)
    return json.loads(m.group(1)) if m else []


def main():
    ev, shots, tmp = [], [], pathlib.Path(tempfile.mkdtemp())
    child = re.search(r'CHILD = """(.*?)"""', (B.ROOT / "tools" / "flight_wind.py").read_text(encoding="utf-8"), re.S).group(1).replace("FORGE", "false").replace("HALF", "false")
    if studio.playing():
        sys.exit("someone is playing")
    studio.call("start_stop_play", {"is_start": True})
    try:
        for _ in range(40):
            if studio.run("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(1)
        studio.run(f"local s = Instance.new('LocalScript') s.Name = 'WatchChild' s.Source = {studio.lstr(child)} s.Parent = game:GetService('Players').LocalPlayer.PlayerScripts return 1", "Client")
        sk = B.SKILLS["average"]
        code = (B.ROOT / "tools" / "gates" / "playtest_bot.luau").read_text(encoding="utf-8")
        studio.run(code.replace("= OPTIONS --", "= " + B.lua(dict(minutes=MIN, seed=SEED, perfect=sk["perfect"], miss=sk["miss"], train=30)) + " --", 1), "Client")
        t0, k = time.time(), 0
        while time.time() - t0 < MIN * 60 + 100 and not any(e["k"] == "end" for e in ev):
            studio_win.run("wake")
            studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            at = time.time() - t0
            time.sleep(27)
            r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
            m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
            if m:
                shots.append((at, m.group(1).replace("\\\\", "\\")))
            ev += log_since(len(ev))
            k += 1
            print(k, B.mmss(at), len(ev), "events", flush=True)
        errs = [x for x in studio.call("get_console_output", {}).splitlines() if re.search(r"error|Stack Begin|attempt to|infinite yield", x, re.I) and "TeamCreate" not in x]
        ev += [{"t": 0, "k": "console", "x": B.SCRUB(x)[:240]} for x in errs[-12:]]
    finally:
        studio.call("start_stop_play", {"is_start": False})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{NAME}.json").write_text(json.dumps(ev), encoding="utf-8")
    md, end = B.report(ev, MIN), [e["d"] for e in ev if e["k"] in ("end", "minute")]
    if end:
        d = end[-1].get("spent", end[-1])
        md += f"\nHands busy {sum(v for k, v in d.items() if k in PLAYS) / sum(d.values()) * 100:.0f} %, films {d['reveal'] / sum(d.values()) * 100:.0f} %: " + ", ".join(f"{k} {v:.0f} s" for k, v in d.items()) + "\n"
    md += "\nFlights: " + "; ".join(f"{e['x']}: {B.mmss(e['t'])}, section {e['d']['zone']}, aim {e['d']['aim']:.0f}, fly {e['d']['fly']:.0f}, films {e['d']['reveal']:.0f} s" for e in ev if e["k"] == "flight") + "\n"
    (OUT / f"{NAME}.md").write_text(md, encoding="utf-8")
    tiles = []
    for i, (at, clip) in enumerate(shots):
        subprocess.run([FF, "-y", "-loglevel", "error", "-i", clip, "-vf", f"fps=1/2,scale={W}:{H}", str(tmp / f"{i:03d}_%03d.png")], check=False)
        for j, f in enumerate(sorted(tmp.glob(f"{i:03d}_*.png"))):
            im = Image.open(f).convert("RGB")
            ImageDraw.Draw(im).text((4, 2), B.mmss(at + j * 2), fill="white", stroke_width=2, stroke_fill="black", font_size=20)
            tiles.append(im)
    for n in range(0, len(tiles), PER):
        part = tiles[n:n + PER]
        sheet = Image.new("RGB", (COLS * W, -(-len(part) // COLS) * H))
        for j, im in enumerate(part):
            sheet.paste(im, (j % COLS * W, j // COLS * H))
        sheet.save(OUT / f"{NAME}_{n // PER + 1}.jpg", quality=82)
    print(md)


if __name__ == "__main__":
    main()
