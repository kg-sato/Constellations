"""_step: the automatic way into the layered look (brief of 28 December: animals as block sculptures with painted skin), for every creature of tools/art/beasts_form/B.
    python tools/art/turn.py tools/art/beasts_voxel/_step.py <Id> [grey | body | colour] [count=45]
The creature's own file of version B runs as it is; this file stands in for the last step of its kit (_blocks.py). There an animal is a few closed pieces with broad cut edges, each
along its own line. Here every thick one of them is laid into thin right-angled layers in its own direction: its sides are flat already, so they stay large and calm, and the cut edges
run off in small steps. Paws become clear boxes with four toes and round claws; painted strokes become squares of the skin; eyes are drawn flat. Hair, feathers, horns, teeth and gear
stay smooth. Parts, hinges, effect places and the box are those of the carved twin.
body = only the animal in grey, without hair -> qa/beasts/voxel/<Id>_body.jpg; grey = with its hair -> <Id>_grey.jpg; colour -> assets/models/BeastsVoxel/<Id>.glb, .json, <Id>.jpg"""
import importlib
import importlib.util
import json
import math
import os
import re
import runpy
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
FORM = os.path.join(ART, "beasts_form", "B")
sys.path[:0] = [FORM, ART, os.path.join(ART, "beasts"), os.path.join(ART, "beasts_mix"), HERE]
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import _blocks as K  # noqa: E402      the kit of version B; beasts_mix has a file with the same name, so it comes first
import beast_facets as F  # noqa: E402
import beast_hybrid as Y  # noqa: E402
import beast_mix as BM  # noqa: E402
import studlib as S  # noqa: E402
import _fine as X  # noqa: E402
import _voxel as V_  # noqa: E402
import _finish as FI  # noqa: E402
import _bare as BA  # noqa: E402
import _pixel as PX  # noqa: E402

A = np.array
CARVED = os.path.join(F.ROOT, "assets", "models", "Beasts")
QA = os.path.join(F.ROOT, "qa", "beasts", "voxel")
unit = lambda v: A(v, float) / max(np.linalg.norm(v), 1e-12)                                                    # noqa: E731


# ------------------------------------------------------------------------------------------------ cells

def fan(f):
    return A([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)])


def solid_of(rings):
    """a closed mesh from rings that lie one behind the other"""
    n, v = len(rings[0]), np.vstack(rings)
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rings) - 1) for k in range(n)]
    f += [tuple(range(n))[::-1], tuple((len(rings) - 1) * n + k for k in range(n))]
    return F.closed(v, f)


def cells(shape, R, o, h, power, lo, dims):
    """which cells of the grid (its corner lo, in the space turned by R round o) lie in the shape. power > 2: its cross sections are drawn out towards their corners first, a circle
    becomes a square with a rounded edge; the box round each section stays"""
    V, T = (shape[0] - o) @ R, fan(shape[1])
    a, b = np.floor(V.min(0) / h - 1).astype(int), np.ceil(V.max(0) / h + 1).astype(int)
    n = b - a
    if power <= 2:
        got = Y.winding(V, T, a * h, h, tuple(n)) >= 2
    else:
        in_ = Y.winding(V, T, a * h, h / 2, tuple(2 * n)) >= 2
        ax = int(np.argmax(np.ptp(V, 0) * (1, 1.15, 1)))
        u, w = [i for i in range(3) if i != ax]
        f = np.moveaxis(in_, (ax, u, w), (0, 1, 2))
        got = np.zeros((n[ax], n[u], n[w]), bool)
        gu, gw = np.meshgrid(2 * np.arange(n[u]) + 1.0, 2 * np.arange(n[w]) + 1.0, indexing="ij")     # the middles of the cells, in fine cells
        for k in range(n[ax]):
            s = f[2 * k] if f[2 * k].sum() >= f[2 * k + 1].sum() else f[2 * k + 1]
            if not s.any():
                continue
            i, j = np.nonzero(s)
            cu, hu, cw, hw = (i.min() + i.max() + 1) / 2, (np.ptp(i) + 1) / 2, (j.min() + j.max() + 1) / 2, (np.ptp(j) + 1) / 2
            x, y = (gu - cu) / hu, (gw - cw) / hw
            m = np.hypot(x, y)
            m = np.where(m > 1e-9, (np.abs(x) ** power + np.abs(y) ** power) ** (1 / power) / np.maximum(m, 1e-9), 1)
            p, q = np.floor(cu + x * m * hu).astype(int), np.floor(cw + y * m * hw).astype(int)
            ok = (p >= 0) & (q >= 0) & (p < s.shape[0]) & (q < s.shape[1])
            got[k][ok] = s[p[ok], q[ok]]
        got = np.moveaxis(got, (0, 1, 2), (ax, u, w))
    out = np.zeros(dims, bool)
    at = a - np.round(lo / h).astype(int)
    out[tuple(slice(i, i + m) for i, m in zip(at, n))] = got
    return out


def plate_cells(shape, P, R, dims, h, o, lo):
    """a fin or a flat ear: its whole outline two to three cells thick, also where the blade itself runs out thin; it follows the bend of the blade"""
    V, T = (shape[0] - o) @ R, fan(shape[1])
    X_, Y_ = lo[0] + (np.arange(dims[0]) + .5) * h, lo[1] + (np.arange(dims[1]) + .5) * h
    low, top = np.full(dims[:2], np.inf), np.full(dims[:2], -np.inf)
    for a, b, c in V[T]:
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        i = np.flatnonzero((X_ >= min(a[0], b[0], c[0])) & (X_ <= max(a[0], b[0], c[0])))
        j = np.flatnonzero((Y_ >= min(a[1], b[1], c[1])) & (Y_ <= max(a[1], b[1], c[1])))
        if abs(d) < 1e-9 or not len(i) or not len(j):
            continue
        x, y = X_[i][:, None], Y_[j][None]
        u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d
        v = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d
        on = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        z = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])
        g = np.ix_(i, j)
        low[g], top[g] = np.where(on, np.minimum(low[g], z), low[g]), np.where(on, np.maximum(top[g], z), top[g])
    Z = lo[2] + (np.arange(dims[2]) + .5) * h
    hit = np.isfinite(low)
    mid, half = np.where(hit, (low + np.where(hit, top, 0)) / 2, 0), np.where(hit, np.maximum((top - np.where(hit, low, 0)) / 2, 1.05 * h), 0)
    return hit[:, :, None] & (np.abs(Z[None, None] - mid[:, :, None]) < half[:, :, None])


def tidy(solid, way):
    """no ledge and no slit narrower than three cells in the cross sections: what a square of three cells cannot reach goes, what it cannot enter is filled"""
    s = np.moveaxis(solid, way, 0)

    dil = lambda a: np.any([np.roll(a, (i, j), (1, 2)) for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)            # noqa: E731
    ero = lambda a: ~dil(~a)                                                                                   # noqa: E731
    s = np.pad(s, ((0, 0), (2, 2), (2, 2)))
    a = dil(ero(s))
    keep = a.sum((1, 2)) > .75 * s.sum((1, 2))              # a thin section stays as it is
    s = np.where(keep[:, None, None], ero(dil(a)), s)
    return np.moveaxis(s[:, 2:-2, 2:-2], 0, way)


def plates(solid, way, most):
    """long calm sides instead of an even staircase: from the thickest place outwards a layer keeps the outline of the one before it until it has changed by more than `most` of a
    step all round; then the outline jumps"""
    s = np.moveaxis(solid, way, 0).copy()
    area = s.sum((1, 2))
    if not area.any():
        return solid
    top = int(np.argmax(area))
    for ways in (range(top + 1, len(s)), range(top - 1, -1, -1)):
        now = s[top]
        for k in ways:
            pad = np.pad(now, 1)
            rim = sum((now & ~np.roll(pad, d, a)[1:-1, 1:-1]).sum() for a in (0, 1) for d in (1, -1))
            if area[k] and (now ^ s[k]).sum() <= most * rim:
                s[k] = now
            now = s[k]
    return np.moveaxis(s, 0, way)


class Grid:
    """the cells of one limb or one part: turned by R round o, a corner of the grid lies in o. runs = what is cut into it: turned boxes (rows) or closed meshes (shape)"""
    def __init__(self, runs, R, o, h, least=4, way=1, slab=1, calm_=.5):
        self.R, self.o, self.h, self.runs = R, A(o, float), h, runs
        V = np.vstack([(r["pts"] - self.o) @ R for r in runs])
        pad = 9 if any(r["m"]["part"].startswith("Head") for r in runs) else 2                                  # room for a brow of bone before a face without a snout
        i0, i1 = np.floor(V.min(0) / h).astype(int) - pad, np.ceil(V.max(0) / h).astype(int) + pad
        self.lo, dims = i0 * h, tuple(i1 - i0)
        self.solid = np.zeros(dims, bool)
        P = (self.lo + (np.stack(np.meshgrid(*[np.arange(n) for n in dims], indexing="ij"), -1).reshape(-1, 3) + .5) * h) @ R.T + self.o
        self.own = np.full(dims, -1)
        order = sorted(range(len(runs)), key=lambda i: runs[i]["m"]["k"])
        for i in order:                                     # what was made later lies on what was there: lips on a skull, a mask on a face
            r, was = runs[i], self.solid.copy()
            self.solid[:] = False
            if "rows" in r:
                q, rows = (P - r["o"]) @ r["R"], r["rows"].copy()
                rows[:, 1:] += r.get("inset", 0) * A((1, -1, 1, -1))
                if r["m"]["part"].startswith(LIMB):         # a hair narrower, or its steps would pierce what it wears
                    rows[:, 1:] += h * .22 * A((1, -1, 1, -1))
                self.solid |= V_.Block.inside(("slab", rows, r["round"] if r.get("round") and r["m"]["part"].startswith("Head") else float(np.clip(r["rc"], 1.2 * h, (3.0 if r["m"]["part"].startswith(("Head", "Jaw")) else 3.4) * h)), 2.0), *q.T, h if min(np.median(rows[:, 2] - rows[:, 1]), np.median(rows[:, 4] - rows[:, 3])) > 4 * h else None).reshape(dims)
            elif "plate" in r:
                self.solid |= plate_cells(r["plate"], P, R, dims, h, self.o, self.lo)
            else:
                self.solid |= cells(r["shape"], R, self.o, h, r.get("power", 2.0), self.lo, dims)
            self.own[self.solid] = i
            self.solid |= was
        c = -i0[0]
        w = min(c, dims[0] - c)
        a = self.solid[max(0, c - w):c + w]
        self.even = w > 1 and abs(self.o[0]) < 1e-6 and abs(R[0, 0]) > .999 and (a ^ a[::-1]).sum() < .08 * max(1, a.sum())
        self.mid, self.half = c, w
        self.same()
        if slab > 1:                                        # along the limb the outline changes only every second cell
            i = np.arange(dims[way])
            i = np.clip((i + i0[way]) // slab * slab + slab // 2 - i0[way], 0, dims[way] - 1)
            self.solid, self.own = np.take(self.solid, i, way), np.take(self.own, i, way)
        if least > 1:
            slim = [i for i, r in enumerate(runs) if "rows" in r and min(np.median(r["rows"][:, 2] - r["rows"][:, 1]), np.median(r["rows"][:, 4] - r["rows"][:, 3])) < 5 * h]
            bed = self.solid & np.isin(self.own, slim)      # a toe, a finger: the calm that takes crumbs away would eat it from its tip
            self.solid = tidy(plates(self.solid, way, calm_), way) | bed
            self.solid = BM.calm(self.solid, least, 3, True, bed)
            self.same()

    def same(self):
        if self.even:                                       # the middle of the animal: both sides alike
            a = self.solid[self.mid - self.half:self.mid + self.half]
            self.solid[self.mid - self.half:self.mid + self.half] = a | a[::-1]

    def full(self, p):
        """which of these places of the creature lie in a full cell"""
        i = np.floor(((p - self.o) @ self.R - self.lo) / self.h).astype(int)
        ok = ((i >= 0) & (i < self.solid.shape)).all(1)
        out = np.zeros(len(p), bool)
        out[ok] = self.solid[tuple(i[ok].T)]
        return out

    def corners(self):
        i = np.argwhere(self.solid)
        q = np.vstack([i + d for d in np.ndindex(2, 2, 2)])
        return (self.lo + np.unique(q, axis=0) * self.h) @ self.R.T + self.o

    def faces(self, tone, others=(), over=None):
        """-> [(four corners in the creature, direction, tone, axis, light of each corner)]. tone(places, direction) -> a number above 0 for each square; what lies in another grid is left out.
        over(places, direction, numbers) paints strokes over it"""
        pad, got = np.pad(self.solid, 1), []
        h, lo, R = self.h, self.lo, self.R
        for ax in range(3):
            u, w = (ax + 1) % 3, (ax + 2) % 3
            for sg in (1, -1):
                next_ = np.roll(pad, -sg, ax)[1:-1, 1:-1, 1:-1]
                open_, deep = (np.moveaxis(m, (ax, u, w), (0, 1, 2)) for m in (self.solid & ~next_, self.solid & next_))
                n = np.zeros(3)
                n[ax] = sg
                above = [R[2, e] * v for e, v in ((w, -1), (u, 1), (w, 1), (u, -1))]                             # how far each side of a face looks up, in the order of its corners
                layers = np.flatnonzero(open_.any((1, 2)))
                for k in layers:
                    seen, under = open_[k], deep[k].copy()
                    i, j = np.nonzero(seen)
                    p = np.zeros((len(i), 3))
                    p[:, u], p[:, w], p[:, ax] = lo[u] + (i + .5) * h, lo[w] + (j + .5) * h, lo[ax] + (k + (sg > 0)) * h
                    q = p @ R.T + self.o
                    t = np.zeros(seen.shape, int)
                    t[i, j] = tone(q, R @ n)
                    if ax == 2 and getattr(self, "inner", None) and self.inner[1] == sg:
                        t[self.inner[0] & (t > 0)] = self.light
                    quiet(t)
                    if over:
                        t[i, j] = over(q, R @ n, t[i, j])
                    for g in others:
                        hid = g.full(q + R @ n * h * .25)
                        t[i[hid], j[hid]] = 0
                        under[i[hid], j[hid]] = True
                    own, over_ = np.pad(open_[k] | deep[k], 1), np.pad(deep[k], 1)
                    walls = sum(np.where(m, 2 ** e, 0) for e, m in enumerate((over_[1:-1, :-2], over_[2:, 1:-1], over_[1:-1, 2:], over_[:-2, 1:-1])))
                    down = abs(int(k) - int(layers[-1] if sg > 0 else layers[0]))
                    for code in np.unique(walls[t > 0]):
                        near = [bool(int(code) >> e & 1) for e in range(4)]
                        for a0, b0, a1, b1, c in rectangles(np.where(walls == code, t, 0), under & (code == 0)):
                            r = np.zeros((4, 3))
                            r[:, ax] = lo[ax] + (k + (sg > 0)) * h
                            r[:, u] = lo[u] + A([a0, a1, a1, a0]) * h + A([-1, 1, 1, -1]) * V_.LAP
                            r[:, w] = lo[w] + A([b0, b0, b1, b1]) * h + A([-1, -1, 1, 1]) * V_.LAP
                            slim = b1 - b0 < 2, a1 - a0 < 2, b1 - b0 < 2, a1 - a0 < 2
                            out = own[a0 + 1:a1 + 1, b0], own[a1 + 1, b0 + 1:b1 + 1], own[a0 + 1:a1 + 1, b1 + 1], own[a0, b0 + 1:b1 + 1]
                            f = V_.step_tone(down, near, [slim[e] and not out[e].any() for e in range(4)], above)
                            way = slice(None) if sg > 0 else slice(None, None, -1)
                            got.append((r[way] @ R.T + self.o, R @ n, c, ax, f[way]))
        return got


def quiet(t, least=5):
    """no crumbs of colour: a patch of a few squares takes the colour round it"""
    tones = np.unique(t[t > 0])
    if len(tones) < 2:
        return
    p = np.pad(t, 1)
    pair = [np.all([p[1 + i:p.shape[0] - 1 + i or None, 1 + j:p.shape[1] - 1 + j or None][:t.shape[0], :t.shape[1]] == t for i, j in ((a, 0), (0, b), (a, b))], 0) for a in (1, -1) for b in (1, -1)]
    lone = (t > 0) & ~np.any(pair, 0)                       # a line one cell wide: no square of four cells of its colour
    new = t.copy()
    for i, j in np.argwhere(lone):
        by = [t[x] for x in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)) if 0 <= x[0] < t.shape[0] and 0 <= x[1] < t.shape[1] and t[x] and not lone[x]]
        if by:
            new[i, j] = max(set(by), key=by.count)
    t[:] = new
    for c in tones:
        for g in BM.patches(t == c):
            if len(g) < least:
                by = [t[x] for i, j in g for x in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)) if 0 <= x[0] < t.shape[0] and 0 <= x[1] < t.shape[1] and t[x] and t[x] != c]
                if by:
                    for x in g:
                        t[x] = max(set(by), key=by.count)


