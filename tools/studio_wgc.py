"""Records the game's picture straight from the Studio window (Windows Graphics Capture, ffmpeg's gfxcapture): a true 60 pictures a second in
1920 x 1080, where Studio's own video_capture gives 30 (owner, 2026-12-31, on the trailer: "improve the transitions aswell as quality").
The window need not be in front and is not activated; while it records it is moved and made so large that the whole picture is on the
screen, and gets its old place back. studio.call("video_capture") comes here when STUDIO_WGC is set, so the film lab works as ever:
    STUDIO_WGC=1 STUDIO_FILM_LEVEL=Level21 python tools/film_lab.py <worker> <case ...> dev=trailer
    python tools/studio_wgc.py big | back | look <out.png>      (the window large, as it was, one picture of it)"""
import ctypes
import json
import os
import pathlib
import subprocess
import sys
import time
from ctypes import wintypes

import studio_win

u = ctypes.windll.user32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except OSError:
    pass
ROOT = pathlib.Path(__file__).resolve().parents[1]
PLACE = ROOT / "qa" / ".studio_window"  # where the owner had his window
W, H = 1920, 1080
AT = (-30, -240)  # the picture begins at 30, 240 of the window: its menus lie above the screen, for Windows paints only what is on a screen
BIG = (*AT, W + 60, H + 340)
run = None  # the recording
# the picture without Roblox's buttons, the films' black bars and what stands in them: the whole 16:9 is the trailer's
CLEAN = """
for _, g in game:GetService('CoreGui'):GetDescendants() do -- SetCore('TopbarEnabled') leaves the menu's buttons where they are
	pcall(function() if g:IsA('ScreenGui') and g.Enabled and string.find(g.Name, 'TopBar') then g.Enabled = false end end)
end
local lp = game.Players.LocalPlayer
if lp:GetAttribute('QAClean') then return end
lp:SetAttribute('QAClean', true)
game:GetService('RunService'):BindToRenderStep('QAClean', 3000, function()
	for _, n in { 'RevealBars', 'TutorialBars', 'FilmSpeed', 'FilmSkip' } do
		local g = lp.PlayerGui:FindFirstChild(n)
		for _, c in if g then g:GetChildren() else {} do if c:IsA('GuiObject') then c.Visible = false end end
	end
end)
"""


def window():
    return studio_win.studio_windows()[0]


def big():
    h = window()
    studio_win.restore(h)
    r = wintypes.RECT()
    u.GetWindowRect(h, ctypes.byref(r))
    if not PLACE.exists():
        PLACE.write_text(json.dumps([r.left, r.top, r.right - r.left, r.bottom - r.top]))
    u.SetWindowPos(h, 0, *BIG, studio_win.SWP_NOZORDER | studio_win.SWP_NOACTIVATE | 0x400)  # SWP_NOSENDCHANGING: or Windows keeps it no taller than the screens
    time.sleep(1)
    u.GetWindowRect(h, ctypes.byref(r))
    return r.right - r.left, r.bottom - r.top


def back():
    if PLACE.exists():
        u.SetWindowPos(window(), 0, *json.loads(PLACE.read_text()), studio_win.SWP_NOZORDER | studio_win.SWP_NOACTIVATE)
        PLACE.unlink()


def source(crop=""):
    return ["-f", "lavfi", "-i", f"gfxcapture=hwnd={window()}:capture_cursor=0:max_framerate=120{crop}"]


def look(out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *source(), "-vf", "hwdownload,format=bgra", "-frames:v", "1", out], check=True)


def start():
    global run
    import studio
    big()
    studio.run(CLEAN, "Client")
    x, y = -AT[0], -AT[1]
    out = pathlib.Path(os.environ["TEMP"]) / f"wgc_{int(time.time())}.mp4"
    run = subprocess.Popen(["ffmpeg", "-v", "error", "-y", *source(), "-vf", f"hwdownload,format=bgra,crop={W}:{H}:{x}:{y}", "-c:v", "hevc_nvenc", "-preset", "p4", "-rc", "constqp", "-qp", "15",
                            "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    run.out = out
    time.sleep(.6)
    return "recording"


def stop():
    run.communicate(b"q", timeout=30)
    return json.dumps({"video": str(run.out)})


if __name__ == "__main__":
    a = sys.argv[1]
    print(big() if a == "big" else back() if a == "back" else look(sys.argv[2]))
