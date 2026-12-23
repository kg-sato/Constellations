"""A child flying, modelled offline: how many rings, coins and storm clouds an average child can still answer to at every wing
tier and at the top speed upgrades, and what a run pays, without and with the speed help (SpawnPlan.Swing, WIND_SPEED and
CorridorVFXClient's view).
    python tools/flight_reach.py [flights=300] [wait=<s from READY to the dash press, 0 = never dashes>]
No Studio. Speeds, stamina, sections and pay are read from src/shared/Config; steering, hits, stamina, tumble, dash and glide follow
FlightClient.stepFlight and FlightServer. Rings, pickups and clouds are drawn by SpawnPlan's own rules (other random numbers than
the game's, so compare shares and averages, not single flights).
The child: knows an item REACT s after it is drawn, goes for the next ring that looks reachable (for a coin first, when one is
near), needs SWITCH s to turn to the next one, aims AIM studs wrong, swerves round a storm cloud that is in the way and would cost
stamina, and presses the full dash button some seconds late."""
import pathlib, re, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
CFG = ROOT / "src/shared/Config"
ARGS = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
B = int(ARGS.get("flights", 300))
WAIT = float(ARGS.get("wait", 4))
REACT, SWITCH, AIM = 0.45, 0.25, 4.0
DT = 1 / 60
LENGTH, HALF_W, HALF_H = 11850.0, 100.0, 42.0
RING_R, COIN_R, CLOUD_R = 18.0, 8.5, 11.0

def nums(name, text):
    return [float(x) for x in re.findall(name + r"\s*=\s*([\d.e+]+)", text)]

wings = [ln for ln in (CFG / "WingsConfig.luau").read_text(encoding="utf-8").splitlines() if "{ Tier =" in ln]
SPEED = [nums("Speed", w)[0] for w in wings]
STAM = [nums("StaminaSeconds", w)[0] for w in wings]
ztext = (CFG / "ZonesConfig.luau").read_text(encoding="utf-8")
Z0, Z1 = np.array(nums("StartS", ztext)[-12:]), np.array(nums("EndS", ztext)[-12:])
ZCLOUDS = [int(x) for x in nums("StormClouds", ztext)[-12:]]
ZGAP, ZPAY = nums("RingGapMult", ztext)[-12:], np.array(nums("StardustPerStud", ztext)[-12:])
ZCOIN = []
for eff, a, b in re.findall(r'Effect = "(\w+)", Amount = ([\d.e+]+) \* 2 / (\d)', ztext):
    ZCOIN.append(float(a) * 2 / float(b) if eff == "Stardust" else 0.0)
assert len(SPEED) == 12 and len(ZCOIN) == 12 and Z1[-1] == LENGTH, "the config's shape changed"

def zone(s):
    return np.clip(np.searchsorted(Z1, s, side="right"), 0, 11)

# the help: how many seconds ahead things show, how far rings swing in at a speed, and from which speed clouds are blown apart
plan = (ROOT / "src/shared/SpawnPlan.luau").read_text(encoding="utf-8")
FROM, FULL, SWING = (float(x) for x in re.search(r"SWING_FROM, SWING_FULL, RING_SWING = (\d+), (\d+), (\d+)", plan).groups())
WIND = nums("WIND_SPEED", plan)[0]
VIEW = nums("VIEW_SECONDS", (ROOT / "src/client/CorridorVFXClient.luau").read_text(encoding="utf-8"))[0]
NONE, HELP = dict(ahead=0.0, reach=0.0, wind=1e9), dict(ahead=VIEW, reach=SWING, wind=WIND)

