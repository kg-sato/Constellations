"""Fits the wing prices in WingsConfig to the TARGET line of tools/pace.py, without Studio. The pen's and the tree's prices follow them (ShopConfig).
    python tools/pace_fit.py [rounds=8] [--players 60] [--write] [--set "<luau>"]
One pair after the other: the price of wings n + 1 decides how long section n lasts, so each is searched with the ones before it fixed;
--write puts the numbers into WingsConfig.luau. The pen's and the tree's prices of a run are still those of the file: write and run it twice."""
import argparse, math, re, sys, pathlib  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pace  # noqa: E402

CONF = pace.P.ROOT / "src/shared/Config/WingsConfig.luau"
ROW = re.compile(r"(\{ Tier = (\d+), .*?, Cost = )([\d.e+]+)")


def nice(v):
    k = 10 ** (math.floor(math.log10(v)) - 1)
    return round(v / k) * k


def lua(cost):
    return " ".join(f"do local w = C.Wings.List[{t}] w.Cost = {nice(c):.6g} end" for t, c in enumerate(cost, 1) if t > 1)


def stays(cost, players, minutes, more=""):
    at = pace.measure(pace.runs(players, minutes, override=lua(cost) + " " + more, batch=15), minutes)[0]
    return [at[n + 1] - at[n] for n in range(pace.N)]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("rounds", nargs="?", type=int, default=8)
    a.add_argument("--players", type=int, default=60)
    a.add_argument("--write", action="store_true")
    a.add_argument("--set", default="")
    a = a.parse_args()
    text = CONF.read_bytes().decode("utf-8")
    cost = [c for _, c in sorted((int(m[2]), float(m[3])) for m in ROW.finditer(text))]
    for n in range(1, pace.N):  # cost[n] = wings n + 1, which end section n
        lo, hi = max(cost[n - 1] * 1.25, 500.0), None
        until = sum(pace.TARGET[:n]) * 1.6 + 8
        want, c = pace.TARGET[n - 1], max(cost[n - 1] * 4, 2000.0)
        for _ in range(a.rounds):
            tail = [c * 1e6 ** (k + 1) for k in range(pace.N - n - 1)]
            s = stays(cost[:n] + [c] + tail, a.players, until, a.set)[n - 1]
            if s > want:
                hi = c
            else:
                lo = c
            c = math.sqrt(lo * hi) if hi else c * 3
        cost[n] = nice(c)
        print(f"wings {n + 1}: {cost[n]:.3g}  section {n} stays {s:.1f} of {want:.1f}", flush=True)
    print("stays", " ".join(f"{v:.1f}" for v in stays(cost, a.players, 260, a.set)))
    if a.write:
        text = CONF.read_bytes().decode("utf-8")  # (it has been a while)

        def price(m):
            t = int(m[2])
            c = f"{cost[t - 1]:.3g}".replace("+", "").replace("e0", "e")
            return m[0] if t == 1 else m[1] + (c if "e" in c else f"{cost[t - 1]:.0f}")
        pace.put(CONF, ROW.sub(price, text))
        print("written")
