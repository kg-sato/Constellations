"""After pace_fit.py: evens all sections at once. Each round plays the game with the file's prices, moves every price a part of the way
towards TARGET and writes it, so that the pen's and the tree's prices, which follow the wings', count too; the best round stays.
    python tools/pace_even.py [rounds=10] [--players 60]"""
import math, sys, pathlib  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pace, pace_fit as F  # noqa: E401,E402


def read():
    return [c for _, c in sorted((int(m[2]), float(m[3])) for m in F.ROW.finditer(F.CONF.read_bytes().decode("utf-8")))]


def write(cost):
    def price(m):
        t = int(m[2])
        return m[0] if t == 1 else m[1] + f"{F.nice(cost[t - 1]):.3g}".replace("+", "").replace("e0", "e")
    pace.put(F.CONF, F.ROW.sub(price, F.CONF.read_bytes().decode("utf-8")))


if __name__ == "__main__":
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 10
    players = int(sys.argv[sys.argv.index("--players") + 1]) if "--players" in sys.argv else 60
    best = None
    for k in range(rounds):
        cost = read()
        at = pace.measure(pace.runs(players, 330, seed=1000 + 100 * (k % 3), batch=15), 330)[0]
        stay = [at[n + 1] - at[n] for n in range(pace.N - 1)]
        off = max(abs(s / t - 1) for s, t in zip(stay, pace.TARGET))
        print(f"{k + 1:2d} worst {off:4.0%} |", " ".join(f"{s:.1f}" for s in stay), flush=True)
        if best is None or off < best[0]:
            best = (off, cost)
        up, new = 0.0, cost[:1]
        for n in range(1, pace.N):  # a price that goes up lifts those after it, or the next section would be over at once
            up += 0.35 * math.log(pace.TARGET[n - 1] / stay[n - 1])
            new.append(cost[n] * math.exp(up if abs(up) < 1 else math.copysign(1, up)))
        write(new)
        pace.econ_local.modules.cache_clear()  # (it reads the files once)
    write(best[1])
    print(f"kept: worst {best[0]:.0%} |", " ".join(f"{c:.2g}" for c in best[1][1:]))
