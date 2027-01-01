"""Coordinator only, Studio open in Edit (no Play): plays many fake players through the real config in a few seconds and
prints when they reach each upgrade, where nothing happens for too long (walls), and what comes too fast (skips).
    python tools/playtest_sim.py [minutes=60] [players=30] [--set "<luau that edits C.Pets / C.Wings / C.Zones / C.Shop / C.Events / C.Workshop>"]
                                 [--skill casual|average|keen|trainer] [--save name] [--frost] [--workshop [--seeds 1000,5000,9000]]
--workshop plays the same players without and with the Wing Workshop, prints its checks and writes qa/workshop_sim.md.
The rules are in tools/gates/econ_sim.luau. tools/playtest_bot.py is the slow, real one: it plays the live game."""
import argparse, datetime, json, pathlib, re, statistics as st, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
# ring / pickup / cloud = chance to touch one that is in reach; watch = share of the cutscene seen (tap to skip);
# train = the most seconds at the training after each flight
SKILLS = {
    "casual": dict(ring=0.30, pickup=0.25, cloud=0.25, perfect=0.20, miss=0.30, watch=1.0, train=40),
    "average": dict(ring=0.50, pickup=0.40, cloud=0.15, perfect=0.40, miss=0.15, watch=0.8, train=60),
    "keen": dict(ring=0.75, pickup=0.60, cloud=0.08, perfect=0.70, miss=0.05, watch=0.45, train=90),
    "trainer": dict(ring=0.50, pickup=0.40, cloud=0.15, perfect=0.40, miss=0.15, watch=0.8, train=300),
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


def simulate(minutes=60, players=30, override="", late="", skills=None, freebies=True, seed=1000, step=5, workshop=False, frost=False):
    src = (ROOT / "tools" / "gates" / "econ_sim.luau").read_text(encoding="utf-8")
    data = {}
    for skill in skills or SKILLS:
        for first in range(0, players, BATCH):  # player k still plays seed + k
            opt = dict(TIMES, minutes=minutes, players=min(BATCH, players - first), freebies=freebies, seed=seed + first,
                       curveStep=step, workshop=workshop, frost=frost, skills={skill: SKILLS[skill]})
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


def workshop_checks(before, after, minutes):
    """The Workshop sim's three checks for one seed's players, and the tables behind them: costs, clear times, tiers."""
    end, checks = minutes * 60, []
    clear, worst = [], 0.0
    # mean, not median: where clear times split into two groups a flight apart (section 3: tier 2 bought on one flight or
    # the next), one player crossing the gap moves the median by a whole flight; a player who never got there counts as
    # the run's end
    first = lambda r, name: next((t for n, t, *_ in r["log"] if n == name), end)
    for skill in before:
        sec = lambda runs: {name: med for med, name, kind, *_ in table(runs, minutes) if kind == "section" and med < end * 9}
        b, a = sec(before[skill]), sec(after[skill])
        for name in sorted(b, key=lambda n: int(n.split()[1])):  # sections at least half the players reach today
            mb, ma = (st.mean(first(r, name) for r in runs) for runs in (before[skill], after[skill]))
            worst = max(worst, abs(ma / mb - 1))
            clear.append(f"| {skill} | {name} | {mmss(mb)} | {mmss(ma)} | {(ma / mb - 1) * 100:+.0f} % | {mmss(b[name])} | "
                         f"{mmss(a[name]) if name in a else 'over half never'} |")
    checks.append(f"{'PASS' if clear and worst <= 0.15 else 'FAIL'} section clear times within 15 % of today "
                  f"(worst {worst * 100:.1f} % over {len(clear)} mean clear times)")
    runs = [r for rs in before.values() for r in rs]
    gap, tier_ok, total = [], True, 0
    for n in range(1, max(len(r["tiers"]) for r in runs) + 1):
        have = [r["tiers"][n - 1] for r in runs if len(r["tiers"]) >= n]
        full, today, held = have[0][3], st.median(x[2] for x in have), st.median(x[5] for x in have)
        total += 3 * have[0][4]  # an old save holds what it earned: this shows whether it buys the whole Workshop at once
        nxt = [r["tiers"][n] for r in runs if len(r["tiers"]) > n]
        if nxt:
            reach = st.median(x[2] for x in nxt)
            tier_ok = tier_ok and full <= reach
            share = f"{reach:,.0f} | {(full - today) / max(1, reach - today) * 100:.0f} %"
        else:
            share = f"no player bought tier {n + 1} |"
        gap.append(f"| {n} | {today:,.0f} | {full:,.0f} | {share} | {held:,.0f} | {total:,.0f} |")
    checks.append(f"{'PASS' if tier_ok and len(gap) > 1 else 'FAIL'} a full Workshop adds at most one wing tier: at every tier "
                  f"it flies no farther than today's next tier when bought ({len(gap)} tiers reached)")
    rate_of = lambda rs, n: sum(r["tiers"][n - 1][1] for r in rs if len(r["tiers"]) >= n) / max(1e-9, sum(r["tiers"][n - 1][0] for r in rs if len(r["tiers"]) >= n)) * 60
    base = before.get("average") or runs
    costs, cost_ok = [], True
    for n in range(1, max(len(r["tiers"]) for r in base) + 1):
        cost, rate = next(r["tiers"][n - 1][4] for r in base if len(r["tiers"]) >= n), rate_of(base, n)
        cost_ok = cost_ok and 2 <= cost / rate <= 4
        train = f"{rate_of(before['trainer'], n):,.0f}" if any(len(r["tiers"]) >= n for r in before.get("trainer", [])) else "-"
        costs.append(f"| {n} | {rate:,.0f} | {train} | {cost:,.0f} | {cost / rate:.1f} |")
    checks.append(f"{'PASS' if cost_ok else 'FAIL'} level n costs 2-4 minutes of the Wing Power average players earn on tier n ({len(costs)} levels)")
    return checks, costs, clear, gap


def workshop(minutes, players, override, late, skills, seeds=(1000,)):
    """Wing Workshop cost sim. The same players play without the Workshop (before: today's flight with its Wing Power
    reach bonus) and with it (after: each buys the cheapest level under the wing tier's cap whenever affordable).
    Checks: section clear times move at most 15 %; a full Workshop at tier n flies no farther than today's tier n + 1 when
    bought; level n costs 2-4 minutes of tier-n Wing Power (average players, before). Each seed plays its own players
    (player k plays seed + k); the tables are the first seed's, the checks every seed's. Writes qa/workshop_sim.md."""
    per, names = [], []
    for seed in seeds:
        before = simulate(minutes, players, override, late, skills, seed=seed)
        after = simulate(minutes, players, override, late, skills, seed=seed, workshop=True)
        names = list(before)
        per.append((seed, *workshop_checks(before, after, minutes)))
        print(f"seed {seed}:\n" + "\n".join(per[-1][1]), flush=True)
    seed, checks, costs, clear, gap = per[0]
    every = [c for row in per for c in row[1]]
    flag = f" --seeds {','.join(str(x) for x in seeds)}" if tuple(seeds) != (1000,) else ""
    md = [f"# Wing Workshop cost sim ({datetime.date.today()})", "",
           f"`python tools/playtest_sim.py {minutes} {players} --workshop{flag}`: {players} players per skill ({', '.join(names)}) for {minutes} "
           f"minutes, the same seeds twice. Before: today's flight, with the Wing Power reach bonus as at commit 9a8055e. After: no "
           "reach bonus; each player buys the cheapest Workshop level under the wing tier's cap whenever affordable; the glide "
           "adds glideSeconds x maxSpeed x 0.7 after the rings, clouds and pickups (Wing Workshop task 4). Flights below are "
           "Good timing, full power, no pet speed. The tables are seed " + str(seed) + "'s.",
           "", "## Checks", "", *[f"- seed {s}: {c}" for s, cs, *_ in per for c in cs],
           "", "## Costs (Wing Power a level, the same for all three stats)", "",
           "| level | Wing Power a minute on that tier (average) | (trainer) | cost | minutes of average play |", "|---|---|---|---|---|", *costs,
           "", "## Section clear times, before and after", "",
           "Mean time to first reach a section, over all players (one who never got there counts as the run's end), for the "
           "sections at least half the players reach today. The medians beside them jump by a whole flight where the times "
           "split into two groups (section 3: tier 2 bought on one flight or the next), so the check uses the mean.", "",
           "| skill | section | before | after | change | median before | median after |", "|---|---|---|---|---|---|---|", *clear,
           "", "## One wing tier", "",
           "| tier | today's flight when bought | full Workshop | today's next tier when bought | share of the gap a full Workshop uses "
           "| Wing Power held when bought | full Workshop up to this tier costs |", "|---|---|---|---|---|---|---|", *gap, ""]
    out = ROOT / "qa" / "workshop_sim.md"
    # the hand-written decision section at the end (review M2, 2026-12-20) survives a rerun
    old = out.read_text(encoding="utf-8") if out.exists() else ""
    at = old.find("\n## Catch-up for old balances")
    out.write_text("\n".join(md) + (old[at:] if at >= 0 else ""), encoding="utf-8")
    return int(any(c.startswith("FAIL") for c in every))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("minutes", nargs="?", type=int, default=60)
    ap.add_argument("players", nargs="?", type=int, default=30)
    ap.add_argument("--set", default="")
    ap.add_argument("--late", default="")  # the same for C.Luck (flight and luck rules)
    ap.add_argument("--skill", action="append")
    ap.add_argument("--save")
    ap.add_argument("--workshop", action="store_true")
    ap.add_argument("--frost", action="store_true")  # Frostfall is on (docs/FROSTFALL.md)
    ap.add_argument("--seeds", default="1000")  # --workshop: comma list, each seed its own players
    a = ap.parse_args()
    if a.workshop:
        sys.exit(workshop(a.minutes, a.players, a.set, a.late, a.skill, tuple(int(x) for x in a.seeds.split(","))))
    d = simulate(a.minutes, a.players, a.set, a.late, a.skill, frost=a.frost)
    if a.save:
        p = ROOT / "qa" / "playtest" / f"{a.save}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d), encoding="utf-8")
    report(d, a.minutes)