def rectangles(t, under):
    """covers the squares t (a number for each tone, 0 = nothing to see) of one layer with few rectangles. A rectangle may run on below what lies on the layer (under): there
    nobody sees it, and a ring of steps needs one rectangle instead of four"""
    left, got = t > 0, []
    while left.any():
        i, j = np.argwhere(left)[0]
        c = t[i, j]
        free = (left & (t == c)) | under
        best = None
        for first in (0, 1):
            a0, b0, a1, b1 = i, j, i + 1, j + 1
            moved = True
            while moved:
                moved = False
                for side in ((0, 1, 2, 3), (2, 3, 0, 1))[first]:
                    while True:
                        if side == 0 and b1 < t.shape[1] and free[a0:a1, b1].all():
                            b1 += 1
                        elif side == 1 and b0 > 0 and free[a0:a1, b0 - 1].all():
                            b0 -= 1
                        elif side == 2 and a1 < t.shape[0] and free[a1, b0:b1].all():
                            a1 += 1
                        elif side == 3 and a0 > 0 and free[a0 - 1, b0:b1].all():
                            a0 -= 1
                        else:
                            break
                        moved = True
            m = left[a0:a1, b0:b1].sum()
            if best is None or m > best[0]:
                best = m, a0, b0, a1, b1
        _, a0, b0, a1, b1 = best
        x, y = np.nonzero(left[a0:a1, b0:b1])               # no further than something is seen
        a0, a1, b0, b1 = a0 + x.min(), a0 + x.max() + 1, b0 + y.min(), b0 + y.max() + 1
        left[a0:a1, b0:b1] = False
        got.append((a0, b0, a1, b1, c))
    return got


# ------------------------------------------------------------------------------------------------ the kit of version B, listened to

SOFT = ("lock", "strands", "vane", "spike", "skin", "horn", "web", "hair", "coat", "shingle", "talon", "feather")
STEP = [.2]                 # the step of the body
HOW = {}
FINE_FACE = dict(tidy=0, slab=2)                            # a narrow snout, a brow that carries something: the calm of the heads would eat it
OWN = dict(WishingStarfish=dict(great=1), BubblePuffer=dict(lean=2, patch=60), CraterGolem=dict(patch=70), AngelCapybara=dict(light=1.22), CometTadpole=dict(lean=2), LoomSpider=dict(needles=1), HoverBot=dict(fierce=1, visor=1, eye=1.15), VortexOctopus=dict(fierce=1, eye=1.7), SpiralNautilus=dict(fierce=1, eye=1.7), GoldenRobin=dict(fierce=1, eye=1.15), SapdropGecko=dict(fierce=1, eye=1.15),
           RainbowPegasus=dict(fierce=1, eye=1.15), KaleidoChameleon=dict(fierce=1, eye=1.25), UmbraRaven=dict(eye=1.4), HalcyonKingfisher=dict(eye=1.35), NectarHummingbird=dict(eye=1.4), AriesRam=dict(eye=1.25), AlienJelly=dict(eye=1.25), SlumberKoala=dict(bowls=1), ParadoxPtero=FINE_FACE)        # what single creatures need otherwise
for _n in ("CloudPuppy PolarisBear SlumberKoala StarHamster PlanetOtter EarthdiverBeaver DewdropCapybara AngelCapybara GumdropFrog SabreCub SnowLeopard AstroCat BlazePanda NeonAxolotl "
           "SirenManatee GravitonHippo MoonRabbit").split():      # round heads by nature: drawn in more than the others
    OWN[_n] = dict(OWN.get(_n, {}), slim=1.25)
# the owner, 29 December: "Make some of the pets, such as the capybara which are considered not household but friendly / cute ones have a less menacing structure". gently() says what that changes
GENTLE = ("AngelCapybara DewdropCapybara PlanetOtter SlumberKoala BlazePanda BlossomSloth SirenManatee OracleDolphin SnowPenguin EarthdiverBeaver TidepoolPlatypus StarhopKangaroo RunetailSquirrel "
          "StaticHedgehog RadiantLlama NeonAxolotl RingletSeal ZenithGiraffe").split()
for _n in GENTLE:
    OWN[_n] = {**dict(gentle=1, eye=1.15, slim=.6, blunt=.86), **{k: v for k, v in OWN.get(_n, {}).items() if k != "slim"}}
for _n in ("AngelCapybara", "DewdropCapybara"):             # "the capybaras core / body is too wide compared to its head"
    OWN[_n].update(slim=.35, wide=.96, blunt=.80)
# the second look at all of them, 29 December (qa/store_pictures/pet_check): what the steps broke into strips and crumbs keeps the clear cut forms of version B; heads stay in steps where they read
BUT_HEAD = "(?!Head|Jaw|Snout)"
for _n, _k in dict(SunScarab=dict(smooth="Head|Jaw"), WishingStarfish=dict(smooth=".", wide=1), HarlequinShrimp=dict(smooth=".|Ear", wide=1), DawnFalcon=dict(smooth="Head|Wing|Body"), SpiralNautilus=dict(smooth=".", wide=1),
                   LanceSwordfish=dict(smooth=".", wide=1), DaybreakSunfish=dict(smooth=".", wide=1), CrystalWhale=dict(smooth=".", wide=1), BubblePuffer=dict(smooth=".", wide=1), AriesRam=dict(slim=0),
                   SpectrumGlider=dict(smooth=BUT_HEAD), CraterGolem=dict(smooth=".", wide=1), HoverBot=dict(smooth=".", wide=1), MeteorManta=dict(smooth=".", wide=1), OracleDolphin=dict(smooth=".", wide=1), DustArmadillo=dict(smooth="Body|Tail"),
                   CometTadpole=dict(smooth=".", wide=1), CloverLadybug=dict(smooth=".", wide=1)).items():
    OWN[_n] = {**OWN.get(_n, {}), "crisp": 1, **_k}
for _n in ("CloudSlime CoilSnail OrbitDrone MechaDog AlienJelly GalaxyShark CyberAlien IcefallKoi SaucerSquid LureAngler VortexOctopus PiscesTwins NovaCaterpillar BlizzardTitan SunrayLionfish PendulumAnkylo "
           "TwinkleSeahorse RelicPlesio LavaTortoise SeleneSwan LanternFirefly LeafsailAnt SingularitySerpent GravitonHippo TeslaEel StarclawCrab CapricornSeagoat WindBunny QuasarPangolin LoomSpider").split():
    OWN[_n] = {**OWN.get(_n, {}), "smooth": ".", "wide": 1}
OWN["BalloonPiglet"] = dict(OWN.get("BalloonPiglet", {}), smooth="Balloon")
OWN["BlizzardTitan"]["eye"] = 1.25
for _n, _k in dict(SirenManatee=".", SnowPenguin=".", RingletSeal=".", EarthdiverBeaver="Body", StaticHedgehog="Body", TidepoolPlatypus="Body", PlanetOtter="Body", AngelCapybara="Body", DewdropCapybara="Body").items():
    OWN[_n] = {"wide": 1, **OWN.get(_n, {}), "smooth": _k}
EYES = []                   # the places of the eyes, as eye_blocks was asked for them
FINE = (("Head", .42), ("Jaw", .42), ("Snout", .42), ("Shin", .74), ("Leg", .80), ("Arm", .80), ("Fore", .74), ("Hand", .6), ("Neck", .85), ("Ear", .46), ("Tail", .7), ("Wing", .6), ("Talon", .5), ("Foot", .6), ("Fist", .5), ("Palm", .5), ("Finger", .4), ("Claw", .5))
# helpers of the kits that make beaks, horns, thorns, hair, fire: what comes out of them is never cut into steps
SMOOTH = dict(_birds="bill streamer plume dish", _raptors="beak dish spike plume hackle bolt", _heavy="beak horn spine crystal blade fringe pelt", _hoofs="branch ringhorn lance flame mane brush",
              _armoured="thorn prong", _scaled="horn blade scute scale scales", _swimmers="spike spark", _brutes="fang claw tuft pelt", _hunters="crystal shard bolt")
LIMB = ("Leg", "Shin", "Arm", "Fore", "Thigh")
WIDER = 1.15                # so much broader than in version B are trunk, neck and limbs
STOUT = [WIDER]             # 1 for an animal in a coat of long hair: its locks were laid on the slim body and would sink into a broader one
_form, _tube, _add, _covered, _edges, _ring = (getattr(K.Clay, n) for n in ("form", "tube", "add", "covered", "edges", "ring"))
_fin = None                 # the fin of the swimmers' file, once it is loaded


def step_of(part):
    return STEP[0] * next((k for n, k in FINE if part.startswith(n)), 1.0)


def softly(clay, name, was, *a, **k):
    """runs a helper; what it makes stays smooth and knows the name of the outermost helper that made it"""
    clay.__dict__["deep"] = clay.__dict__.get("deep", 0) + 1
    if clay.deep == 1:
        clay.__dict__["maker"] = name
    try:
        return was(*a, **k)
    finally:
        clay.deep -= 1


def soft(name):
    was = getattr(K.Clay, name)

    def call(self, *a, **k):
        if name in ("strands", "shingle") and isinstance(a[0], str) and a[0].startswith(("Body", "Neck")):      # hair that grows round the trunk: part, middle, half width, half height
            a = (a[0], a[1], a[2] * STOUT[0], a[3] * (1 + (STOUT[0] - 1) * .45), *a[4:])
        return softly(self, name, was, self, *a, **k)
    return call


def smooth_(was):
    """what a helper of the kits makes in here stays smooth"""
    def call(first, *a, **k):
        clay = first
        while hasattr(clay, "clay"):
            clay = clay.clay
        if not isinstance(clay, K.Clay):
            return was(first, *a, **k)
        return softly(clay, was.__name__, was, first, *a, **k)
    return call


def tube(self, part, line, sizes, up, tones, cut=.32, twin=False, n=8):
    if n == 8 and not self.__dict__.get("deep", 0) and part.startswith((*LIMB, "Neck", "Body")) and max(min(q) for q in sizes) > .16:
        sizes = [(a * STOUT[0], b * STOUT[0]) for a, b in sizes]
        if part.startswith("Body"):                         # what lies on the side of the trunk moves out with it
            line = [A(q, float) * (STOUT[0], 1, 1) for q in line]
    self.__dict__["now"] = dict(line=[A(q, float) for q in line], sizes=list(sizes), up=A(up, float), n=n)
    try:
        return _tube(self, part, line, sizes, up, tones, cut, twin, n)
    finally:
        self.now = None


def ring(self, part, c, rx, rz, *a, **k):
    k_ = (STOUT[0], 1 + (STOUT[0] - 1) * .45) if part.startswith(("Body", "Belly", "Chest", "Neck")) else (1, 1)
    return _ring(self, part, c, rx * k_[0], rz * k_[1], *a, **k)


def fin(clay, *a, **k):
    n = len(clay.forms)
    got = _fin(clay, *a, **k)
    for i, m in enumerate(clay.forms[n:]):
        if not m["part"].endswith("Glow") and not m.get("tube"):
            m["fin"] = True
    return got


def form(self, part, rings, tones, twin=False, solid=True, k=0):
    was = len(self.forms)
    _form(self, part, rings, tones, twin, solid, k)
    for i, m in enumerate(self.forms[was:]):
        m["soft"], m["home"] = self.__dict__.get("deep", 0) > 0, self
        m["maker"] = self.maker if m["soft"] else None
        t = self.__dict__.get("now")
        if t:
            m["tube"] = {**t, "line": [q @ K.FLIP for q in t["line"]], "up": K.FLIP @ t["up"]} if i else t
        m["frame"] = self.__dict__.get("turned")


def frame_form(was):
    def call(self, *a, **k):
        clay = getattr(self.clay, "clay", self.clay)
        clay.__dict__["turned"] = self.R
        try:
            return was(self, *a, **k)
        finally:
            clay.turned = None
    return call


def kind(m):
    """block = it is laid into steps, mark = a stroke painted on the skin, thin = it stays as it is"""
    if "kind" in m:
        return m["kind"]
    part, rings = m["part"], m["rings"]
    smooth = HOW.get("smooth")
    if smooth and (m.get("fin") or re.match(smooth, part)) and (not part.startswith("Ear") or "Ear" in smooth):      # shells, balls, fins, machines: the steps broke their shape
        HOW["smooth"] = None
        was = kind(m)                                       # what stays as it is anyway keeps its soft light
        HOW["smooth"] = smooth
        if was == "block" or HOW.get("crisp") and not m.get("soft"):
            m["kind"], m["facet"], was = "thin", True, "thin"
        return was
    if part.startswith(("Tusk", "Horn", "Antler", "Spear", "Spike", "Crest", "Crown", "Halo", "Claw", "Beak", "Mandible", "Star", "Whisker")):
        return "thin"
    if part.startswith("Shin") and HOW.get("needles"):      # legs that end in a point as thin as a needle: the grid would eat it and the animal would hover
        return "thin"
    if part.startswith("Ear") and (m.get("soft") and not m.get("free") or HOW.get("bowls")):                        # bowls: round ears that would become barrels
        return "thin"
    if m.get("soft") or not m["solid"] or re.search(r"(Glow|Face)\d*$", part):
        return "thin"
    size = A([sorted(np.ptp((r - r.mean(0)) @ np.linalg.svd(r - r.mean(0))[2].T, 0))[-2:] for r in rings])          # how thick and how wide it is at each ring
    long = sum(np.linalg.norm(b.mean(0) - a.mean(0)) for a, b in zip(rings, rings[1:]))
    big, h = size[:, 0].max(), STEP[0] * (.42 if part.startswith((*LIMB, "Ear")) else .95 if part.startswith(("Talon", "Fist", "Hand", "Finger", "Claw", "Palm")) else .60 if part.startswith(("Head", "Jaw", "Snout", "Body")) else 1.0)
    if part.startswith(("Tail", "Coil", "Hood", "Tentacle")) and not m.get("fin"):              # a tail, a tentacle, the body of a snake: one smooth taper
        m["kind"] = "thin"
        return "thin"
    if m.get("fin") or part.startswith("Ear") and big > .12 and len(rings[0]) > 4:
        m["thick"], m["kind"] = big, "block"
        return "block"
    ends = sorted((size[0, 1], size[-1, 1]))
    point = ends[0] < .34 * size[:, 1].max() and ends[1] > .55 * size[:, 1].max() and long > .8 * size[:, 1].max()       # a horn, a splinter, a claw
    m["thick"] = big
    if part.startswith("Head") and m.get("tube") and point and len(rings) > 4:                                      # a beak drawn as one long tube
        m["kind"] = "thin"
        return "thin"
    if part.startswith("Ear") and not m.get("tube") and not any(o["part"] == part and o.get("kind") == "block" for o in m["home"].forms):
        m["kind"] = "block"                                 # the first piece of a flat ear is the ear
        return "block"
    if part.startswith("Ear"):                              # the hollow of an ear is cut into it by grids()
        m["kind"] = "gone"
        return "gone"
    made = m.get("frame") is not None and not m.get("tube")                                                         # a skull, a cheek, a jaw: laid in steps however narrow its nose
    face = [np.vstack(o["rings"]) for o in m["home"].forms if o["part"] == part and o.get("frame") is not None and not o.get("tube")] if "home" in m else []
    on_face = bool(face) and ((np.vstack(rings) > np.vstack(face).min(0) - STEP[0]) & (np.vstack(rings) < np.vstack(face).max(0) + STEP[0])).all()
    if part.startswith("Head") and m.get("tube") and m["tube"]["n"] == 8 and not point and big > .9 * STEP[0] and on_face:       # a brow: plates that rise with it
        m["kind"] = "block"
        return "block"
    m["kind"] = "thin" if big < 2.4 * h or point and len(rings) < 9 and big < 6 * h and not made else "block"
    return m["kind"]


def stretches(m):
    """a form that bends is cut at its bends: every stretch of it lies in its own direction -> [(rings, frame)]"""
    rings, c = m["rings"], [r.mean(0) for r in m["rings"]]
    ways = [unit(b - a) if np.linalg.norm(b - a) > 1e-6 else None for a, b in zip(c, c[1:])]
    runs, i = [], 0
    while i < len(ways):
        j, d = i + 1, c[i + 1] - c[i]
        while j < len(ways) and (ways[j] is None or np.linalg.norm(c[j + 1] - c[j]) < .25 * np.linalg.norm(d) or unit(d) @ ways[j] > math.cos(math.radians(26))):
            d = d + (c[j + 1] - c[j])
            j += 1
        runs.append((i, j))
        i = j
    out = []
    for i, j in runs:
        d = unit(c[j] - c[i]) if np.linalg.norm(c[j] - c[i]) > 1e-6 else A((0, 1.0, 0))
        if m.get("frame") is not None and m["part"].startswith(("Head", "Jaw", "Snout")):
            R = m["frame"]
        else:
            t = m.get("tube")
            x = np.cross(d, t["up"]) if t is not None and np.linalg.norm(np.cross(d, t["up"])) > .2 else A((1.0, 0, 0)) - d * d[0]
            x = unit(x - d * (x @ d)) if np.linalg.norm(x - d * (x @ d)) > .1 else unit(np.cross(d, (0, 0, 1.0)))
            R = np.stack([x, d, np.cross(x, d)], 1)
            if R[0, 0] < 0:                                 # the same handedness on both sides
                R = R * (-1, 1, -1)
        out.append((rings[i:j + 1], R))
    return out


def frame_of_plate(rings, up=None):
    """the frame of a flat thing: x and y lie in it, z stands on it"""
    p, c = np.vstack(rings), [r.mean(0) for r in rings]
    long, _, n = np.linalg.svd(p - p.mean(0), full_matrices=False)[2]
    d = c[-1] - c[0]
    d = d - n * (d @ n)
    d = unit(d) if np.linalg.norm(d) > .3 * np.ptp((p - p.mean(0)) @ long) else long        # its rings may lie on one another instead of behind one another
    return np.stack([np.cross(d, n), d, n], 1)


