"""Section 1, Breeze Valley (Day 11, fat and cute; see tools/art/chunk.py)."""
from chunk import *          # noqa: F401,F403


@species
def SkyChick():
    """Duckling shape: a big square head on a fat egg of a body, a wide flat beak, stub wings, two thick orange feet."""
    p = chunk_pet("SkyChick", beak=(255, 150, 40), foot=(255, 138, 30), P2=(255, 200, 52))
    v = torso(p, (0, 0.1, 0.78), (0.56, 0.6, 0.48), belly="S")
    for s in p.sides():
        L = post_leg(p, s, "", 0.27, 0.04, 0.34, 0.13, "foot", foot=None, knee=False, toes=False)
        L.box((0.27, -0.12, 0.07), (0.19, 0.24, 0.075), "foot", rnd=0.03)
        for dx in (-0.075, 0.075):
            L.cut(s_box((0.27 + dx, -0.34, 0.06), (0.035, 0.07, 0.07)))
    h = head(p, (0, -0.22, 1.66), (0.58, 0.52, 0.48))
    face(p, 0.34, 1.74, EYE, blush="blush")
    h.box((0, -0.8, 1.52), (0.28, 0.17, 0.1), "beak", rnd=0.05)                               # wide flat beak
    h.stamp(["mmmmmm"], 0, 1.5, pal={"m": "foot"})
    h.box((0, -0.18, 2.16), (0.12, 0.16, 0.1), "P2", rnd=0.05)                                # down tuft
    h.box((0, -0.06, 2.26), (0.08, 0.12, 0.07), "P2", rnd=0.04)
    for s in p.sides():
        w = sculpt(p, p.part("WingL" if s > 0 else "WingR", motion="flap", pivot=(0.56, -0.16, 1.02)))
        w.box((0.63, 0.1, 0.86), (0.08, 0.3, 0.24), "P2", rnd=0.06, stud=True)
        w.box((0.63, 0.42, 0.8), (0.075, 0.1, 0.14), "P2", rnd=0.05)
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.66, 1.06)))
    t.box((0, 0.74, 1.1), (0.2, 0.13, 0.13), "P2", rnd=0.06)
    t.box((0, 0.86, 1.2), (0.13, 0.09, 0.09), "P2", rnd=0.04)
    return p


@species
def CloudPuppy():
    """A fat samoyed puppy: block head as wide as the body, pale blue muzzle and paws, floppy ears, curled plume tail, the
    sky-blue cloud collar with its gem."""
    p = chunk_pet("CloudPuppy", S2=(150, 200, 246), inner=(255, 190, 200), pad=(196, 222, 250), M=(226, 238, 255))
    v = torso(p, (0, 0.18, 0.84), (0.56, 0.6, 0.46))
    for s in p.sides():
        post_leg(p, s, "F", 0.36, -0.14, 0.52, 0.22, foot="pad")
        post_leg(p, s, "H", 0.36, 0.52, 0.52, 0.22, foot="pad")
    for i in range(14):                                                                      # fluffy cloud collar
        a = 2 * 3.14159 * i / 14
        import math
        v.ell((0.5 * math.cos(a), -0.36, 1.0 + 0.36 * math.sin(a)), (0.15, 0.13, 0.15), "S2")
    p.glowp("Body", (120, 200, 255)).blk((0.17, 0.1, 0.17), (0, -0.56, 0.72), rot=(0, 45, 0), pal="A")
    h = head(p, (0, -0.56, 1.52), (0.6, 0.48, 0.48))
    face(p, 0.35, 1.64, blush="blush")
    muzzle(h, (0, -1.08, 1.34), (0.27, 0.15, 0.17), "M")
    for s in p.sides():
        e = sculpt(p, p.part("EarL" if s > 0 else "EarR", parent="Head", motion="flop", pivot=(0.46, -0.5, 1.92)))
        e.cap((0.38, -0.5, 1.92), (0.5, -0.5, 2.2), 0.24, 0.1, "P", flat=(1, 0.6, 1))
        e.paint(s_box((0.45, -0.66, 2.04), (0.09, 0.09, 0.13), rnd=0.03), "inner")
    t = sculpt(p, p.part("Tail", motion="wag", pivot=(0, 0.74, 1.1)))
    t.box((0, 0.9, 1.26), (0.2, 0.16, 0.24), "P", rnd=0.1, stud=True)
    t.box((0, 0.76, 1.5), (0.19, 0.2, 0.15), "S2", rnd=0.09)
    return p