def layout(rng):
    """SpawnPlan.Build and StormClouds for B flights: items sorted by S (padded with S = inf), clouds [B, n]."""
    rows, clouds = [], []
    for _ in range(B):
        ox = oy = 0.0
        s, it = 45.0, []
        while s < LENGTH - 20:
            z = int(zone(s))
            ox = float(np.clip(ox + rng.uniform(-24, 24), -55, 55))
            oy = float(np.clip(oy + rng.uniform(-12, 12), -23.1, 23.1))
            it.append((s, ox, oy, 0, z))
            s += 55 * ZGAP[z] * rng.uniform(0.85, 1.25)
        for z in range(12):
            for k in range(3):
                f = 0.3 + (k + 0.5) / 3 * 0.55 + rng.uniform(-0.08, 0.08)
                it.append((Z0[z] + (Z1[z] - Z0[z]) * f, rng.uniform(-55, 55) * 0.85, rng.uniform(-23.1, 23.1), 1, z))
        it.sort()
        rows.append(it)
        c = []
        for z in range(12):
            for k in range(ZCLOUDS[z]):
                f = 0.15 + 0.8 * (k + 0.5) / ZCLOUDS[z] + rng.uniform(-0.04, 0.04)
                c.append((Z0[z] + (Z1[z] - Z0[z]) * f, rng.uniform(-70, 70), rng.uniform(-25.2, 25.2), z))
        c.sort()
        clouds.append(c)
    n = max(map(len, rows)) + 16
    items = np.full((B, n, 5), np.inf)
    for b, it in enumerate(rows):
        items[b, :len(it)] = it
        items[b, len(it):, 1:] = 0
    cl = np.full((B, len(clouds[0]) + 4, 4), np.inf)
    cl[:, :len(clouds[0])] = np.array(clouds)
    cl[:, len(clouds[0]):, 1:] = 0
    return items, cl