def fit(run, R):
    """a turned box round a stretch: how wide and high it is along it, measured in the frame R. Where no box fits, the piece is cut as it is"""
    rings, o = run["rings"], run["o"]
    q = [(g - o) @ R for g in rings]
    long = q[-1][:, 1].mean() - q[0][:, 1].mean()
    if long < 0:
        q, long = q[::-1], -long
    rows = [[g[:, 1].mean(), g[:, 0].min(), g[:, 0].max(), g[:, 2].min(), g[:, 2].max()] for g in q]
    rows = [g for i, g in enumerate(rows) if not i or g[0] > max(w[0] for w in rows[:i]) + 1e-4]
    fill = [abs(sum(g[i - 1][0] * g[i][2] - g[i][0] * g[i - 1][2] for i in range(len(g)))) / 2 / max(np.ptp(g[:, 0]) * np.ptp(g[:, 2]), 1e-9) for g in q]
    if len(rows) < 2 or np.median(fill) < .60 or max(np.ptp(g[:, 1]) for g in q[1:-1] or q) > .8 * long + .3 * max(np.ptp(q[0][:, 0]), 1e-6):
        run["shape"] = solid_of(rings)
        return False
    rows = A(rows)
    half = np.minimum(rows[:, 2] - rows[:, 1], rows[:, 4] - rows[:, 3]) / 2
    for end in (0, -1):                                     # at a bend both boxes reach over the joint
        if run["bends"][end]:
            e = rows[end].copy()
            e[0] += (-1 if end == 0 else 1) * .55 * half[end]
            rows = np.vstack([e, rows] if end == 0 else [rows, e])
    run.update(rows=rows, R=R, rc=.40 * float(np.median(half)), round=float(np.median(fill)) < .86 and float(np.median([math.sqrt((1 - f) * np.ptp(g[:, 0]) * np.ptp(g[:, 2]) / .858) for f, g in zip(fill, q)])))
    run.pop("shape", None)
    return True


def swell(rows, h, first, last):
    """the ends of a box run off in steps: one long calm face, then `first` and `last` steps at its two ends, more above and at the sides than below"""
    a, z = rows[0, 0], rows[-1, 0]
    new, inner = [], rows
    for n, end, sg in ((first, a, 1), (last, z, -1)):
        if not n:
            continue
        zone = min(n * 1.6 * h, .38 * (z - a))
        for y in np.linspace(0, zone, 2 * n + 1):
            t = 1 - y / zone
            q = A([end + sg * y, *[np.interp(end + sg * y, rows[:, 0], rows[:, i]) for i in (1, 2, 3, 4)]])
            d = min(n * h, .75 * min(q[2] - q[1], q[4] - q[3]) / 2) * t ** 1.5
            new.append(q + (0, .8 * d, -.8 * d, .45 * d, -d))
        inner = inner[(inner[:, 0] - end) * sg > zone]
    out = np.vstack([inner, *new]) if new else rows
    return out[np.argsort(out[:, 0])]


def relief(q_runs, part, level, h):
    """trunk: steps at the rump and where the neck begins, the plates of shoulder and hip one step proud of the flank. Leg: steps at its upper end, its muscle a plate one step proud"""
    big = q_runs[0]
    if "rows" not in big:
        return
    limb_ = part.startswith(("Leg", "Arm", "Thigh"))
    if not limb_ and not part.startswith(("Body", "Belly", "Chest")):
        return
    side = -1 if limb_ and big["c"][0] < 0 else 1
    for r in q_runs[1:]:
        if "rows" not in r or r["m"].get("eye") or abs(r["R"][:, 1] @ big["R"][:, 1]) < .9:
            continue
        rows, shift = r["rows"], (r["o"] - big["o"]) @ big["R"]
        flip = np.sign(shift[0]) if not limb_ else np.sign((big["R"][:, 0] * side)[0]) or 1
        if not limb_ and abs(shift[0]) < .35 * big["rows"][:, 2].max():
            continue                                        # a hump, a ridge: not a plate on the side
        y = rows[:, 0] + shift[1]
        wall = np.interp(y, big["rows"][:, 0], big["rows"][:, 2 if flip > 0 else 1]) - shift[0]
        rows[:, 2 if flip > 0 else 1] = wall + flip * 1.1 * h
        inner = 1 if flip > 0 else 2
        rows[:, inner] = np.where((wall - rows[:, inner]) * flip > h, rows[:, inner], wall - flip * 1.5 * h)
        r["rows"], r["rc"] = swell(rows, h, 3, 3), 1.8 * h
    if limb_:
        big["rows"] = swell(big["rows"], h, 0 if big["bends"][0] else 5, 0)
    else:
        big["rows"], big["rc"] = swell(big["rows"], h, 5, 7), max(big["rc"], 3.4 * h)


def runs_of(self, part):
    """the few turned boxes that fit the pieces of a part: every straight stretch of a tube, a skull, a trunk is one box whose width and height change along it"""
    out = []
    for m in [m for m in self.forms if m["part"] == part and kind(m) == "block"]:
        if m.get("fin") or part.startswith("Ear") and not m.get("tube"):
            m["fin"], R = True, frame_of_plate(m["rings"])
            out.append(dict(m=m, plate=solid_of(m["rings"]), pts=np.vstack(m["rings"]), R=R, c=np.vstack(m["rings"]).mean(0)))
            continue
        parts = stretches(m)
        for k, (rings, R) in enumerate(parts):
            pts = np.vstack(rings)
            run = dict(m=m, R=R, o=pts.mean(0), c=pts.mean(0), pts=pts, rings=rings, bends=(k > 0, k < len(parts) - 1))
            fit(run, R)
            out.append(run)
    for r in out:
        r["size"] = float(np.prod(np.ptp((r["pts"] - r["c"]) @ r["R"], 0)))
    return sorted(out, key=lambda r: -r["size"])


def grids(self, part):
    """the grids of a part, made from the pieces that it has so far: head and trunk are cut on one grid, a limb on one for each stretch in its own direction"""
    self.melt()
    mine = [m for m in self.forms if m["part"] == part and kind(m) == "block"]
    key = (part, len(mine))
    store = self.__dict__.setdefault("grids_", {})
    if part in self.__dict__.get("blocks", {}):             # things(): the body is somebody else's
        return store.setdefault(part, [Held(q) for q in self.blocks[part]])
    if key in store:
        return store[key]
    groups = []
    head, limb_ = part.startswith(("Head", "Jaw", "Snout")), part.startswith(LIMB)
    one = head or part.startswith(("Body", "Belly", "Chest", "Ear"))
    for r in runs_of(self, part):
        best = None
        for g in groups if not r["m"].get("fin") else ():   # a fin is cut in its own plane, never with the trunk
            if g["runs"][0]["m"].get("fin"):
                continue
            turn_ = math.degrees(math.acos(min(1, np.sort(np.abs(g["R"].T @ r["R"]).max(0))[0])))
            near = (r["pts"].min(0) < g["hi"]).all() and (r["pts"].max(0) > g["lo"]).all()
            same = abs(g["R"][:, 1] @ r["R"][:, 1]) > .8    # toes that stand forward from a shin, horns that stand off a head: grids of their own, or the calm of the large one eats them
            home = ((r["pts"] > g["low"] - 2 * STEP[0]) & (r["pts"] < g["top"] + 2 * STEP[0])).all(1).mean() > .7
            if near and same and (turn_ < 13 or r["size"] < (.30 if limb_ else .22) * g["size"]) or one and home and (r["size"] < .5 * g["size"] or turn_ < 40):
                best = g if best is None or g["size"] > best["size"] else best
        if best is None:
            best = dict(R=r["R"], runs=[], size=r["size"], lo=r["pts"].min(0), hi=r["pts"].max(0), low=r["pts"].min(0), top=r["pts"].max(0))
            groups.append(best)
        best["runs"].append(r)
        best["lo"], best["hi"] = np.minimum(best["lo"], r["pts"].min(0)), np.maximum(best["hi"], r["pts"].max(0))
    seen_ = self.__dict__.setdefault("seen_", {})
    own_ = seen_.setdefault(part, len(seen_))
    h, out = step_of(part) * (1 + .013 * (own_ % 6)), []    # no two parts have their layers in one plane: there the faces would flicker in the game
    for g in groups:
        R, big = g["R"], g["runs"][0]
        o = big["c"].copy()
        if abs(R[0, 0]) > .999 and abs(big["c"][0]) < .05:  # it stands in the middle of the animal: a border of its grid too
            R = np.stack([(1.0, 0, 0), unit(R[:, 1] * (0, 1, 1)), unit(R[:, 2] * (0, 1, 1))], 1)
            if not head and np.abs(R[1]).max() > .82:       # a body that leans a little keeps level layers
                R = np.eye(3)
            o[0] = 0
        fin, thin = big["m"].get("fin"), big["m"]["thick"]
        o = o + R[:, 1] * h * .11 * (own_ % 5) + R[:, 2] * h * .13 * (own_ % 4)
        if fin:
            o = o + R[:, 2] * thin / 2
        way = int(np.argmax(np.abs(R.T @ big["R"][:, 1])))
        level = R if way == 1 else np.stack([R[:, (way - 1) % 3], R[:, way], R[:, (way + 1) % 3]], 1)              # the same axes, y along the limb
        if STOUT[0] == 1 and part.startswith(("Body", "Leg", "Shin")):
            for r in g["runs"]:
                r["inset"] = min(.55 * h, .09 * r["m"]["thick"])
        for r in g["runs"]:                                 # what leans only a little is measured along the axes of the grid: its sides stay flat, there are no slanting ones to crumble
            if "rows" in r and abs(r["R"][:, 1] @ level[:, 1]) > .74:
                fit(r, level * (1, 1, np.sign(np.linalg.det(level)) or 1))
        fine = min(h, thin / (2.2 if fin else 3.4), max(.45 * h, min(r["m"]["thick"] for r in g["runs"]) / 2.4) if limb_ else h)       # toes decide how fine a foot is cut
        relief(g["runs"], part, level, fine)
        q = Grid(g["runs"], R, o, fine, 1 if fin or thin < 3 * h else 12 if head else 5, way, int(HOW.get("slab", 4)) if head else 1, HOW.get("calm", 1.0 if head else .7))
        if head and not fin and thin >= 3 * h and HOW.get("tidy", 1):              # a face is calm: no ledge and no slit narrower than three cells whichever way one looks, no patch of only a few cells
            for ax in (way + 1, way + 2, way):
                q.solid = tidy(q.solid, ax % 3)
            q.solid = BM.calm(q.solid, int(HOW.get("patch", 24)), 3, True)
            q.same()
        for e in eyes_of(part):                             # nothing stands before a drawn eye, and nothing opens behind it
            i = np.argwhere(np.ones(q.solid.shape, bool))
            v = ((q.lo + (i + .5) * q.h) @ R.T + o - e["o"]) @ e["R"] / e["k"]
            wide = (np.abs(v[:, 0]) < .33) & (v[:, 2] > -.21) & (v[:, 2] < .21)
            q.solid[tuple(i[wide & (v[:, 1] < EYE_Y + .8 * q.h / e["k"]) & (v[:, 1] > -.6)].T)] = False
            q.solid[tuple(i[(np.abs(v[:, 0]) < .36) & (v[:, 2] >= .21) & (v[:, 2] < .42) & (v[:, 1] < EYE_Y + .5 * (v[:, 2] - .21)) & (v[:, 1] > -.6)].T)] = False        # no forehead before the brow
            if any(run["m"].get("eye") for run in g["runs"]):
                q.solid[tuple(i[wide & (v[:, 1] >= EYE_Y + .8 * q.h / e["k"]) & (v[:, 1] < .30)].T)] = True
            if HOW.get("pit", 1) and any(run["m"].get("eye") for g_ in groups for run in g_["runs"]):       # every layer of this head opens there
                socket(q, e, i, v, any(run["m"].get("eye") for run in g["runs"]))
        if head and any(run["m"].get("eye") for run in g["runs"]) and not re.match(HOW.get("smooth", "-"), "Head"):
            for e in eyes_of(part):
                features(q, e)
        if part.startswith("Ear") and q.solid.any():
            hollow(self, part, q, big)
            if getattr(q, "inner", None):
                tufts(self, part, q)
        if q.solid.any():
            out.append(q)
    store[key] = out
    return out


def emboss(q, mid, half, way, layers, tone=None, flat_=False):
    """lays a plate on the skin: every column of cells inside the window (middle, half sizes, both in the creature) grows by `layers` cells towards `way`. flat_ = the plate has one even
    face, `layers` above the middle of the skin under it: on a slope the steps under it do not come through"""
    a = int(np.argmax(np.abs(q.R.T @ way)))
    sg = np.sign((q.R.T @ way)[a])
    u, w = [i for i in range(3) if i != a]
    s, own = (np.moveaxis(m, (a, u, w), (0, 1, 2)) for m in (q.solid, q.own))
    s, own = (s, own) if sg > 0 else (s[::-1], own[::-1])
    c, r = (q.R.T @ (mid - q.o) - q.lo) / q.h - .5, np.maximum(np.abs(q.R.T) @ half / q.h, .5)
    top = {}
    for i in range(max(0, int(np.ceil(c[u] - r[u]))), min(s.shape[1] - 1, int(np.floor(c[u] + r[u]))) + 1):
        for j in range(max(0, int(np.ceil(c[w] - r[w]))), min(s.shape[2] - 1, int(np.floor(c[w] + r[w]))) + 1):
            k = np.flatnonzero(s[:, i, j])
            if len(k):
                top[i, j] = int(k[-1])
    if not top:
        return
    level = int(np.median(list(top.values()))) + layers
    for (i, j), k in top.items():
        if flat_ and abs(k - level) > 9:                    # the skin falls away here: the plate ends
            continue
        z = slice(k + 1, min((level if flat_ else k + layers) + 1, s.shape[0] - 1))
        if flat_ and k > level:
            s[level + 1:k + 1, i, j] = False
        s[z, i, j] = True
        own[z if tone is None else slice(max(0, k - 1), z.stop), i, j] = own[k, i, j] if tone is None else tone


def features(q, e):
    """what makes a skull out of a box (docs/VOXEL_LOOK.md, 17): a stair of small plates from the back of the eye down to
    the jaw, two short bars on the cheek"""
    k, side = e["k"], np.sign(e["o"][0]) or 1
    out, front, up = q.R[:, 0] * np.sign(q.R[0, 0] * side), q.R[:, 1] * -np.sign(q.R[1, 1]), q.R[:, 2] * np.sign(q.R[2, 2])
    at = lambda x, y, z: e["o"] + (out * x - front * y + up * z) * k                                           # noqa: E731
    size = lambda x, y, z: np.abs(q.R) @ A((x, y, z)) * k                                                      # noqa: E731
    for i in range(4):                                      # the stair from the eye to the jaw
        emboss(q, at(0, .38 + .085 * i, -.02 - .19 * i), size(.6, .055, .115), out, 2 if i % 2 else 1, flat_=True)
    for i in range(3):                                      # upright bars before it
        emboss(q, at(0, .16 + .11 * i, -.34 - .05 * i), size(.6, .035, .13), out, 1, flat_=True)


def tufts(clay, part, q):
    """hair inside an ear goes, the flat inside is drawn; what reaches out of the ear stays"""
    lo, hi = q.lo, q.lo + A(q.solid.shape) * q.h
    for m in clay.forms:
        if m["part"] == part and m.get("soft"):
            v = (np.vstack(m["rings"]) - q.o) @ q.R
            if ((v > lo + q.h) & (v < hi - q.h)).all(1).mean() > .75:
                m["kind"] = "gone"


def hollow(clay, part, q, run):
    """an ear is an arch of steps, one cell wide, round a flat inside that lies one cell deeper"""
    t = run["m"].get("tube")
    laid = [np.vstack(m["rings"]).mean(0) for m in clay.forms if m["part"] == part and kind(m) == "gone"]                      # the kit had laid the hollow on the open side
    up = q.R[:, 2] @ (np.mean(laid, 0) - np.vstack(run["m"]["rings"]).mean(0)) if laid else q.R[:, 2] @ t["up"] if t else -q.R[1, 2]
    i = np.nonzero(q.solid.any(2))
    x0, x1, y1, tip = i[0].min(), i[0].max(), i[1].max(), run["rows"][-1] if "rows" in run else None
    if tip is not None and tip[2] - tip[1] > .24 * (run["rows"][:, 2] - run["rows"][:, 1]).max():                  # a blunt ear gets a round top
        c, rad = (x0 + x1) / 2, (x1 - x0 + 1) / 2
        gx, gy = np.meshgrid(np.arange(q.solid.shape[0]), np.arange(q.solid.shape[1]), indexing="ij")
        q.solid &= ~((gy > y1 - rad) & (np.hypot(gx - c, gy - (y1 - rad)) > rad + .1))[:, :, None]
    i = np.flatnonzero(q.solid.any((0, 1)))
    q.solid[:, :, i[0]:i[-1] + 1] = q.solid.any(2)[:, :, None]         # as thick at its rim as in its middle
    s = np.moveaxis(q.solid, 2, 0)
    s = s if up > 0 else s[::-1]                            # the last layer is the open side
    flat = s.any(0)
    p = np.pad(flat, 1)
    ways = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    inner = np.all([np.roll(p, d, (0, 1)) for d in ways], 0)[1:-1, 1:-1]
    if min(np.ptp(np.nonzero(flat)[0]), np.ptp(np.nonzero(flat)[1])) > 8:
        p = np.pad(inner, 1)
        inner = np.all([np.roll(p, d, (0, 1)) for d in ways], 0)[1:-1, 1:-1]
    if inner.sum() < 4 or s.any((1, 2)).sum() < 2:
        return
    top = np.where(flat, len(s) - 1 - np.argmax(s[::-1], 0), -1)
    for i, j in np.argwhere(inner):
        s[top[i, j], i, j] = False
    q.inner = inner, (1 if up > 0 else -1)


