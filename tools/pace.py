"""How long players stay in each section (owner, 2026-12-25: "the time it takes for
each section is linear until 10, then they get a boost via the new feature and then it scales linearly again").
Runs on this PC without Studio, from the files in src (tools/econ_local.py), a second or two.
    python tools/pace.py [players=60] [minutes=330] [--boost 3] [--skill average] [--set "<luau>"] [--pass 16] [--stubborn] [--sessions 30]
    python tools/pace.py --odds [--write]
Prints for every section: when the players get there (mean), how long they stay, the target line, the wings they come with, the
flights they make and how many players never landed in it. The players are those of tools/gates/econ_sim.luau with the training levels;
--boost = what the feature of section 10 would multiply the money by on top of the pet airship, which is played as it is (1 = the game as it
is); --pass = they own that training pass; --stubborn = they train their whole time even when the next section is open already; --sessions = they play so many minutes a day and come
back the next one, with what the time away paid.
--odds: the true chance of every rarity at the luck the players had, beside the day before luck came out of the hoops (WAS), and the
PetsConfig.SectionLuck that gives pets as good as then; --write puts it into PetsConfig.luau."""
import argparse, json, math, re, statistics as st, sys, pathlib, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import econ_local, playtest_sim as P  # noqa: E401,E402

N, FEATURE = 16, 10
# minutes in sections 1 .. 16 (owner, 2027-01-02: "the time spent on each section is actually a little low as you go on ... By section 10 i want like a 17 min
# per section that flatlines and increases again to 16 that takes 20 min to reach from 15"): an even climb from 3.2 to 17, the same for 10, 11 and 12,
# where the airship is new, and then a minute more each
TARGET = [3.2 + 13.8 * k / (FEATURE - 1) for k in range(FEATURE)] + [17.0] * 2 + [17.0 + k for k in range(1, N - FEATURE - 1)]
# --odds: what the rarities of a landing's pets were worth on average (IncomeMult) and how often the rarest came, in sections 1 .. 16 on 1 January
# 2027 and each rarity's share, before luck came out of the hoops (the same players, commit 4970f825)
WAS = [
    (3.55, 245, [0.50597, 0.29982, 0.12912, 0.04644, 0.01457, 0.00408]),
    (11.22, 154, [0.43012, 0.31807, 0.15952, 0.06404, 0.02177, 0.00647]),
    (16.2, 173, [0.53486, 0.31968, 0.11121, 0.02845, 0.00579]),
    (38.65, 209, [0.55814, 0.31055, 0.10184, 0.0247, 0.00477]),
    (51.64, 241, [0.47462, 0.31351, 0.14115, 0.05098, 0.01559, 0.00416]),
    (89.28, 217, [0.54229, 0.32214, 0.10597, 0.02499, 0.00461]),
    (113.68, 203, [0.41713, 0.33427, 0.1638, 0.06114, 0.01875, 0.00492]),
    (166.56, 228, [0.52525, 0.33522, 0.11005, 0.02509, 0.00439]),
    (191.34, 231, [0.41396, 0.34074, 0.16434, 0.05928, 0.01737, 0.00432]),
    (248.02, 212, [0.47239, 0.369, 0.12569, 0.02819, 0.00473]),
    (284.61, 228, [0.37064, 0.36133, 0.18059, 0.06464, 0.0184, 0.00439]),
    (363.32, 227, [0.44963, 0.38775, 0.13028, 0.02793, 0.00441]),
    (410.27, 263, [0.36826, 0.36886, 0.18024, 0.06203, 0.01682, 0.0038]),
    (520.11, 278, [0.46537, 0.38435, 0.12214, 0.02454, 0.0036]),
    (591.43, 305, [0.36552, 0.37661, 0.17978, 0.05946, 0.01535, 0.00328]),
    (858.13, 320, [0.3556, 0.38398, 0.18276, 0.0595, 0.01503, 0.00313]),
]
SRC = (P.ROOT / "tools" / "gates" / "econ_sim.luau").read_text(encoding="utf-8")


def runs(players, minutes, skill="average", boost=1.0, override="", seed=1000, batch=5, **more):
    jobs, out = [], []
    for first in range(0, players, batch):
        opt = dict(P.TIMES, minutes=minutes, players=min(batch, players - first), freebies=True, seed=seed + first, curveStep=5,
                   boostAt=FEATURE, boost=boost, **more, skills={skill: P.SKILLS[skill]})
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


def put(path, text):
    for left in range(20, -1, -1):  # somebody else's tool may be reading it just now
        try:
            return path.write_bytes(text.encode("utf-8"))
        except OSError:
            if not left:
                raise
            time.sleep(0.3)


def skipped(data):
    """-> how many of the players never landed in section 1 .. 16 although they came farther, and how many skipped any"""
    each = [{int(name.split()[-1]) for name, *_ in r["log"] if name.startswith("skipped section")} for r in data]
    return [sum(n in s for s in each) for n in range(1, N + 1)], sum(bool(s) for s in each)


def show(m, data):
    at, by, fl, buys = m
    each, anybody = skipped(data)
    pays = [st.median([row[3] for r in data for row in r["rolls"][1:] if row[0] == z and len(row) > 3] or [0]) for z in range(1, N + 1)]
    print("section  arrives  stays  target  wings  flights here  skipped by  a flight pays (times what the pen pays meanwhile)")
    for n in range(N):
        print(f"{n + 1:7d} {at[n]:8.1f} {at[n + 1] - at[n]:6.1f} {TARGET[n]:7.1f} {by[n]:6g} {fl[n + 1] - fl[n]:8g} {each[n]:12d} {pays[n]:12.2f}")
    print(f"{anybody} of {len(data)} players skipped a section")
    print("last wings", f"{at[N]:.1f}", "| bought:", " ".join(f"{w}@{t:.0f}" for w, t in buys.items()))