def fly(v, stam, tier, items, cl, h=NONE, glide=0.0, wait=WAIT, dodge=True, seed=5):
    rng = np.random.default_rng(seed)
    r = np.arange(B)
    ahead = max(450.0, h["ahead"] * v)
    ringR, coinR = RING_R + h["reach"] * float(np.clip((v - FROM) / (FULL - FROM), 0, 1)), COIN_R
    wind = v >= h["wind"]
    steer = float(np.clip(v * 0.6, 46, 146))
    glideS = glide * v * 0.7
    base = min(v * stam + glideS, LENGTH)
    hard = np.full(B, min(base * 1.2, LENGTH))
    st, stmax = np.full(B, float(stam)), np.full(B, float(stam))
    s, ox, oy, vx, vy, t = (np.zeros(B) for _ in range(6))
    ptr, cptr = np.zeros(B, int), np.zeros(B, int)
    tgt, act = np.full(B, -1), np.zeros(B)              # item index gone for, when the hands start to follow
    ax, ay = np.zeros(B), np.zeros(B)
    seen = np.full(cl.shape[:2], np.inf)
    tumble, dashT, ready, charge = np.full(B, -9.0), np.full(B, -9.0), np.full(B, np.inf), np.zeros(B)
    caught, passed, coins, coinsPassed = (np.zeros(B) for _ in range(4))
    hits, free, dashes, money, shake = (np.zeros(B) for _ in range(5))
    gate = np.full(B, -9.0)
    zn = np.zeros(B, int)
    live = np.ones(B, bool)
    while live.any():
        # what is ahead of each flyer
        w = ptr[:, None] + np.arange(14)
        it = items[r[:, None], w]
        ds = it[:, :, 0] - s[:, None]
        left = ds / v
        # the next target: known for REACT s, far enough off to turn to, and it looks reachable
        need = (tgt < 0) | (tgt < ptr)
        if need.any():
            room = np.maximum(0, left - SWITCH - 0.1) * steer * 0.9
            R = np.where(it[:, :, 3] == 0, ringR, coinR) * 0.7
            ok = (ds <= ahead - v * REACT) & (left > SWITCH) & (np.abs(it[:, :, 1] - ox[:, None]) <= room + R) \
                & (np.abs(it[:, :, 2] - oy[:, None]) <= room * 0.7 + R)
            way = np.maximum(np.abs(it[:, :, 1] - ox[:, None]), np.abs(it[:, :, 2] - oy[:, None]) / 0.7) / steer
            coin = ok & (it[:, :, 3] == 1) & (left < way + 0.7)  # he leaves the rings for a coin only when he must
            has = ok.any(1)
            j = np.where(coin.any(1), coin.argmax(1), ok.argmax(1))
            new = need & has
            tgt = np.where(new, w[r, j], np.where(need, -1, tgt))
            act = np.where(new, t + SWITCH, act)
            ax = np.where(new, it[r, j, 1] + rng.normal(0, AIM, B), ax)
            ay = np.where(new, it[r, j, 2] + rng.normal(0, AIM, B), ay)
        go = (tgt >= 0) & (t >= act)
        gx, gy = np.where(go, ax, ox + vx * 0.1), np.where(go, ay, oy + vy * 0.1)
        # a storm cloud on the way there: seen for REACT s, then round it
        c = cl[r[:, None], cptr[:, None] + np.arange(3)]
        tc = (c[:, :, 0] - s[:, None]) / v
        far = steer * np.maximum(tc, 0)
        px = ox[:, None] + np.clip(gx - ox, -1e3, 1e3)[:, None].clip(-far, far)
        py = oy[:, None] + np.clip(gy - oy, -1e3, 1e3)[:, None].clip(-far * 0.7, far * 0.7)
        dx, dy = px - c[:, :, 1], py - c[:, :, 2]
        dist = np.hypot(dx, dy)
        costs = (c[:, :, 3] >= tier) & (not wind)
        inway = costs & (dist < CLOUD_R + 4) & (tc * v < ahead) & (tc > 0)
        ci = cptr[:, None] + np.arange(3)
        old = seen[r[:, None], ci]
        seen[r[:, None], ci] = np.where(inway & np.isinf(old), t[:, None], old)
        if dodge:
            act2 = inway & (t[:, None] - seen[r[:, None], ci] >= REACT)
            d = act2.any(1)
            q = act2.argmax(1)
            n = np.maximum(dist[r, q], 0.5)
            gx = np.where(d, c[r, q, 1] + dx[r, q] / n * (CLOUD_R + 12), gx)
            gy = np.where(d, c[r, q, 2] + dy[r, q] / n * (CLOUD_R + 12), gy)
            go = go | d
        tum = t - tumble
        spin = tum < 1.2
        ix = np.where(go & ~spin, np.clip((gx - ox - 0.08 * vx) / 8, -0.9, 0.9), 0)
        iy = np.where(go & ~spin, np.clip((gy - oy - 0.08 * vy) / 8, -0.9, 0.9), 0)
        tx, ty = ix * steer, iy * steer * 0.7
        a = 1 - np.exp(-7 * DT)
        ovx = vx
        vx, vy = vx + (tx - vx) * a, vy + (ty - vy) * a
        shake += np.where(live, np.abs(vx - ovx), 0)
        ox, oy = np.clip(ox + vx * DT, -HALF_W, HALF_W), np.clip(oy + vy * DT, -HALF_H, HALF_H)
        tk = np.where(spin, 1 - 0.75 * np.sin(np.pi * np.clip(tum / 1.2, 0, 1)), 1)
        dk = np.where(t - dashT < 1.5, 1.8, 1.0)
        ns = np.minimum(s + v * np.minimum(1, t / 0.4) * tk * dk * DT, hard - glideS)
        ns = np.where(live, ns, s)
        # rings and coins crossed in this frame
        for _ in range(3):
            i0 = items[r, ptr]
            x = live & (i0[:, 0] <= ns)
            if not x.any():
                break
            ring = i0[:, 3] == 0
            got = x & (np.hypot(i0[:, 1] - ox, i0[:, 2] - oy) <= np.where(ring, ringR, coinR))
            zi = np.where(np.isfinite(i0[:, 4]), i0[:, 4], 0).astype(int)
            passed += x & ring
            coinsPassed += x & ~ring
            caught += got & ring
            coins += got & ~ring
            money += np.where(got & ring, 15 * ZPAY[zi], 0) + np.where(got & ~ring, np.array(ZCOIN)[zi], 0)
            st = np.where(got & ring, st + 0.4, st)
            full = got & ring & (charge < 100) & (charge + 25 >= 100)
            ready = np.where(full & (wait > 0), t + rng.exponential(max(wait, 0.01), B), ready)
            charge = np.where(got & ring, np.minimum(100, charge + 25), charge)
            ptr = ptr + x
        for _ in range(2):
            c0 = cl[r, cptr]
            x = live & (c0[:, 0] <= ns)
            if not x.any():
                break
            hit = x & (np.hypot(c0[:, 1] - ox, c0[:, 2] - oy) <= CLOUD_R)
            zi = np.where(np.isfinite(c0[:, 3]), c0[:, 3], 0).astype(int)
            bad = hit & (zi >= tier) & (t - gate >= 1.5) & (not wind)
            hits += bad
            free += hit & ~bad
            st = np.where(bad, np.maximum(0, st - 0.15 * stmax), st)
            tumble = np.where(bad & ~spin, t, tumble)
            cptr = cptr + x
        s = ns
        z = zone(s)
        gate = np.where(z != zn, t, gate)
        zn = z
        use = live & (t >= ready) & ~spin
        if use.any():
            grant = 0.25 * stam
            hard = np.where(use, np.minimum(hard + v * (grant + 1.5 * 0.8), LENGTH), hard)
            st = np.where(use, st + grant, st)
            dashT, ready, charge = np.where(use, t, dashT), np.where(use, np.inf, ready), np.where(use, 0, charge)
            dashes += use
        st = st - DT * tk
        st = np.clip(st, 0, np.maximum(0, (hard - glideS - s) / v))
        stmax = np.maximum(stmax, st)
        t = t + np.where(live, DT, 0)
        live = live & (st > 0) & (s < hard - glideS - 0.01)
    s = np.minimum(s + glideS, LENGTH)
    pay = np.floor(s * ZPAY[zone(s)]) + money
    return dict(rings=caught.sum() / max(1, passed.sum()), coins=coins.sum() / max(1, coinsPassed.sum()), hits=hits.mean(), free=free.mean(),
                dist=s.mean(), pay=pay.mean(), ringpay=money.mean() / pay.mean(), dashes=dashes.mean(), secs=t.mean(), shake=(shake / np.maximum(t, 1)).mean(),
                passed=passed.mean(), best=int(zone(np.percentile(s, 90))))

