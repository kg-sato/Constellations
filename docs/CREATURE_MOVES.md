# Signature moves: how to write one

Every creature has ONE move and ONE effect of its own. They are data: one entry in `src/client/Pets/Moves/S<section>.luau` (S01 to S17; make the file when it is missing, copy the head of `S01.luau`). The engine is `src/client/Pets/CreatureMoves.luau`; you do not change it. Start from the lines `MOVE:` and `EFFECT:` at the end of the creature's docstring in `tools/art/beasts/<Id>.py`, and take the names of its parts and its spots from `assets/models/Beasts/<Id>.json` (`parts[].name`, `emit`).

The move plays now and then in the pen, beside its player while he stands, when somebody taps the pet, and in the pet's own picture of its reveal (its first 1.5 to 2.7 seconds are seen there: put the best moment before second 1.3).

## The four tables

```lua
SkyChick = {
	Time = 2.1,                                  -- seconds, 1.5 to 2.8
	Pose = { <part> = { { second, pitch, yaw, roll, up, ahead, aside }, ... } },
	Shake = { { from, to, <part>, degrees, times a second } },
	Fx = { { second, <kind>, <spot>, { options } } },
	Sound = { { second, <key of AudioConfig>, volume, pitch } },   -- two or three; pitch only for the Voice... keys, 1 = as recorded
}
```

**Pose.** The part turns about its own joint, on top of what the pet does anyway. Between two keys it moves softly; before the first and after the last key it is at rest. Leave out zeros at the end. A part that has to wait needs a key of rest: `{ 0.7, 0 }, { 0.95, 20 }` starts at 0.7.
- Angles in degrees. `pitch` + = nose up, a leg forward; `yaw` + = to its left; `roll` + = its right side up. `up`, `ahead` and `aside` (+ = to its left; for a pair: outward) = shares of the pet's height.
- `Body` = the whole creature over its planted feet: pitch + rears up about the hips, pitch - bows about the shoulders, `up` - crouches (0.03 to 0.08), `up` + leaves the ground (its legs then go along). Up to 26 degrees looks like a rear on four legs, 16 on two.
- `Jaw`: pitch + opens it (16 to 26).
- One name for a pair: `Wing` = `WingL` and `WingR`, `LegF` = both front legs, also `ShinF`, `Ear`, `Arm`. For a pair, roll + raises both and yaw + swings both forward. `LegFL` alone is one leg.
- `Tail` and `Neck` take their further pieces (`Tail2`, `Neck2` ...) with them, each 0.1 s later.
- A leg with keys leaves the ground while they are not zero: `LegF` 40 to 46 with `ShinF` -44 to -64 is a raised paw. All other feet stay where they are.

**Shake**: a trembling head, a mane that is shaken: 2 to 9 degrees, 7 to 14 times a second.

**Fx.** `spot` = a name of the JSON's `emit` (`"Mouth"`; `"Wing"` = `WingL` and `WingR`), or `"Feet"` = the ground under it. All sizes and ways are shares of the pet's height, so they fit every size. `Color` = one colour or a list the piece goes through in its life.

| Kind | What | Options (default) |
|---|---|---|
| `burst` | pieces fly off to all sides | N (16), Shape (star), Size (0.09), Speed (1.5), Life (0.8), Fall (0), Cone (180), Grow (0.3) |
| `ring` | a ring of pieces runs out over the ground; `Up = true`: upright round the spot, as from a roar | N (26), Shape (streak), Reach (1.1), Life (0.6), Size (0.12) |
| `breath` | a stream straight ahead of the spot; from a mouth: where the head looks | For (0.7 s), N a second (45), Shape (flame), Long (1.3), Size (0.16), Grow (2), Cone (9), Tilt (0) |
| `beam` | a ray straight ahead | For (0.6 s), Long (1.4), Wide (0.13), Tilt (0) |
| `orbit` | pieces circle the creature at the spot's height | N (6, at most 8), For (1.2 s), Reach (0.7), Turns (1.2), Rise (0), Size (0.12), Shape (star; none of twinkle spark block flame smoke bolt confetti) |
| `flare` | its own lights flare up, starting at the spot | For (0.8 s), Color (white) |
| `quake` | the camera trembles when it is near | Strong (0.3) |

