"""Coordinator only, during Play: sweep 7 aspect ratios with StudioDeviceSimulatorService, run tools/gates/ui_probe.luau
in the Client datamodel on each, and save a screen_capture per device to qa/ui_sweep/<label>.png.
    python tools/ui_sweep.py [label ...]       prints one summary line per device and writes qa/ui_sweep/report.json"""
import json, os, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "ui_sweep"
PROBE = (ROOT / "tools" / "gates" / "ui_probe.luau").read_text(encoding="utf-8")
# (label, device preset id or None for a custom resolution, custom width, custom height)
DEVICES = [
    ("pc_16x9", "hd_1080", 0, 0),
    ("mac_16x10", "average_macbook", 0, 0),
    ("ipad_4x3", "ipad_10th_generation", 0, 0),
    ("phone_16x9", "iphone_7", 0, 0),
    ("phone_19x9", "iphone_16_pro", 0, 0),
    ("phone_20x9", "samsung_galaxy_s25_ultra", 0, 0),
    ("ultrawide_21x9", None, 2560, 1080),
    ("trailer", None, 1920, 1080),  # really that many pixels (Studio draws hd_1080 with 2192 x 1232), for tools/studio_wgc.py
]


def set_device(dev, w, h, dm):
    if dev:
        code = (f'local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("{dev}") '
                f'pcall(function() s:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft) end) '
                f'task.wait(1.5) return tostring(s:GetResolutionAsync())')
    else:
        name = "constellation_uw" if (w, h) == (2560, 1080) else f"constellation_{w}x{h}"
        code = (f'local s = game:GetService("StudioDeviceSimulatorService") '
                f'local id for _, d in s:GetDeviceListAsync() do if d == "{name}" then id = d end end '
                f'if not id then id = s:CreateDeviceAsync({{ Name = "{name}", Width = {w}, Height = {h}, PixelDensity = 110, DeviceForm = Enum.DeviceForm.Desktop }}) end '
                f's:SetDeviceAsync(id) task.wait(1.5) return tostring(s:GetResolutionAsync())')
    return studio.run(code, dm)


def main():
    want = set(sys.argv[1:])
    OUT.mkdir(parents=True, exist_ok=True)
    report = {}
    for label, dev, w, h in DEVICES:
        if want and label not in want:
            continue
        r = set_device(dev, w, h, "Client")
        if "error" in r.lower() or "not" in r.lower() and "valid" in r.lower():
            r = set_device(dev, w, h, "Edit")
        time.sleep(1.0)
        probe = studio.run(PROBE, "Client")
        j = {}
        if "UIPROBE " in probe:
            try:
                j = json.loads(probe.split("UIPROBE ", 1)[1].strip())
            except Exception as e:  # keep the raw text for the log
                j = {"parseError": str(e), "raw": probe[-400:]}
        else:
            j = {"raw": probe[-400:]}
        os.environ["STUDIO_SHOT"] = str(OUT / f"{label}.png")
        studio.call("screen_capture", {"capture_id": label})
        report[label] = {"device": dev or f"{w}x{h}", "resolution": r.strip()[-60:], **j}
        print(label, r.strip()[-40:], json.dumps(j.get("counts", j.get("raw", ""))))
    try:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
    except Exception:
        pass
    (OUT / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
