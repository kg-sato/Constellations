"""Films the walk up to the Sky Tree in the hub (src/client/Cine/TreeFilm.luau) in Play and cuts it into contact sheets with every shot at its
first, middle and last tenth (docs/FILM_PLAN.md section 5). One Play on a seeded save without a level; refuses while Studio is in Play,
starts and stops it itself.
    python tools/tree_film.py [case ...] [nocut]     (default: every case, qa/tree_film)
    python tools/tree_film.py case ... looks buy phone calm nocut     and those parts of tools/sky_tree_shots.py after them, in the same Play
    python tools/tree_film.py cut [case ...]         the sheets of the last run, with the window after the film: no Studio, so outside the lock
    python tools/tree_film.py canvas                 the cards in qa/canvas/13-upgrade-hut out of those
  arrive          the hut's prompt for the first time: the whole film, then the window
  arrive_s        the prompt again: the short one
  skip            the whole one, and a real click on the picture after a second
  p_arrive        the prompt on the phone (20:9)
  calm_arrive     under Reduced Motion: a still picture
Prints per case the runner's own line (FilmLog: length and every shot), frame times, particles, draw calls and triangles, the long
frames of the window that opens after it, what the film did not give back, and the session's script errors. It borrows the Workshop films' tool (its watch, its state, its cutting)."""
import json, pathlib, shutil, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sky_tree_shots as T  # noqa: E402
import workshop_film as W  # noqa: E402
import review_play, studio, studio_win, ui_sweep  # noqa: E402

W.OUT = OUT = T.ROOT / "qa" / "tree_film"
W.ERRORS += r"|TreeFilm|SkyTree"
AFTER = 3.2  # the clip goes on into the window: the tree grows there
OPENS = f"r.open = {{}} local t0 = os.clock() while os.clock() - t0 < {AFTER} do local dt = RS.RenderStepped:Wait() if os.clock() - t0 < 1 then table.insert(r.open, math.floor(dt * 1000 + 0.5)) end end"
WATCH = W.WATCH.replace("task.wait(1.2)", OPENS)
assert "r.open" in WATCH
PC, PHONE = W.PC, W.PHONE
# device, what: Tap = a click on the picture after a second; Whole = under QACineFresh; Wait = the game leaves 25 s between a film and a short one
CASES = {
    "arrive": (PC, {}),
    "arrive_s": (PC, {"Wait": 25}),
    "skip": (PC, {"Whole": True, "Tap": True}),
    "p_arrive": (PHONE, {"Whole": True}),
    "calm_arrive": (PC, {"Calm": True, "Wait": 25}),
}
W.WANT = WANT = [a for a in sys.argv[1:] if a in CASES] or list(CASES)
PARTS = [a for a in sys.argv[1:] if a in T.PARTS]
SAVE = {**T.SAVE, "Levels": {}, "Stardust": 9_000_000_000}
FILM = "return tostring(p:GetAttribute('FilmName'))"
SCREEN = "return 'OPEN ' .. tostring(p:GetAttribute('UIModalOpen') == true)"


def shut():
    T.attr("QAOpenScreen", "SkyTree")
    T.attr("QAOpenScreen", "")
    time.sleep(0.8)