def covered(self, pts, part, but=None):
    """as the kit's own: which places lie inside the part. Here the steps count, so that things rest on them"""
    if but is not None:
        return _covered(self, pts, part, but)
    got = np.zeros(len(pts), bool)
    for g in grids(self, part):
        got |= g.full(pts)
    old = self.forms
    self.forms = [m for m in old if m["part"] == part and kind(m) != "block"]
    try:
        return got | _covered(self, pts, part)
    finally:
        self.forms = old


def edges(self, part, y0, y1):
    if STOUT[0] == 1:                                       # a cloth lies on the coat of hair, not on the box under it
        return _edges(self, part, y0, y1)
    got = []
    for g in grids(self, part):
        q = g.corners()
        q = q[(q[:, 1] > y0 - g.h) & (q[:, 1] < y1 + g.h)]
        got += [(a, c) for a, c in np.unique(np.round(q[:, [0, 2]], 3), axis=0)]
    old = self.forms
    self.forms = [m for m in old if kind(m) != "block"]
    try:
        return got + _edges(self, part, y0, y1)
    finally:
        self.forms = old


def paw(self, part, x, y, xs, w, sole, claw, web=None, wide=.41, long=1.0, high=1.0, hook=1.0, **k):
    """a paw of clear boxes: sole, a step on the back of the hand, four separate toes with a step each, round dark claws that bend to the ground"""
    h = STEP[0] * .5
    xs, w = [t * .80 for t in xs], w * .80                 # tight feet: the toes stand close together
    half = max(abs(t) for t in xs) + w * 1.04
    back, front, z = y + .36 * long + .14, y - .30 * long - .44, .46 * high
    knuckle = front + .42 * (back - front)
    box = lambda x0, x1, y0, y1, z0, z1: _add(self, part, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), tone=sole, bev=0, **k)      # noqa: E731
    box(x - half + .02, x + half - .02, knuckle, back, 0, z)
    box(x - half + h, x + half - h, knuckle + h * .4, back - h, z - .02, z + h * .9)
    for i, t in enumerate(sorted(xs)):
        a = (max(xs) + min(xs)) / 2
        q = (t - a) / max(half - w, 1e-6)
        tip = front + h * 1.1 * q * q
        box(x + t - w * .95, x + t + w * .95, tip, knuckle + h, 0, z * .94)
        box(x + t - w * .95 + h * .35, x + t + w * .95 - h * .35, tip + h * .8, knuckle + h * .8, z * .9, z * .94 + h * .75)
        if HOW.get("gentle"):                               # a short blunt nail
            _add(self, part, (x + t, tip - .02, z * .27), (w * .55, .07, z * .25), tone=claw, bev=0, **k)
            continue
        for flip in (False, True) if k.get("twin") else (False,):
            root, end = A((x + t, tip + w * .15, z * .66)), A((x + t, tip - (.07 + .06 * hook), .02))
            q_ = V_.drop(root, end, w * .70, w * .60, (0, -1, .35), A(claw[2], float) * .72, bend=.34, m=5, n=8, light=1.35)
            q_["V"] = np.maximum(q_["V"], (-1e9, -1e9, .004))        # it bends to the ground, not into it
            self.__dict__.setdefault("claws", []).append((K.other(part), V_.mirror(q_)) if flip else (part, q_))


def eye_blocks(e, coat, brow, lid, dark, fall=5, slant=0, s=1.0, almond=True):
    """the kit cuts an almond window into a closed frame; here only the bulk of that frame stays, and the eye is drawn on its front"""
    s *= HOW.get("eye", 1)                                  # how much larger than the kit had them
    if HOW.get("fierce"):
        slant, fall = min(slant, -14), min(fall, -16)
    if HOW.get("gentle"):                                   # a round eye, a thin brow that falls to the outside
        slant, fall = 0, 9
    EYES.append(dict(e=e, coat=coat, brow=brow, lid=lid, dark=dark, fall=fall, slant=slant, s=s))
    w_ = .72 if HOW.get("gentle") and re.match(HOW.get("smooth", "-"), "Head") else 1                              # a round eye on a smooth head needs no such broad frame: it looked like goggles
    ring = lambda y, x0, x1, z0, z1, c: [e.at(A((x * w_, y, z * w_)) * s) for x, z in ((x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c), (x0 + c, z0), (x1 - c, z0))]      # noqa: E731
    n = len(EYES_OF(e.clay).forms)
    if brow:
        for x, z, w in ((.03, .275, .38), (.06, .345, .32)):
            e.add(A((x * w_, -.03 + .5 * (z - .275), z * w_ ** .5)) * s, A((w * w_, .11, .040 * w_)) * s, (0, fall, 0), brow, bev=0)
    e.clay.form(e.part, [ring(.72, -.58, .34, -.52, .46, .12), ring(.16, -.52, .48, -.47, .42, .11), ring(.0, -.46, .46, -.41, .37, .10), ring(EYE_Y, -.40, .40, -.32, .30, .08)], coat, twin=True)
    for m in EYES_OF(e.clay).forms[n:]:
        m["kind"], m["thick"], m["eye"] = "block", .5 * s, True


EYE_Y = -.05                # where the drawn eye stands in the frame of eye_blocks (its front looks along -y)
EYES_OF = lambda clay: getattr(clay, "clay", clay)                                                             # noqa: E731
# a drawn eye, from the nose to the temple: K = outline, D = iris in the shade of the lid, I = iris, P = pupil, W = light
# the measures: docs/VOXEL_LOOK.md, 20 to 23; the fierce one is the eye of CosmicLion.py
FIERCE = ("..........KKKK", "......KKKKKIIK", "..KKKKIIIIIIKK", "KKIWWPIIIIIIK.", "KIIWPPIIIIDKK.", "KIDPPPIDDDDK..", "KDDDPPDDDKKK..", "KKKKKKKKKK....")
MILD = (".KKKKKKK.", "KKIIIIIKK", "KIPPPWWIK", "KIPPPWWIK", "KIPPPPPIK", "KIPPPPPIK", "KDDPPPDDK", ".KKKKKKK.")


GREAT = ("....KKKKKK....", "..KKDDDDDDKK..", ".KDDDIPPIDDDK.", ".KDIIIPPIIIDK.", "KDIWWIPPIIIIDK", "KIIWWPPPPIIIIK", "KIIIIPPPPIIIIK", "KIIIIPPPPIWIIK", "KIIIIIPPIIIIIK", ".KIIIIPPIIIIK.", ".KKIIIPPIIIKK.",
         "..KKIIIIIIKK..", "....KKKKKK....")      # one great eye in the middle


def drawing(e):
    """-> the drawn eye that this one gets, how large its pixels are, how high its upper edge lies (in eyes)"""
    rows = GREAT if HOW.get("great") else FIERCE if e["slant"] < -8 else MILD
    return rows, (.60 / 14 if rows is FIERCE else .62 / 14 if rows is GREAT else .40 / 9), (.20 if rows is FIERCE else .28 if rows is GREAT else .18)


def socket(q, e, i, v, own=True):
    """the owner, 28 December: "they have eye socket / divots that the eyes are actually palced in while ours is just placed flately". The skull opens where the eye lies, a fifth of its width deep (as
    measured on the lion of the reference), at least two cells; draw_eyes() lines it. i, v = the cells of the grid, and where they lie before the eye; own = the skull itself, not a plate on it"""
    rows, px, z0 = drawing(e)
    rim, cell = V_.pit(rows)[1], q.h / e["k"]
    deep = max(HOW.get("pit", 1) * .20 * len(rows[0]) * px, 2 * cell)
    x, z = (v[:, 0] - .05) / px + len(rows[0]) / 2, (z0 - v[:, 2]) / px
    d = np.roll(rim, -1, 0) - rim
    far = np.max([(d_[1] * (x - a[0]) - d_[0] * (z - a[1])) / np.hypot(*d_) for a, d_ in zip(rim, d)], 0) * px             # how far outside the edge
    q.solid[tuple(i[(far < .6 * cell) & (v[:, 1] > -.6) & (v[:, 1] < EYE_Y + deep + (.7 * cell if own else .2))].T)] = False
    if own:
        e["src"]["pit"] = deep, cell


def clear(parts, e, rim, at, look, deep):
    """nothing smooth hangs in a hollow or lies over it: rings of light round the older, round eyes"""
    o, x, z = at(0, 0, 0), at(1, 0, 0) - at(0, 0, 0), at(0, 1, 0) - at(0, 0, 0)
    d = np.roll(rim, -1, 0) - rim
    for n, p in parts.items():
        if not p.faces or not n.startswith(e["part"]) or p.kind == "lid":
            continue
        w = A([np.mean([tuple(p.verts[i]) for i in f], 0) for f in p.faces]) - o
        q = np.stack([w @ x / (x @ x), w @ z / (z @ z)], 1)
        far = np.max([(d_[1] * (q[:, 0] - a[0]) - d_[0] * (q[:, 1] - a[1])) / np.hypot(*d_) for a, d_ in zip(rim, d)], 0)
        h = w @ look / e["k"]
        gone = (far < (1.2 if p.kind != "part" else 0)) & (h > -deep - .02) & (h < (.16 if p.kind != "part" else -.01))
        if gone.all():                                      # it was nothing else: a part must keep a surface, so it goes behind the floor
            for i in {i for f in p.faces for i in f}:
                p.verts[i] = Vector(p.verts[i]) - Vector(look * (deep + .20) * e["k"])
            continue
        for k in ("faces", "cols", "uvs"):
            setattr(p, k, [f for f, g in zip(getattr(p, k), gone) if not g])


def eyes_of(part=None):
    """the places of all eyes: middle, frame (x to the temple, y into the head, z up), size"""
    out = []
    for q in EYES:
        e = q["e"]
        for flip in (False, True) if e.twin and not hasattr(e.clay, "clay") else (False,):
            M = K.FLIP if flip else np.eye(3)
            name = K.other(e.part) if flip else e.part
            if part is None or name == part:
                out.append(dict(q, src=q, o=M @ e.o, R=M @ e.R, k=e.k * q["s"], part=name))
    return out


def other_eyes(b, lids):
    """lenses, turrets, one great eye: they get the same drawn eye, before whatever holds them. Its place and its look come from the lid"""
    parts, out = b.pet.parts, []
    for name, mid in lids.items():
        if any(np.linalg.norm(mid - e["o"]) < .6 * e["k"] for e in eyes_of()) or "Eye" + name[3:] not in parts or not parts["Eye" + name[3:]].faces:
            continue
        p = parts[name]
        v, look = A([tuple(q) for q in p.verts]), unit(p.offs[0])
        x = unit(np.cross((0, 0, 1.0), look))
        x = x if (x[1] if abs(x[1]) > .3 else x[0] * mid[0]) > 0 else -x            # to the temple
        z = np.cross(x, -look)
        wide = np.ptp(v @ x)
        near = np.vstack([A([tuple(q.verts[i]) for f in q.faces for i in f]) for n, q in parts.items() if q.kind != "lid" and q.faces and (n == p.parent or n.startswith((p.parent,) if HOW.get("visor") else (p.parent, "Eye" + name[3:])))])
        d = near - mid
        flat_ = d - np.outer(d @ look, look)
        front = max([0.0, *(d @ look)[(np.linalg.norm(flat_, axis=1) < .42 * wide) & (d @ look < .8 * wide)]])
        out.append(dict(o=mid + look * (front + .02), R=np.stack([x, -look, z if z[2] > 0 else -z], 1), k=.52 * wide / .40 * HOW.get("eye", 1), part=p.parent, slant=-14 if HOW.get("fierce") else 0, lid=[A(p.cols[0], float)] * 3, plane=0.0, name=name))
    return out


def buried(parts, places, look, most):
    """how far an eye has to come out so that plates, lenses and brows cover no more than a fifth of it"""
    v, f = [], []
    for n, p in parts.items():
        if p.kind != "lid" and p.faces and not n.startswith(("Eye", "Lid", "Jaw", "Whisker", "Leg", "Arm", "Shin", "Wing")):
            f += [tuple(i + len(v) for i in q) for q in p.faces]
            v += [tuple(q) for q in p.verts]
    if not f:
        return 0.0
    tree, deep = BVHTree.FromPolygons(v, f), []
    for q in places:                                        # from outside towards the eye: the first skin on the way
        hit = tree.ray_cast(Vector(q + look * most), Vector(-look), most)
        deep.append(0.0 if hit[0] is None else most - hit[3])
    far = float(np.quantile(deep, .86))
    return far + .012 if far > .01 else 0.0


def draw_eyes(b):
    if FACES:                                               # they come with the face
        return
    """fills the parts of the eyes: a dark outline that stays, iris, pupil and light that slide with a look, a lid over them"""
    parts = b.pet.parts
    lids = {n: np.mean([tuple(v) for v in p.verts], 0) for n, p in parts.items() if p.kind == "lid" and re.match(r"Lid[LR]\d*$", n) and p.verts}
    for e in eyes_of() + other_eyes(b, lids):
        name = e.get("name") or min(lids, key=lambda n: np.linalg.norm(lids[n] - e["o"]), default=None)
        still = name is None or np.linalg.norm(lids[name] - e["o"]) > max(.6 * e["k"], .5)                     # an eye that has no lid: it is drawn and stays as it is
        name = "Lid?" if still else name
        eye, glow = "Eye" + name[3:], "Eye" + name[3:] + "Glow"
        if still:
            eye = e["part"] + "Face" if e["part"] + "Face" in parts else e["part"]
            glow = e["part"] + "Glow" if e["part"] + "Glow" in parts else eye
            old = min((n for n, p in parts.items() if re.fullmatch(r"Eye[LR]\d*", n) and p.verts), key=lambda n: np.linalg.norm(np.mean([tuple(v) for v in parts[n].verts], 0) - e["o"]), default=None)
            if old and np.linalg.norm(np.mean([tuple(v) for v in parts[old].verts], 0) - e["o"]) < .8 * e["k"]:    # it has the parts of an eye, only no lid: the old ball goes
                eye, glow = old, old + "Glow"
        rows, px, z0 = drawing(e)
        look = -e["R"][:, 1]
        light = A(parts[glow].glow if glow in parts and getattr(parts[glow], "glow", None) is not None else (120, 220, 255), float)
        dark = A((20, 14, 24), float)
        at = lambda x, z, d, e=e: e["o"] + e["R"] @ A(((x - len(rows[0]) / 2) * px + (.05 if "name" not in e else 0), e.get("plane", EYE_Y) - d, (z0 if "name" not in e else len(rows) * px / 2) - z * px)) * e["k"]          # noqa: E731, B023

        out = buried(parts, [at(x + .5, z + .5, .015) for z, row in enumerate(rows) for x, c in enumerate(row) if c != "."], look, .55 * e["k"])
        e["o"] = e["o"] + look * out
        hollow_ = []                                        # its walls, the ring of skin round it, and what closes it behind the ring
        if "pit" in e:
            deep, cell = e["pit"]
            clear(parts, e, V_.pit(rows)[1], at, look, deep)
            skin_ = parts[e["part"]]                        # it has the colour of the coat that it lies in
            v_ = A([tuple(q) for q in skin_.verts])
            tri = [(v_[list(f)], np.reshape(c, (-1, 3)).mean(0)) for f, c in zip(skin_.faces, skin_.cols)]
            tri = [(q.mean(0), c) for q, c in tri if F.normal(q) @ look > .5 and abs((q.mean(0) - e["o"]) @ look) < .35 * e["k"]]
            tree = BVHTree.FromPolygons([tuple(q) for q in v_], [tuple(f) for f in skin_.faces])
            tri = [(q, c) for q, c in tri if tree.ray_cast(Vector(q + look * .01), Vector(look), .8 * e["k"])[0] is None]     # only what one sees: no palate

            def skin(p):
                by = sorted(tri, key=lambda t: np.linalg.norm(t[0] - p))[:7]
                return np.median([c for _, c in by], 0) if by else A(e["lid"][1], float)
            hollow_ = V_.funnel(rows, at, look, deep, 1.35 * cell / px, -(deep + .10) - out / e["k"], -.2 * cell, skin)
            e["plane"] = e.get("plane", EYE_Y) + deep

        def tiles(which, part, d, colour, sides=True, grow=0.0):
            t = A([[c in which for c in row] for row in rows], int)
            polys = []
            for a0, b0, a1, b1, _ in rectangles(t, np.zeros_like(t, bool)):
                q = [at(b0 - grow, a0 - grow, d), at(b1 + grow, a0 - grow, d), at(b1 + grow, a1 + grow, d), at(b0 - grow, a1 + grow, d)]
                q = q if F.normal(A(q)) @ look > 0 else q[::-1]
                polys.append((q, colour, 0))
                if sides:
                    polys += [([q[(i + 1) % 4], q[i], q[i] - look * ((d + .03) * e["k"] + out), q[(i + 1) % 4] - look * ((d + .03) * e["k"] + out)], colour, 0) for i in range(4)]
            write(b, part, polys)
        for n in (eye, glow) if still and eye.startswith("Eye") else () if still else (eye, glow, name):
            if n in parts:
                K.empty(parts[n])
                parts[n].uvs = []
        if eye not in parts:
            b.part(eye, e["part"], "face", None, tuple(e["o"]))
            b.part(glow, eye, "glow", None, tuple(e["o"]), tuple(light))
        face = e["part"] + "Face" if e["part"] + "Face" in parts else e["part"]              # what no rare colour may tint
        write(b, e["part"], hollow_)
        tiles("KDIPW", face, .0, dark)
        tiles("K", face, .045, dark)
        tiles("D", eye, .020, F.mix(light, dark, .30), False, .0)
        tiles("I", glow, .020, light, False, .0)
        tiles("P", eye, .030, dark, False, .0)
        tiles("W", eye, .034, (255, 255, 255), False, .12)
        uncover(parts, [at(x + .5, z + .5, .05) for z, row in enumerate(rows) for x, c in enumerate(row) if c in "DIPW"], look, (e["pit"][0] if "pit" in e else .02) * e["k"], (eye, glow))
        if still:
            continue
        tone = e["lid"]
        tiles("KDIPW", name, .075, A(tone[1], float), True, .40)          # larger than the outline: nothing of the open eye looks out
        parts[name].offs = [tuple(look)] * len(parts[name].verts)
        parts[name].way, parts[name].pivot = (look, e["o"]), None




