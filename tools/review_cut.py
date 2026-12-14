"""Cut the review kit's stills and gameplay video from the recorded clips (qa/review/clips, tools/review_play.py), so
the cut is written down and can be repeated. Day 4 cut both by hand and the cut points were lost.
    python tools/review_cut.py sheets            a small timestamped contact sheet per clip -> qa/review/clips/sheets/
    python tools/review_cut.py stills            STILLS below -> qa/day6_stills/<name>.jpg
    python tools/review_cut.py video             SEGMENTS below -> qa/review/clips/gameplay_1080.mp4 (game sound kept) and
                                                 qa/review/site/gameplay.mp4 (720p); prints the chapter start times
    python tools/review_cut.py site              only the 720p page copy again, from the cut that is already there
Times are seconds into each clip. Edit STILLS and SEGMENTS after a new recording (read the sheets first)."""
import os, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLIPS = ROOT / "qa" / "review" / "clips"
FFMPEG = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
FONT = r"C\:/Windows/Fonts/arialbd.ttf"
FADE = 0.4  # tools/make_trailer.py crossfade
SITE_MB = 27  # target for the page's 720p copy; the Day 5 cut came out 11% over its target (30 MB asked, 33.3 MB made)

# name -> (clip, seconds); first set for the Day 5 recording of 2026-12-10, checked again for Day 6
STILLS = {
    "ftue_spawn": ("01_first30.mp4", 3.0), "ftue_launch": ("01_first30.mp4", 7.0), "ftue_fly": ("01_first30.mp4", 9.0),
    "ftue_pet": ("01_first30.mp4", 23.0), "hub_ambience": ("02_tour.mp4", 13.0),
    "fly_z1": ("01_first30.mp4", 10.0), "fly_z2": ("01_first30.mp4", 17.0), "fly_z3": ("05_route.mp4", 0.3),
    "fly_z4": ("05_route.mp4", 4.0), "fly_z5": ("05_route.mp4", 7.0), "fly_z6": ("05_route.mp4", 11.0),
    "rv_ladder": ("06_reveals.mp4", 17.5), "rv_ladder_gold": ("06_reveals.mp4", 19.5), "rv_common": ("06_reveals.mp4", 9.5),
    "rv_close": ("06_reveals.mp4", 22.0), "rv_legendary": ("06_reveals.mp4", 24.0),
    "rv_mythic_shift": ("07_mythic.mp4", 10.0), "rv_mythic": ("07_mythic.mp4", 14.5),
    "rv_secret_orb": ("08_secret.mp4", 11.0), "rv_secret": ("08_secret.mp4", 15.0),
}
# (chapter title, clip, start, end); a chapter title of None continues the chapter before it
SEGMENTS = [
    ("The first 30 seconds", "01_first30.mp4", 4.0, 30.0),
    ("Hub tour", "02_tour.mp4", 5.5, 23.5),
    ("Menus", "03_menus.mp4", 5.5, 29.5),
    ("Sections 3 to 6 on tier 6 wings", "05_route.mp4", 0.0, 13.6),
    ("Three pets swoop in", "05_route.mp4", 13.6, 30.0),
    ("Common reveal", "06_reveals.mp4", 5.6, 13.4),
    ("Legendary reveal", "06_reveals.mp4", 15.6, 28.8),
    ("Mythic reveal", "07_mythic.mp4", 5.6, 20.6),
    ("Secret reveal", "08_secret.mp4", 5.6, 22.8),
    ("Base plot", "09_plot.mp4", 10.4, 19.0),
]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print("FAILED", " ".join(str(c) for c in cmd)[:200], r.stderr[-300:])
    return r.returncode == 0


def sheets():
    out = CLIPS / "sheets"
    out.mkdir(exist_ok=True)
    for clip in sorted(CLIPS.glob("[01]*.mp4")):
        vf = (rf"fps=1,scale=320:-2,drawtext=fontfile='{FONT}':text='%{{eif\:t\:d}}':x=6:y=4:fontsize=26:fontcolor=white:"
              "box=1:boxcolor=black@0.6,tile=8x4")
        run([FFMPEG, "-y", "-loglevel", "error", "-i", str(clip), "-vf", vf, "-frames:v", "1", "-q:v", "5", str(out / (clip.stem + ".jpg"))])
        print("sheet", clip.stem)


def stills():
    out = ROOT / "qa" / "day6_stills"
    out.mkdir(exist_ok=True)
    for name, (clip, t) in STILLS.items():
        ok = run([FFMPEG, "-y", "-loglevel", "error", "-ss", str(t), "-i", str(CLIPS / clip), "-frames:v", "1", "-q:v", "2", str(out / f"{name}.jpg")])
        print("still", name, clip, t, "ok" if ok else "FAILED")


def site_copy(full, seconds):
    """720p copy for the review page. Two passes to a fixed size: the artifact host takes files up to 32 MiB, and a
    fixed quality (crf 25) gave 45 MB for the Day 5 cut."""
    site = ROOT / "qa" / "review" / "site" / "gameplay.mp4"
    kbps = int(SITE_MB * 8000 / seconds) - 128
    log = str(CLIPS / "site_pass")
    base = [FFMPEG, "-y", "-loglevel", "error", "-i", str(full), "-vf", "scale=1280:720", "-c:v", "libx264", "-preset", "slow",
            "-b:v", f"{kbps}k", "-passlogfile", log]
    run(base + ["-pass", "1", "-an", "-f", "null", "NUL"])
    run(base + ["-pass", "2", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(site)])
    for f in CLIPS.glob("site_pass*"):
        f.unlink()
    print("site copy", round(site.stat().st_size / 1e6, 1) if site.exists() else "missing", "MB at", kbps, "kbit/s video")


def video():
    args, chapters, at = [], [], 0.0
    for i, (title, clip, a, b) in enumerate(SEGMENTS):
        if title:
            chapters.append([round(at, 1), title])
        args.append(f"{CLIPS / clip}@{a}-{b}")
        at += (b - a) - (FADE if i < len(SEGMENTS) - 1 else 0)
    full = CLIPS / "gameplay_1080.mp4"
    env = dict(os.environ, TRAILER_AUDIO="1")
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "make_trailer.py"), str(full)] + args, env=env, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-400:])
    site_copy(full, at)
    print("length", round(at, 1), "s")
    print("CHAPTERS =", chapters)


if __name__ == "__main__":
    if sys.argv[1:2] == ["site"]:  # re-encode the page copy from the cut that is already there
        full = CLIPS / "gameplay_1080.mp4"
        secs = float(subprocess.run([FFMPEG.replace("ffmpeg.exe", "ffprobe.exe"), "-v", "error", "-show_entries", "format=duration",
                                     "-of", "csv=p=0", str(full)], capture_output=True, text=True).stdout)
        site_copy(full, secs)
    else:
        {"sheets": sheets, "stills": stills, "video": video}[sys.argv[1] if len(sys.argv) > 1 else "sheets"]()
