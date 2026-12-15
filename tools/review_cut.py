"""Cut the review kit's stills and gameplay video from the recorded clips (qa/review/clips, tools/review_play.py), so
the cut is written down and can be repeated. Day 4 cut both by hand and the cut points were lost.
    python tools/review_cut.py sheets            a small timestamped contact sheet per clip -> qa/review/clips/sheets/
    python tools/review_cut.py stills            STILLS below -> qa/day13_stills/<name>.jpg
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

# name -> (clip, seconds), for the Day 13 recording of 2026-12-15 (Day 12's mythic reveal and cutscenes kept). RV = the staged ground reveals of tools/reveal_clip.py,
# CI = the hub cutscenes of tools/cine_clip.py
RV, CI = "../../day4_reveal/", "../../cine/"
LEG, SEC = (RV + f"d13r_pc_16x9_{n}.mp4" for n in ("legendary", "secret"))
MYT, MUL = RV + "d12r_pc_16x9_mythic.mp4", RV + "d13a_pc_16x9_multi.mp4"
WINGS, UNBOX, MERGE, INDEX, GRAND, POP = (CI + n + ".mp4" for n in ("d12f_pc_16x9_wings6", "d13h_pc_16x9_unbox", "d12h_pc_16x9_merge",
                                                                       "d12h_pc_16x9_index", "d12h_pc_16x9_grand", "d12e_pc_16x9_pop"))
F30, TOUR, ROUTE = "01_first30.mp4", "02_tour.mp4", "05_route.mp4"
STILLS = {
    "ftue_spawn": (F30, 0.5), "ftue_launch": (F30, 2.3), "ftue_wake": (F30, 18.4), "ftue_pet": (F30, 20.5),
    "hub_play": (TOUR, 0.3), "hub_pens": (TOUR, 1.4), "wingshop": (TOUR, 5.4), "shrine": (TOUR, 11.4), "pad_power": ("04_starter.mp4", 1.3),
    "pen_walk": ("09_plot.mp4", 3.4), "pen_walk2": ("09_plot.mp4", 9.4),
    "fly_z1": (ROUTE, 1.4), "fly_z2": (ROUTE, 3.4), "fly_z3": (ROUTE, 6.4), "fly_z4": (ROUTE, 9.4), "fly_z5": (ROUTE, 12.4), "fly_z6": (ROUTE, 16.4),
    "rv_fall": (LEG, 2.0), "rv_odds": (LEG, 6.0), "rv_wide": (LEG, 7.0), "rv_legendary": (LEG, 10.0), "rv_summary": (LEG, 14.5),
    "rv_mythic": (MYT, 11.0), "rv_secret_dark": (SEC, 4.6), "rv_secret": (SEC, 11.8), "rv_secret_star": (SEC, 10.7), "rv_three": (MUL, 8.8),
    "fall_gate": (MUL, 2.8), "odds_secret": (SEC, 7.7),
    "cine_wings": (WINGS, 2.6), "cine_unbox": (UNBOX, 2.6), "cine_merge": (MERGE, 3.0), "cine_index": (INDEX, 3.4), "cine_grand": (GRAND, 2.8),
    "cine_pop": (POP, 1.6),
}
# (chapter title, clip, start, end); a chapter title of None continues the chapter before it
SEGMENTS = [
    ("The first 30 seconds", F30, 0.0, 29.5),
    ("Hub tour", TOUR, 1.0, 19.5),
    ("Pets in your pen", "09_plot.mp4", 0.6, 13.4),
    ("All six sections", ROUTE, 0.6, 29.6),
    ("Three pets at once", MUL, 0.6, 16.5),
    ("Legendary reveal", LEG, 0.6, 16.6),
    ("Secret reveal", SEC, 0.6, 19.2),
    ("Hub cutscenes", WINGS, 0.8, 5.6),
    (None, UNBOX, 0.8, 5.0),
    (None, MERGE, 0.8, 4.2),
    (None, INDEX, 0.8, 5.6),
    (None, GRAND, 0.8, 5.8),
    (None, POP, 0.8, 4.0),
    ("Menus", "03_menus.mp4", 0.6, 26.0),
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
    out = ROOT / "qa" / "day13_stills"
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
    base = [FFMPEG, "-y", "-loglevel", "error", "-i", str(full), "-vf", "scale=1280:720", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "slow",  # 4:4:4 (the capture's format) does not play in Firefox or Safari
           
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