def pets():
    """-> for each section its rarities from the commonest up, as (name, N of the true chance, IncomeMult); SectionLuck"""
    text = PETS.read_text(encoding="utf-8")
    order = re.search(r"RarityOrder = \{(.*?)\}", text, re.S).group(1)
    rows = {m[1]: (float(m[2].replace("_", "")), float(m[3])) for m in re.finditer(r"(?m)^\t(\w+) = \{ Tier = \d+, Shown = \{ ([\d_.e]+), .*?IncomeMult = ([\d.]+)", text)}
    own = text[text.index("PetsConfig.List = {"):text.index("PetsConfig.Exclusives = {")]
    has = {(int(m[2]), m[1]) for m in re.finditer(r'Rarity = "(\w+)", Section = (\d+)', own)}
    return [[(r, *rows[r]) for r in re.findall(r"\w+", order) if (z, r) in has] for z in range(1, N + 1)], [float(x) for x in re.search(LUCK, text).group(2).split(",")]


PETS, LUCK = P.ROOT / "src/shared/Config/PetsConfig.luau", r"(PetsConfig\.SectionLuck = \{ )([^}]*?)( \})"


def chances(rarities, lucks):
    """LuckMath.GetZoneTable by rarity, averaged over these lucks (the section's own in them)"""
    out = [0.0] * len(rarities)
    for luck in lucks:
        left = 1.0
        for i in range(len(rarities) - 1, -1, -1):
            x = luck / rarities[i][1]
            take = left if i == 0 else left * x / (1 + x)
            out[i] += take / len(lucks)
            left -= take
    return out


STEP = 1.1  # the section's own luck grows at least so many times from one section to the next: the number on the HUD leaps at every gate


def fit(sections, lucks):
    """-> SectionLuck: the pets as good as they were (WAS), the chase pet between 1 in 350 and 1 in 1,500, every section's more than the one before it"""
    def find(rar, his, enough):
        lo, hi = 1e-3, 1e12
        for _ in range(60):
            s = math.sqrt(lo * hi)
            lo, hi = (lo, s) if enough(chances(rar, [x * s for x in his]), rar) else (s, hi)
        return lo
    want = [[find(r, h, lambda c, _: 1 / c[-1] < 1500), find(r, h, lambda c, rar: sum(x * y[2] for x, y in zip(c, rar)) > was[0]), find(r, h, lambda c, _: 1 / c[-1] < 350)]
            for r, was, h in zip(sections, WAS, lucks)]
    most = [w[2] for w in want]
    for z in range(N - 2, -1, -1):
        most[z] = min(most[z], most[z + 1] / STEP)
    out = [1 / STEP]
    for (least, good, _), top in zip(want, most):
        out.append(max(float(f"{min(max(good, least), top):.2g}"), float(f"{math.ceil(out[-1] * STEP * 100) / 100:.3g}") if len(out) > 1 else 1.0))
    return out[1:]


def odds(data, write):
    sections, luck = pets()
    lucks = [[row[1] for r in data for row in r["rolls"][1:] if row[0] == z] for z in range(1, N + 1)]
    new = fit(sections, lucks)
    used = new if write else luck
    for z, (rar, was, his, s, n) in enumerate(zip(sections, WAS, lucks, used, new), 1):
        now = chances(rar, [x * s for x in his])
        print(f"section {z}: his luck median {st.median(his):,.0f}, mean {st.mean(his):,.0f}, x the section's {s:g} (a fit gives {n:g}); shown 1 in {rar[0][1]:,.0f} .. {rar[-1][1]:,.0f}; "
              f"worth {sum(c * r[2] for c, r in zip(now, rar)):.1f} (was {was[0]:.1f}), the rarest 1 in {1 / now[-1]:.0f} (was {was[1]:.0f})")
        print("    now  " + "  ".join(f"{r[0]} {100 * c:.2f}%" for r, c in zip(rar, now)))
        print("    was  " + "  ".join(f"{r[0]} {100 * c:.2f}%" for r, c in zip(rar, was[2])))
    if write:
        text = PETS.read_bytes().decode("utf-8")
        put(PETS, re.sub(LUCK, lambda m: m[1] + ", ".join(f"{x:.3g}".replace("+0", "").replace("+", "") for x in new) + m[3], text))
        print("written")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("players", nargs="?", type=int, default=60)
    a.add_argument("minutes", nargs="?", type=float, default=330)
    a.add_argument("--boost", type=float, default=1.0)
    a.add_argument("--skill", default="average")
    a.add_argument("--set", default="")
    a.add_argument("--pass", dest="trainPass", type=int, default=1)
    a.add_argument("--stubborn", action="store_true")
    a.add_argument("--sessions", type=float, default=0)
    a.add_argument("--odds", action="store_true")
    a.add_argument("--write", action="store_true")
    a = a.parse_args()
    got = runs(a.players, a.minutes, a.skill, a.boost, a.set, trainPass=a.trainPass, stubborn=a.stubborn, **({"sessions": a.sessions} if a.sessions else {}))
    if a.odds:
        odds(got, a.write)
    else:
        show(measure(got, a.minutes), got)
