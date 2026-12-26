"""Films the Studio window at 60 frames a second while Play runs, and cuts a small clip for every important moment (owner, 2026-12-25:
"playing the whole game through and recording (60fps do t make it too high quality) clips of the important parts to review later").
Used by tools/progress_log.py full. Windows' own window capture: Studio may lie behind other windows (not minimized), nothing takes the
focus. There is no sound in the clips.
    r = Recorder(raw.mkv); r.start(); ...; r.stop(); cut(raw.mkv, late, moments(diary), folder)"""
import pathlib, re, subprocess, sys, time  # noqa: E401
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, studio_win  # noqa: E401,E402
from PIL import Image  # noqa: E402

FF = "ffmpeg"
W, H = 1216, 684  # fits into Studio's view on this screen
DEVICE = f"""local s = game:GetService("StudioDeviceSimulatorService") local id
for _, d in s:GetDeviceListAsync() do if d == "constellation_film" then id = d end end
id = id or s:CreateDeviceAsync({{ Name = "constellation_film", Width = {W}, Height = {H}, PixelDensity = 110, DeviceForm = Enum.DeviceForm.Desktop }})
s:SetDeviceAsync(id) task.wait(1.5) return tostring(s:GetResolutionAsync())"""
PINK = """local g = Instance.new("ScreenGui") g.Name = "QAPink" g.DisplayOrder = 1e6 g.IgnoreGuiInset = true g.ScreenInsets = Enum.ScreenInsets.None
local f = Instance.new("Frame") f.Size = UDim2.fromScale(1, 1) f.BorderSizePixel = 0 f.BackgroundColor3 = Color3.new(1, 0, 1) f.Parent = g
g.Parent = game:GetService("Players").LocalPlayer.PlayerGui return 1"""


