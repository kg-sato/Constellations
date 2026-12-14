"""Cut the review kit's stills and gameplay video from the recorded clips (qa/review/clips, tools/review_play.py), so
the cut is written down and can be repeated. Day 4 cut both by hand and the cut points were lost.
    python tools/review_cut.py sheets            a small timestamped contact sheet per clip -> qa/review/clips/sheets/
    python tools/review_cut.py stills            STILLS below -> qa/day9_stills/<name>.jpg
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

# name -> (clip, seconds), for the Day 9 recording of 2026-12-14. RV = the staged ground reveals of tools/reveal_clip.py
RV = "../../day4_reveal/"
COM, LEG, MYT, SEC, MUL = (RV + f"d9v{n}.mp4" for n in ("1_pc_16x9_common", "4_pc_16x9_legendary", "5_pc_16x9_mythic", "6_pc_16x9_secret", "6m_pc_16x9_multi"))
STILLS = {
    "ftue_spawn": ("01_first30.mp4", 0.5), "ftue_launch": ("01_first30.mp4", 2.0), "ftue_fly": ("01_first30.mp4", 5.0), "ftue_pet": ("01_first30.mp4", 21.5),
    "hub_play": ("02_tour.mp4", 0.3), "sky_hub": ("02_tour.mp4", 3.2), "ped_plot": ("09_plot.mp4", 4.2), "offer_card": ("10_offer.mp4", 2.5), "offer_shop": ("10_offer.mp4", 12.0),
    "fly_z1": ("01_first30.mp4", 4.0), "fly_z2": ("01_first30.mp4", 11.0), "fly_z3": ("05_route.mp4", 6.0),
    "fly_z4": ("05_route.mp4", 9.0), "fly_z5": ("05_route.mp4", 12.0), "fly_z6": ("05_route.mp4", 16.0),
    "rv_fall": (COM, 1.1), "rv_impact": (COM, 2.0), "rv_shadow": (LEG, 4.0), "rv_gold": (LEG, 6.2), "rv_walk": (LEG, 7.4), "rv_legendary": (LEG, 9.8),
    "rv_common": (COM, 5.6), "rv_mythic_shadow": (MYT, 7.2), "rv_mythic": (MYT, 11.2), "rv_secret_shadow": (SEC, 7.0), "rv_secret": (SEC, 13.0),
    "rv_three": (MUL, 10.8), "rv_summary": (LEG, 13.8),
}
# (chapter title, clip, start, end); a chapter title of None continues the chapter before it
SEGMENTS = [
    ("The first 30 seconds", "01_first30.mp4", 0.0, 29.5),
    ("Hub tour", "02_tour.mp4", 1.0, 19.5),
    ("Teleport card", "10_offer.mp4", 0.2, 13.5),
    ("Pedestals fill themselves", "09_plot.mp4", 0.6, 13.4),
    ("All six sections, tier 6 wings", "05_route.mp4", 0.6, 29.6),
    ("Three pets at once", MUL, 0.5, 15.0),
    ("Common reveal", COM, 0.5, 9.0),
    ("Legendary reveal, Giant", LEG, 0.5, 14.0),
    ("Mythic reveal", MYT, 0.5, 16.2),
    ("Secret reveal, Colossal", SEC, 0.5, 18.0),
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
    out = ROOT / "qa" / "day9_stills"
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
