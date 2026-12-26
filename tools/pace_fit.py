"""Fits the wing prices (and, a little, their stamina) in WingsConfig to the TARGET line of tools/pace.py, without Studio.
    python tools/pace_fit.py [rounds=6] [--players 60] [--prices] [--write]
Gauss-Newton on ln(stay / target) with the same players every time; --prices leaves the stamina alone
(since 2026-12-26 it decides which section a pair opens); --write puts the numbers into WingsConfig.luau."""
import argparse, concurrent.futures as cf, math, re, sys, pathlib  # noqa: E401
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pace  # noqa: E402

CONF = pace.P.ROOT / "src/shared/Config/WingsConfig.luau"
ROW = re.compile(r"(\{ Tier = (\d+), .*?StaminaSeconds = )([\d.e+]+)(, Cost = )([\d.e+]+)")


def nice(v):
    k = 10 ** (math.floor(math.log10(v)) - 1)
    return round(v / k) * k


def lua(cost, stam):
    return " ".join(f"do local w = C.Wings.List[{t}] w.Cost = {nice(c):.6g} w.StaminaSeconds = {s:.1f} end" for t, (c, s) in enumerate(zip(cost, stam), 1) if t > 1)


def stays(x, base, players):
    cost, stam = split(x, base)
    m = pace.measure(pace.runs(players, 200, override=lua(cost, stam), batch=15), 200)
    at = m[0]
    return np.array([at[n + 1] - at[n] for n in range(pace.N)]), m


def split(x, base):
    c0, s0 = base
    n = len(c0) - 1
    cost = [c0[0]] + [c0[i + 1] * math.exp(x[i]) for i in range(n)]
    for i in range(2, len(cost)):
        cost[i] = max(cost[i], cost[i - 1] * 1.25)  # each pair dearer than the one before
    return cost, [s0[0]] + [s0[i + 1] * math.exp(x[n + i]) for i in range(n)]


def resid(st):
    return np.log(np.maximum(st, 0.05) / np.array(pace.TARGET))[1:]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("rounds", nargs="?", type=int, default=6)
    a.add_argument("--players", type=int, default=60)
    a.add_argument("--tries", type=int, default=600)
    a.add_argument("--prices", action="store_true")
    a.add_argument("--write", action="store_true")
    a = a.parse_args()
    text = CONF.read_bytes().decode("utf-8")
    rows = sorted((int(m[2]), float(m[5]), float(m[3])) for m in ROW.finditer(text))
    base = ([max(r[1], 1) for r in rows], [r[2] for r in rows])
    n = len(rows) - 1
    x = np.zeros(2 * n)
    # a price may move far, stamina only a few percent: it decides which wings open a section, and how long a flight lasts
    size = np.concatenate([np.full(n, 1.5), np.full(n, 1e-6 if a.prices else 0.06)])
    step = np.concatenate([np.full(n, 0.35), np.full(n, 0.03)])
    st, _ = stays(x, base, a.players)
    best = (float(np.sum(resid(st) ** 2)), x, st)
    for k in range(a.rounds):
        with cf.ThreadPoolExecutor(3) as ex:
            cols = list(ex.map(lambda i: resid(stays(best[1] + step * (np.arange(2 * n) == i), base, a.players)[0]), range(2 * n)))
        r0 = resid(best[2])
        J = np.stack([(c - r0) / s for c, s in zip(cols, step)], 1) * size
        got = False
        for lam in (0.3, 1, 3, 10):
            d = np.linalg.solve(J.T @ J + lam * np.eye(2 * n), -J.T @ r0 - 0.05 * best[1] / size) * size
            for t in (1.0, 0.5):
                y = best[1] + np.clip(t * d, -1.2 * size, 1.2 * size)
                st, _ = stays(y, base, a.players)
                e = float(np.sum(resid(st) ** 2))
                if e < best[0]:
                    best, got = (e, y, st), True
        print(f"round {k + 1}: error {best[0]:.3f} | stays", " ".join(f"{v:.1f}" for v in best[2]), flush=True)
        if not got:
            break
    # then small random steps, a few numbers at a time: buying is a jump, so the slopes above only lead near it
    rng, sigma = np.random.default_rng(1), 0.3
    for k in range(a.tries // 6):
        tries = [best[1] + rng.normal(size=2 * n) * size * sigma * (rng.random(2 * n) < 0.2) for _ in range(6)]
        with cf.ThreadPoolExecutor(3) as ex:
            for y, (st, _) in zip(tries, ex.map(lambda y: stays(y, base, a.players), tries)):
                e = float(np.sum(resid(st) ** 2))
                if e < best[0]:
                    best = (e, y, st)
                    print(f"try {6 * k}: error {e:.3f} | stays", " ".join(f"{v:.1f}" for v in st), flush=True)
        sigma = max(0.12, sigma * 0.985)
    cost, stam = split(best[1], base)
    print("Cost", [f"{nice(c):.3g}" for c in cost[1:]])
    print("StaminaSeconds", [f"{s:.1f}" for s in stam[1:]])
    if a.write:
        def put(m):
            t = int(m[2])
            if t == 1:
                return m[0]
            c = f"{nice(cost[t - 1]):.3g}".replace("+", "").replace("e0", "e")
            return f"{m[1]}{stam[t - 1]:.1f}".removesuffix(".0") + m[4] + (c if "e" in c else f"{nice(cost[t - 1]):.0f}")
        CONF.write_bytes(ROW.sub(put, text).encode("utf-8"))
        print("written")
