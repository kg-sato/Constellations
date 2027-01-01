"""Coordinator only, Studio open in Edit (no Play): plays many fake players through the real config in a few seconds and
prints when they reach each upgrade, where nothing happens for too long (walls), and what comes too fast (skips).
    python tools/playtest_sim.py [minutes=60] [players=30] [--set "<luau that edits C.Pets / C.Wings / C.Zones / C.Shop / C.Events / C.Workshop>"]
                                 [--skill casual|average|keen|trainer] [--save name] [--frost]
The rules are in tools/gates/econ_sim.luau. tools/playtest_bot.py is the slow, real one: it plays the live game."""
import argparse, json, pathlib, re, statistics as st, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
# ring / pickup / cloud = chance to touch one that is in reach (rings: tools/gates/flight_aim.luau, nobody steers 0.3 to 0.5, a child's thumb 0.65, a good player 0.98); watch = share of the cutscene seen (tap to skip);
# train = the most seconds at the training after each flight
SKILLS = {
    "casual": dict(ring=0.40, pickup=0.25, cloud=0.25, perfect=0.20, miss=0.30, watch=1.0, train=40),
    "average": dict(ring=0.65, pickup=0.40, cloud=0.15, perfect=0.40, miss=0.15, watch=0.8, train=60),
    "keen": dict(ring=0.90, pickup=0.60, cloud=0.08, perfect=0.70, miss=0.05, watch=0.45, train=90),
    "trainer": dict(ring=0.65, pickup=0.40, cloud=0.15, perfect=0.40, miss=0.15, watch=0.8, train=300),
}
# measured in the live game by tools/playtest_bot.py
TIMES = dict(joinSeconds=8, padSeconds=4.5, shopSeconds=6, menuSeconds=2, returnSeconds=3.5, side=0.6)
WALL = 240     # no buy, section or goal for this long
BUSY = {"buy", "section", "goal"}
BATCH = 5      # players a Studio call: the MCP cuts its reply at about 100,000 characters


def lua(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {lua(x)}" for k, x in v.items()) + " }"
    return str(v)


def simulate(minutes=60, players=30, override="", late="", skills=None, freebies=True, seed=1000, step=5, frost=False):
    src = (ROOT / "tools" / "gates" / "econ_sim.luau").read_text(encoding="utf-8")
    data = {}
    for skill in skills or SKILLS:
        for first in range(0, players, BATCH):  # player k still plays seed + k
            opt = dict(TIMES, minutes=minutes, players=min(BATCH, players - first), freebies=freebies, seed=seed + first,
                       curveStep=step, frost=frost, skills={skill: SKILLS[skill]})
            out = studio.run(src.replace("= OPTIONS --", "= " + lua(opt) + " --", 1).replace("\tOVERRIDE\n", "\t" + override + "\n", 1).replace("\tLATE\n", "\t" + late + "\n", 1))
            m = re.search(r"SIM (\{.*\})", out, re.S)
            if not m:
                sys.exit("no result: " + out[-900:])
            data.setdefault(skill, []).extend(json.loads(m.group(1))[skill])
    return data


def mmss(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


def table(runs, minutes):
    """name -> (kind, share of players that got there, p10, median, p90 of the time, median flights)"""
    got = {}
    for r in runs:
        for name, t, kind, flights in r["log"]:
            got.setdefault(name, [kind, [], []])
            got[name][1].append(t)
            got[name][2].append(flights)
    rows = []
    for name, (kind, ts, fs) in got.items():
        full = sorted(ts + [minutes * 60 * 9] * (len(runs) - len(ts)))
        pick = lambda q: full[min(len(full) - 1, int(q * len(full)))]
        rows.append((pick(0.5), name, kind, len(ts) / len(runs), pick(0.1), pick(0.9), st.median(fs)))
    return sorted(rows)


def walls(runs):
    """for each player the gaps of WALL s or more without a buy, a section or a goal"""
    out = []
    for r in runs:
        ev = [(0, "join")] + [(t, n) for n, t, k, _ in r["log"] if k in BUSY]
        out.append([(a, b, b[0] - a[0]) for a, b in zip(ev, ev[1:]) if b[0] - a[0] >= WALL])
    return out


def report(data, minutes):
    for skill, runs in data.items():
        print(f"\n== {skill}: {len(runs)} players, {minutes} minutes")
        end = minutes * 60 * 9
        for med, name, kind, share, p10, p90, fl in table(runs, minutes):
            if share >= 0.15:
                f = lambda v: "later" if v >= end else mmss(v)
                print(f"  {f(med):>6}  ({f(p10):>6} .. {f(p90):>6})  {share * 100:3.0f} %  {kind:7} {name}  [flight {fl:.0f}]")
        seen = {}
        for gaps in walls(runs):
            for a, b, g in gaps:
                seen.setdefault((a[1], b[1]), []).append(g)
        big = sorted(seen.items(), key=lambda kv: -len(kv[1]))[:8]
        print("  walls (4 minutes or more without a purchase, section or goal):")
        for (a, b), g in big:
            print(f"    {len(g) / len(runs) * 100:3.0f} % of players: {mmss(st.median(g))} from '{a}' to '{b}'")
        last = [max([t for _, t, k, _ in r["log"] if k in BUSY] or [0]) for r in runs]
        print(f"    last purchase, section or goal of the session: median {mmss(st.median(last))}")
        print("  minute: income a second, Stardust held, Wing Power, wings, best section, flights, luck, reach (medians)")
        for m in sorted({int(k) for r in runs for k in r["curve"]}):
            rows = [r["curve"][str(m)] for r in runs if str(m) in r["curve"]]
            if rows:
                print(f"    {m:3d}: " + "  ".join(f"{st.median(c):g}" for c in zip(*rows)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("minutes", nargs="?", type=int, default=60)
    ap.add_argument("players", nargs="?", type=int, default=30)
    ap.add_argument("--set", default="")
    ap.add_argument("--late", default="")  # the same for C.Luck (flight and luck rules)
    ap.add_argument("--skill", action="append")
    ap.add_argument("--save")
    ap.add_argument("--frost", action="store_true")  # Frostfall is on (docs/FROSTFALL.md)
    a = ap.parse_args()
    d = simulate(a.minutes, a.players, a.set, a.late, a.skill, frost=a.frost)
    if a.save:
        p = ROOT / "qa" / "playtest" / f"{a.save}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d), encoding="utf-8")
    report(d, a.minutes)
