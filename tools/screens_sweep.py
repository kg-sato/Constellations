"""Coordinator only, during Play: open every sidebar screen through the Studio-only LocalPlayer attribute QAOpenScreen, run
tools/gates/ui_probe.luau with the screen open, capture it, then close it with the panel's X. Per device.
    python tools/screens_sweep.py [label ...]   labels from tools/ui_sweep.py DEVICES (default: pc_16x9 phone_20x9)
Writes qa/screens/<label>/<Screen>.png, a sheet.png per device and qa/screens/report.json."""
import json, os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
import ui_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "screens"
# Day 16 (Snipe layout): Pets is the gold plate in the right column, Wings / Daily / Settings are top bar minis and the
# odds button sits on the Luck row of the money stack
BUTTONS = {"Shop": "HUD.Sidebar.ShopCell.Shop", "Wings": "TopbarHUD.Minis.WingsCell.Wings", "Index": "HUD.Sidebar.IndexCell.Index",
           "Pets": "HUD.Sidebar.PetsCell.Pets", "Daily": "TopbarHUD.Minis.DailyCell.Daily",
           "Settings": "TopbarHUD.Minis.SettingsCell.Settings", "Odds": "HUD.Currency.Luck.ViewOdds"}


def click(rel):
    pg = "game.Players." + studio.run("return game:GetService('Players').LocalPlayer.Name", "Client").strip().splitlines()[-1] + ".PlayerGui."
    return studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [
        {"action": "mouseButtonClick", "mouse_button": "left", "instance_path": pg + rel}]})


def main():
    want = sys.argv[1:] or ["pc_16x9", "phone_20x9"]
    report = {}
    for label, dev, w, h in ui_sweep.DEVICES:
        if label not in want:
            continue
        ui_sweep.set_device(dev, w, h, "Client")
        time.sleep(1.0)
        d = OUT / label
        d.mkdir(parents=True, exist_ok=True)
        for name, rel in BUTTONS.items():
            # open through the Studio-only HUDController seam: mouse clicks miss under device emulation scaling
            c = studio.run(f"game:GetService('Players').LocalPlayer:SetAttribute('QAOpenScreen', '{name}') return 'set'", "Client")
            time.sleep(2.0)
            opened = studio.run("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('UIModalOpen'))", "Client").strip()[-5:]
            probe = studio.run(ui_sweep.PROBE, "Client")
            j = json.loads(probe.split("UIPROBE ", 1)[1].strip()) if "UIPROBE " in probe else {"raw": probe[-300:]}
            os.environ["STUDIO_SHOT"] = str(d / f"{name}.png")
            studio.call("screen_capture", {"capture_id": f"{label}_{name}"})
            closed = studio.run("game:GetService('Players').LocalPlayer:SetAttribute('QAOpenScreen', '') return 'closed'", "Client")
            time.sleep(0.8)
            report[f"{label}/{name}"] = {"open": opened, "click": c[-40:], "close": closed[-40:], **j}
            print(label, name, "open", opened, c[-10:], "close", closed[-10:], json.dumps(j.get("counts", j.get("raw", ""))))
        try:
            from PIL import Image
            ims = [Image.open(d / f"{n}.png") for n in BUTTONS]
            iw, ih = ims[0].size
            sheet = Image.new("RGB", (iw * 2, ih * 4), "white")
            for i, im in enumerate(ims):
                sheet.paste(im, ((i % 2) * iw, (i // 2) * ih))
            sheet.save(d / "sheet.png")
        except Exception as e:
            print("sheet failed", e)
    studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
    (OUT / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
