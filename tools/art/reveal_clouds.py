"""reveal_clouds (owner, 2026-12-22: "I just dont really like the looks of the clouds in the reveal"): the clouds of the pet reveals in the
films' own style, heaps of soft-edged blocks fused into closed skins (blockkit, film_clouds). reveal_sets.py puts them into its packs in
place of the voxel stacks (Shared) and the round billows (Storm). Each returns a worldkit Mesh in Roblox space, front +Z."""
import numpy as np

import worldkit as K
from blockkit import LAMPS, Heap, lit, split
from film_clouds import DAY, Pile, air

STORM = ((54, 52, 96), (112, 110, 164), (146, 146, 198), (252, 252, 255))     # its light is painted on: the plain's own is too dim for it


def rbx(mesh, dark=.66, sun=(-.36, -.42, .84)):
    """blockkit's front -Y, up +Z -> front +Z, up +Y. The light on it is painted on, from above, a little left and in front: `dark` = what is
    left of a block's colour on its side away from that; what turns in the film takes it from straight above"""
    v, f, c, n = (np.asarray(q) for q in mesh)
    k = np.clip((n @ np.array(sun) + .55) / 1.35, 0, 1)
    c = c * (dark + (1 - dark) * k * k * (3 - 2 * k))[:, None]
    to = lambda p: np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1)                  # noqa: E731
    return K.Mesh(to(v).tolist(), [tuple(int(i) for i in q) for q in f], [(230, 234, 255)] * len(f), round=(c.tolist(), to(n).tolist()))


GLOOM = (((.25, .4, -1), .62), ((-.5, 1, .1), .16)), (.62, .68, 1, .42), (.42, .4, .9, .3)     # the storm: moonlight from above, violet seams


def soft(mesh, more=1.0, lamps=LAMPS):
    """owner, 2026-12-23: "I really liked that look of the clouds, for other parts pf the game": their light baked in (blockkit.lit), warm
    heads and blue seams. more = how many times its triangles it may have, so that the light has corners to lie on"""
    size = np.ptp(mesh[0], axis=0).max()
    most = size / 12 if more > 1 else size
    while more > 1 and len(split(mesh, most)[1]) > more * len(mesh[1]):
        most *= 1.15
    return rbx(lit([mesh], most=most, reach=size / 3, lamps=lamps)[0], 1)


def billow(p, c, s, out, n, small=0, k=(.4, .66)):
    """a puff of cloud: a big block with n smaller ones crowded on its upper and outer side, `small` crumbs on those. Every one is turned
    and sized its own way: even rows of them read as a stone wall"""
    r = p.r
    out = np.array(out, float) / np.linalg.norm(out)
    p.put(*c, s, (r.uniform(.94, 1.2), r.uniform(.9, 1.08), r.uniform(.8, 1)))
    turn = r.uniform(0, 7)
    for i in range(n):
        a = turn + i * 2 * np.pi / n + r.uniform(-.35, .35)
        d = .75 * out + np.array((np.cos(a), .3 * np.sin(a), .8 * np.sin(a) + .28))
        d /= np.abs(d).max()
        t = s * r.uniform(*k)
        q = np.array(c) + d * s * .5 * r.uniform(.84, 1.04)
        p.put(*q, t, (r.uniform(.9, 1.2), 1, r.uniform(.84, 1.04)))
        if i < small:
            e = d + np.array((r.uniform(-.6, .6), -.3, .7))
            p.put(*(q + e / np.abs(e).max() * t * .52), t * r.uniform(.42, .6))


def bank(seed, heads):
    """a cloud wall for the distance, 340 wide: three heads of uneven height on one broad foot"""
    p = Pile(air(DAY, 300, 0, 1.25), seed, tilt=15, bevel=.2)
    r = p.r
    p.put(0, 16, 40, 1, (250, 60, 110))
    for k, (x, top, w) in enumerate(heads):
        billow(p, (x, 4, top - w * .8), w * 1.35, (0, -.6, 1), 3)
        billow(p, (x + r.uniform(-.2, .2) * w, 0, top * .5), w * 1.7, (.4 if k == 2 else -.4 if k == 0 else 0, -1, .3), 2)
    for i in range(5):
        s = r.uniform(66, 104)
        billow(p, (-142 + 71 * i + r.uniform(-12, 12), -18 + r.uniform(-8, 8), 16 + r.uniform(-8, 10)), s, (0, -1, .6), 1)
    return soft(p.mesh(), 1.5)