class Recorder:
    def __init__(self, raw):
        self.raw, self.p = pathlib.Path(raw), None
        self.raw.parent.mkdir(parents=True, exist_ok=True)

    def view(self):
        """where the game's picture lies in the window: the box of a pink sheet over it"""
        studio.run(PINK, "Client")
        time.sleep(0.6)
        png = self.raw.with_suffix(".png")
        h = studio_win.studio_windows()[0]
        subprocess.run([FF, "-y", "-v", "error", "-filter_complex", f"gfxcapture=hwnd={h}:capture_cursor=0,hwdownload,format=bgra", "-frames:v", "3", "-update", "1", str(png)], check=True)
        studio.run("game:GetService('Players').LocalPlayer.PlayerGui.QAPink:Destroy() return 1", "Client")
        im = Image.open(png).convert("RGB")
        r, g, b = im.split()
        box = Image.merge("RGB", (r.point(lambda v: 255 * (v > 240)), g.point(lambda v: 255 * (v < 15)), b.point(lambda v: 255 * (v > 240)))).convert("L").point(lambda v: 255 * (v > 250)).getbbox()
        png.unlink()
        return h, im.size, box

    def start(self):
        studio_win.run("wake")
        h, (w0, h0), (x0, y0, x1, y1) = self.view()
        w, hh = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
        print("picture", w, "x", hh, "in the window at", x0, y0, flush=True)
        src = f"gfxcapture=hwnd={h}:max_framerate=60:capture_cursor=0:crop_left={x0}:crop_top={y0}:crop_right={w0 - x0 - w}:crop_bottom={h0 - y0 - hh},hwdownload,format=bgra,fps=60"
        self.log = open(self.raw.with_suffix(".log"), "w")
        self.p = subprocess.Popen([FF, "-y", "-v", "info", "-stats_period", "10", "-filter_complex", src, "-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "32", "-maxrate", "8M", "-g", "60", str(self.raw)],
                                  stdin=subprocess.PIPE, stderr=self.log, creationflags=0x4000)  # below normal priority: the game comes first
        while not (self.raw.exists() and self.raw.stat().st_size > 0) and self.p.poll() is None:
            time.sleep(0.05)
        return time.time()

    def stop(self):
        if self.p and self.p.poll() is None:
            self.p.communicate(b"q", timeout=60)
        self.log.close()


def moments(diary, top):
    """[(from, to, title)] in the diary's seconds; top = the names of the pets whose first time is worth a clip; so is the first of each rarity"""
    phases = [(e["t"], e["x"]) for e in diary if e["k"] == "do"]
    ends = [(a[0], b[0], a[1]) for a, b in zip(phases, phases[1:])]
    seen, out = set(), []

    def film(t, before=1, after=4):  # films that touch the moment, one after the other
        got = [(a, b) for a, b, x in ends if x.startswith("film") and b >= t - before and a <= t + after]
        return (min(a for a, _ in got), max(b for _, b in got)) if got else None

    def add(t, title, lead=3, tail=6, most=60, after=4):
        f = film(t, after=after)
        a, b = min(t - lead, f[0] - 1 if f else 1e9), max(t + tail, f[1] + 2 if f else 0)
        out.append((max(0, a), min(b, a + most), title))

    hub = [a for a, b, x in ends if x == "hub" and a > 30]
    if hub:
        out.append((0, min(hub[0] + 4, 150), "The opening"))
    for e in diary:
        t, k, x, d = e["t"], e["k"], e["x"], e.get("d") or {}
        if k == "section":
            fly = [(a, b) for a, b, p in ends if p == "fly" and a <= t + 1]
            a, b = fly[-1] if fly else (t - 15, t + 5)
            out.append((max(0, a - 4), min(b + 14, a + 60), f"Section {d['n']} {x}"))
        elif k == "wings":
            add(t, f"Wings {d['n']} {x}", after=8)  # the walk home from the shop comes first
        elif k == "goal" or k == "event":
            if x not in seen and t > 40:  # what is on as he joins is no moment
                add(t, x, tail=10)
                seen.add(x)
        elif k == "pet" and d.get("new") and (x in top or d["rarity"] not in seen):
            add(t, f"{d['rarity']} {x}", lead=1, tail=10)
        elif k in ("free", "tree", "training", "refused"):
            name = re.sub(r"[\d(,].*", "", x).strip() if k != "training" else "Training upgrade"
            if name not in seen:
                add(t, {"tree": "Sky Tree ", "refused": "Refused "}.get(k, "") + name)
            seen.add(name)
        if k == "pet":
            seen.add(d["rarity"])
    drill = [(a, b) for a, b, x in ends if x == "train" and b - a > 8]
    for n, (a, b) in enumerate(drill[:1] + drill[1:][-1:]):
        out.append((a - 2, min(b + 3, a + 40), "First training" if n == 0 else "Last training"))
    out.sort(key=lambda c: (c[0], -c[1]))
    joined = []
    for a, b, title in out:
        if joined and a < joined[-1][1] and (b <= joined[-1][1] or b - joined[-1][0] < 90):
            joined[-1] = (joined[-1][0], max(b, joined[-1][1]), joined[-1][2] + (", " + title if title not in joined[-1][2] and joined[-1][2].count(",") < 4 else ""))
        else:
            joined.append((a, b, title))
    return joined


def cut(raw, late, wanted, folder):
    """late = seconds of film before the diary's second 0"""
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)

    def one(i):
        a, b, title = wanted[i]
        name = f"{i + 1:03d}_{int(a // 3600)}-{int(a % 3600 // 60):02d}-{int(a % 60):02d}_{re.sub(r'[^A-Za-z0-9]+', '-', title)[:60].strip('-')}.mp4"
        subprocess.run([FF, "-y", "-v", "error", "-ss", f"{max(0, a + late):.2f}", "-i", str(raw), "-t", f"{b - a:.2f}", "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "34", "-maxrate", "4M",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(folder / name)], check=True)
        return dict(t=round(a, 1), len=round(b - a, 1), title=title, file=f"{folder.name}/{name}")
    with ThreadPoolExecutor(3) as pool:
        return list(pool.map(one, range(len(wanted))))
