"""_bolt: lightning that branches like the root of a tree: fork() as solids, fork_on() on a wing or fin, fork_lay() on
a skin, fork_mark() as windows for a painted or raised marking (cracks in ice, stone and lava); and wear(), which puts a piece of _gear on a part. No zigzags in the shape of an S: they are a hate symbol (CREATURE_BRIEF.md)."""
import os
import sys

import numpy as np

from beast_facets import loft, stroke

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _gear as G  # noqa: E402


def root(arms=3, spread=42, seed=1):
    """the plan of a fork of the length 1: [(points (along, across), half widths against the trunk's), ...], the trunk first. The arms leave it
    in turns at different heights and have different lengths, so that it never looks like a letter"""
    rnd, s = np.random.default_rng(seed), 1 if seed % 2 else -1
    trunk = np.array([(0, 0), (.30, .055 * s), (.64, -.045 * s), (1, .04 * s)])
    out = [(trunk, (1, .70, .42, 0))]
    for i in range(arms):
        t, long = (.15, .37, .57, .74)[i] * rnd.uniform(.94, 1.06), (.52, .42, .31, .20)[i] * rnd.uniform(.92, 1.10)
        k, w = s * (-1) ** i, .74 * np.interp(t, (0, .30, .64, 1), (1, .70, .42, 0))
        a = np.radians(spread * (1, .80, 1.12, .9)[i])
        p, d, e = np.array([t, np.interp(t, trunk[:, 0], trunk[:, 1])]), np.array((np.cos(a), k * np.sin(a))), np.array((np.cos(a * .45), k * np.sin(a * .45)))
        out.append((np.array([p - d * .02, p + d * long * .5, p + d * long * .5 + e * long * .55]), (w, w * .62, 0)))
    return out


def fork(a, b, look, w=.2, arms=3, spread=42, flat=.5, seed=1):
    """forked lightning from a to its longest point at b that shows its broad side to `look` -> [closed solids]. w = half its width at a"""
    a, d = np.array(a, float), np.array(b, float) - np.array(a, float)
    side = np.cross(d, look)
    side = side / np.linalg.norm(side) * np.linalg.norm(d)
    return [loft([a + d * x + side * y for x, y in p], [(w * q, w * q * flat) if q else 0 for q in r], 4, look, 0) for p, r in root(arms, spread, seed)]


def fork_on(grid, n, w=.12, arms=3, spread=34, flat=.55, seed=1, span=(.25, .92)):
    """the same on the skin of a wing or fin: grid, n = what beast_facets.web gives back, span = from where to where along the bones"""
    rows, cols = grid.shape[0] - 1, grid.shape[1] - 1

    def on(r, c):
        r, c = np.clip(r, 0, rows - 1e-6), np.clip(c, .25, cols - .25)
        i, j = int(r), int(c)
        return (grid[i, j] * (1 - c + j) + grid[i, j + 1] * (c - j)) * (1 - r + i) + (grid[i + 1, j] * (1 - c + j) + grid[i + 1, j + 1] * (c - j)) * (r - i)
    long = np.linalg.norm(on(span[1] * rows, cols / 2) - on(span[0] * rows, cols / 2))

    def place(x, y):
        r = (span[0] + (span[1] - span[0]) * x) * rows
        return on(r, cols / 2 + y * long / max(np.linalg.norm(on(r, cols) - on(r, 0)), .2) * cols)
    return [loft([place(x, y) for x, y in p], [(w * q, w * q * flat) if q else 0 for q in r], 4, n, 0) for p, r in root(arms, spread, seed)]


def fork_lay(skin, a, b, look, w=.1, arms=3, spread=42, flat=.5, seed=1, high=.02):
    """the same laid on a skin, from the place next to a to the place next to b; far cheaper than a cut marking"""
    comb = G.H.Comb(skin)
    a, d = np.array(a, float), np.array(b, float) - np.array(a, float)
    side = np.cross(d, look)
    side = side / np.linalg.norm(side) * np.linalg.norm(d)
    out = []
    for p, r in root(arms, spread, seed):
        at = [comb.near(a + d * x + side * y) for x, y in p]
        n = sum(q[1] for q in at)
        out.append(loft([q + m * high for q, m in at], [(w * v, w * v * flat) if v else 0 for v in r], 4, n / np.linalg.norm(n), 0))
    return out


def fork_mark(at, look, size, w=.12, turn=0, arms=3, spread=48, seed=1, **k):
    """the same as windows for Skin.mark and Skin.inlay, seen along `look`. at = its middle, w = its width at the root, turn = degrees from the way to the right"""
    return [q for p, r in root(arms, spread, seed) for q in stroke(at, look, (p - (.5, 0)) * size, np.maximum(r, .12) * w, roll=turn, **k)]


def bolt(a, b, look, w=.2, zig=.3, jogs=1, flat=.35, root=.7, thin=.7):
    """OLD, only until ZeusEagle no longer uses it: take fork(). A zigzag from a to its point at b that shows its broad side to `look`. w = half its width, zig = how far it jumps to the side,
    jogs = how often, flat = its thickness against its width, root = its width at a, thin = how much of the width is gone before the point"""
    a, b = np.array(a, float), np.array(b, float)
    side = np.cross(b - a, look)
    side = side / np.linalg.norm(side) * zig
    path, r, total, t = [a], [w * root], jogs + 1 + .3 * jogs, 0
    for _ in range(jogs):
        for step, s in ((1, 1), (.3, -1)):
            t += step / total
            path.append(a + (b - a) * t + side * s)
            r.append(w * (1 - thin * t))
    return loft([*path, b], [(q, q * flat) for q in r] + [0], 4, look, 0)


def wear(b, part, *skins, light=None):
    """puts pieces of _gear on a part; what has the colour `light` goes on its glow part, which is made if it is not there yet
    (Glow<part> for a leg, because names that begin with Leg or Shin are legs)"""
    lit = "Glow" + part if part.startswith(("Leg", "Shin")) else part + "Glow"
    for s in skins:
        s, glow = G.split(s, light) if light is not None else (s, None)
        b.put(part, s, studs=False)
        if glow and glow.q:
            if lit not in b.pet.parts:
                b.part(lit, part, "glow", glow=light)
            b.put(lit, glow, studs=False)
