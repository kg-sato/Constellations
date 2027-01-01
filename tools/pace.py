"""How long players stay in each section (owner, 2026-12-25: "the time it takes for
each section is linear until 10, then they get a boost via the new feature and then it scales linearly again").
Runs on this PC without Studio, from the files in src (tools/econ_local.py), a second or two.
    python tools/pace.py [players=60] [minutes=150] [--boost 3] [--skill average] [--set "<luau>"]
Prints for every section: when the players get there (mean), how long they stay, the target line, the wings they come with, the
flights they make. The players are those of tools/gates/econ_sim.luau with the training levels; --boost = what the feature of
section 10 would multiply the money by on top of the pet airship, which is played as it is (1 = the game as it is)."""
import argparse, json, re, statistics as st, sys, pathlib  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import econ_local, playtest_sim as P  # noqa: E401,E402

N, FEATURE = 16, 10
# minutes in sections 1 .. 9, then 10 .. 16 (the last one until the last wings)
TARGET = [4.0] + [3.6 + 0.7 * k for k in range(8)] + [6.5 + 1.0 * k for k in range(7)]  # 2027-01-01: longer, with the training in it
SRC = (P.ROOT / "tools" / "gates" / "econ_sim.luau").read_text(encoding="utf-8")


def runs(players, minutes, skill="average", boost=1.0, override="", seed=1000, batch=5):
    jobs, out = [], []
    for first in range(0, players, batch):
        opt = dict(P.TIMES, minutes=minutes, players=min(batch, players - first), freebies=True, seed=seed + first, curveStep=5, workshop=True,
                   boostAt=FEATURE, boost=boost, skills={skill: P.SKILLS[skill]})
        jobs.append(SRC.replace("= OPTIONS --", "= " + P.lua(opt) + " --", 1).replace("\tOVERRIDE\n", "\t" + override + "\n", 1).replace("\tLATE\n", "\n", 1))
    for r in econ_local.many(jobs):
        out += json.loads(re.search(r"SIM (\{.*\})", r, re.S).group(1))[skill]
    return out


def measure(data, minutes):
    """-> mean arrival at sections 1 .. 16 and at the last wings (minutes), the wings and flights there (medians), when each pair is bought"""
    at, by, fl, buys = [0.0], [1], [0], {}
    ev = [{name: (t / 60, f) for name, t, _, f in r["log"]} for r in data]
    for w in range(2, N + 1):
        buys[w] = st.mean(e.get(f"wings {w}", (minutes, 0))[0] for e in ev)
    for k in [f"section {n}" for n in range(2, N + 1)] + [f"wings {N}"]:
        t = [e.get(k, (minutes, 0)) for e in ev]
        at.append(st.mean(x[0] for x in t))
        fl.append(st.median(x[1] for x in t))
        by.append(st.median(max([1] + [w for w in range(2, N + 1) if e.get(f"wings {w}", (1e9,))[0] <= x[0]]) for e, x in zip(ev, t)))
    return at, by, fl, buys


def show(m):
    at, by, fl, buys = m
    print("section  arrives  stays  target  wings  flights here")
    for n in range(N):
        print(f"{n + 1:7d} {at[n]:8.1f} {at[n + 1] - at[n]:6.1f} {TARGET[n]:7.1f} {by[n]:6g} {fl[n + 1] - fl[n]:8g}")
    print("last wings", f"{at[N]:.1f}", "| bought:", " ".join(f"{w}@{t:.0f}" for w, t in buys.items()))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("players", nargs="?", type=int, default=60)
    a.add_argument("minutes", nargs="?", type=float, default=150)
    a.add_argument("--boost", type=float, default=1.0)
    a.add_argument("--skill", default="average")
    a.add_argument("--set", default="")
    a = a.parse_args()
    show(measure(runs(a.players, a.minutes, a.skill, a.boost, a.set), a.minutes))
