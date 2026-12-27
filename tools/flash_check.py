"""Do recorded clips flash too fast? (owner, 2026-12-27: "make sure its not too fast to account of epilispy"). Reads videos only, no Studio.
    python tools/flash_check.py <clip.mp4 ...> [--calm]
WCAG 2.3.1: a flash is a pair of opposing changes of brightness, each 10 % or more of full white with the darker side under 0.8,
over at least a quarter of the picture at the same time; more than three in a second is too many. The picture is measured in 32 x 18 tiles.
A change counts when a quarter of them go the same way within a tenth of a second (a cut to a brighter picture is one too).
--calm: Reduced Motion clips, where one flash in a second is the most.
Prints for each clip: the worst second and its flashes; exits 1 when a clip has too many."""
import concurrent.futures, pathlib, subprocess, sys
import numpy as np

W, H, FPS, SPAN, STEP, AREA = 32, 18, 30, 3, 0.10, 0.25


def luminance(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={FPS},scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE, check=True).stdout
    c = np.frombuffer(raw, np.uint8).reshape(-1, H * W, 3) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c @ np.array([0.2126, 0.7152, 0.0722])


def turns(y):
    """[(frame, +1 or -1)]: the picture's changes, each against the way of the one before it"""
    a, b = y[:-SPAN], y[SPAN:]
    dark = np.minimum(a, b) < 0.8
    ways = {1: (b - a >= STEP) & dark, -1: (a - b >= STEP) & dark}
    out, last = [], None  # last = the tiles of the change before, so things that fly by in different places are no flash
    for i in range(len(dark)):
        for way, tiles in ways.items():
            now = tiles[i]
            if out and out[-1][1] == way:
                last = last | now if now.mean() >= AREA else last
            elif now.mean() >= AREA and (last is None or (now & last).mean() >= AREA):
                out.append((i, way))
                last = now
    return out


def worst(y):
    at = [i for i, _ in turns(y)]
    best = (0, 0.0)
    for k, i in enumerate(at):
        n = sum(1 for j in at[k:] if j - i < FPS) // 2  # two changes = one flash
        best = max(best, (n, -i / FPS))
    return best[0], -best[1]


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    most, bad = 1 if "--calm" in sys.argv else 3, 0
    # its own check: a picture that goes light and dark five times a second, and one that breathes slowly
    t = np.arange(90)[:, None] / FPS * np.ones((1, W * H))
    assert worst(0.3 + 0.2 * np.sign(np.sin(2 * np.pi * 5 * t + 0.1)))[0] == 5 and worst(0.3 + 0.2 * np.sin(2 * np.pi * 0.4 * t))[0] == 0
    with concurrent.futures.ThreadPoolExecutor(4) as pool:  # four at a time, so the PC stays usable
        found = list(pool.map(lambda a: worst(luminance(pathlib.Path(a))), args))
    for a, (n, at) in zip(args, found):
        bad += n > most
        print(("TOO MANY " if n > most else "ok       ") + f"{n} in the second from {at:.1f} s  {pathlib.Path(a).stem}", flush=True)
    sys.exit(bool(bad))