def storm(seed, heads, low=False):
    """the storm's wall and roof, 410 wide: the little cloud he picks, grown to a mountain"""
    p = Pile(air(STORM, 300, 10, 1.15), seed, tilt=17, bevel=.2)
    r = p.r
    deep = ((40, 38, 78), (92, 90, 142))
    p.put(0, 30, 96, 1, (320, 84, 190), deep)
    few = 1 if low else 0
    for i in range(4):                                          # the foot: broad, forward
        billow(p, (-148 + 99 * i + r.uniform(-14, 14), -r.uniform(6, 34), 30 + r.uniform(-10, 16)), r.uniform(96, 132), ((i - 1.5) * .3, -1, .5), 2, 0 if low else 1)
    for i in range(3):                                          # the belly
        billow(p, (-104 + 104 * i + r.uniform(-16, 16), r.uniform(-14, 8), 118 + r.uniform(-14, 18)), r.uniform(104, 138), ((i - 1) * .4, -1, .6), 4 - 2 * few)
    for x, top, w in heads:                                     # the towers
        billow(p, (x + r.uniform(-8, 8), 14, top - w * 1.05), w * 1.75, (x / 200, -.6, 1), 4 - few, 0 if low else 1)
        p.put(x + r.uniform(-.4, .4) * w, 18, top - w * .24, w * r.uniform(.9, 1.15))
    return soft(p.mesh(), 1, GLOOM)


def puff(seed, flip=1):
    """a loose lump, 20 studs: storm debris, spray, a nest"""
    p = Pile(air(DAY, 12, -12), seed, tilt=17, bevel=.2)
    for x, y, z, s in ((0, 0, 0, 11.5), (-5.6, -1.2, -1.8, 8.2), (5.8, 1, -1.2, 8.8), (1.2, -4.6, 1.2, 7.4), (-1, 4.6, -1.6, 8), (2.2, .6, 5.2, 7.2), (-3.4, .4, 3.8, 6)):
        p.put(flip * x, y, z, s)
    return soft(p.mesh())


def sea():
    """the cloud sea round the plain, 2000 across, a hole in the middle where the plain stands: rings of broad blocks on a floor"""
    p = Pile(air(DAY, 120, -70, 1.2), 5, tilt=6, bevel=.16)
    r = p.r
    deep = ((120, 136, 206), (176, 190, 238))
    for i in range(12):                                         # the floor: no hole to look through
        a = i * np.pi / 6
        p.h.add((645 * np.cos(a), 645 * np.sin(a), -84 + .4 * (i % 2)), (610, 372, 44), (0, 0, np.degrees(a)), deep, bevel=0)
    for ring, (d, n, s) in enumerate(((414, 13, 172), (548, 14, 226), (712, 15, 276), (862, 17, 296))):
        for i in range(n):
            a = 2 * np.pi * (i + .5 * (ring % 2) + r.uniform(-.14, .14)) / n
            w, t = s * r.uniform(.86, 1.12), r.uniform(74, 124) * (.8 + .1 * ring)
            x, y = d * np.cos(a), d * np.sin(a)
            p.h.add((x, y, -84 + t / 2 + r.uniform(-6, 8)), (w, w * r.uniform(.7, .92), t), (r.uniform(-3, 3), r.uniform(-3, 3), np.degrees(a) + r.uniform(-24, 24)))
            if (i + ring) % 2:
                q = w * r.uniform(.38, .52)
                p.h.add((x * .97, y * .97, -84 + t + q * .12), (q * 1.2, q, q * .7), (r.uniform(-5, 5), r.uniform(-5, 5), r.uniform(0, 90)))
    return soft(p.mesh())


GALE = (((66, 40, 146), (146, 92, 236)), ((192, 152, 252), (255, 242, 255)), ((112, 68, 206), (216, 168, 255)))    # foot, head of a ribbon's blocks: the plain is dim


def funnel(seed, arms):
    """one storey of the Epic's cyclone, 100 across, 44 high: ribbons of blocks that climb once round it, each in its own violet, so its turn is
    seen; smaller blocks tear off their outer side, leaning back. A closed ring: the lens stands inside it too"""
    h = Heap(None, .17)
    r = np.random.default_rng(seed)
    n, way = 8, .68                                             # blocks in a ribbon, and how much of the way round it climbs
    for i in range(arms):
        tone = GALE[(i + seed) % 3]
        for j in range(n):
            u = (j + .5) / n
            a = 2 * np.pi * (u * way - i / arms)
            big = np.sin(np.pi * (.12 + .8 * u)) ** .6
            R, z = 42 + r.uniform(-1.5, 1.5) + 5 * (u - .5), -16 + 32 * u + r.uniform(-1, 1)
            t = 23 * (.6 + .5 * big) * (1.5 if arms == 2 else 1)
            turn = np.degrees(a) + 90 + r.uniform(-7, 7)
            h.add((R * np.cos(a), R * np.sin(a), z), (31 * r.uniform(.94, 1.08), 13 * r.uniform(.8, 1.3), t), (r.uniform(-6, 6), -13 + r.uniform(-4, 4), turn), tone)
            if (j + i) % 2:
                q, b = r.uniform(9, 14), a - r.uniform(.1, .3)
                h.add(((R + 8.5) * np.cos(b), (R + 8.5) * np.sin(b), z + r.uniform(-.2, .35) * t), (q * 1.7, q, q), (r.uniform(-12, 12), -20 + r.uniform(-8, 8), turn - 16), tone)
    return rbx(h.mesh(), .6, (0, 0, 1))


