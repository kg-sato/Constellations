# Wind Tunnel: training you fly (design, 2026-12-22)

## Intent
The owner: "PLan with me to design a better training system to be more fun and incorporate the updates in there too." Of three playable sketches they picked **Wind Tunnel** (`qa/canvas/9-training/v7-1-wind-tunnel.html`).

Why training is weak today: the player hangs from a bar and holds one button, and the three wing upgrades sit in a window apart from it. The tunnel makes training a small flight on the spot and puts the upgrades in the player's way.

## Approaches considered
1. **Wind Tunnel (picked by the owner).** Steer in a roaring tunnel, catch feathers, dodge storm clouds, fly through the upgrade you want. Closest to the game's own flying, so it also trains the child for the run.
2. Pet Lift: flap on a closing ring to lift heavier and heavier loads. Funny loads, but still one button on a beat.
3. Wisp Chase: chase sprites that carry the upgrades. Most freedom, hardest to steer on a phone.

## Goals, and what it must not become
- Goals: fun with one thumb for an 8 to 12 year old; an upgrade is something you do and see, not a menu row; it looks like the rest of the game (blocky, solid, no thin or open models).
- Not: a faster way to earn. Not: a second Sky Tree. Not: a game you can lose.

## One visit
1. **Way in.** The player steps into the ring at their pen's Workshop as today, jumps to the bar, the wind lifts them flat, they let go and are blown through a burst of block clouds into the tunnel. First time about 2.5 s, later 0.8 s.
2. **Fly.** The avatar flies on the spot, seen from behind; the tunnel rushes past. Steering is the flight's own input (stick, WASD, arrows, `SteerSpeed`, `InvertY`), and dragging anywhere also works. Strings of feathers come in curves to follow; storm clouds come in between.
3. **Feathers.** Each feather fills the bar at the foot of the screen. Fifteen fill it: a gust, a burst of speed, and the wind goes up a gear. Six gears, each faster and in a sky and colour of its own. Every fifth gust is golden and pays more.
4. **Storm clouds.** A hit knocks the player back, scatters the bar's last feathers and drops the wind one gear. Nobody is ever thrown out and nothing earned is lost.
5. **Upgrade gates.** When the player can pay for at least one level, the next full bar brings three gates: Size, Speed, Glide, each with its icon and price. A gate they cannot pay for, or that waits for the next wing tier, is shut with blocks and a lock. Flying through an open one buys the level: time slows for 1.75 s, the camera swings round to the front, the wings grow (or the wind streams, or the glide spreads) and the new level stands beside them. Then the wind goes on.
6. **Way out.** Leave (button, X, gamepad B). The player drops through a cloud and lands beside the bar.

**Standing still.** After 8 s without input the wind calms: no storm clouds, no gates, and training pays what standing still pays today. Any input starts it again.

## Rules that do not change
- Pay: a caught feather is one of today's flaps (`HubAction "Flap"`). The server's clock, the 6 x AFK ceiling, the Mega and Jackpot Gusts and the row (Lift) stay as they are; gate0's training rows stay green untouched. The client keeps caught feathers in a queue and sends them at the server's 3 a second.
- Prices and caps of the 36 levels, the passes and the 2x Training boost.
- The server's rule for who may buy (`WorkshopBuy`): a gate sends it and shows the upgrade only once the server says yes. A refusal closes that gate with a shake.
- The Workshop at the pen, its three looks and its window at the pad (effect switches; buying without flying).

## What goes
Hanging and tapping as the way to train, the FLAP button, the tube with its stars, the "Next Upgrade" bar and the purple Workshop button on the training screen.

## Screen
Wing Power on top; three small tiles on the left, one per upgrade, each showing its level and filling up toward its price (they glow when affordable); the feather bar at the foot; Leave. The dynamic island stays on top. No sentences: the first visit shows a hand that drags left and right until the player steers.

## The upgrade films
A stat's first level still plays its whole film (`Cine/WorkshopFilm`), entered through the gate and left back into the tunnel, once per stat. Every later level is the moment in the tunnel. The film of the Workshop growing (18 and 36 levels) plays on the way out.

## Made for children
- No storm clouds in the first 20 s of a first visit, at most two at once in the first two gears.
- Feathers are caught a little wider than they look; storm clouds hit a little narrower than they look.
- The gates stand across the whole tunnel, one third each: there is no way to miss, and an open gate glows from far off.

## Art
Blender, blocky and closed from every side, in the clouds' style: one mesh per tunnel ring in six looks; the storm cloud of the flight with the fall film's face; the flight's feather; three gates with block shutters; the great fan at the end. The avatar is the player's own, with their own wings at their trained size and their unlocked effects. Skies come from the sections' faces (`Cine/Sets` SKIES).

## Sound
The music plays on, never lower. Wind that rises with the gear, a feather note that climbs the scale along a string, a thud for a storm cloud, a swell as the gates come, the stat's own upgrade sounds.

## How it is built (builder's part)
- The tunnel is a place of its own far from the map with a copy of the avatar in it, as in `Cine/Sets` ("the real one stands held in the hub the whole time"): the character stays on its spot, so the server's distance check and the other players see training as today. Others see the trainee held up by a column of wind at the bar, wings beating.
- New `src/client/Flight/WindTunnel.luau` (world, items, hits, gears, gates, camera) and `src/client/UI/TunnelUI.luau` (screen). `TrainingClient` keeps the ring, the `Train` remote, the held character, leaving, and the pens' looks.
- Hits are judged on the client; the server pays by its own clock, so cheating earns what holding the button earns today.
- Reduced Motion: no camera swing, no shake, gears change without the rush.
- Budget: at most 160 moving parts, one pooled set per session, no per-frame instance creation; 60 fps on an iPhone 15 class phone.
- QA: `QATrain = "auto"` steers itself; a probe measures pay a minute at the top against `TrainCeiling`, buys all three stats through real gates, and drives a hit, a shut gate, a lost connection answer, leaving in every phase, dying and respawning.

## Done when
- gate0 is green without a change to its training rows, and an hour of auto play never pays above 6 x AFK.
- On PC and phone, with real input: way in, feathers, storm hit, all three gates, a shut gate, standing still, way out.
- No errors in the log, no parts left behind after ten visits.
- The owner has played it.
