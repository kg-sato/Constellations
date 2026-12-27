"""Is a clip calm enough for Reduced Motion? Measures how the whole picture moves: sliding, zooming and turning. Reads videos only, no Studio.
    python tools/calm_check.py <clip.mp4 ...>
Eight by five tiles of every picture are matched with the picture a fifteenth of a second later (phase correlation). When most tiles agree on one movement it
is the camera, or a world that rushes by; a single thing that flies past is not. Prints for each clip its fastest half second: slide in
picture widths a second, zoom in per cent a second, turn in degrees a second, and when. A cut is no movement. RUSH = more than MOST: look at it there.
tools/flash_check.py --calm looks for flashes."""
import concurrent.futures, pathlib, subprocess, sys
import numpy as np

W, H, FPS, TILE, HALF = 320, 180, 15, 64, 7  # HALF = the pictures of half a second
MOST = {"slide": 0.3, "zoom": 20, "turn": 15}


def pictures(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={FPS},scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32) / 255


SPOTS = [(x, y) for y in np.linspace(0, H - TILE, 5).astype(int) for x in np.linspace(0, W - TILE, 8).astype(int)]
WINDOW = np.outer(np.hanning(TILE), np.hanning(TILE))


def move(a, b):
    """slide, zoom and turn from picture a to picture b, or None (a cut, a plain picture, nothing in common)"""
    A, B = (np.stack([(p[y:y + TILE, x:x + TILE] - p[y:y + TILE, x:x + TILE].mean()) * WINDOW for x, y in SPOTS]) for p in (a, b))
    busy = (A.std((1, 2)) > 0.012) & (B.std((1, 2)) > 0.012)
    F = np.fft.rfft2(B) * np.conj(np.fft.rfft2(A))
    peak = np.fft.irfft2(F / (np.abs(F) + 1e-6), s=(TILE, TILE))
    at = peak.reshape(len(SPOTS), -1).argmax(1)
    d = np.stack([(at % TILE + TILE // 2) % TILE - TILE // 2, (at // TILE + TILE // 2) % TILE - TILE // 2], 1).astype(float)
    ok = busy & (peak.max((1, 2)) > 0.08)
    if ok.sum() < 12:
        return None
    c = np.array(SPOTS, float) + TILE / 2 - (W / 2, H / 2)
    # d = slide + (zoom, turn) about the middle: least squares, the tiles that do not fit thrown out
    for _ in range(4):
        x, y, n = c[ok, 0], c[ok, 1], ok.sum()
        M = np.concatenate([np.stack([np.ones(n), np.zeros(n), x, -y], 1), np.stack([np.zeros(n), np.ones(n), y, x], 1)])
        s = np.linalg.lstsq(M, np.concatenate([d[ok, 0], d[ok, 1]]), rcond=None)[0]
        fit = np.stack([s[0] + s[2] * c[:, 0] - s[3] * c[:, 1], s[1] + s[2] * c[:, 1] + s[3] * c[:, 0]], 1)
        now = busy & (np.abs(fit - d).max(1) < 2.5)
        if now.sum() < 12:
            return None
        ok = now
    return np.array([np.hypot(s[0], s[1]) / W * FPS, abs(s[2]) * 100 * FPS, abs(np.degrees(s[3])) * FPS])


def worst(p):
    m = [move(a, b) for a, b in zip(p[:-1], p[1:])]
    v = np.array([x if x is not None else (np.nan,) * 3 for x in m]).reshape(-1, 3)
    best = [(float("nan"), 0.0)] * 3        # nan = too plain a picture to measure: look at it
    for i in range(len(v) - HALF + 1):
        w = v[i:i + HALF]
        if np.isfinite(w[:, 0]).sum() >= HALF - 2:
            for k, q in enumerate(np.nanmedian(w, 0)):
                best[k] = max(best[k], (float(q), i / FPS)) if best[k][0] == best[k][0] else (float(q), i / FPS)
    return best


if __name__ == "__main__":
    # its own check: a picture that slides by 3 px, one that grows by 3 per cent and one that stands
    r = np.random.default_rng(1)
    big = np.kron(r.random((80, 120)), np.ones((6, 6))).astype(np.float32)
    def look(dx, k):
        yy, xx = np.mgrid[0:H, 0:W]
        return big[((yy - H / 2) / k + 240).astype(int), ((xx - W / 2) / k + 360 - dx).astype(int)]
    assert abs(move(look(0, 1), look(3, 1))[0] - 3 / W * FPS) < 0.02 and 30 < move(look(0, 1), look(0, 1.03))[1] < 60 and move(look(0, 1), look(0, 1)).max() < 0.5
    files = [pathlib.Path(a) for a in sys.argv[1:]]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        found = list(pool.map(lambda f: worst(pictures(f)), files))
    bad = 0
    for f, b in zip(files, found):
        rush = any(q > MOST[n] for (q, _), n in zip(b, MOST))
        bad += rush
        print(("RUSH " if rush else "ok   " if b[0][0] == b[0][0] else "NOT MEASURED ") + "  ".join(f"{n} {q:.2f} at {t:.1f} s" if n == "slide" else f"{n} {q:.0f} at {t:.1f} s" for (q, t), n in zip(b, MOST)) + "  " + f.stem, flush=True)
    sys.exit(bool(bad))
