# The night of 28 December 2026

## Finished
- **All 141 pets in the new look** (layered blocks with painted skin, like your second TikTok). They stand in the game with walking, blinking eyes, folded wings, far models and seats. Pictures: `qa/progress/show/pets_layered_1.jpg` to `_3.jpg`; the lion beside his lion: `qa/progress/show/lion_v3_beside.jpg`.
  - Cosmic Lion: a mane of 152 sharp wedges, finer steps, three brow plates, a calm white muzzle. 18,900 triangles.
  - All others: calm faces, a dark mouth line, smooth beaks and horns, eyes that nothing covers. 16,700 triangles on average, 28,100 at most.
  - 70 pets in the hub: 60 frames a second on the PC.
- **Film characters in the same look**: smith, phoenix, ravens, guide star, sea giant, king, falcon, birds of the bell, Boreas and his merchant. Films 6, 7, 8, 10, 11, 13, 15 and Boreas filmed again: no errors, 60 frames a second.
- **Reveals, merges, gifts, eggs, call back, day 7** filmed with the new pets: no errors.
- **Loading screen**: the new capybara, also in the tip pictures. Its fur is a little lighter than before.
- **Sound**: ten moments nearer to other games (click, coins, buying, training note, perfect launch, wing beat, egg pick, legendary reveal, claims, hub music). Quiet mix kept: every sound on its step, nothing cut, no holes. Page to hear old and new: `qa/rp/sound/index.html`.
- Checks: `gate0`, compile, play run, every window on PC and phone: passed.

## Not finished
- (being worked on: phone playthrough with Reduced Motion, whole film round for the review pages, review pages)

## Known small things
- Mecha Dog (head and jaw) and Daybreak Sunfish (fin and tail) have a spot of about 0.15 square studs that may flicker from very near.
- Pet cards are small pictures without smoothing, so the fine steps look a little grainy there.

## Decided for you
- Pets: you were asleep, so the look went into the game after the lion held beside his. The old carved pets are still there (`assets/models/Beasts`, all uploads kept): `python tools/creature_shapes.py all from=assets/models/Beasts game` brings them back.
- Sound pairs: the new one of each pair is in the game. The old ids stand in the comments of `src/shared/AudioConfig.luau`, so each one can come back alone.
- The models of the pets (450 MB) are not on GitHub; `python tools/art/beasts_voxel/_all.py` builds them again in four minutes.

## Yours to decide
- Pets: is this the look?
- Sound: listen to the ten pairs on the page and say which old ones you want back. Nobody has listened to them yet, they were only measured.
- Airship: it brings about 80 % of the money from section 14 on. Keep it?
- Airship: it makes no sound when it leaves or comes home. Shall it?