def hut():
    """the hero at the hut's prompt, the window shut"""
    if W.client(SCREEN).endswith("true"):
        shut()
    T.last(T.TO_HUT)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        raise SystemExit("Studio is in Play: someone is playtesting")
    studio_win.run("big")
    label, dev, calm, report = {d[0]: d for d in ui_sweep.DEVICES}, PC, False, {}
    ui_sweep.set_device(*label[dev][1:], "Edit")
    T.play(SAVE)
    try:
        for _ in range(60):
            if W.client(W.READY).endswith("ready"):
                break
            time.sleep(2)
        T.last(T.OFFER_GONE)
        for name in WANT:
            d, how = CASES[name]
            rec, t0 = {}, time.time()
            if d != dev:
                shut()
                ui_sweep.set_device(*label[d][1:], "Client")
                dev = d
                time.sleep(1.5)
            if bool(how.get("Calm")) != calm:
                calm = not calm
                W.client(W.REDUCED % ("true" if calm else "false"))
            T.attr("QACineFresh", "Whole" in how)
            time.sleep(how.get("Wait", 0))
            hut()
            before = W.grab("STATE", W.client(W.STATE))
            review_play.front()
            W.film(True)
            W.client(WATCH)
            time.sleep(0.4)
            rec["prompt"] = T.last(T.PROMPT)
            for _ in range(4 if how.get("Tap") else 0):
                time.sleep(0.7)
                if "Tree" in W.client(FILM):
                    W.mouse(x=700, y=420)
            raw = ""
            for _ in range(40):
                raw = W.client("return 'WATCH ' .. tostring(p:GetAttribute('QAWatch'))")
                if "{" in raw:
                    break
                time.sleep(1)
            clip = W.film(False)
            w = rec["watch"] = W.grab("WATCH", raw)
            rec["window"] = W.client(SCREEN)
            rec["left"] = W.differ(before, W.grab("STATE", W.client(W.STATE)))
            if clip:
                shutil.copyfile(clip, OUT / f"{name}_raw.mp4")
            report[name] = rec
            away = ", ".join(f"shot {k} {100 * b / a:.0f} %" for k, (a, b) in sorted((w.get("away") or {}).items(), key=lambda x: float(x[0])) if b)
            print(f"{name}: {w.get('log')}\n   mean {w.get('mean', 0):.1f} ms, p95 {w.get('p95', 0):.1f}, worst {w.get('worst', 0):.1f} over {w.get('frames')} frames | fx peak {w.get('fx')} a second | "
                  f"draws {w.get('draws0')} -> {w.get('draws')}, tris {w.get('tris')}, parts {w.get('parts')}, emitters {w.get('emitters')} | {rec['window']} {rec.get('prompt', '')} | {time.time() - t0:.0f} s\n"
                  f"   the window's first second: frames over 25 ms {[x for x in w.get('open') or [] if x > 25]}\n   his head outside the picture: {away or 'never'}\n   not as before: {json.dumps(rec['left'])}", flush=True)
            if not w.get("began"):
                print("   it did not play; console:", W.errors()[-6:], flush=True)
                if name == WANT[0]:
                    break  # nothing will: give Studio back
        shut()
        if PARTS:
            T.attr("QACineFresh", False)
            T.wake()
            rep = json.loads(T.REPORT.read_text(encoding="utf-8")) if T.REPORT.exists() else {}
            report["broke off"] = T.captures(rep, PARTS)
            T.REPORT.write_text(json.dumps(rep, indent=1), encoding="utf-8")
        report["errors"] = W.errors()
        print("errors", len(report["errors"]), *report["errors"][-14:], sep="\n    ")
    finally:
        (OUT / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
        T.stop({}, "session errors")
        time.sleep(2)
        studio.run('game:GetService("StudioDeviceSimulatorService"):SetDeviceAsync("hd_1080") task.wait(1) return 1', "Edit")


def cut():
    data = json.loads((OUT / "report.json").read_text(encoding="utf-8"))
    for key in WANT:
        w = data.get(key, {}).get("watch") or {}
        if w.get("ended"):
            w["shots"].append(["window", w["ended"]])  # the match cut belongs to the film
            w["ended"] += AFTER - 0.4
            W.cut(key, data[key])


CARDS = {
    "arrive": ("v6-film-arrive", "v6 \u00b7 film 13, walking up to the Sky Tree for the first time: it wakes, its wings open behind it, and the lens goes in on the light where the window's heart is"),
}


def canvas():
    from PIL import Image
    for key, (stem, title) in CARDS.items():
        pages = [Image.open(p) for p in sorted(OUT.glob(f"{key}_[0-9].jpg"))]
        sheet = Image.new("RGB", (pages[0].width, sum(p.height for p in pages)))
        y = 0
        for p in pages:
            sheet.paste(p, (0, y))
            y += p.height
        sheet.save(T.CANVAS / f"{stem}-sheet.jpg", quality=86)
        shutil.copyfile(OUT / f"{key}.mp4", T.CANVAS / f"{stem}-pc.mp4")
        for name, what in ((f"{stem}-pc.mp4", title), (f"{stem}-sheet.jpg", title + " (every shot at its first, middle and last tenth)")):
            (T.CANVAS / name).with_suffix(".json").write_text(json.dumps({"kind": "capture", "path": f"qa/canvas/13-upgrade-hut/{name}", "title": what}), encoding="utf-8")
    print("canvas cards in", T.CANVAS)


if __name__ == "__main__":
    if "canvas" in sys.argv:
        canvas()
    else:
        if "cut" not in sys.argv:
            main()
        if "nocut" not in sys.argv:
            cut()
