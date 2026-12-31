"""CoilSnail of plates (docs/VOXEL_LOOK.md, 8h): its shell is the largest of it: a copper coil, wide at the ground, that winds up in four turns and leans back a little, one unbroken band of light between them; a long flat
violet foot with a wavy edge, out of which back, neck and head rise in one curve; a long low head with four thin feelers, the upper two with a small lamp.    python tools/art/beasts_plates/CoilSnail.py"""
import numpy as np
from _plates import A, Line, Pet, turn, unit
from SpiralNautilus import lay, plates

VIEW, HEAD = 52, ((.05, -2.6, 2.75), 1.35)
POSES = {"crawl": {"Body": (0, 0, 5), "Head": (6, 0, -9), "Tail": (0, 0, -16), "Shell": (0, 0, 20), "EarL": (0, 0, 12), "EarR": (-10, 0, 0)},
         "attack": {"Body": (-5, 0, 0), "Head": (-12, 0, 0), "Jaw": (20, 0, 0), "Tail": (12, 0, 0), "Shell": (0, 0, -20), "EarL": (-18, 0, 0), "EarR": (-18, 0, 0)}}
TONES = dict(copper=(236, 96, 28), bright=(255, 176, 66), armour=(112, 78, 134), brow=(74, 44, 92), deep=(52, 22, 44), skin=(255, 196, 82), face=(255, 206, 98), cream=(255, 242, 214), mouth=(206, 28, 48), horn=(214, 88, 30))
LIGHT = (60, 230, 255)
WIDE, TURNS, LESS, RISE, LEAN = .60, 3.8, 1.48, 2.30, turn(x=-12)       # half as thick as this is the coil at the ground, so many turns, so much thinner with each, it rises by so many halves a turn, and leans back
STAIR = A([(1, -.62), (1, .62), (.80, .62), (.80, 1), (-1, 1), (-1, -1), (.80, -1), (.80, -.62)])                # the outline of the coil: (outwards, up), its outer corners one step