def uncover(parts, places, look, deep, eye):
    """what still runs through the hollow before an eye goes: the edge of a plate, a point of light of the older eye"""
    for _ in range(6):
        ids, v, f = [], [], []
        for n, p in parts.items():
            if n not in eye and p.kind != "lid":
                for i, q in enumerate(p.faces):
                    ids.append((n, i))
                    f.append(tuple(range(len(v), len(v) + len(q))))
                    v += [tuple(p.verts[j]) for j in q]
        tree, gone = BVHTree.FromPolygons(v, f), {}
        for q in places:
            hit = tree.ray_cast(Vector(q), Vector(look), deep)
            if hit[0] is not None:
                n, i = ids[hit[2]]
                gone.setdefault(n, set()).add(i)
        if not gone:
            return
        for n, w in gone.items():
            for k in ("faces", "cols", "uvs"):
                setattr(parts[n], k, [q for i, q in enumerate(getattr(parts[n], k)) if i not in w])


def carried(was, ends):
    """some animals are built in a clay of their own that is then turned and set into the animal's: what this file knows of each form and of each eye goes with them.
    ends(arguments) -> source, target, turn, place, names of the parts"""
    def call(*a, **k):
        src, to, M, at, names = ends(*a, **k)
        src.melt()
        n, mine = len(to.forms), list(src.forms)
        out = was(*a, **k)
        for q, new in zip(mine, to.forms[n:]):
            new.update({w: q[w] for w in ("soft", "maker", "kind", "thick", "eye", "fin", "free") if w in q}, home=to, frame=None if q.get("frame") is None else M @ q["frame"])
            if q.get("tube"):
                new["tube"] = {**q["tube"], "line": [M @ v + at for v in q["tube"]["line"]], "up": M @ q["tube"]["up"]}
        move_eyes([q for q in EYES if EYES_OF(q["e"].clay) is src], M, at, to, names)
        return out
    return call


def move_eyes(eyes, M, at, clay=None, names=lambda p: p):
    """these eyes are turned by M and set at `at`, both sides"""
    for q in eyes:
        EYES.remove(q)
        for flip in (False, True) if q["e"].twin else (False,):
            G = K.FLIP if flip else np.eye(3)
            part = K.other(q["e"].part) if flip else q["e"].part
            EYES.append(dict(q, e=types.SimpleNamespace(o=M @ (G @ q["e"].o) + at, R=M @ (G @ q["e"].R), k=q["e"].k, part=names(part), clay=clay or q["e"].clay, twin=False)))


def K_dark(tone):
    """the darkest colour of a tone of the kit, or of a list of them"""
    while isinstance(tone, list):
        tone = tone[0]
    return min((A(c, float) for c in tone[:4] if np.ndim(c) == 1), key=lambda c: c.sum(), default=A((40, 30, 60.0)))


def gently():
    """a friendly animal: round eyes (eye_blocks), no fangs, no rows of teeth, the mouth almost closed, short nails (paw), a shorter snout and a fuller head (slim). What a creature has of its own
    (tusks, the chisels of a beaver) its own file asks HOW for"""
    mods = {n: importlib.import_module(n) for n in ("_heavy", "_hoofs", "_hunters", "_scaled", "_swimmers", "_brutes")}
    for m in mods.values():
        for fn in ("teeth", "fang"):
            if hasattr(m, fn):
                setattr(m, fn, lambda *a, **k: None)
    for name, fn, at in (("_heavy", "frames", 6), ("_hoofs", "heads", 6), ("_hunters", "heads", 6), ("_scaled", "start", 5), ("_swimmers", "start", 6), ("_brutes", "face", 6)):
        was = getattr(mods[name], fn)
        setattr(mods[name], fn, lambda *a, _was=was, _at=at, **k: _was(*a[:_at], a[_at] * HOW.get("gape", .25), *a[_at + 1:], **k))
    horn, tube_, lock_ = mods["_heavy"].horn, K.Clay.tube, K.Clay.lock

    def white(t):
        while isinstance(t, (list, tuple, np.ndarray)) and isinstance(t[0], (list, tuple, np.ndarray)):
            t = t[0]
        return min(t[:3]) > 190
    mods["_heavy"].horn = lambda q, pts, up, r, tones, part=None, *a, **k: None if (part or q.part).startswith(("Jaw", "HeadFace")) else horn(q, pts, up, r, tones, part, *a, **k)

    def tube(self, part, line, sizes, up, tones, *a, **k):  # chisels above stay as two short front teeth
        if part in ("HeadFace", "JawFace") and white(tones):
            if part == "JawFace":
                return None
            line = [A(line[0]) + (A(p) - A(line[0])) * .42 for p in line]
        return tube_(self, part, line, sizes, up, tones, *a, **k)
    K.Clay.tube = tube
    K.Clay.lock = lambda self, part, pts, up, wide, thick, tones, *a, **k: None if part in ("HeadFace", "JawFace", "Jaw") and white(tones) else lock_(self, part, pts, up, wide, thick, tones, *a, **k)
    face = mods["_hunters"].face
    mods["_hunters"].face = lambda *a, **k: face(*a, **{**k, "teeth": 0, "fangs": False})


def listen():
    for n in SOFT:
        setattr(K.Clay, n, soft(n))
    K.Clay.form, K.Clay.tube, K.Clay.covered, K.Clay.edges, K.Clay.paw, K.Clay.put, K.Clay.ring = form, tube, covered, edges, paw, put, ring
    K.Frame.form = frame_form(K.Frame.form)
    K.eye_blocks = eye_blocks
    hunters = importlib.import_module("_hunters")
    lay = hunters.lay
    hunters.lay = lambda clay, part, p, out, rim, step=.32: lay(clay, part, p, out, rim, max(step, .9))              # the skin has steps now: a plate may bridge several
    global _fin
    swim = importlib.import_module("_swimmers")
    _fin, swim.fin = swim.fin, fin
    for c in [c for c in vars(swim).values() if isinstance(c, type) and "set" in vars(c)]:
        c.set = carried(c.set, lambda self, names=None: (self.clay, self.to, self.m, self.o, lambda p: (names or {}).get(p, p)))
    sea = importlib.import_module("beasts._s15_sea")

    def lean(b, degrees, about=(0, 0, 0), _was=sea.lean):   # a fish that is turned as a whole when it is finished: its eyes go with it
        c, s, o = math.cos(math.radians(degrees)), math.sin(math.radians(degrees)), A(about, float)
        M = A([(1, 0, 0), (0, c, -s), (0, s, c)])
        move_eyes(list(EYES), M, o - M @ o)
        return _was(b, degrees, about)
    sea.lean = lean
    heavy = importlib.import_module("_heavy")
    heavy.moved = carried(heavy.moved, lambda clay, small, R, at, names: (small, clay, R, at, lambda p: names[p]))
    for name, fns in SMOOTH.items():
        m = importlib.import_module(name)
        for fn in fns.split():
            if hasattr(m, fn):
                setattr(m, fn, smooth_(getattr(m, fn)))
    for m in (K, hunters):                                  # no visor over the eyes, only the short slanting brow of eye_blocks (the owner, 28 December: "Some of the eyebrow ridges are too extreme now, just make them look agressive thats it")
        m.brow = lambda *a, **k: None
    importlib.import_module("_birds").owl = lambda f, y=-.62, **tones: FACES.append(dict(h=f, y=y, tones=tones))
    if HOW.get("gentle"):
        gently()
    if HOW.get("cat", ARGS[0] in LIONS):
        old_heads, old_face = hunters.heads, hunters.face

        def heads(b, clay, part, o, k, hinge, *a, **kw):
            h, j = old_heads(b, clay, part, o, k, hinge, *a, **kw)
            h.hinge_ = hinge
            return h, j

        def face(h, j, T, kind="snout", w=1.0, *a, **kw):
            clay = h.clay
            while hasattr(clay, "clay"):
                clay = clay.clay
            n, m = len(clay.forms), len(clay.all)
            old_face(h, j, T, kind, w, *a, **kw)
            for q in clay.forms[n:]:                        # what grows out of the head still finds its skin, nobody sees it
                q["kind"], q["lion"] = "gone", True
            del clay.all[m:]
            FACES.append(dict(h=h, j=j, T=T, w=w, hinge=h.hinge_, snout=kw.get("snout")))
        hunters.heads, hunters.face, hunters.eyes = heads, face, lambda *a, **k: None
    lips = K.lips

    def lined(f, tone, kind="snout", gum=None, wide=1.0, high=1.0, long=1.0, rows=None):
        """the dark line of the mouth, as the animals of the reference have it: along the lower edge of the lip, round the front and up at its corner"""
        lips(f, tone, kind, gum, wide, high, long, rows)
        q = K._sized(rows or K.HEADS[kind]["lip"], wide, high, long)
        q = sorted(q, key=lambda r: r[0])
        x1, z0 = [r[1][1] for r in q], [r[2] for r in q]
        way = [(0, q[0][0] - .02, z0[0] + .02), (x1[0] * .62, q[0][0] - .015, z0[0])] + [(x + .012, r[0], z) for x, r, z in zip(x1, q, z0)]
        way.append((x1[-1] + .02, q[-1][0] + .10, z0[-1] + .10))
        if HOW.get("gentle"):                               # a smile
            way[-1] = (x1[-1] + .03, q[-1][0] + .13, z0[-1] + .24)
        r_ = [.030, .036] + [.042] * len(q) + [.014]
        clay = f.clay
        while hasattr(clay, "clay"):
            clay = clay.clay
        dark = tuple(F.mix(A(K_dark(tone), float), (22, 14, 38), .80))
        softly(clay, "lipline", clay.tube, f.part, [f.at(p) for p in way], [(r * f.k, r * f.k) for r in r_], f.R @ A((0, 0, 1.0)), [dark] * (len(way) - 1), n=6, twin=True)

    K.lips = lined
    for fn in ("lips", "jaw"):                              # the two halves of a beak
        was = getattr(K, fn)
        setattr(K, fn, lambda f, tone, kind="snout", *a, _was=was, _soft=smooth_(was), **k: (_soft if kind == "beak" else _was)(f, tone, kind, *a, **k))


# ------------------------------------------------------------------------------------------------ the painted strokes

def strokes(clay):
    """thin strokes that lie on the skin (stripes, scars, lines of light) are taken out of the forms -> {part of the skin: [stroke]}; their squares get the colour later"""
    got = {}
    for m in clay.forms:
        t = m.get("tube")
        if not t or m.get("soft") or m["part"].startswith("Ear") or t["n"] != 4 or min(min(s) for s in t["sizes"]) > .075 or not m["solid"]:
            continue
        glow = m["part"].endswith("Glow")
        skin = m["part"][:-4] if glow else m["part"]
        c, o = A([r.mean(0) for r in m["rings"]]), unit(t["up"])
        if grids(clay, skin) and any(g.full(c - o * d).mean() > .6 for g in grids(clay, skin) for d in (.06, .14)) and covered(clay, c + o * .20, skin).mean() < .3:
            if glow or max(max(q) for q in t["sizes"]) < .45 * grids(clay, skin)[0].h:
                m["kind"], m["stroke"] = "thin", True       # finer than a step: it stays a fine line on the skin, follow() has laid it on the steps
                continue
            m["kind"] = "mark"
            got.setdefault(skin, []).append(dict(line=t["line"], w=[max(q) for q in t["sizes"]], up=o, tone=m["tones"], glow=glow, part=m["part"]))
    return got


def on_stroke(s, q, n, g):
    """which squares (places q, direction n) lie under a stroke. On the grid it is one straight bar, never a slanting row of
    squares and never two bars side by side: those read as letters or signs"""
    out = np.zeros(len(q), bool)
    if n @ s["up"] < -.2:                                   # the small faces between two layers belong to the stripe that runs over them
        return out
    h, line = g.h, (A(s["line"]) - g.o) @ g.R
    p, m = (q - g.o) @ g.R, int(np.argmax(np.abs(g.R.T @ s["up"])))
    u, w = [a for a in range(3) if a != m]
    if np.ptp(line[:, u]) < np.ptp(line[:, w]):
        u, w = w, u                                         # it runs along u
    o = np.argsort(line[:, u])
    lu, lw, wide, deep = line[o, u], line[o, w], A(s["w"], float)[o], line[o, m]
    a, z = lu[0], lu[-1]
    if z - a < .8 * h:
        return out
    snap = lambda x: np.round(x / h) * h                                                                       # noqa: E731
    mid = (a + z) / 2
    cells_ = max(2 if g.h > .55 * STEP[0] else 1, int(round(2 * np.interp(mid, lu, wide) * 1.1 / h)))
    low = snap(np.interp(mid, lu, lw) - cells_ * h / 2)
    out |= (p[:, u] > snap(a)) & (p[:, u] < max(snap(z), snap(a) + h)) & (p[:, w] > low) & (p[:, w] < low + cells_ * h) & (np.abs(p[:, m] - np.interp(p[:, u], lu, deep)) < .5)
    return out


# ------------------------------------------------------------------------------------------------ from the clay to the creature

def full(c):
    """the painted skin is not pale: a middling colour gets fuller, white, grey and full ones stay"""
    c = A(c, float)
    if c.ndim == 1 and c.max() < 185 and c[0] > c[1] > c[2]:                # a brown coat that shall be a light one
        c = c * HOW.get("light", 1)
    v, lo = c.max(), c.min()
    k = (v - lo) / max(v, 1)
    if k < 1e-6:
        return c
    if c[2] > c[0] and k < .3:                              # silver, ice and lilac are meant so
        return c * min(1, 205 / v)
    if c[0] > c[1] > c[2] and k > .28:                      # gold and orange: the game's light makes a middling yellow olive
        c = c * (1, .92, 1)
        lo = c.min()
        k = (v - lo) / v
    want = k * .55 if k < .16 else k + .18 * k * (1 - k) * min(1, (k - .16) / .14)         # a cream becomes a clean white, a sand becomes an orange
    return (v - (v - c) * (want / k)) * (1 - .05 * min(1, k * 2)) * min(1, (205 if k < .16 else 240) / v)


ROUND = 64.0                # the picture place of faces that shall look round: pieces_of() finds them by it; _finish.py lays the picture itself


SOFT_SKIN = .8              # own= of what grows on the animal but is no body: horns, thorns, feathers
SKIN = 9.0                  # the second picture place of faces of the animal itself: pieces_of() tells them from what it wears


def write(b, part, polys, smooth=False, own=True, step=0.0):
    """[(corners, colour, axis[, light of each corner])] -> triangles of a part. A colour is one for each corner of a triangle. step = the size of a block: _pixel.py paints these faces in squares"""
    p = b.pet.parts[part]
    for q, c, ax, *light_ in polys:
        k = len(p.verts)
        p.verts += [Vector(v) for v in q]
        c = A([full(x) for x in c]) if np.ndim(c) == 2 else full(c)
        if p.kind != "glow" and light_:
            n = F.normal(A(q))
            c = c * V_.side_tone(n[None])[0] * light_[0][:, None]
        c = np.clip(np.broadcast_to(c, (len(q), 3)), 0, 255)
        if step:
            n = 2 * SKIN + PX.code([max(1, round(float(np.linalg.norm(A(q[1 + e]) - A(q[e]))) / step)) for e in (0, 1)])
        for i in range(1, len(q) - 1):
            t = (0, i, i + 1)
            p.faces.append(tuple(k + j for j in t))
            p.cols.append(c[list(t)])
            p.uvs.append([(float(light_[0][j]), n) for j in t] if step else [(ROUND * smooth, SKIN * own)] * 3)


