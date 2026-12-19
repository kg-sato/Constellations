"""Sky Tree (upgrade hut) storyboard card -> qa/canvas/13-upgrade-hut/v1-storyboard.html.

Uses tools/storyboard_cards.py's check / card / smoke on one board defined here, without its main(): that main renumbers
the cards in qa/canvas/10-motion-storyboards, and this board belongs to its own feature folder.

    python tools/upgrade_hut_board.py            # check, write the card, smoke-run it in node
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import storyboard_cards as S  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "canvas" / "13-upgrade-hut" / "v1-storyboard.html"
W, H = 320, 180  # the card's panel in px (storyboard_cards' JS)

# branch colours (the screen's twigs): Pens = money green, Wings = sky cyan, Pets = violet; gold = owned
PEN, WING, PET, GOLD, LOCK = "#59e36b", "#4fd5ff", "#c37bff", "#ffd23f", "#dbe8ff"


def line(x1, y1, x2, y2, c, px=2.2, **kw):
    """a straight stroke from (x1, y1) to (x2, y2) (panel fractions) as a turned `ui` bar"""
    dx, dy = (x2 - x1) * W, (y2 - y1) * H
    el = {"t": "ui", "x": (x1 + x2) / 2, "y": (y1 + y2) / 2, "w": math.hypot(dx, dy) / W, "h": px / H,
          "rot": math.degrees(math.atan2(dy, dx)), "fill": c}
    el.update(kw)
    return el


# ------------------------------------------------------------------------------------------------ the world (Part A)

def world_tree(lit=0.0, open_=0.45, glow=False):
    """the hut: a deck, a bark trunk, a crown of feathers (a wing pair), the floating sign"""
    els = [
        {"t": "ui", "x": 0.62, "y": 0.9, "w": 0.46, "h": 0.07, "fill": "#efe3c4"},
        {"t": "ui", "x": 0.62, "y": 0.6, "w": 0.055, "h": 0.5, "fill": "#b07a46"},
        line(0.62, 0.84, 0.55, 0.88, "#b07a46", 6), line(0.62, 0.84, 0.69, 0.88, "#b07a46", 6),
        {"t": "wings", "x": 0.62, "y": 0.36, "s": 0.4, "c": "#fff4d6", "open": open_},
        {"t": "text", "x": 0.62, "y": 0.08, "v": "SKY TREE", "s": 0.07, "c": "#7fe9ff"},
        {"t": "text", "x": 0.62, "y": 0.15, "v": "Upgrades!", "s": 0.04, "c": "#ffffff"},
    ]
    for i, (x, y) in enumerate(((0.55, 0.33), (0.69, 0.31), (0.6, 0.24), (0.66, 0.4))):
        els.append({"t": "ring", "x": x, "y": y, "r": 0.025, "c": GOLD if lit > i / 4 else "#ffffff", "glow": glow, "lw": 2})
    return els


A1 = {
    "n": "Walk up", "d": 0.7, "bg": "hub",
    "shot": "Wide 3/4 of the hut, slow push in", "act": "Walks in from the left, slows, tips the head up at the tree",
    "ui": "The prompt 'Upgrade' bubble rises by the trunk (the only UI)", "vfx": "Feather motes drift off the crown",
    "sfx": "Leaf rustle, soft wind",
    "draw": world_tree() + [
        {"t": "bits", "kind": "feather", "dir": "down", "n": 6, "c": "#fff4d6", "sz": 0.03},
        {"t": "player", "x": 0.18, "y": 0.86, "s": 0.34, "wings": "#c9d2dc", "open": 0.4, "to": {"x": 0.43}, "e": "out"},
        {"t": "pill", "x": 0.75, "y": 0.62, "v": "E  Upgrade", "s": 0.035, "c": "#9dff3c", "sc": 0, "to": {"sc": 1}, "a": 0.6, "e": "back"},
    ],
}
A2 = {
    "n": "Touch the trunk", "d": 0.7, "bg": "hub",
    "shot": "Over the shoulder, closer; the camera eases in as the hand lands", "act": "Reaches out and lays a hand on the bark, head up",
    "ui": "None: the prompt fades as the hand lands", "vfx": "A ring of light where the hand touches",
    "sfx": "Wood creak, soft chime",
    "draw": [{"t": "cam", "x": 0.1, "y": 0.2, "v": "PUSH IN", "ang": 15}] + world_tree() + [
        {"t": "player", "x": 0.5, "y": 0.86, "s": 0.4, "wings": "#c9d2dc", "open": 0.4, "pose": "reach", "back": True, "up": 1},
        {"t": "ring", "x": 0.6, "y": 0.66, "r": 0.01, "to": {"r": 0.12}, "c": GOLD, "fade": True, "a": 0.45, "glow": True},
    ],
}
A3 = {
    "n": "Light climbs, crown opens", "d": 0.7, "bg": "hub",
    "shot": "Tilt up the trunk with the light to the crown", "act": "Looks up, mouth open; the free hand rises",
    "ui": "None", "vfx": "Light runs up the trunk; the feather crown spreads; the fruit lamps light one by one",
    "sfx": "Rising shimmer, big feather whoosh",
    "draw": [{"t": "cam", "x": 0.12, "y": 0.75, "v": "TILT UP", "ang": -60}] + world_tree(lit=1, open_=0.45, glow=True)[:3] + [
        {"t": "wings", "x": 0.62, "y": 0.36, "s": 0.4, "c": "#fff4d6", "open": 0.4, "to": {"open": 1}, "a": 0.5, "e": "back"},
        {"t": "ring", "x": 0.62, "y": 0.8, "r": 0.03, "c": GOLD, "glow": True, "kf": {"y": [[0, 0.8], [0.55, 0.38], [1, 0.38]]}},
        {"t": "burst", "x": 0.62, "y": 0.36, "r": 0.3, "c": GOLD, "a": 0.55},
        {"t": "player", "x": 0.5, "y": 0.86, "s": 0.4, "wings": "#c9d2dc", "open": 0.5, "pose": "gasp", "face": "o", "up": 1, "look": 1},
    ],
}

# ------------------------------------------------------------------------------------------------ the screen (Part B)

TRUNK = (0.34, 0.95, 0.78)  # x, bottom y, top y
# twig: (name, colour, base x, node count drawn, owned) - the screen has one node per level (15 / 1 / 15 / 13 / 5)
TWIGS = [("SPACE", PEN, 0.1, 1, 0), ("INCOME", PEN, 0.21, 7, 2), ("TRAINING", WING, 0.34, 7, 3), ("LUCK", PET, 0.47, 6, 1), ("BAG", PET, 0.58, 5, 1)]


def node_xy(bx, i):
    """the i-th node of a twig: leaves alternate either side of the stem, climbing"""
    return bx + (0.028 if i % 2 else -0.028), 0.66 - i * 0.068


def tree_ui(owned_shift=None, grow=None, show_card=True):
    """the Sky Tree screen: dimmed world, title, trunk, boughs, twigs of nodes, the stat card. owned_shift = {twig: +n}"""
    owned_shift = owned_shift or {}
    tx, ty0, ty1 = TRUNK
    els = [{"t": "dim", "al": 0.35, "c": "#17305c"},
           {"t": "text", "x": 0.14, "y": 0.08, "v": "SKY TREE", "s": 0.085, "c": "#7fe9ff"},
           {"t": "pill", "x": 0.95, "y": 0.08, "v": "X", "s": 0.04, "c": "#ff5b5b", "fill": "#ff5b5b", "tc": "#ffffff", "rot": 8},
           {"t": "pill", "x": 0.6, "y": 0.08, "v": "$ 18.2K", "s": 0.035, "c": "#9dff3c"},
           line(tx, ty0, tx, ty1, "#b07a46", 9)]
    for name, col, bx, n, own in TWIGS:
        own += owned_shift.get(name, 0)
        els.append(line(tx, ty1, bx, 0.72, "#b07a46", 5))
        top = node_xy(bx, n - 1)[1]
        els.append(line(bx, 0.72, bx, top, "#f3e6c8", 2.4))
        els.append({"t": "pill", "x": bx, "y": 0.77, "v": name, "s": 0.024, "c": col, "fill": col, "tc": "#ffffff"})
        for i in range(n):
            x, y = node_xy(bx, i)
            done = i < own
            els.append(line(bx, y, x, y, GOLD if done else "#f3e6c8", 2))
            els.append({"t": "ring", "x": x, "y": y, "r": 0.026 if i < n - 1 else 0.034, "c": GOLD if done else (col if i == own else LOCK),
                        "lw": 4.5 if done else 2.4, "glow": done})
    if show_card:
        els += [{"t": "ui", "x": 0.83, "y": 0.56, "w": 0.3, "h": 0.8, "fill": "rgba(120,200,255,0.30)"},
                {"t": "ui", "x": 0.83, "y": 0.33, "w": 0.24, "h": 0.25, "fill": PEN},
                {"t": "rays", "x": 0.83, "y": 0.33, "r": 0.2, "al": 0.25},
                {"t": "text", "x": 0.83, "y": 0.33, "v": "$", "s": 0.12, "c": "#ffffff"},
                {"t": "text", "x": 0.83, "y": 0.52, "v": "PEN INCOME", "s": 0.05, "c": "#9dff3c"},
                {"t": "text", "x": 0.83, "y": 0.6, "v": "Lv 2 / 15", "s": 0.035, "c": "#ffffff"}]
    return els


def stat_row(cf=None, ct=None, a=0.0):
    if cf is None:
        return [{"t": "text", "x": 0.83, "y": 0.7, "v": "x1.45 > x1.75", "s": 0.045, "c": GOLD}]
    return [{"t": "text", "x": 0.83, "y": 0.7, "v": "x1.75 > x2.1", "s": 0.045, "c": GOLD, "al": 0, "to": {"al": 1}, "a": a}]


def buy_button(text="BUY $6K", **kw):
    el = {"t": "pill", "x": 0.83, "y": 0.84, "v": text, "s": 0.045, "c": "#2f8f1f", "fill": "#7de24a", "tc": "#ffffff"}
    el.update(kw)
    return el


B1 = {
    "n": "Screen opens: trunk", "d": 0.45, "bg": "hub",
    "shot": "Blur over the world (screen)", "act": "(world blurred behind the window)",
    "ui": "World blurs; SKY TREE title slams in frame-breaking; the trunk draws up from the bottom", "vfx": "-",
    "sfx": "Whoosh, wood knock",
    "draw": [{"t": "dim", "al": 0, "to": {"al": 0.35}, "c": "#17305c"},
             {"t": "text", "x": 0.14, "y": 0.08, "v": "SKY TREE", "s": 0.085, "c": "#7fe9ff", "sc": 1.8, "to": {"sc": 1}, "e": "back"},
             {"t": "ui", "x": 0.34, "y": 0.95, "w": 0.028, "h": 0.0, "fill": "#b07a46", "to": {"h": 0.34, "y": 0.865}, "e": "out", "a": 0.3}],
}
B2 = {
    "n": "Boughs grow, one at a time", "d": 1.0, "bg": "hub",
    "shot": "Screen", "act": "-",
    "ui": "PENS, then WINGS, then PETS: each bough grows out, its label chip pops as it arrives, its nodes pop bottom to top (owned gold first, then the next one with its price)",
    "vfx": "Small leaf pops per node", "sfx": "Three rising plucks, node ticks",
    "draw": tree_ui(show_card=False) + [{"t": "sheen", "x": 0.34, "y": 0.5, "w": 0.66, "h": 0.9}],
}
B3 = {
    "n": "Stat card slides in", "d": 0.45, "bg": "hub",
    "shot": "Screen", "act": "-",
    "ui": "The card for the cheapest next node slides in from the right: icon tile with rays, PEN INCOME, Lv 2 / 15, then x1.45 > x1.75, then the lime BUY $6K button",
    "vfx": "-", "sfx": "Card swish",
    "draw": tree_ui() + stat_row() + [buy_button(sc=0, to={"sc": 1}, a=0.5, e="back")],
}
C1 = {
    "n": "Buy: press", "d": 0.3, "bg": "hub",
    "shot": "Screen", "act": "-", "ui": "BUY squashes; $6K drains from the money pill at the top", "vfx": "Coins hop from the pill into the button",
    "sfx": "Purchase click",
    "draw": tree_ui() + stat_row() + [buy_button(sc=0.88, to={"sc": 1}, e="back"),
                                      {"t": "cursor", "x": 0.86, "y": 0.86, "clicks": 1, "at": 0.05, "touch": True},
                                      {"t": "bits", "kind": "coin", "dir": "in", "x": 0.83, "y": 0.84, "r": 0.4, "n": 6}],
}
LIGHT_PATH = {"x": [[0, 0.34], [0.35, 0.34], [0.6, 0.21], [1, node_xy(0.21, 2)[0]]],
              "y": [[0, 0.95], [0.35, 0.78], [0.6, 0.72], [1, node_xy(0.21, 2)[1]]]}
C2 = {
    "n": "Buy: light runs up the twig", "d": 0.5, "bg": "hub",
    "shot": "Screen", "act": "-", "ui": "A glowing feather runs from the trunk's foot up the PENS bough and the INCOME twig to the next node; the stem behind it turns gold",
    "vfx": "Feather trail", "sfx": "Rising whoosh",
    "draw": tree_ui() + stat_row() + [buy_button(),
                                      {"t": "ring", "x": 0.34, "y": 0.95, "r": 0.02, "c": "#ffffff", "glow": True, "lw": 4, "kf": LIGHT_PATH},
                                      {"t": "bits", "kind": "feather", "dir": "float", "x": 0.25, "y": 0.75, "r": 0.1, "n": 5, "c": GOLD}],
}
NX, NY = node_xy(0.21, 2)
C3 = {
    "n": "Buy: the node blooms", "d": 0.4, "bg": "hub",
    "shot": "Screen", "act": "-", "ui": "The node pops 0.6 > 1.25 > 1, fills gold, rays spin behind it, a ring shockwave",
    "vfx": "6 feathers burst out of the node; tiny shake", "sfx": "Bloom chime",
    "draw": tree_ui(owned_shift={"INCOME": 1}) + stat_row() + [buy_button(),
                                                               {"t": "rays", "x": NX, "y": NY, "r": 0.16, "al": 0.4, "c": GOLD},
                                                               {"t": "ring", "x": NX, "y": NY, "r": 0.015, "to": {"r": 0.034}, "c": GOLD, "lw": 5, "glow": True, "e": "back"},
                                                               {"t": "ring", "x": NX, "y": NY, "r": 0.03, "to": {"r": 0.16}, "c": "#ffffff", "fade": True},
                                                               {"t": "bits", "kind": "feather", "dir": "out", "x": NX, "y": NY, "r": 0.18, "n": 6, "c": "#fff4d6", "grav": 8},
                                                               {"t": "shake", "amp": 1.5}],
}
C4 = {
    "n": "Buy: the stat counts up beside it", "d": 0.65, "bg": "hub",
    "shot": "Screen", "act": "-",
    "ui": "Beside the node 'x1.75' counts up from x1.45 and settles with a pop; the card's row turns to x1.75 > x2.1 and Lv 3 / 15 ticks",
    "vfx": "-", "sfx": "Tick-up, then a soft ding",
    "draw": tree_ui(owned_shift={"INCOME": 1}) + stat_row(1.45, 1.75, 0.5) + [
        buy_button("BUY $22K"),
        {"t": "text", "x": NX + 0.09, "y": NY, "cf": 145, "ct": 175, "pre": "x", "suf": "%", "s": 0.05, "c": GOLD, "a": 0.0, "b": 0.7},
        {"t": "note", "v": "count-up shown as 145% > 175% (x1.45 > x1.75)"}],
}
C5 = {
    "n": "Buy: the next node wakes", "d": 0.4, "bg": "hub",
    "shot": "Screen", "act": "-",
    "ui": "The stem to the next node lights; that node pops from frosted lock to open with its price bubble ($22K, red when short); the card's button follows (BUY $22K or 'Need $3.8K')",
    "vfx": "Small pop", "sfx": "Soft pop",
    "draw": tree_ui(owned_shift={"INCOME": 1}) + [
        {"t": "text", "x": 0.83, "y": 0.7, "v": "x1.75 > x2.1", "s": 0.045, "c": GOLD},
        buy_button("BUY $22K"),
        {"t": "pill", "x": node_xy(0.21, 3)[0], "y": node_xy(0.21, 3)[1] - 0.075, "v": "$22K", "s": 0.028, "c": "#ffffff", "fill": "#7de24a", "tc": "#ffffff",
         "sc": 0, "to": {"sc": 1}, "e": "back"}],
}
D1 = {
    "n": "Branch maxed: crown", "d": 0.9, "bg": "hub",
    "shot": "Screen", "act": "-",
    "ui": "When a twig's last node is bought its crown turns into a gold star, the whole twig lights in one sweep from base to tip, and 'PEN SPACE MAXED!' slams in beside it; the card shows MAX in gold",
    "vfx": "Gold sweep, star rays", "sfx": "Fanfare sting",
    "draw": tree_ui(owned_shift={"SPACE": 1}) + [
        {"t": "rays", "x": 0.1, "y": 0.66, "r": 0.2, "al": 0.45, "c": GOLD},
        {"t": "burst", "x": 0.1, "y": 0.66, "r": 0.2, "c": GOLD},
        {"t": "text", "x": 0.14, "y": 0.5, "v": "PEN SPACE MAXED!", "s": 0.05, "c": GOLD, "sc": 1.8, "to": {"sc": 1}, "e": "back", "rot": -6},
        buy_button("MAX", fill="#ffd23f", c="#b07a00")],
}

BOARD = {
    "id": "sky-tree-upgrades",
    "name": "Sky Tree: touch the tree, the screen grows, every buy blooms",
    "area": "Hub: upgrade hut",
    "bg": "hub",
    "code": "Planned: src/client/UI/SkyTreeScreen.luau (screen + buy animation, Cinematics scene 'SkyTree'), "
            "src/client/UI/WorldBillboards.luau (prompt), src/client/Flight/HubAmbience.luau (crown feathers), tools/art/hub_shops.py (HubSkyTree)",
    "trigger": "Walk up to the Sky Tree hut and use its prompt 'Upgrade'; press BUY on a node (HubAction BuyLevel)",
    "status": "OK",
    "verdict": "New (owner 2026-12-18: 'another hut similar to the wing upgrades thats basically a skill tree'). Planned motion; build follows this card.",
    "now": "Nothing yet: since the Shop lost its Upgrades tab, Bag Size and Pen Space cannot be bought anywhere; Pen Income and "
           "Lucky Charm sell only on the hub offer card, Training at the training ring.",
    "plan": "Part A (in the world, about 2 s, brief form when repeated within 25 s or with Reduced Motion): the player walks "
            "up, lays a hand on the bark, the light climbs the trunk and the feather crown spreads; then the screen opens. "
            "Part B (screen): the trunk draws, the PENS / WINGS / PETS boughs grow one after another with their nodes, then "
            "the stat card slides in. Part C (every buy, about 1.6 s, never blocks the next press): BUY squashes, a "
            "feather of light runs up the twig, the node blooms, the new value counts up beside the node, the next node "
            "wakes with its price. Part D: a twig's last node crowns it. The screen covers the world, so the character "
            "acts in Part A only; per-buy acting would need the avatar in the card (open question).",
    "beats": [A1, A2, A3, B1, B2, B3, C1, C2, C3, C4, C5, D1],
}


def main():
    b = dict(BOARD)
    b["_file"] = "upgrade_hut_board.py"
    errors = S.check([b])
    if errors:
        print("\n".join(errors))
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(S.card(b), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")
    return 0 if S.smoke([OUT]) else 1


if __name__ == "__main__":
    sys.exit(main())