def coil(p, part, stations, tone, colour=None):
    """a winding of blocks that hang together at their corners, so that no gap and no splinter opens between them: stations = [(place, frame, outline), ...]; each block is dark behind and light in front"""
    rings = [o + P @ R[:, [0, 2]].T for o, R, P in stations]
    V = np.concatenate([np.stack([a, np.roll(a, -1, 0), np.roll(z, -1, 0), z], 1) for a, z in zip(rings, rings[1:])]).reshape(-1, 3)
    N = np.repeat(unit(np.cross(V[2::4] - V[::4], V[3::4] - V[1::4])), 4, 0)
    if colour:
        p.glow[part] = tuple(colour)
    C = p.plain(tone, V, N) * np.tile(A([.84, .84, 1.04, 1.04]), len(V) // 4)[:, None]
    p.parts.setdefault(part, []).append(dict(V=V, F=np.arange(len(V)).reshape(-1, 4), C=np.clip(C, 0, 255), U=np.zeros((len(V), 2)), smooth=False))


def build():
    p = Pet("CoilSnail", TONES, .10)
    m, o = p.mid, p.hinge["Shell"] * (1, 1, 0) + (0, .10, .92)
    p.fade["copper"] = "bright", (0, 0, 1.4), (0, 0, 4.2)
    # the shell: eight blocks a turn; below its first turn it winds into the back
    k = lambda a: LESS ** -max(a, 0)                                                                            # noqa: E731
    far = lambda a: 1.62 * WIDE * k(a) * (1 + .8 * min(a, 0))                                                   # noqa: E731
    high = lambda a: WIDE + RISE * WIDE * ((1 - k(a)) / np.log(LESS) + min(a, 0))                               # noqa: E731
    way = lambda a: A(np.sin(2 * np.pi * a), -np.cos(2 * np.pi * a), 0)                                         # noqa: E731
    R = lambda a: LEAN @ np.stack([way(a), np.cross((0, 0, 1), way(a)), (0, 0, 1)], 1)                          # noqa: E731    outwards, along, up
    spot = lambda a, out, up: o + LEAN @ (way(a) * out + (0, 0, up))                                            # noqa: E731
    turns = np.arange(-.5, TURNS + .01, .125)
    coil(p, "Shell", [(spot(a, far(a), high(a)), R(a), STAIR * WIDE * k(a)) for a in turns], "copper")
    band = [(spot(a, 0, (high(a) + high(a + 1)) / 2), R(a), A([(.2, -.5 * WIDE * k(a)), (out, -.5 * WIDE * k(a)), (out, .5 * WIDE * k(a)), (.2, .5 * WIDE * k(a))])) for a in turns if a < TURNS - .95 for out in [(far(a + 1) + WIDE * k(a + 1)) * .97 * (1 + .6 * min(a, 0))]]
    coil(p, "ShellGlow", band, "deep", LIGHT)
    top = high(TURNS) + WIDE * k(TURNS)
    p.block("Shell", spot(0, 0, top - .05), lay(LEAN), .10).slab([(-.2, .45, -.45, .45), (.1, .45, -.45, .45)], .2, "armour")
    lamp = spot(0, 0, top + .33)
    p.light("ShellGlow", LIGHT, lamp, LEAN, .11).egg((0, 0, 0), .36, power=2.2)
    # the foot: two flat sheets with a wavy edge, the pale one wider; its end belongs to the tail
    flat = A([(0, 0, 1), (0, -1, 0), (1, 0, 0)]).T
    y = np.linspace(-2.45, 3.52, 60)
    wave = lambda q, w: w * np.clip(1 - np.abs((q - .535) / 3.0) ** 2.8, .02, 1) ** .6 + .11 * np.sin(q * 5.2)  # noqa: E731    half its width at a place
    for part, a, z in (("Body", -2.45, 2.02), ("Tail", 1.90, 3.52)):
        q = y[(y >= a) & (y <= z)]
        for w, lo, hi, tone in ((1.42, .0, .16, "cream*.92"), (1.30, .13, .40, "armour")):
            p.block(part, (m, 0, .01 if part == "Body" else .025), flat, .085).outline((lo, hi), [*((-v, wave(v, w)) for v in q), *((-v, -wave(v, w)) for v in q[::-1])], tone)
    # back, neck and tail in one curve, the throat pale
    curve = Line([(m, 3.30, .36, .16, .14), (m, 2.50, .52, .44, .30), (m, 1.30, .68, .80, .50), (m, .10, .76, .92, .58), (m, -1.00, .92, .84, .60), (m, -1.62, 1.42, .70, .54), (m, -1.86, 2.10, .58, .48), (m, -2.02, 2.74, .54, .42)],
                 up=lambda s: (0, np.clip((s - .5) * 3, 0, 1), 1.05 - np.clip((s - .5) * 3, 0, 1)))
    c = curve.mark
    skin = dict(core="skin*.42", h=.12, rc=.7, edge=None, dull=.84, shine=.10)
    plates(p, "Tail", curve, (c[0], c[1], c[1] * .45 + c[2] * .55), "skin", gap=lambda i: int(i > 0), **skin)
    plates(p, "Body", curve, (c[1] * .5 + c[2] * .5, c[3], c[4], c[5], c[6], c[7]), "skin", gap=lambda i: int(i > 0), **skin, band=lambda i: dict(on="below", wide=.74, tone="cream", border="skin*.8", ends=1, long=1) if i > 1 else ())
    # the head: long and low, a flat brow of violet, a thin slit of a mouth with four small teeth
    b = p.block("Head", (m, -2.40, 2.84), turn(x=6), .08)
    b.box((-.64, .64), (-.40, .72), (-.32, .32), 0, "face").box((-.56, .56), (-.80, 0), (-.32, .16), 0, "face").box((-.48, .48), (-1.12, 0), (-.32, .08), 0, "face")
    b.box((.16, .32), (-1.2, -1.04), (-.16, 0), 0, cut=True, both=True).paint((.1, .4), (-1.05, -.9), (-.2, 0), "deep", both=True)
    q = p.block("Head", (m, -2.20, 3.18), turn(x=12), .08)
    q.box((-.72, .72), (-.40, .72), (-.08, .16), 0, "armour").box((-.48, .48), (-.64, .72), (0, .24), 0, "armour").box((-.16, .16), (-.96, .72), (0, .32), 0, "bright")
    p.eye([b, q], (m + .60, -2.70, 2.90), (1, -.85, .05), .72, (47, 215, 239), slant=14, brow=2.8, beam=2)
    j = p.block("Jaw", p.hinge["Jaw"], turn(x=13), .08)
    j.box((-.48, .48), (-.80, .3), (-.16, .08), 0, "face").box((-.40, .40), (-1.04, 0), (-.16, .08), 0, "cream").box((-.32, .32), (-.88, .3), (0, .2), 0, cut=True).paint((-.32, .32), (-.88, .3), (-.1, .01), "mouth")
    for e in (1, -1):
        p.fang("HeadFace", b.at((e * .36, -1.00, -.30)), np.eye(3), .24, .13), p.fang("JawFace", j.at((e * .32, -.88, .06)), turn(x=13), .16, .11, True)
        t = "LR"[e < 0]
        tip = A(m + e * 1.08, -3.22, 4.46)
        p.horn("Ear" + t, Line([(m + e * .40, -1.95, 3.10, .18), (m + e * .72, -2.02, 3.72, .16), (m + e * .98, -2.40, 4.22, .13), (*(tip + (0, .22, -.04)), .11)], up=(0, 1, 1.2)), 4, lambda i: "horn" if i < 3 else "bright", .10, 0, edge=None)
        p.light("Ear%sGlow" % t, LIGHT, tip, None, .07).egg((0, 0, 0), .17, power=2.2)
        p.horn("Head", Line([(m + e * .42, -3.10, 2.56, .11), (m + e * .72, -3.28, 2.42, .10), (m + e * .84, -3.46, 2.40, .08)], up=(0, 0, 1)), 2, lambda i: "horn", .14, 0, edge=None)
    p.speck("HeadGlow")
    return p, {"ShellTop": lamp}


if __name__ == "__main__":
    pet, moved = build()
    pet.save(moved)
