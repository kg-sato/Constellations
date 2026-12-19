# Pet animations: v1 storyboards

Built by `python tools/pet_anim/build.py` (specs in `tools/pet_anim/boards.py`). Each board is a live card: play it, scrub it, drag the sliders (beat lengths, motion amount, spring looseness, effect strength), and mark Needs edit on anything.

| Board | Where | Loop | What it shows |
|---|---|---|---|
| [Tier ladder: what each rarity tier adds](v1-01-tier-ladder.html) | Overview: one stat card per tier (the same layers run in the pen) | 15.6 s, 6 beats | All five tiers side by side, each playing its signature in turn; table of what each tier adds |
| [Menu idle: T1 Pals (Common, Uncommon)](v1-02-menu-idle-t1-pals.html) | Pets menu: the stat card's ViewportFrame | 10.6 s, 7 beats | Base life layer + one family idle, notice, happy hop; Uncommon sparkles |
| [Menu idle: T2 Show-offs (Rare, Epic)](v1-02-menu-idle-t2-show-offs.html) | Pets menu: the stat card's ViewportFrame | 10.2 s, 7 beats | Fidget set, pointer tracking, a timed trick with wind-up; motes, rings, Epic sheen and UI trail |
| [Menu idle: T3 Legends (Legendary, Mythic)](v1-02-menu-idle-t3-legends.html) | Pets menu: the stat card's ViewportFrame | 8.1 s, 7 beats | Signature trick: eye contact, wind-up, rear-and-roar out of the card, landing, proud pose; rays or orbit motes |
| [Menu idle: T4 Ascended (Sacred to Supreme)](v1-02-menu-idle-t4-ascended.html) | Pets menu: the stat card's ViewportFrame | 8.8 s, 7 beats | Hover, accessory as a second character, blessing; one motif per rarity (switchable) |
| [Menu idle: T5 Secret](v1-02-menu-idle-t5-secret.html) | Pets menu: the stat card's ViewportFrame | 8.2 s, 7 beats | Locked stare, slow blink, steps up and taps the glass, blinks out and reappears on the frame edge |
| [Menu reactions: hover, select, hello, pop-out, Place in Pen, Lock, Delete](v1-03-menu-react.html) | Pets menu: the grid tiles and the stat card | 8.7 s, 8 beats | Tile hover and press, select drop-in, tier hello, pop-out toward the cursor, Place in Pen cheer, Lock nod, Delete cower |
| [Pen life: T1 Pals (Common, Uncommon)](v1-04-pen-life-t1-pals.html) | Hub pen, seen from the path outside the front fence | 13.4 s, 8 beats | Wander, sniff, notice you, run to the fence, greet, groom, sleep in the nest |
| [Pen life: T2 Show-offs (Rare, Epic)](v1-04-pen-life-t2-show-offs.html) | Hub pen, seen from the path outside the front fence | 11.6 s, 8 beats | Spots a friend, play-bow, chase, tumble, trick for you, nap in a heap |
| [Pen life: T3 Legends (Legendary, Mythic)](v1-04-pen-life-t3-legends.html) | Hub pen, seen from the path outside the front fence | 10.8 s, 8 beats | Patrol with glowing prints, perch, pose, leap, landing shockwave, neighbours flinch and watch |
| [Pen life: T4 Ascended (Sacred to Supreme)](v1-04-pen-life-t4-ascended.html) | Hub pen, seen from the path outside the front fence | 11.6 s, 8 beats | Hovering stroll, blesses a small pet, halo turns before the head, rises for an accessory show, neighbours bow |
| [Pen life: T5 Secret](v1-04-pen-life-t5-secret.html) | Hub pen, seen from the path outside the front fence | 12.2 s, 8 beats | Others keep away; notices you from far; blink-steps to the fence; walks with you; local dome; sleeps one eye open |
| [Body families: the same verbs on eight skeletons](v1-05-species-families.html) | Menu card and pen (each verb plays the same way in both) | 9.8 s, 6 beats | Fox, chick, dragon, shark, eel, spider, slime, golem: breathe, look, move, notice, happy, sleep |
| [Performance: LOD near, far, off-screen and menus; the cost per tier](v1-06-performance.html) | Hub from above: 8 pens full (80 pets); the player walks from the spawn to pen 1 | 11.0 s, 6 beats | Hub from above: LOD rings, view check, menu pause, Reduced Motion; cost model against the 2.0 ms budget; per-tier caps |

Status and next step: see STATUS.md in this folder.
