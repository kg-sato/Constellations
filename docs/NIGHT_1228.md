# The night of 28 December 2026

## Finished
- **All 141 pets in the new look** (layered blocks with painted skin, like your second TikTok). They stand in the game with walking, blinking eyes, folded wings, far models and seats. Pictures: `qa/progress/show/pets_layered_1.jpg` to `_3.jpg`; the lion beside his lion: `qa/progress/show/lion_v3_beside.jpg`.
  - Cosmic Lion: a mane of 152 sharp wedges, finer steps, three brow plates, a calm white muzzle. 18,900 triangles.
  - All others: calm faces, a dark mouth line, smooth beaks and horns, eyes that nothing covers. 16,700 triangles on average, 28,100 at most.
  - 70 pets in the hub: 60 frames a second on the PC.
- **Film characters in the same look**: smith, phoenix, ravens, guide star, sea giant, king, falcon, birds of the bell, Boreas and his merchant. Films 6, 7, 8, 10, 11, 13, 15 and Boreas filmed again: no errors, 60 frames a second.
- **Reveals, merges, gifts, eggs, call back, day 7** filmed with the new pets: no errors.
- **Loading screen**: the new capybara, also in the tip pictures. Its fur is a little lighter than before.
- **Sound**: ten moments nearer to other games (click, coins, buying, training note, perfect launch, wing beat, egg pick, legendary reveal, claims, hub music). Quiet mix kept: every sound on its step, nothing cut, no holes. Page to hear old and new (private): https://claude.ai/artifact/8o6m7BNCiPDKCxvRnjJqMg.
- **The whole game played on a phone shape** with Reduced Motion: new save to the last wings in 92 minutes, 79 flights, no errors. One fault found and mended: the "Call Back" button stayed on the screen at the start of the wing films.
- **About 90 films recorded again** on PC and phone with the new pets: no errors, all looked at.
- **Your notes from last night (04:23 to 04:29)**: all done, the answers stand first on the review page. The Aero Jet fault was real and is mended.
- **Review pages** renewed, private to you: https://claude.ai/artifact/8DgpfAop61Us9iGLvCVYta (new for you) and https://claude.ai/artifact/UejTfAeepzK7UJLWghcVZs (the rest).
- Checks at the end: `gate0`, compile, play run, every window on PC and phone: passed. Place saved as version 1793.

## Evening of 28 December: the owner's fourth round (docs/REVIEW_NOTES_4.md)
- **Slimmer, more athletic heads** on all 141 pets, the lion too; in the game with far models, folded wings, seats and the capybara of the loading screen.
- **Pens**: the pets wander over the whole pen, no rows any more (`Pets/PenWalk`).
- **Winter Egg card**: all six creatures move at every frame.
- **Airship**: crates are boosts for the next flights (money times 9 and more, some with luck), no money of their own; sound when it leaves and comes home. The time to the last wings is the same.
- **Frostfall** starts on 30 December, 0:00 in Toronto; a clock at the bottom of the hub says when it begins again.
- **Wings**: Paper, Lunar Crystal, Galaxy, First Light and Olympian were changed on the 27th, but the review page still showed the clips from before; all 16 pairs filmed again.
- Tests: gate0, compile, play run, every window on PC and phone, airship with real clicks (42 checks), egg card, Frostfall visit on a phone (one red check was the test's own: it counted the pen's income as a gain; repaired, runs clean).

## Not finished
- Nothing of the order is open. Not tested because only the real site can show it: saving in the real store, a real purchase, a real phone.
- The airship grading page still shows the ships as they were at 07:33.

## Known small things
- Pet cards are small pictures without smoothing, so the fine steps look a little grainy there.

## Decided for you
- Pets: you were asleep, so the look went into the game after the lion held beside his. The old carved pets are still there (`assets/models/Beasts`, all uploads kept): `python tools/creature_shapes.py all from=assets/models/Beasts game` brings them back.
- Sound pairs: the new one of each pair is in the game. The old ids stand in the comments of `src/shared/AudioConfig.luau`, so each one can come back alone.
- The models of the pets (450 MB) are not on GitHub; `python tools/art/beasts_voxel/_all.py` builds them again in four minutes.

## Yours to decide
- Sound: listen to the ten pairs on the page and say which old ones you want back. Nobody has listened to them yet, they were only measured.