def limb(points, wide, deep, tone, tip=False):
    """a crooked bar through the points, every section shared by the two pieces that meet there, so it never comes apart: verts, faces, colours,
    normals in Roblox axes. wide, deep = its size at each point; tone(point) its colour; tip = the last section shrinks to a point"""
    P = np.array(points, float)
    n = len(P)
    way = np.array([(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]) for i in range(n)])
    way /= np.linalg.norm(way, axis=1)[:, None]
    out = np.array([p * (1, 0, 1) for p in P]) if np.abs(P[:, 2]).max() > 20 else np.tile((0., 0, 1), (n, 1))    # round a middle line, or flat
    out /= np.linalg.norm(out, axis=1)[:, None]
    side = np.cross(way, out)
    side /= np.linalg.norm(side, axis=1)[:, None]
    ring = [[P[i] + side[i] * wide[i] / 2 * x + out[i] * deep[i] / 2 * y for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for i in range(n)]
    if tip:
        ring[-1] = [P[-1]] * 4
    V, F, C, N = [], [], [], []
    def face(q, away):
        q = [np.array(v) for v in q]
        m = np.cross(q[1] - q[0], q[2] - q[0]) + np.cross(q[2] - q[0], q[3] - q[0])
        if m @ away < 0:
            q, m = q[::-1], -m
        k = [i for i in range(4) if np.linalg.norm(q[i] - q[i - 1]) > 1e-6]
        F.append([len(V) + i for i in range(len(k))])
        V.extend(q[i] for i in k)
        C.extend(tone(q[i]) for i in k)
        N.extend([m / max(np.linalg.norm(m), 1e-9)] * len(k))
    for i in range(n - 1):
        mid = (P[i] + P[i + 1]) / 2
        for j in range(4):
            q = (ring[i][j], ring[i][(j + 1) % 4], ring[i + 1][(j + 1) % 4], ring[i + 1][j])
            face(q, np.mean(q, 0) - mid)
    face(ring[0], -way[0])
    if not tip:
        face(ring[-1], way[-1])
    return V, F, C, N


def neon(limbs):
    V, F, C, N = [], [], [], []
    for v, f, c, n in limbs:
        F += [tuple(i + len(V) for i in q) for q in f]
        V += v
        C += c
        N += n
    return K.Mesh(np.array(V).tolist(), F, [(230, 234, 255)] * len(F), round=(np.array(C, float).tolist(), np.array(N).tolist()))


def bolt():
    """a fork of lightning, 150 tall, for Neon: one crooked bar without a gap, three branches growing out of its corners"""
    def tone(p):
        u = float(np.clip(p[1] / 150, 0, 1))
        return tuple(np.array((168, 112, 255)) * (1 - u) + np.array((255, 236, 255)) * u)
    main = [(8, 150, 0), (-9, 121, 0), (6, 110, 0), (-15, 78, 0), (3, 66, 0), (-11, 32, 0), (1, 0, 0)]
    out = [limb(main, (10, 11, 10, 10, 8.5, 7, 1), (7, 7, 7, 6, 6, 5, 1), tone, True)]
    for way in ([(-13, 80, 0), (-30, 56, 0), (-24, 46, 0), (-34, 22, 0)], [(-7, 121, 0), (17, 100, 0), (12, 90, 0), (24, 66, 0)], [(-10, 34, 0), (14, 20, 0), (11, 13, 0), (19, -2, 0)]):
        out.append(limb(way, (6.5, 5.5, 4.5, 1), (5, 4.5, 4, 1), tone, True))
    return neon(out)


def gleam(seed, turns=1.25):
    """the lightning wound round one storey of the cyclone, for Neon: a crooked bar half sunk into its blocks, so its turn is seen from far off"""
    from film_props import glow
    r = np.random.default_rng(seed)
    n = 22
    hot, cold = glow((255, 226, 255)), glow((190, 92, 255))
    P, W = [], []
    for i in range(n + 1):
        u = i / n
        a, R = 2 * np.pi * turns * u, 49.5 + r.uniform(-1.2, 1.2)
        P.append((R * np.cos(a), -17 + 34 * u + (4.2 if i % 2 else -4.2) * r.uniform(.5, 1.2), R * np.sin(a)))
        W.append(1.4 + 5.2 * np.sin(np.pi * u) ** .7)
    tone = lambda p: tuple(np.array(cold) + (np.array(hot) - np.array(cold)) * (1 - min(1, abs(p[1]) / 17)))    # noqa: E731
    return neon([limb(P, W, [9] * (n + 1), tone)])