`Tilt` = degrees up from straight ahead: 90 is a jet straight up (a volcano, a blowhole), with `Fall` it comes down again.

Shapes: star twinkle spark streak feather shard block flame ember smoke dust nebula wisp bolt snow bubble petal heart gear confetti grains rain.

## Rules
- One clear idea in three beats: wind-up (0.3 to 0.6 s), the hit (its effect in the same instant), an end that settles. No second idea.
- At most 7 effects and about 100 pieces in all. No full-screen flash, no circle that stays round the pet, no text.
- Two creatures of one section never share a move. `rgb` from the creature's own model.
- Nothing to do for phones, Performance Mode and Reduced Motion: the engine draws fewer pieces (0.7 and 0.5 of them), lets at most three moves run at once (one in Performance Mode), and under Reduced Motion plays only a tapped one, small, without rearing, shaking, rays or circling pieces.
- First `python tools/moves_check.py <Id ...>`: one second, no Studio. It names parts and spots the creature does not have, wrong times, unknown effects and too many pieces.
- Then look at it: `python tools/studio_lock.py <name> -- python tools/beasts_look.py moves <Id ...>` puts the files into Studio, plays each move twice and writes `qa/beasts/game/move_<Id>.jpg` (12 pictures over its time) and `.mp4`. Read the console lines it prints: a part or spot that the creature does not have is named there.

## The shows of the two rarest rarities

`src/client/Pets/Moves/Top.luau` holds one entry for `Ascended` and one for `Primordial`: a show of 5 to 6 seconds that every creature of the rarity makes in the pen, every 24 seconds and once when its player comes near. It is written like a move, with two more fields: `Any = true` (it fits any creature, what one does not have is left out; its only spot is `"Feet"`) and `Answers = { seconds }` (when the mark under it swells). `tools/moves_check.py` tries it on every creature of the rarity.

## Two examples

A simple one, a Common on two legs:

```lua
SkyChick = { -- rears up with its wings flung open, stamps, and screeches at you
	Time = 2.1,
	Pose = {
		Body = { { 0.25, -8 }, { 0.55, 16 }, { 0.8, 16 }, { 0.95, -7 }, { 1.2, 6 }, { 1.75, 6 } },
		Head = { { 0.25, -14 }, { 0.55, 10 }, { 0.95, -12 }, { 1.2, 26 }, { 1.75, 24 } },
		Jaw = { { 1.05, 0 }, { 1.2, 18 }, { 1.75, 18 } },
		LegR = { { 0.4, 0 }, { 0.7, 42, 0, 0, 0.08 }, { 0.82, 42, 0, 0, 0.08 }, { 0.95, 0 } },
		Wing = { { 0.25, 0, -14, -16 }, { 0.55, 0, 12, 46 }, { 0.85, 0, 6, 26 }, { 1.2, 0, 18, 54 }, { 1.75, 0, 16, 48 } },
		Tail = { { 0.55, -16 }, { 1.2, 24 }, { 1.75, 20 } },
	},
	Shake = { { 1.2, 1.8, "Head", 5, 9 }, { 1.2, 1.8, "Wing", 5, 8 } },
	Fx = {
		{ 0.95, "ring", "Feet", { Color = { CREAM, SKY }, Reach = 1.2, N = 24 } },
		{ 0.95, "burst", "Feet", { Shape = "dust", Color = CREAM, N = 8, Speed = 0.9, Size = 0.16, Grow = 1.3, Life = 0.6 } },
		{ 1.2, "burst", "Wing", { Shape = "feather", Color = { GOLD, SKY }, N = 12, Speed = 1.3, Size = 0.13, Fall = 0.6, Life = 1.2 } },
		{ 1.2, "ring", "Mouth", { Color = { CREAM, SKY }, Reach = 0.55, N = 14, Life = 0.4, Size = 0.08, Up = true } },
	},
	Sound = { { 0.5, "WingFlapBig", 0.25 }, { 0.95, "BodyThud", 0.2 }, { 1.18, "PetGreet", 0.4 } },
},
```