ROWS = [(f"{i + 1}", SPEED[i], STAM[i], i, 0.0) for i in range(12)] \
    + [(f"{i + 1} full", min(SPEED[i] * (1 + 0.2 * (i + 1) / 12), 612.5), STAM[i] * (1 + 0.2 * (i + 1) / 12), i, 0.25 * (i + 1)) for i in (2, 4, 6, 8, 10)] \
    + [("12 full", 612.5, STAM[11] * 1.2, 11, 3.0)]

BEST = {}  # row -> the furthest section after some ten flights today: storm clouds before it only burst (FlightClient.hitCloud)

def table(h, title, wait=WAIT, old=None):
    items, cl = layout(np.random.default_rng(11))
    print(f"\n{title}  ({B} flights a row, " + (f"the dash pressed {wait:g} s after READY on average)" if wait > 0 else "no dash used)"))
    print("wings     speed  sees ahead  rings/s  rings caught  coins caught  costly cloud hits  avoided  dashes  seconds  studs  pay" + ("  (studs, pay against today)" if old else ""))
    res = {}
    for name, v, st, tier, gl in ROWS:
        if (name, wait) not in BEST:
            BEST[name, wait] = max(tier, fly(v, st, tier, items, cl, NONE, gl, wait)["best"])
        tier = BEST[name, wait]
        a = fly(v, st, tier, items, cl, h, gl, wait)
        b = fly(v, st, tier, items, cl, h, gl, wait, dodge=False)
        av = f"{1 - a['hits'] / b['hits']:.0%}" if b["hits"] > 0.05 else "-"
        res[name] = a
        print(f"{name:8s} {v:6.0f} {max(450, h['ahead'] * v) / v:8.2f} s {a['passed'] / a['secs']:8.1f} {a['rings']:12.0%} {a['coins']:12.0%} "
              f"{a['hits']:9.2f} of {b['hits']:.2f} {av:>10s} {a['dashes']:9.1f} {a['secs']:8.1f} {a['dist']:7.0f}  {a['pay']:.3g}"
              + (f"  ({a['dist'] / old[name]['dist'] - 1:+.1%}, {a['pay'] / old[name]['pay'] - 1:+.1%})" if old else ""), flush=True)
    return res

if __name__ == "__main__":
    today = table(NONE, "WITHOUT THE HELP")
    table(HELP, f"WITH IT: {VIEW:g} s of view, rings swing in up to {SWING:g} studs, clouds blown apart from {WIND:g} studs/s", old=today)