def ear_light(clay, part, g):
    """the tone of the inside of an ear: what the kit had laid into it, lighter; else the coat itself, lighter"""
    t = [m["tones"][len(m["tones"]) // 2] for m in clay.forms if m["part"] == part and kind(m) == "gone"] or [g.runs[0]["m"]["tones"][0]]
    t = t[0][0] if isinstance(t[0], list) else t[0]
    return tuple(tuple(np.asarray(F.mix(A(c, float), (255, 236, 226), .42))) for c in t[:3])


def flat(tone):
    """the plain colour of a tone of the kit; the paint gives it its light"""
    return F.ramp(list(zip((-1.2, -.6, 0, 1), tone[3::-1])), float(np.clip(tone[4], -1.2, 1))) if len(tone) == 5 else A(tone[1], float)


def apart(g, part, done, least=.05, most=.34, axes=(0, 1, 2)):
    """moves a grid by a hair, so that none of its layers lies in a layer of another part that it touches: there the faces would flicker in the game. done = the layers of the grids before it, it adds its own"""
    q = g.corners()
    lo, hi = q.min(0) - g.h, q.max(0) + g.h
    planes = []
    for a in range(3):
        n, s = g.R[:, a], np.moveaxis(np.pad(g.solid, 1), a, 0)
        d = g.o @ n + g.lo[a] + np.flatnonzero((s[1:] != s[:-1]).any((1, 2))) * g.h
        met = [d2 * np.sign(n @ n2) for n2, d2, p2, lo2, hi2 in done if p2 != part and abs(n @ n2) > .9995 and (lo < hi2).all() and (hi > lo2).all()]
        if met and len(d) and a in axes:
            met = np.concatenate(met)
            far = lambda e: np.abs((d + e)[:, None] - met[None]).min()                                         # noqa: E731, B023
            tries = [e * w * g.h for e in np.arange(0, most, .03) for w in (1, -1)]
            move = next((e for e in tries if far(e) > least * g.h), max(tries, key=far))
            g.o, d = g.o + n * move, d + move
        planes.append((n, d, part, lo, hi))
    done += planes


def settle(self, parts):
    done = []
    for part in parts:
        for g in grids(self, part):
            apart(g, part, done)


def put(self, b, grey=None):
    """stands for Clay.put: the thick forms as steps, everything else as the kit has it"""
    self.melt()
    marks = strokes(self)
    for part in {m["part"] for m in self.forms}:            # no part of the creature may lose everything it had
        mine = [m for m in self.forms if m["part"] == part]
        if not any(kind(m) in ("block", "thin") for m in mine):
            for m in mine:
                m["kind"] = "gone" if m.get("lion") else "thin"
    count, tones = {}, [None]
    ids = {}

    def number(tone):
        key = json.dumps(tone, default=lambda v: np.asarray(v).tolist())
        if key not in ids:
            ids[key] = len(tones)
            tones.append(tone)
        return ids[key]
    settle(self, sorted({m["part"] for m in self.forms}))
    for part in sorted({m["part"] for m in self.forms}):
        mine = grids(self, part)
        for gi, g in enumerate(mine):
            trees = []
            for r in g.runs:                                # the skin of every piece with its tones
                verts, idx, tone_ = [], [], []
                for p, _, t in self.sides(dict(r["m"], solid=True))[0]:
                    idx.append(tuple(range(len(verts), len(verts) + len(p))))
                    verts += [tuple(v) for v in p]
                    tone_.append(number(t))
                trees.append((BVHTree.FromPolygons(verts, idx), tone_))

            def tone(q, n, g=g, trees=trees):
                out = np.ones(len(q), int)
                if grey is not None:
                    return out
                i = np.clip(np.floor(((q - n * g.h * .5 - g.o) @ g.R - g.lo) / g.h).astype(int), 0, A(g.own.shape) - 1)
                who = g.own[tuple(i.T)]
                for k, v in enumerate(q):
                    if who[k] < 0:                          # filled later: the piece that lies nearest
                        who[k] = min(range(len(trees)), key=lambda j: (trees[j][0].find_nearest(Vector(v)) or (0, 0, 0, 9e9))[3])
                    tree, tone_ = trees[who[k]]
                    if len(set(tone_)) == 1:
                        out[k] = tone_[0]
                        continue
                    by = tree.find_nearest_range(Vector(v), g.h * 2.2)
                    out[k] = tone_[min(by, key=lambda f: f[3] - .9 * g.h * (f[1] @ Vector(n)))[2] if by else tree.find_nearest(Vector(v))[2]]
                return out

            def over(q, n, out, g=g, part=part):
                for s in marks.get(part, []) if grey is None else ():
                    t = s["tone"][len(s["tone"]) // 2]
                    out = np.where(on_stroke(s, q, n, g), number(t[0] if isinstance(t, list) else t), out)
                return out
            if getattr(g, "inner", None):
                g.light = number(ear_light(self, part, g))
            faces = g.faces(tone, [o for j, o in enumerate(mine) if j != gi], over)
            self.__dict__.setdefault("steps_", {}).setdefault(part, []).append(len(b.pet.parts[part].faces))    # from here on: steps
            write(b, part, [(q, flat(tones[c]) if grey is None else grey, ax, f) for q, n, c, ax, f in faces], step=g.h)
            count[part] = count.get(part, 0) + 2 * len(faces)
            self.steps_[part].append(len(b.pet.parts[part].faces))
    old = self.forms
    self.forms = [m for m in old if kind(m) == "thin"]
    for q in self.all:
        q["bev"] = 0
    if HOW.get("body"):
        self.forms = []
    for part, m in rest(self, b, grey).items():
        count[part] = count.get(part, 0) + m
    self.forms = old
    for part, q in self.__dict__.get("claws", []):
        if q.get("lit"):                                    # the feet of _bare.py: their colours are finished
            write(b, part, [(q["V"][list(f)], q["C"][list(f)] if grey is None else np.tile(A(grey, float), (len(f), 1)), 0) for f in q["F"]], own=False)
            count[part] = count.get(part, 0) + V_.count(q)
            continue
        c = q["C"].reshape(-1, 3)
        write(b, part, [(q["V"][list(f)], c[list(f)].mean(0) if grey is None else A(grey, float) * .36, 0) for f in q["F"]], True)
        count[part] = count.get(part, 0) + V_.count(q)
    return count


COAT = "strands lock brush mane tuft hackle pelt fringe hair coat shingle".split()
HAIR = "strands lock brush mane tuft hackle pelt fringe hair".split()


def wedge(line, wide, up, colours, lean=.22, high=.55, fall=.30):
    """one lock: a long wedge with hard sides and a real point. line = its middle from root to tip, wide = half its width, colours = from root to tip, lean = how far its ridge lies to
    one side -> [(corners, colour of each corner)]"""
    t = A((0, .16, .38, .62, .83, 1))
    p = V_.curve(line, 41)[np.round(t * 40).astype(int)]
    d, n, s = V_.frames(p, up)
    w = wide * A((.50, .86, 1.0, .80, .45, 0))
    c = np.stack([np.interp(t, np.linspace(0, 1, len(colours)), q) for q in A(colours, float).T], 1)
    L_, M_, R_ = p - s * w[:, None] - n * (w * fall)[:, None], p + s * (w * lean)[:, None] + n * (w * high)[:, None], p + s * w[:, None] - n * (w * fall)[:, None]
    out = []
    for a, z, k in ((L_, M_, 1.04 if lean > 0 else .84), (M_, R_, .84 if lean > 0 else 1.04), (R_, L_, .60)):
        for i in range(len(t) - 1):
            q = [a[i], z[i], z[i + 1], a[i + 1]] if i < len(t) - 2 else [a[i], z[i], p[-1]]
            f = A([c[i], c[i], c[i + 1], c[i + 1]])[:len(q)] * k
            out.append((A(q), f))
    mid = p.mean(0)                                         # all corners go round the same way, seen from outside
    v = sum(np.dot(q[0] - mid, np.cross(q[1] - mid, q[2] - mid)) for q, _ in out)
    return out if v > 0 else [(q[::-1], f[::-1]) for q, f in out]


def lock_of(m, i):
    """a lock of the kit, built anew from its middle line: one broad wedge with a point and two narrow ones that lie beside it and end earlier, all leaning a little differently"""
    t = m["tube"]
    line, up = A(t["line"], float), unit(t["up"])
    wide = max(max(q) for q in t["sizes"])
    line = np.vstack([line, line[-1] + unit(line[-1] - line[-2]) * .30 * np.linalg.norm(line[-1] - line[0])])
    tones = [flat(q[0] if isinstance(q, list) else q) for q in m["tones"]]
    long = np.linalg.norm(line[-1] - line[0])
    side = unit(np.cross(line[-1] - line[0], up))
    turn_ = 1 if i % 2 else -1
    out = wedge(line, wide * 1.02, up, tones, .24 * turn_)
    x = np.linspace(0, 1, len(line))[:, None]
    for sg, reach, w, k in ((turn_, .86, .50, .92), (-turn_, .72, .42, 1.06)):
        q = line[0] + (line - line[0]) * reach + side * sg * wide * (.62 + .55 * x) + up * wide * (.10 - .22 * x) + unit(line[-1] - line[0]) * long * .10
        out += [(p, c * k) for p, c in wedge(q, wide * w, up, tones, -.24 * sg)]
    return out


def rest(self, b, grey):
    """the kit's own put for what is thin: hair, feathers, horns, single boxes; without the faces that nobody sees"""
    count = {}
    if HOW.get("bald"):                                     # the owner, 30 December: no fur on animals of the land and on birds (_bare.py)
        self.forms = [m for m in self.forms if not (m.get("maker") in COAT and not m["part"].endswith(("Face", "Glow")) and re.match(HOW.get("shorn", "Body|Neck|Mane|Leg|Shin|Arm|Fore|Thigh|Tail|Head|Jaw|Belly|Chest"), m["part"]))]
    hairs = [m for m in self.forms if m.get("maker") in HAIR and m.get("tube") and not m["part"].endswith(("Face", "Glow")) and max(max(q) for q in m["tube"]["sizes"]) > .07]
    for part in {m["part"] for m in hairs}:
        gs, polys = grids(self, part), []
        for i, m in enumerate([m for m in hairs if m["part"] == part]):
            m["wedge"] = True
            v = np.vstack(m["rings"])
            if gs and np.any([g.full(v) for g in gs], 0).mean() > .7:
                continue
            polys += [(q, c if grey is None else grey, 0) for q, c in lock_of(m, i)]
        write(b, part, polys)
        count[part] = sum(len(q) - 2 for q, *_ in polys)
    kept, self.forms = self.forms, [m for m in self.forms if not m.get("wedge")]
    for part in {q["part"] for q in self.all + self.forms}:
        mine = [q for q in self.all if q["part"] == part and not q["ghost"]]
        plan = [(p, n, edge, q["tone"], q["k"], i) for i, q in enumerate(mine) for p, n, edge in self.polys(q)]
        for j, m in enumerate(self.forms):
            if m["part"] == part:
                plan += [(p, n, 0, tone, m["k"], -1 - j) for p, n, tone in self.sides(m)[0]]
        if not plan:
            continue
        z = np.concatenate([p[:, 2] for p, *_ in plan])
        self.span = (z.min() + z.max()) / 2, max(1e-6, np.ptp(z) / 2)
        sunk = set()
        for j, m in enumerate(self.forms):                  # a lock or a plate of which only a corner still looks out goes as a whole
            if m["part"] == part and grids(self, part):
                v = np.vstack([a * (1 - t) + c * t for a, c in zip(m["rings"], m["rings"][1:]) for t in (0, .5, 1)])
                gs = grids(self, part)
                in_ = np.any([g.full(v) for g in gs], 0)
                near = in_ | np.any([g.full(v + d * g.h * .55 * w) for g in gs for d in g.R.T for w in (1, -1)], 0)       # less than about half a step stands out
                if not m.get("stroke") and (in_.mean() > .55 or near.all() and in_.mean() > .25):
                    sunk.add(-1 - j)
        plan = [q for q in plan if q[5] not in sunk] or plan
        cells_ = [(m, self.sides(m)[1]) for m in self.forms if m["part"] == part and m["solid"]]
        out, round_, firm = [], [], []                      # firm = what is a body of its own, not a horn, a thorn or a feather: _cubes.py makes blocks of it
        for p, n, edge, tone, k, who in plan:
            pts = [p.mean(0)] + [p[i] * .96 + p.mean(0) * .04 for i in range(len(p))] + [(p[i] + p[i - 1]) / 2 * .96 + p.mean(0) * .04 for i in range(len(p))]
            pts = A(pts) + n * .003
            hid = np.zeros(len(pts), bool)
            for g in grids(self, part):
                hid |= g.full(pts)
            for i, q in enumerate(mine):
                if i != who:
                    hid |= (np.abs((pts - q["c"]) @ q["R"]) < q["h"]).all(1)
            for j, (m, cs) in enumerate(cells_):
                if m is not (self.forms[-1 - who] if who < 0 else None):
                    for N, D in cs:
                        hid |= (pts @ N.T < D - .001).all(1)
            if hid.all():
                continue
            c = self.colour(tone, k, n, edge, p[:, 2].mean(), K.calm(part)) if grey is None else A(grey, float)
            (out if who >= 0 else firm if self.forms[-1 - who].get("facet") and not self.forms[-1 - who].get("soft") else out if self.forms[-1 - who].get("facet") else round_).append((p, c, int(np.argmax(np.abs(n)))))
        write(b, part, firm)
        write(b, part, out, own=SOFT_SKIN)
        write(b, part, round_, True)
        out += round_ + firm
        count[part] = count.get(part, 0) + sum(len(p) - 2 for p, *_ in out)
    self.forms = kept
    return count


# ------------------------------------------------------------------------------------------------ light, pictures, the run

def stout_gear(b, clay, own):
    """cuffs, greaves and rings were made for the thinner limbs of version B: they grow as the limbs have grown, round the middle line of the limb"""
    was, lines = F.Beast.put, {}
    for m in clay.forms:
        if m["part"].startswith(LIMB) and kind(m) == "block" and (m["part"] not in lines or m["thick"] > lines[m["part"]][0]):
            lines[m["part"]] = m["thick"], A([q.mean(0) for q in m["rings"]])

    def put_(self, name, *skins, **k):
        line = next((lines[n][1] for n in (name, re.sub(r"(Glow|Face)$", "", name)) if n in lines), None)
        if line is not None:
            new = []
            for s in skins:
                q2 = []
                for q in s.q:
                    q = A(q, float)
                    c = nearest(line, q)
                    q2.append(c + (q - c) * STOUT[0] * 1.03)
                new.append(F.Skin(q2, list(s.c)))
            skins = new
        return was(self, name, *skins, **k)
    F.Beast.put = put_
    try:
        own.gear(b, clay)
    finally:
        F.Beast.put = was


# ------------------------------------------------------------------------------------------------ the things alone, for an animal that is built with _kit.py

class Held:
    """a Block of _voxel.py that answers as a Grid does"""
    def __init__(self, block):
        self.full, self.R, self.o, self.h, self.runs = block.holds, block.R, block.o, block.h * block.k, []
        full, lo, _ = block.cells()
        i = np.argwhere(full > 0)
        q = np.unique(np.vstack([i + d for d in np.ndindex(2, 2, 2)]), axis=0)
        self.at = (lo + q * block.h) * block.k @ block.R.T + block.o

    def corners(self):
        return self.at


HORNS = "horn spike branch ringhorn lance thorn prong crystal shard spine blade".split()


def piece(polys, cols, smooth=False, glow=False):
    """polygons with a colour each -> a piece of _voxel.py; a smooth one shares its corners"""
    V = np.vstack(polys).astype(float)
    F_, n = [], 0
    for q in polys:
        F_.append(tuple(range(n, n + len(q))))
        n += len(q)
    C = np.repeat(A([np.broadcast_to(A(c, float), 3) for c in cols]), [len(q) for q in polys], 0)
    if smooth:
        _, first, index = np.unique(np.round(V, 4), axis=0, return_index=True, return_inverse=True)
        index = index.ravel()
        V, C, F_ = V[first], C[first], [f for f in (tuple(dict.fromkeys(index[list(f)].tolist())) for f in F_) if len(f) > 2]
    return dict(V=V, F=F_, C=C, U=np.zeros((len(V), 2)), smooth=smooth, glow=glow)


def things(pid, blocks, hair=()):
    """what a creature of version B carries, without the animal itself -> {part: [piece, ...]}: everything of its gear(), the parts that its prepare() leaves as they are carved, its
    lights and its horns, and the smooth hair of the parts named in `hair`. blocks = {part: [Block, ...]} of the animal that shall carry it: all of it is seated on them.
    Not in it: trunk, limbs, paws, head, jaw, teeth, eyes, lids. Runs in Blender, leaves the scene as it is"""
    if K.Clay.put is not put:
        listen()
    EYES.clear()
    STOUT[0] = 1
    own = BM.load(os.path.join(FORM, pid + ".py"), "things_" + pid)
    b = BM.load(os.path.join(ART, "beasts", pid + ".py"), pid).build()
    parts = b.pet.parts
    v = np.vstack([A([tuple(q) for q in p.verts]) for p in parts.values() if p.kind != "lid" and p.verts])
    for p in parts.values():
        if p.kind == "part" and p.pivot is None and p.verts:
            w = A([tuple(q) for q in p.verts])
            p.pivot = Vector((w.min(0) + w.max(0)) / 2)
    STEP[0] = max(np.ptp(v[:, 1]), np.ptp(v[:, 2])) / 50
    clay = K.Clay(own.MIDDLE, getattr(own, "RISE", .24))
    clay.blocks = blocks
    own.prepare(b, clay)
    mine = lambda n: not re.match(r"(Eye|Lid)", n) and not re.match(r"(Head|Jaw)\d*(Face)?$", n)                # noqa: E731
    left = {n: len(p.faces) for n, p in parts.items() if p.faces and p.kind != "lid" and mine(n) and n not in blocks}
    X.LEAN[0] = 2
    X.eyes(b, own.EYE, own.PUPIL, own.FIERCE)
    X.LEAN[0] = 0
    out = {}
    for n, count in left.items():                           # whole parts as they are carved
        p = parts[n]
        out[n] = [piece([A([tuple(p.verts[i]) for i in f]) for f in p.faces[:count]], p.cols[:count], glow=p.kind == "glow")]
    own.sculpt(b, clay)
    clay.melt()
    strokes(clay)
    for m in clay.forms:
        n, glow = m["part"], bool(re.search(r"Glow\d*$", m["part"]))
        horn_ = m.get("maker") in HORNS and not n.startswith(LIMB) and not n.endswith("Face")
        if not (glow and not n.startswith("Eye") or horn_ or n in hair and m.get("soft")):
            continue
        faces = clay.sides(m)[0]
        z = np.concatenate([p[:, 2] for p, *_ in faces])
        clay.span = (z.min() + z.max()) / 2, max(1e-6, np.ptp(z) / 2)
        out.setdefault(n, []).append(piece([p for p, *_ in faces], [clay.colour(t, m["k"], d, 0, p[:, 2].mean(), .7) for p, d, t in faces], True, glow))
    was = F.Beast.put

    def put_(self, name, *skins, **k):
        got = was(self, name, *skins, **k)
        for s in skins if not name.startswith(("Eye", "Lid")) else ():
            if s.q:
                out.setdefault(name, []).append(dict(piece(s.q, s.c, glow=parts[name].kind == "glow"), gear=True))
        return got
    F.Beast.put = put_
    try:
        own.gear(b, clay)
    finally:
        F.Beast.put = was
    for n in [n for n in out if n.startswith(LIMB) and re.sub(r"(Glow|Face)$", "", n) in blocks]:                # cuffs were made for the slimmer limbs of version B
        name = re.sub(r"(Glow|Face)$", "", n)
        rings = max((m for m in clay.forms if m["part"] == name and not m.get("soft") and m["solid"]), key=lambda m: np.prod(np.ptp(np.vstack(m["rings"]), 0)), default=None)
        if rings is None:
            continue
        line, held = A([q.mean(0) for q in rings["rings"]]), [q for q in grids(clay, name)]
        for q in [q for q in out[n] if q.get("gear")]:
            c = nearest(line, q["V"])
            inside = lambda k: np.any([g.full(c + (q["V"] - c) * k) for g in held], 0).mean()                    # noqa: E731, B023
            want = _covered(clay, q["V"], name).mean() + .03
            k = next((k for k in np.arange(1, 1.81, .05) if inside(k) <= want), 1.0)
            q["V"] = c + (q["V"] - c) * k
    return out


def nearest(line, q):
    """the places on a line that lie nearest to the places q"""
    best = None
    for a, z in zip(line, line[1:]):
        d = z - a
        c = a + d * np.clip((q - a) @ d / max(d @ d, 1e-9), 0, 1)[:, None]
        far = np.linalg.norm(q - c, axis=1)[:, None]
        best = (c, far) if best is None else (np.where(far < best[1], c, best[0]), np.minimum(far, best[1]))
    return best[0]


def pieces_of(p):
    """a part as pieces of _voxel.py: its flat faces, and those that shall look round"""
    out = []
    v = [u[0][1] if isinstance(u, (list, tuple)) and len(u) else 0 for u in p.uvs]
    for smooth, skin, steps, soft_ in ((False, False, False, False), (False, True, False, False), (False, True, False, True), (True, False, False, False), (True, True, False, False), (False, True, True, False)):
        ids = [i for i, u in enumerate(p.uvs) if (v[i] > 1.5 * SKIN) == steps and (skin and not smooth and SKIN / 2 < v[i] < SKIN * .9) == soft_ and (isinstance(u, (list, tuple)) and len(u) and u[0][0] > ROUND / 2) == smooth and bool(isinstance(u, (list, tuple)) and len(u) and u[0][1] > SKIN / 2) == skin]
        if not ids:
            continue
        V = A([[tuple(p.verts[j]) for j in p.faces[i]] for i in ids]).reshape(-1, 3)
        C = np.concatenate([np.broadcast_to(A(p.cols[i], float), (3, 3)) for i in ids])
        if p.kind == "glow":
            C = np.tile(A(p.glow if getattr(p, "glow", None) is not None else (255, 255, 255), float), (len(V), 1))
        F_ = np.arange(len(V)).reshape(-1, 3)
        if smooth:                                          # corners that lie in one place are one corner
            _, first, index = np.unique(np.round(V, 4), axis=0, return_index=True, return_inverse=True)
            F_, V, C = index.ravel()[F_], V[first], C[first]
        out.append(dict(V=V, F=[tuple(f) for f in F_.tolist()], C=C, U=np.zeros((len(V), 2)), smooth=smooth, skin=skin))
        if soft_:
            out[-1]["soft"] = True
        if steps:
            out[-1]["steps"] = dict(n=A([v[i] - 2 * SKIN for i in ids]), amb=A([[c[0] for c in p.uvs[i]] for i in ids]))
    return out


def unflicker(parts, near=.005, off=.013, rounds=7):
    """faces of two parts that lie in one plane, look the same way and cover each other would flicker in the game: those of the light, or else of the smaller part, come out by a hair"""
    sys.path.append(os.path.join(F.ROOT, "tools"))
    from hybrid_check import shared
    names = [n for n, p in parts.items() if p.kind != "lid" and p.faces]
    for turn_ in range(rounds):
        who, tri = [], []
        for i, n in enumerate(names):
            p = parts[n]
            v = A([tuple(q) for q in p.verts])
            for j, f in enumerate(p.faces):
                for k in range(1, len(f) - 1):
                    who.append((i, j))
                    tri.append(v[[f[0], f[k], f[k + 1]]])
        tri, who = A(tri), A(who)
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        size = np.linalg.norm(n, axis=1)
        ok = size > 1e-5
        tri, who, n = tri[ok], who[ok], n[ok] / size[ok, None]
        d, groups, move = (n * tri[:, 0]).sum(1), {}, {}
        for i, key in enumerate(map(tuple, np.round(n + .005 * (turn_ % 2), 2) + 0.0)):        # every second time the bins lie half a bin further
            groups.setdefault(key, []).append(i)
        first = {i: (parts[m].kind in ("glow", "face"), -len(parts[m].faces)) for i, m in enumerate(names)}
        for ids in groups.values():
            ids = A(ids)[np.argsort(d[ids])]
            ax = int(np.argmax(np.abs(n[ids[0]])))
            u, w = [a for a in range(3) if a != ax]
            f = tri[ids][:, :, [u, w]]
            e = f[0]
            if (e[1, 0] - e[0, 0]) * (e[2, 1] - e[0, 1]) - (e[1, 1] - e[0, 1]) * (e[2, 0] - e[0, 0]) < 0:
                f = f[:, ::-1]
            lo, hi, far = f.min(1), f.max(1), d[ids]
            for i in range(len(ids)):
                js = np.arange(i + 1, np.searchsorted(far, far[i] + near))
                js = js[(who[ids[js], 0] != who[ids[i], 0]) & (lo[js] < hi[i]).all(1) & (hi[js] > lo[i]).all(1)]
                for j in js:
                    if shared(f[i], f[j]) > 1e-4:
                        a, c = ids[i], ids[j]
                        one = a if first[who[a, 0]] > first[who[c, 0]] else c
                        move[tuple(who[one])] = n[one]
        if not move:
            continue
        done = set()
        for (i, j), way in move.items():
            p = parts[names[i]]
            for k in p.faces[j]:
                if (i, k) not in done:
                    done.add((i, k))
                    p.verts[k] = Vector(p.verts[k]) + Vector(way * off * (1 + .37 * turn_))


DOG, FOX = dict(long=1.24, nose=.80), dict(long=1.20, nose=.62)
LIONS = dict(SnowLeopard={}, SabreCub={}, AstroCat={}, LaserPanther={}, RimeWolf=DOG, LunarWolf={**DOG, "size": .80}, SparkWolf={**DOG, "size": .83}, MagmaHound={**DOG, "tusk": (1.35, 1.2)}, CloudPuppy=dict(nose=.95, tusk=(1, 2.4)), MarbleCerberus=DOG, PrismFox=FOX, VoidKitsune=FOX)
FACES = []                  # which creatures get the measured face of the lion (_face.py), and where; asked for with cat=1, or in LIONS


def reseat(parts, root, old, new, k, back, steps, pits):
    """what sat on the old skin of a head (or jaw) moves to the new one: a flat mark bends with it, a horn or a jewel moves in one piece. back(places) = how
    far back they lie: at the back of the head nothing moves; steps = {part: [from, to, ...]} the faces that were cut in steps: what is left of them on the head belongs to the old skull and goes. Nothing lies over the eyes (pits)"""
    def under(n):
        while n in parts and n != root:
            n = parts[n].parent
            if n is None or re.match(r"(Head|Jaw)[LR]?\d?$", n) and n != root:
                return False
        return n == root
    for n, p in parts.items():
        if not p.faces or not under(n) or n.startswith(("Eye", "Lid", "Bird")):
            continue
        s = steps.get(n, []) if n == root else []
        cut = {i for x, y in zip(s[::2], s[1::2]) for i in range(x, y)}
        for w in ("faces", "cols", "uvs"):
            setattr(p, w, [q for i, q in enumerate(getattr(p, w)) if i not in cut])
        if not p.faces:
            continue
        V = A([tuple(v) for v in p.verts])
        _, same = np.unique(np.round(V, 3), axis=0, return_inverse=True)
        same = same.ravel()
        up = np.arange(same.max() + 1)

        def top(i):
            while up[i] != i:
                up[i] = up[up[i]]
                i = up[i]
            return i
        for f in p.faces:
            for i in f[1:]:
                up[top(same[i])] = top(same[f[0]])
        used = sorted({i for f in p.faces for i in f})
        who = {}
        for i in used:
            who.setdefault(0 if n.startswith("Ear") else top(same[i]), []).append(i)
        for ids in who.values():
            far, move = [], []
            for i in ids:
                q, nn, _, d = old.find_nearest(Vector(V[i]))
                far.append(d)
                hit = new.ray_cast(q + nn * .7 * k, -nn, 1.4 * k)[0]
                move.append(tuple((hit if hit is not None and (hit - q).length < .4 * k else new.find_nearest(q)[0]) - q))
            far, move = A(far), A(move)
            flat_ = far.max() < .16 * k
            ok = (np.linalg.norm(move, axis=1) < .5 * k) & (back(V[ids]) < (1.9 if flat_ else 1.55))
            near = ok & (far <= max(np.quantile(far, .3), .06 * k))
            if not near.any():
                continue
            whole = np.median(move[near], 0)
            if flat_ and np.ptp(V[ids], 0).max() < .9 * k and np.linalg.norm(move - whole, axis=1).max() > .08 * k:     # a short stripe stays straight where the new skin has steps
                out_ = V[ids].mean(0) - V[used].mean(0) * (1, 0, 0) - (0, *V[ids].mean(0)[1:])
                flat_, whole = False, move[near][np.argsort(move[near] @ unit(out_ + 1e-6))[int(.8 * near.sum())]]
            for i, m, d in zip(ids, move, far):
                v = Vector(V[i] + (m if flat_ else whole))
                q, _, _, e = new.find_nearest(v) if flat_ else (v, 0, 0, 0)
                d = min(d, .05 * k)
                p.verts[i] = q + (v - q) * (d + .01 * k) / e if e > d + .03 * k else v                          # no end of a stripe sticks out past the nose
        V = A([tuple(v) for v in p.verts])
        keep = np.ones(len(p.faces), bool)
        for pit_ in pits:
            q = pit_.flat(A([V[list(f)].mean(0) for f in p.faces]))
            d = np.roll(pit_.rim, -1, 0) - pit_.rim
            keep &= ~((np.max([(d_[1] * (q[:, 0] - a[0]) - d_[0] * (q[:, 1] - a[1])) / np.hypot(*d_) for a, d_ in zip(pit_.rim, d)], 0) < .03 * k) & (np.abs(q[:, 2]) < .3 * k))
        for w in ("faces", "cols", "uvs"):
            setattr(p, w, [q for q, g in zip(getattr(p, w), keep) if g])


def lion_faces(own, b, parts, bare, clay):
    """the measured face of the lion in place of the kit's: broad blunt muzzle, smooth sides, calm brow, sockets. It hangs at the hinge of the creature's own jaw and is turned as its head is.
    size = against the old head, long = the muzzle, nose = how wide it is at its tip, down = how far the bridge falls against the axis of the head"""
    load = lambda n: sys.modules.get("voxel" + n) or _load("voxel" + n, os.path.join(HERE, n + ".py"))             # noqa: E731
    kit, face = load("_kit"), load("_face")
    got, seats = {}, []
    for q in FACES:
        if "tones" in q:
            got.update(owl_face(own, q, parts))
            continue
        h, j, T, o = q["h"], q["j"], q["T"], {**dict(size=.82, long=1.0, nose=1.0, down=16, gape=1.0), **LIONS.get(own.PID, {})}
        c = {n: tuple(full(flat(T[t]))) for n, t in dict(coat="coat", pale="light", nose="nose", mouth="gum", throat="pit", tongue="tongue", tooth="tooth").items()}
        c["lip"] = tuple(F.mix(A(K_dark(T["light"]), float), (22, 14, 38), .80))
        if q["snout"]:
            c["mask"] = tuple(full(flat(q["snout"][-1])))
        a = kit.Animal(own.PID, c)
        k, tags = h.k * o["size"] * q["w"] ** .5, h.tags
        eye = parts.get("Eye" + tags[0] + "Glow")
        light = eye.glow if eye is not None and getattr(eye, "glow", None) is not None else (120, 220, 255)
        gape = math.degrees(math.acos(np.clip((np.trace(h.R.T @ j.R) - 1) / 2, -1, 1)))
        f = face.cat_face(a, h.at(own.HINGE if hasattr(own, "HINGE") else q["hinge"]), B=k, R=h.R @ K.turn((o["down"], 0, 0)), gape=gape * o["gape"], light=light, part=h.part, jaw=j.part, tags=tags, crown=True, tusk=o.get("tusk", (1, 1)))
        made = a.all()
        for n, ps in made.items():
            fr, y0 = (f.jaw, -.33) if n.startswith(j.part) else (f, .755)
            for g in ps if o["long"] != 1 or o["nose"] != 1 or o.get("wide", 1) != 1 else ():
                v = (A(g["V"]) - fr.o) @ fr.R / fr.k
                t = np.clip((y0 - v[:, 1]) / .8, 0, 1.1)
                v[:, 0] *= (1 - (1 - o["nose"]) * t) * o.get("wide", 1)          # wide = the whole face broader ("face isnt wide enough", the owner on the wolf)
                v[:, 1] = np.where(v[:, 1] < y0, y0 - (y0 - v[:, 1]) * o["long"], v[:, 1])
                g["V"] = v @ fr.R.T * fr.k + fr.o
            got.setdefault(n, []).extend(ps)
        for root in (h.part, j.part):
            shells = []
            for polys in ([p for m in clay.forms if m.get("lion") and m["part"] == root for p, _, _ in clay.sides(dict(m, solid=True))[0]], [A(g["V"])[list(f_)] for g in made[root] for f_ in g["F"]]):
                v, ix = [], []
                for p in polys:
                    ix.append(tuple(range(len(v), len(v) + len(p))))
                    v += [tuple(x) for x in p]
                shells.append(BVHTree.FromPolygons(v, ix))
            seats.append((root, *shells, h.k, lambda v, f=f, r=root: ((v - f.o) @ f.R / f.k)[:, 1] if r[0] == "H" else np.zeros(len(v)), clay.__dict__.get("steps_", {}), f.pits))
    for s in seats:
        reseat(parts, *s)
    return {n: (pieces_of(parts[n]) if n in parts and parts[n].faces and n not in bare and not n.startswith(("Eye", "Lid")) else []) + q for n, q in got.items()}


def owl_face(own, q, parts):
    """an owl: two round discs in steps, turned a little to the sides so that they meet in a ridge, one large round eye deep in the middle of each, a slanting brow (the owner, 29 December: "the owl is
    wrong": smooth plates had cut its eyes in half). q = the frame of the head, the tones, brow = None where horns grow over the eyes"""
    kit, f = sys.modules.get("voxel_kit") or _load("voxel_kit", os.path.join(HERE, "_kit.py")), q["h"]
    a = kit.Animal(own.PID, {n: tuple(flat(t) if min(flat(t)) > 190 else full(flat(t))) for n, t in q["tones"].items() if t is not None})        # white stays white
    k, wide, light = f.k, .54, parts["EyeLGlow"].glow
    for s, tag in ((1, "L"), (-1, "R")):
        g = math.radians(11)
        n, t = f.R @ A((s * math.sin(g), -math.cos(g), 0)), f.R @ A((math.cos(g), s * math.sin(g), 0))
        R = np.stack([n, t, f.R[:, 2]], 1)                  # x to the front, y to the creature's left, z up
        b = a.block(f.part, f.at((0, q["y"], .02)), R, .32, False, k)
        for r, front, tone in ((.52, .06, "rim"), (.45, .13, "disc"), (.345, .19, "heart")):
            ring = [(max(-.012, .375 + r * math.cos(w)) * s, r * .97 * math.sin(w)) for w in 2 * np.pi * (np.arange(20) + .5) / 20]
            b.outline((-.34, front), ring if s > 0 else ring[::-1], tone)
        if q["tones"].get("brow") is not None:
            for i in range(6):                              # low at the beak, high at the temple
                b.outline((0, .30 - .008 * i), [((x + .02) * s, z) for x, z in ((.105 * i, .15 + .045 * i), (.105 * i + .112, .15 + .045 * i), (.105 * i + .112, .29 + .045 * i), (.105 * i, .29 + .045 * i))], "brow")
        cells, o, _ = b.cells()
        at = b.at((0, .385 * s, .0))
        c = np.argwhere(cells > 0)
        near = (np.abs((c[:, 1] + .5) * b.h + o[1] - .385 * s) < .1) & (np.abs((c[:, 2] + .5) * b.h + o[2]) < .1)
        at = at + n * ((c[near, 0].max() + 1) * b.h + o[0]) * k
        pit = kit.Socket(at, n, s, wide * k, V_.OWL, f.R[:, 2], .15 * wide * k, tag, room=.008, open_=(1.07, 1.09), sink=.004)
        a.pits.append((f.part, pit))
        a.see(f.part, tag, V_.eye(pit.floor + n * .004, n, s, light, a.tones["heart"], wide * k, V_.OWL, f.R[:, 2]))
    return a.all()


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    sys.modules[name] = m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def slim(b, clay):
    """the owner on the first round (28 December): the faces were fat, those of the reference are athletic. Every finished head is drawn in along the axes of its own grid: narrower, most
    of all at the nose and at the jaw, its lower face less deep. What stands off the skull (ears, horns) only moves in with it. Width falls evenly along the head, so each step stays flat"""
    k, parts = HOW.get("slim", 1.0), b.pet.parts
    if not k or FACES or re.match(HOW.get("smooth", "-"), "Head"):             # a head without steps has its measures from version B
        return

    def under(n, root):
        while n in parts and n != root:
            n = parts[n].parent
            if n is None or re.match(r"Head[LR]?$", n) and n != root:
                return False
        return n == root
    for root in [n for n in parts if re.match(r"Head[LR]?$", n)]:
        mine = [q for q in clay.__dict__.get("grids_", {}).get((root, sum(m["part"] == root and kind(m) == "block" for m in clay.forms)), []) if hasattr(q, "own")]
        if not mine:
            continue
        g = max(mine, key=lambda q: q.solid.sum())
        R = g.R * np.sign(g.R[(0, 1, 2), (0, 1, 2)])        # x to its left, y to the back, z up
        inside = (g.lo + (np.argwhere(g.solid) + .5) * g.h) * np.sign(g.R[(0, 1, 2), (0, 1, 2)])
        lo, hi = np.quantile(inside, .01, axis=0), np.quantile(inside, .99, axis=0)
        mid, half = (lo[0] + hi[0]) / 2, (hi[0] - lo[0]) / 2
        eye = [(e["o"] - g.o) @ R for e in eyes_of(root)]
        level = np.mean([q[2] for q in eye]) if eye else lo[2] * .4 + hi[2] * .6
        eyes_y = np.mean([q[1] for q in eye]) - .10 if eye else lo[1] * .5 + hi[1] * .5

        def narrow(q):
            q = (q - g.o) @ R
            front, low = np.clip((hi[1] - q[:, 1]) / (hi[1] - lo[1]), 0, 1.1), np.clip((level - q[:, 2]) / max(level - lo[2], .1), 0, 1.4)
            s = 1 - k * (HOW.get("side", .16) + HOW.get("nose", .17) * front + HOW.get("chin", .15) * low)
            x = q[:, 0] - mid
            x = np.where(np.abs(x) < half, x * s, x - np.sign(x) * half * (1 - s))
            z = np.where(q[:, 2] < level, level + (q[:, 2] - level) * (1 - k * HOW.get("deep", .15)), q[:, 2])
            y = np.where(q[:, 1] < eyes_y, eyes_y + (q[:, 1] - eyes_y) * HOW.get("blunt", 1), q[:, 1])           # a shorter snout
            return np.c_[x + mid, y, z] @ R.T + g.o
        for n, p in parts.items():
            if p.verts and under(n, root) and not n.startswith("Bird"):
                for q, v in zip(p.verts, narrow(A([tuple(q) for q in p.verts]))):
                    q[:] = v


def fixes():
    """the files _fix_*.py: what the audit of all 141 (30 December) repaired on single creatures, one file for each kind of animal. ALL = {Id: function of the Air of _hover.py}, HAIR = {Id: function -> {part: pieces}}"""
    import glob
    return [importlib.import_module(os.path.basename(f)[:-3]) for f in sorted(glob.glob(os.path.join(HERE, "_fix_*.py")))]


def run(own, mode, out):
    """as run() of the kit: parts, hinges, effect places and the box come from the carved builder, the creature's own file fills them"""
    pid, grey = own.PID, mode != "colour"
    S.new_scene()
    b = BM.load(os.path.join(ART, "beasts", pid + ".py"), pid).build()
    parts = b.pet.parts
    v = np.vstack([A([tuple(q) for q in p.verts]) for p in parts.values() if p.kind != "lid" and p.verts])
    low, top = v.min(0), v.max(0)
    off, air, new, spots = A([(low[0] + top[0]) / 2, (low[1] + top[1]) / 2, low[2]]), {}, {}, None
    carved = {n: [list(q) for q in (p.verts, p.faces, p.cols)] for n, p in parts.items()}
    for p in parts.values():
        if p.kind == "part" and p.pivot is None and p.verts:
            w = A([tuple(q) for q in p.verts])
            p.pivot = Vector((w.min(0) + w.max(0)) / 2)
    w = np.vstack([A([tuple(q) for q in p.verts]) for n, p in parts.items() if p.kind == "part" and p.verts and re.match(r"(Body|Belly|Chest|Neck|Head|Jaw|Leg|Shin|Coil)", n)])
    STEP[0] = max(np.ptp(w[:, 1]), np.ptp(w[:, 2])) / HOW.get("count", 46 if b.pet.rarity in ("Common", "Uncommon") else 58) * (1 + .15 * HOW.get("lean", 0))
    clay = K.Clay(own.MIDDLE, getattr(own, "RISE", .24))
    STOUT[0] = 1 if re.search(r"\bpelt\(", open(os.path.join(FORM, pid + ".py"), encoding="utf-8").read()) else HOW.get("wide", WIDER)
    own.prepare(b, clay)
    if grey:
        for p in parts.values():
            if p.kind != "lid":
                K.empty(p)
    else:
        X.LEAN[0] = 2
        had = {n: len(p.faces) for n, p in parts.items()}
        X.eyes(b, own.EYE, own.PUPIL, own.FIERCE)
        floor = {n: (had.get(n, 0), len(p.faces)) for n, p in parts.items() if p.kind == "face" and not n.startswith("Eye")}
        X.LEAN[0] = 0
        for n in parts:
            if n.startswith("Head") and parts[n].kind in ("part", "glow"):
                K.empty(parts[n])
    own.sculpt(b, clay)
    if grey:
        for p in parts.values():
            if p.kind in ("glow", "face"):
                K.empty(p)
    for p in parts.values():                                # pictures of the skin only where write() lays them
        p.uvs = [[(0.0, 0.0)] * 3 for _ in p.faces]
    kept = {n: len(p.faces) for n, p in parts.items()}
    n = clay.put(b, (150, 150, 156) if grey else None)
    print("STEPS %.3f, triangles %d" % (STEP[0], sum(n.values())), dict(sorted(n.items())), flush=True)
    if grey:
        for p in parts.values():
            if p.kind in ("glow", "face"):
                K.empty(p)
                p.uvs = []
    else:
        for n, (a, z) in floor.items() if EYES or FACES else ():     # the dark floors of the fine eyes: drawn ones have none
            for w in ("faces", "cols", "uvs"):
                q = getattr(parts[n], w)
                setattr(parts[n], w, q[:a] + q[z:])
        stout_gear(b, clay, own)
        draw_eyes(b)
        import _hover
        a = _hover.Air(b, clay, kept)
        if "pieces" in ARGS:
            _hover.show(a)
            sys.exit()
        _hover.ALL.get(pid, lambda a: None)(a)              # what hovers over or beside it leaves it here: neither the box of the carved twin nor the narrow head nor the new face touches it
        import _fit
        if "asis" not in ARGS:
            _fit.auto(a, pid)                               # what it wears lies on its skin
            if BA.of(pid, "ALL"):                           # it calls the older repairs itself where it still wants them
                BA.of(pid, "ALL")(a)
            for m in fixes() if not BA.of(pid, "ALL") else ():         # and what the audit of 30 December found on this one
                m.ALL.get(pid, lambda a: None)(a)
        if "loose" in ARGS:
            _fit.report(a)
            sys.exit()
        air, new, spots = a.done()
        if air:                                             # where a thing was the outermost of the creature, the rest is not drawn out to its place
            v = np.vstack([A([tuple(p.verts[i]) for f in p.faces for i in f]) for p in parts.values() if p.kind != "lid" and p.faces])
            loose = a.lo < low + .05, a.hi > top - .05
            low, top = np.where(loose[0], np.maximum(low, v.min(0)), low), np.where(loose[1], np.minimum(top, v.max(0)), top)
        for n, p in parts.items() if abs(low[2]) < .05 else ():     # all soles stand in one plane, nothing reaches into the ground
            for q in p.verts if n.startswith(("Shin", "Leg", "Foot", "Talon")) else ():
                if q[2] < .035:
                    q[2] = low[2]
        slim(b, clay)
        moved = getattr(own, "MOVED", 0)                    # a creature that stands otherwise than its carved twin: its own joints, effect places and box; the number = how much larger it gets
        moved_ = moved or HOW.get("bald")                   # without its fur it has a size of its own: nothing is drawn out to the box of the carved twin
        if not moved_:
            K.draw_in(b, low, top)
        free = HOW.get("gentle") or any("tones" in q for q in FACES)             # an owl's beak is short, that of its carved twin was a lance
        if not moved_:
            BM.boxed(b, (low[0], min(q[1] for p in parts.values() if p.kind != "lid" for q in p.verts), low[2]) if free else low, top)
    for n, p in parts.items() if HOW.get("gentle") and not grey else ():
        if n.endswith("Face") and carved[n][1] and not p.faces and parts[n[:-4]].verts:             # a mouth without teeth: every part needs a surface, so a crumb lies inside the jaw
            c = np.mean([tuple(q) for q in parts[n[:-4]].verts], 0)
            q = [c + A(k) * .03 for k in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]
            write(b, n, [([q[i] for i in f], (190, 90, 100), 0) for f in ((0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2))])
    bare = {n for n, p in parts.items() if not p.faces}
    for n, (v, f, c) in carved.items() if not grey else ():
        if n in parts and f and not parts[n].faces and not (HOW.get("gentle") and re.match(r"(Head|Jaw)(Face)?$", n)):            # what the new body has swallowed whole comes back as it was carved
            print("STAYS CARVED:", n)
            parts[n].verts, parts[n].faces, parts[n].cols, parts[n].uvs = v, f, c, [[(0.0, 0.0)] * 3 for _ in f]
    for name, p in parts.items():
        if re.match(r"Eye.*Glow$", name) and getattr(p, "glow", None) is not None:
            p.glow = tuple(deeper(p.glow))
    if not grey:
        unflicker(parts)
        if air:
            unflicker(air)
    places = None
    if not grey and moved:
        w = A([tuple(q) for p in parts.values() if p.kind != "lid" for f in p.faces for q in (p.verts[i] for i in f)])
        off = A([0, (w[:, 1].min() + w[:, 1].max()) / 2, w[:, 2].min()])
        places = {n: A(tuple(p.pivot)) for n, p in parts.items() if p.pivot is not None}, {n: A(tuple(q)) for n, q in b.emit.items()}, moved
    done = {n: q for n, q in ((n, pieces_of(p)) for n, p in parts.items()) if q}
    if FACES and not grey:
        faces = lion_faces(own, b, parts, bare, clay)      # it also moves what sits on the head
        done = {n: q for n, q in ((n, pieces_of(p)) for n, p in parts.items()) if q}
        done.update(faces)
    if not grey:
        import _manes
        if not HOW.get("bald"):
            done.update(_manes.ALL.get(pid, dict)())
        for m in fixes() if not HOW.get("bald") else ():
            done.update(getattr(m, "HAIR", {}).get(pid, dict)())
        if BA.of(pid, "HAIR"):
            done.update(BA.of(pid, "HAIR")(done))
        done.update({n: pieces_of(p) for n, p in air.items()})
        BA.finish(pid, done, own, new, carved)
        moved_spots = getattr(sys.modules.get("_mold"), "SPOTS", None)         # effect places that went along with a new horn or tail
        spots = {**(spots or {}), **moved_spots} if moved_spots else spots
    return FI.save(pid, done, off, out, not grey, {n: p.parent for n, p in parts.items()}, free=bool(HOW.get("gentle")) or any("tones" in q for q in FACES), places=places, new=new, bare=bool(HOW.get("bald")), **(dict(spots=spots, loose=loose) if air else dict(spots=spots) if spots else {}))


def deeper(c):
    """the light of an eye: Neon washes every colour out, so it starts fuller; a white light stays white"""
    c = A(c, float)
    v, lo = c.max(), c.min()
    k = (v - lo) / max(v, 1)
    return c if k < .12 else (v - (v - c) * max(1, .80 / k)) * .94


def stage():
    """the light of the reference: soft and from the front, so that every step shows on a dark ground"""
    F.stage()
    sc = bpy.context.scene
    sun = bpy.data.objects["sun"]
    sun.data.energy, sun.data.angle = 2.3, math.radians(8)
    sun.rotation_euler = Vector((-.55, .62, -.72)).to_track_quat("-Z", "Y").to_euler()
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.93, .95, 1, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = .62


def game(o, glow):
    """the light of the hub as _studio.py has it (fitted to pictures from there): no shade in corners, so the paint has to show the steps"""
    me = o.data
    a = me.color_attributes[0]
    c, n = np.empty(len(a.data) * 4, "f4"), np.empty(len(me.loops) * 3, "f4")
    a.data.foreach_get("color", c)
    me.corner_normals.foreach_get("vector", n)
    c, n, loop = c.reshape(-1, 4)[:, :3].astype(float), n.reshape(-1, 3), np.empty(len(me.loops), "i4")
    me.loops.foreach_get("vertex_index", loop)
    c = c if a.domain == "CORNER" else c[loop]
    if not glow:
        n = n @ A(o.matrix_world.to_3x3().normalized()).T
        up = np.clip(n @ A((.20, -.15, .97)), 0, 1)[:, None]
        c = c * .93 * (A((.775, .869, .922)) * (1 - up) + A((1.013, 1.110, 1.151)) * up)
        mean = (c @ A((.3, .59, .11)))[:, None]
        c = (mean + (c - mean) * 1.386 - .5) * 1.337 + .559
        c = np.where(c > .6, .6 + .37 * np.tanh((c - .6) / .37), np.clip(c, 0, 1)) / .93
    c = np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
    me.color_attributes.new("lit", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.c_[c, np.ones(len(c))].astype("f4").ravel())
    name = "game_glow" if glow else "game"
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        t, l = m.node_tree.nodes, m.node_tree.links
        e, v = t.new("ShaderNodeEmission"), t.new("ShaderNodeVertexColor")
        v.layer_name = "lit"
        l.new(e.outputs[0], t["Material Output"].inputs[0])
        if glow:
            l.new(v.outputs[0], e.inputs[0])
        else:
            i, x = t.new("ShaderNodeTexImage"), t.new("ShaderNodeMix")
            i.image = bpy.data.images.load(os.path.join(HERE, "mottle.png"))
            x.data_type, x.blend_type = "RGBA", "MULTIPLY"
            x.inputs[0].default_value = 1
            l.new(v.outputs[0], x.inputs[6])
            l.new(i.outputs[0], x.inputs[7])
            l.new(x.outputs[2], e.inputs[0])
    me.materials.clear()
    me.materials.append(m)


def pictures(pid, out, wide=((38, 12), (90, 6), (0, 6)), near=((0, 4), (38, 10))):
    S.STUD_TEX = os.path.join(HERE, "mottle.png")
    F.OUT = out
    stage()
    _, obs, d = F.load(pid, None)
    bpy.context.view_layer.update()
    lights = {q["name"]: q.get("glow_color") for q in d["parts"] if q["kind"] == "glow"}
    for o in obs:
        if o.name.split(".")[0] not in lights:              # lights keep the shining material that load() gave them
            game(o, False)
    at = lambda names: [tuple(o.matrix_world @ v.co) for o in obs if o.name.split(".")[0] in names for v in o.data.vertices]      # noqa: E731
    head = A(at(("Head", "Jaw")) or at([o.name.split(".")[0] for o in obs]))
    lo, hi = head.min(0), head.max(0)
    got = [F.fit(obs, e, y, 1000, 900) for y, e in wide]
    for yaw, e in near:
        F.camera((lo + hi) / 2, np.linalg.norm(hi - lo) * .86, e, yaw, 1000, 900, 70)
        got.append(F.shoot())
    return got


def main_(own):
    mode = next((a for a in ("body", "grey", "colour") if a in ARGS), "colour")
    HOW["body"] = mode == "body"
    out = os.path.join(QA, "tmp") if mode != "colour" else os.path.join(F.ROOT, "assets", "models", "BeastsVoxel")
    run(own, mode, out)
    g = pictures(own.PID, out)
    F.save(np.vstack([np.hstack([g[2], g[3]]), np.hstack([g[1], g[4]]), np.hstack([g[0], g[0]])])[900:] if 0 else np.vstack([np.hstack([g[1], g[3]]), np.hstack([g[0], g[4]])]),
           os.path.join(QA, own.PID + ("" if mode == "colour" else "_" + mode) + ".jpg"))


ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if __name__ == "__main__":
    os.makedirs(os.path.join(QA, "tmp"), exist_ok=True)
    HOW.update(OWN.get(ARGS[0], {}))
    HOW["bald"] = BA.of(ARGS[0]) is not None                # the files of single creatures ask for it while they load
    for m_ in fixes():
        HOW.update(getattr(m_, "OWN", {}).get(ARGS[0], {}))
    HOW.update(dict(bald=1, smooth=".|Ear", wide=1) | BA.of(ARGS[0]) if BA.of(ARGS[0]) is not None else {})
    HOW.update({k: float(v) if re.fullmatch(r"-?[\d.]*\d", v) else v for k, v in (a.split("=", 1) for a in ARGS if "=" in a)})
    listen()
    BA.listen()
    K.main = main_
    runpy.run_path(os.path.join(FORM, ARGS[0] + ".py"), run_name="__main__")