A rich one, a Celestial with neck, wings and four legs:

```lua
NebulaDragon = { -- rises on its hind legs with its neck drawn back; one huge beat of its wings, and a nebula rolls out
	Time = 2.8,
	Pose = {
		Body = { { 0.35, -5, 0, 0, -0.03 }, { 0.9, 24 }, { 1.3, 26 }, { 1.62, 8, 0, 0, 0, 0.05 }, { 2.2, 6 } },
		Neck = { { 0.35, -10 }, { 0.9, 20 }, { 1.3, 22 }, { 1.62, -20 }, { 2.2, -16 } },
		Head = { { 0.9, -20 }, { 1.3, -22 }, { 1.62, 14 }, { 2.2, 10 } },
		Jaw = { { 1.4, 0 }, { 1.62, 16 }, { 2.2, 16 } },
		Wing = { { 0.35, 0, -10, -18 }, { 0.95, 0, -12, 40 }, { 1.35, 0, -10, 46 }, { 1.62, 0, 26, -26 }, { 2.0, 0, 8, 12 } },
		LegF = { { 0.4, 0 }, { 0.95, 46 }, { 1.3, 42 }, { 1.62, 0 } },
		ShinF = { { 0.4, 0 }, { 0.95, -64 }, { 1.3, -58 }, { 1.62, 0 } },
		Tail = { { 0.9, -14, 10 }, { 1.62, 12, -12 }, { 2.2, 8, 6 } },
	},
	Shake = { { 1.62, 2.2, "Head", 3, 9 } },
	Fx = {
		{ 0.5, "flare", "TailTip", { For = 1.2 } },
		{ 1.6, "burst", "Wing", { Shape = "nebula", Color = { PINK, NEBULA }, N = 14, Speed = 1.1, Size = 0.34, Grow = 1.8, Life = 1.1 } },
		{ 1.6, "burst", "Wing", { Shape = "star", Color = { rgb(255, 220, 255), PINK }, N = 22, Speed = 1.8, Size = 0.07, Life = 1 } },
		{ 1.62, "ring", "Feet", { Color = { PINK, NEBULA }, Reach = 1.4, N = 30 } },
		{ 1.62, "quake", "Feet", { Strong = 0.35 } },
		{ 1.68, "beam", "Mouth", { Color = PINK, For = 0.6, Long = 1.3, Wide = 0.11 } },
		{ 1.68, "breath", "Mouth", { Shape = "star", Color = { rgb(255, 230, 255), PINK }, For = 0.55, N = 34, Size = 0.07, Grow = 0.4, Long = 1.5 } },
	},
	Sound = { { 0.45, "WingFlapBig", 0.25 }, { 1.55, "StormGust", 0.45 }, { 1.66, "GlideShimmer", 0.25 } },
},
```

## On a card

A menu's picture draws no particles, so there the card paints the effects itself: it sets `handle.paint = function(kind, spots, o)` and gets every row of `Fx` when it is due (`UI/EggCard.luau`, `painter`). Such a creature makes no sound.

## Sound

One sound leads: the animal's own voice (`VoiceHowl`, `VoiceElephant`, `VoiceDragon` ...) or the blow the move is about. It is 6 dB under the music's middle, the next one 11 dB, the third 15 dB. Do not guess the volume: the same number is loud for one key and silent for another. The engine does the rest: every sound fades out within 0.6 s after the move, at most two creatures are heard at once (a tapped one, then his own, then the nearest), one that plays by itself is half as loud, and another player's pet is heard only within 35 studs. How it was measured: docs/SOUND_MIX.md.
