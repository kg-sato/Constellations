# Making the look-alike cutscenes different (2026-12-23)

The owner, 2026-12-23: "Some of our animations / cutscenes are repetitive / isnt different enough. The forge cutscenes are basically all the
same and some of the cutscenes are too similar." The wings' films: `docs/SET_FILMS.md`. This file: all the others. Each section is one job, for one
helper, in files of its own. Older words that hold: "slow down some of the cutscenes, they go by a bit fast", "Make the cutscene for arriving in
each section a little shorter" (they stay as short as they are), "Use the salute animation less, have more human expression / visuals".

## 0. Rules for all of them

1. A film must be known by its first picture and by its last. No two films (or versions of one) share the first picture, the way the hero is shown at
   the peak, or the closing picture: another side, height, distance, lens, another thing he does.
2. Versions of a film that comes again and again (falls, reveals, take-offs, landings) take turns and never come twice in a row. A test attribute picks
   one (as `QAFallFight` does).
3. No shared body move in more than three films. Used far too often until now: handsOnHead (17 files), mouthCovered (12), shieldFace (11), startleJump (11),
   openArms (10), gustHit (10), leanCurious (9), fistPull (8), backAway (8), jumpForJoy (7), peekFingers (7). Section 9 says who keeps which. The new moves
   are there too: use them, or build your own out of poses.
4. What must stay: every hand-over to the game (camera, stick, server clock, stamina, light), the length, what the player is told and where he can read it,
   Reduced Motion, the skip, the faster films, both budgets (PC and phone), QTEs and what they do. The look: block clouds, round-edged blocks, soft light.
5. The camera rules of `docs/FILM_PLAN.md` section 1. No new text, no new UI, nothing explained.
6. Look at everything on the PC and on the phone (three pictures a shot), whole and short, and with the eyes of a child who has seen the other versions ten
   times: is this one really another film?

## 1. The falls (`Pets/FallFilm`, `FallFights`, `FallPoses`, `FallStage`)

Three fights exist; what comes before and after them is the same in all. New: three openings and three endings, put together so that no landing repeats the last
one's opening, fight or ending. The first landing of all keeps today's opening ("Evening") and ending ("Backwards"). The pets are taken in the opening; the
fight begins with the storm's hand closed round them; after the ending he, the crater and the three clouds lie where they lie today, for the pick.
Put the openings and the endings into modules of their own beside FallFights (`FallOpenings`, `FallEndings`: the same way of adding beats).

Openings (whole 14 to 16 s as today, short 4 to 5 s):
- **Evening** (today's): the glide with three pets, the eyes behind them.
- **The soft bed.** Night with a big moon. He is tired, drops onto a small fat cloud, pats it like a pillow, the three pets roll up against him. The cloud rises and sinks
  a little: it breathes. He feels it, taps it, puts his ear to it. The lens goes back, and back, and back: the cloud is the tip of the giant's nose. Under them two
  yellow eyes open and squint at him. One slow look into each other's eyes. It sneezes them off; the pets tumble down its brow into its open hand.
- **The hunt.** No calm at all: it begins in the middle of a chase. Walls of black cloud race by, he flies as hard as he can with the three pets before him, looks back
  under his arm; behind them one hand after the other shoots out of the walls and claps shut like a gate. Far ahead a round hole of evening light, their way out; it
  becomes smaller. He pushes the pets on, one, two; a wing's length before the light the hole closes, and it was the mouth of the giant. He hangs before its teeth.

Endings (whole 10 to 12 s, short 4 to 5 s):
- **Backwards** (today's): on his back, reaching up for what he lost; the burning pile.
- **Head first.** He shakes himself and dives after the three clouds. The lens dives with him, close over his shoulder. He gets one hand on the first cloud and sees the
  pet's eye in its hollow; lightning strikes between them. The ground fills the picture. He throws his wings open as a brake and skips over the plain like a flat stone,
  once, twice, three times, ploughs a long furrow and stays on his seat with stars round his head; the three clouds come down before, beside, behind him, and he hops at
  each one.
- **The falling star.** From the ground, a quiet meadow of the section, one flower close to the lens. A star falls, swells, breaks into four. The lens does not move
  until the blow throws it over: turning sky, earth, sky. Then smoke, embers, and a hand that comes over the crater's edge; he pulls himself up, coughs, sees the clouds.

How it is built (2026-12-23). `Pets/FallFilm` still is the frame: the stage, the cast, the clock, the skip, the pick's last state (`F.Settle`). `Pets/FallOpenings.luau` and `Pets/FallEndings.luau`
lay the beats of the others with the same helpers as `Pets/FallFights` (the table K in FallFilm; an ending gets G too, the helpers of the fall and of the plain): `K.beat(name, real seconds, shot, enter,
step, cues)`. Read FallFilm's own `crane` .. `slip` (openings) and `fall` .. `after` (endings) to see how the stage is used, and take none of their pictures.
- An opening starts under the clouds that close over the flight (they tear open in `Light`) and ends where FallFights begins: the pets closed in the storm's hand `hands[1]`, he before it; in the quick cut of fight 2
  (Breath, `K.fight == 2`) they are still round him. Whole 14 to 16 s, quick 2.9 to 3.6 s: today's is 2.9 (`giant`), and the short film stays about 13 s in all.
- An ending starts with him thrown out of the sky, the three clouds beside him, and ends as `after` does: the crater open (`G.crash()` does the crash itself: the ground mode of the character, the crater, the blow), he on his
  spot, the clouds on theirs, the last picture exactly `site.Pick` / `site.PickAim` / `site.Fov`, the giant walking away (`G.goAway(dt)` every frame, `G.looksBack(seconds)`), smoke on (`G.smoke(true)`, `G.smoulder(dt)`).
  Whole 10 to 12 s, quick 5.6 to 6.6 s. A skip jumps over all of it into the same last state.
- Reduced Motion always gets FallFilm's own.
- `COUNT` at the top of each module = how many are built: raise it when yours is good; until then only the test attributes (QAFallOpening, QAFallEnding) reach them.
- Testing: `python tools/film_lab.py <worker> open2` (its beats up to the fight's first second), `open2_s`, `end3`, `end3_s` (from the fight's last moment to the pick), with `_z7` another section, `_f2` another fight, `_k` a skip;
  `fall_s_o2_e3` the whole short film; `dev=phone_20x9`. The tool puts both modules into the running game by itself; other files need a sync by the main chat.

## 2. The pet reveals (`Pets/RevealRamp`, `RevealFilm`, `RevealWorlds/*`)

The worlds, the exits and the eight endings differ already. What every reveal shares is its first third (the same ruin from the same side, he crouches at the left,
the same knocks, the same close-up with a blue flame) and its last picture (he left, the pet right, the number right, the card below).
- **Four ways to the cloud**, by turns, each with its own light, camera side and closeness; the knocks climb through the colours in each as they do now (that rule and the
  suspense stay: never past the true rarity):
  1. *Lean in* (today's).
  2. *The rodeo*: the cloud is shy and hops away from him like a hen. He goes after it on tiptoe, pounces, sits on it, and each knock from inside throws him higher. Lens before and
     below them, everything in the middle, his legs in the air.
  3. *The camp fire*: he sits behind the cloud, chin on its rim, and looks down into it: each knock lights his face from below in its colour, long shadows on the ruin behind him. He knocks,
     something knocks back, he looks up at us. Lens close, low, straight from the front.
  4. *The rope*: a thread of lightning hangs out of it. He takes it, pulls, it pulls back: tug of war across the whole picture, his heels plough the ground, every knock
     jerks him nearer. Lens from the side, far, flat, then on the ground at his heels.
- **Four hushes** instead of one close-up: his face from the front, lit from below; only his hands, which open and close; the cloud alone, small in the black, and his breath; an eye in
  the crack that looks for him.
- **Six last pictures**, chosen by the pet's size and by turns, name, number and card in places that fit each (nothing covers a face): today's; from the ground between the pet's front paws,
  he behind it with his chin on its back; both on their backs in the grass from straight above; he on its back (only a large one); it on his head or shoulders (only a small one);
  both come walking side by side towards the lens, which backs away.
- In the thirteen worlds the player's first move is another one in each (section 9).

## 3. Arriving in a section (`Cine/HorizonFilm`, `SectionRoutes`)

Eleven lands, one choreography. Now each land does something with him that only this land can do. As long as today (6.0 to 6.2 real seconds, or it does not fit the server's clock), begins at the game's own
view and ends in it, he is a double, only the free lines of SectionRoutes are used (Race, View, Ways). Order, side, distance, lens, roll and his act are the land's own. A module per land or one table of acts
(`Cine/HorizonActs`).
- 2 Rainbow Cloudlands: he bursts through a bank of cloud and comes out in all colours, shakes himself like a wet dog, colour flies at the lens; then he runs his hand along the rainbow.
- 3 Thunder Spire: darkness. He is seen only in the light of the strikes, each time somewhere else and nearer; at the last one he hangs before the lens, hair and wings on end, smoking.
- 4 Starlight Orbit: weight goes. He turns slowly, upside down, rows with his arms, the lens turns the other way, until down is down again and he drops back into flight.
- 5 Lunar Crater: he touches down and crosses it in three giant leaps, each landing a ring of dust, with the lens low on the ground.
- 6 Zodiac Nebula: from far off: stars light up round him and join to a sign as large as the land; he shoots through its heart.
- 7 Mars Magma Core: the ground behind him blows up; he races towards the lens before a wall of fire that comes nearer; out at the last moment, one wing tip smokes, he pats it out.
- 8 Saturnian Ice Rings: he sets his feet on the ring and skates: a long curve on one leg, spray of ice at the lens, a spin, off the edge.
- 9 Cyber Mothership: a beam catches him, hands up; a grid of light goes over him from head to toe, thinks, turns green, and the ship shoots him on like a ball.
- 10 Event Horizon: he is pulled backwards; the picture stretches (lens in, zoom out); he rows against it with all his strength, hangs still for a breath, breaks free.
- 11 Mount Olympus: a hand of cloud as large as a house comes down, he lands on its palm, bows to whoever is above; it flicks him on with one finger.
- 12 Astral Pantheon: time holds its breath: he goes slowly through a pane of stars, and on the other side a huge second self of light opens its wings behind him and becomes one with him.

How it is built (2026-12-23). `Cine/HorizonFilm` is the frame (the double, the clock, the brake, the skip, the light, the hand-over); a land's own film is a function in
`Cine/ArrivalsNear.luau` (2 to 6) or `Cine/ArrivalsFar.luau` (7 to 12). What it returns and what it is handed: the comment OWN in HorizonFilm. The example: `Near[4]`. A land without a
function plays the old film, so they can be done one after the other. Reduced Motion keeps the two still pictures for every land.
- The film stands in the real, built land. Free of walls are: the race line (`k.Race`, `k.RaceEye`), the lens' way past the landmark (`k.View(u)`, `k.Set(u)`: 25 studs round it, and the line from it
  to the landmark), and the game's own view (`k.Chase()`). Put him 12 to 20 studs before the lens there, things to touch and stand on round him, the landmark behind him. Never hide it for the whole film.
- The first shot takes over the game's view (`k.RaceEye`, 18 mm), so that nothing jumps; but the land's idea must show within the first half second. The last one ends on `k.Chase()` at 17.1 mm.
- The ways back (`k.Out`): only Mars keeps "turn". Neighbours never use the same one: 2 swing, 3 rush, 4 drop, 5 rise, 6 over, 7 turn, 8 swing (other side), 9 rush, 10 over (with a spin), 11 drop, 12 rise.
- He wears black in every test (the owner's own avatar) and may wear anything: `k.him.Rim(0.5 to 1)` before a dark land. The wings stay open wherever they can: they are what the game is about.
- Things out of `k.Part` (blocks, round edges come from the light: no thin plates), `k.Cloud` (names in `Pets/CutsceneArt`), `k.Prop` (names in ReplicatedStorage.Assets.CorridorProps); at most 60 on the PC,
  25 on the phone (`k.Phone`), moved by `Step(t)` from t alone.
- Testing: `python tools/film_lab.py <worker> land7 land7_k` (whole, and skipped after 1.6 s), then `dev=phone_20x9`; about a minute each; the tool puts your module into the running game by itself. The sheet
  shows three pictures a shot. The line CASE says the real seconds: 6.2 at the most (HorizonFilm warns), 5.4 at the least. PERF: groups of half a second, "median/worst frame"; worst 40 ms after the first one.

## 4. The sky events (`Cine/EventFilm`, `Flight/EventArrival`)

The sun keeps today's film: he flies up to it and the front throws him over. The other two get films of their own (about as long, the same arrival in the sky, the same hand-over):
- **Storm: hold on!** He stays on the ground. The wind comes: leaves, then stones, then he: he grabs the nearest thing that holds (a post, the pad's edge; if none is near, a block he drops behind) and
  flies out from it like a flag, feet to the sky, lens low and hand-held, everything rushes past it. A bolt strikes a stone's throw away. Then the eye of the storm: sudden quiet, one shaft of light on him, he hangs there a
  moment longer, looks round, and falls on his seat.
- **Eclipse: the shadow.** Nobody flies, nothing explodes. From high up: the edge of the shadow runs over the hills, over the sections' walls, over the plaza, lamp after lamp lights up. On the ground: he plays with
  his own shadow until it goes out. Dark. The ring lights up behind him; slowly, without a stroke, he and every petal round him rise from the ground; he turns once in the air with closed arms; they all come down softly.

## 5. Upgrades at the Workshop (`Cine/WorkshopFilm`)

Four stories that differ in the middle but open on the same wide lawn, share the close-up of his face and end with him facing us, the number at the right.
- **Wing Size** is told from below: the lens lies in the grass; his shadow grows over it, over the fence, over the pens. Last picture: he from straight above, his wings cover the lawn, the number between them.
- **Top Speed** is told by the lens that cannot keep up: it runs after him, loses him, finds only his trail, swings round, he is behind it. Last picture: he skids to a stop on his heels out of the depth of the
  picture, dust overtakes him, the number is blown in and wobbles.
- **Glide** is told from the air, without a cut or nearly: one slow circle round him while the lawn lets go. Last picture: he lies in the air on his back, hands behind his head, legs crossed, the number floats beside him.
- **Growth** begins in the dark under the lawn, among roots and light in the cracks, and breaks out with the new gate. Last picture: from the hub, the gate in all its size, he small on top of it.
The short cut of each is its own best moment and its own last picture.

## 6. The Sky Tree's next looks (`Cine/SetsTree`)

Seven looks, one choreography (the wings swing forward, close, glow, fly open). The way to the heart may stay for all, but shorter; the change itself is the look's own, with its own camera and his own part in it:
- 2 rainbow pastels: colour is poured: it runs from the heart into the arms and drips from feather to feather, he runs along under it with open arms and is drenched.
- 3 the northern night: all goes out. Dark. He holds the one light that is left. Star by star, then curtain by curtain the wings are drawn on the sky. Nothing bursts.
- 4 the storm: the heart is struck; for the length of each bolt the wings stand there as bones of light, each time another piece of them has become the new ones; thunder, black, thunder.
- 5 fire: they burn from the tips inwards, ash snows on him, dark; he blows on the last ember in his hand, and out of it they rise again.
- 6 ice: frost creeps out of the heart over arms, meadow and him; he stands frozen in his pose; one crack runs through everything; it shatters, and the ice wings stand behind it.
- 7 the galaxy: everything is drawn into the heart, wings, isles, light, he holds on with both arms; a black point; then it all comes back out, turning.
- 8 Olympus: sunrise. The light climbs the wings feather by feather to a slow drum, doors of light open behind them, he is lifted on a column of light with folded arms.

## 7. Merge, Index page, gift (`Cine/SetsFusion`, `SetsHall`, `SetsGift`): the last pictures

Good films of their own up to the peak; then he always stands beside the thing, the words above. New last pictures:
- Merge: the grown pet lowers its head to him, he can lay both arms round its nose; lens low at his back, the pet fills the picture; its name low.
- Index: from over the golden statue's shoulder down on him, tiny in the great hall, and all the hall's lights go on away from him.
- Gift: pile on: he lies at the bottom, the pets on top of him, only his head and one arm look out; lens on the floor before his face; the cards above.

## 8. Take-off and coming home (`Cine/TakeoffFilm`, `HomecomingFilm`): seen every round

The whole ones (first of a session) stay. The short cuts (3.6 s, 3.4 s), which come back every few minutes, get three more versions each, by turns:
- Take-off: *Straight up*: the lens hangs high over the pad and looks down, the hub small as a toy; he grows out of it and shoots past. *The run-up*: from the side: he runs along the pad, jumps off its edge, is gone below it, and
  comes up before the lens with one stroke. *The gust*: the lens lies at the pad among the feathers of his wings, they fold, everything trembles, and it is dragged along behind him.
- Coming home: *Too fast*: he comes in low, brakes with his heels through the grass and stops with his nose at the lens. *Express*: a small cloud carries him in, shakes him off onto his seat among his pets and trots away. *There he is*: from
  the grass, his pets stand in a ring and look up, a shadow grows between them, he lands in the middle and vanishes under them.

## 9. Body moves: who keeps what

`python -P tools/film_alike.py --moves` prints which move (`Flight/BodyPose` REACTIONS and the films' own poses) is in which film. A move is in at most three films, never twice among films of the same kind, and what a film has him do is written in its line of `docs/FILM_LEDGER.md`: read that before giving him something to do.

## 10. Films that come again and again: versions that take turns

The owner, 2026-12-23: "Make sure that if there are alot of cutscenes, they are all unique, non repetitive so that its never boring." What a player sees every few minutes needs more than one version. Never the same twice running, a test attribute picks one, lengths, texts, presses and hand-overs stay as they are.
No two days begin alike (2026-12-24): each session used to open with the same whole films (take-off, coming home, merge, gift, walk to the
Sky Tree) and then the same order. Now a newcomer's first session has them whole, later sessions every other time (`FilmSpeed.Whole`), and
where the short ones begin is luck.
- **Merge, short** (7.3 s; the whole one, 14.6 s, only for the first merge of a session and the first into the biggest size: until 2026-12-24 each new size began it again; `SetsFusion`): 1 *The comets*, today's. 2 *The totem*: he waves the three pets up onto each other's backs, the tower tips over him, he holds against it with both hands and his shoulder; at his press it goes together like an accordion, the grown pet comes down over him, he shuts himself in his wings and then sits at its feet as in an armchair. 3 *The scuffle*: three pets race into one ball of cloud; paws, ears and stars look out of it, it rolls at him, he walks backwards before it; he pokes it, it pulls him in; at his press it bursts and throws him up, and he lies flat on the grown pet's head and shrugs. After the whole film, which is version 1's story, 2 comes first.
- **Gift with a pet, short** (10.8 s; the first of a session and the seventh day keep the meteor; `SetsGift`): 1 *The meteor*, today's. 2 *The runaway*: the gift has the pets' feet under it and runs from him over the meadow; he throws himself on it, is carried along backwards, pulls at the lid (the presses), it trips. 3 *The balloons*: the gift floats away on a bunch of balloons; he flies up, hangs on its ribbon, with every pull (the presses) one balloon goes; they sink, faster and faster, and it comes down over him: dark, two eyes, then the lid.
- **Index page** (17 s; every page once, a dozen and more; `SetsHall`, `HallWays`): the page chooses (sections 1, 4, 7, 10 play 1; 2, 5, 8, 11 play 2; 3, 6, 9, 12 play 3), so two pages after one another never look alike. 1 today's flight down the hall; 2 *The ride*: he tickles the section's first giant awake, it sniffs at him, throws him onto its head and gallops through the hall with him; before his own statue he shows it how strong he is, and it does as he does; 3 *The relay*: he pulls faces at a giant, and they pass him on from paw to paw like a ball, in one picture without a cut, into the dark hands of his own statue.
- **Into a land he knows** (1.5 s, he keeps the stick, no film camera; several times a flight; `HorizonFilm` KNOWN): five ways by turns: arms and wings wide; a dart with one fist ahead that bores through; on edge with one wing straight up, waving; upright, three turns like down a slope; head over heels and flung open. From behind his wings hide arms and legs, so each turns his whole figure (`State.FilmTurn`, laid over the flight by FlightClient).
- **Into a storm cloud** (1.2 s with the stick locked, several times a flight until the wings blow the clouds away; `Cine/MomentsFilm` TUMBLES): three ways by turns, the time and what it costs are the same. 1 *Once round* the line of flight, the lens swings out beside him. 2 *Head over heels*, twice, balled up, the lens goes up over him. 3 *The top*: whirled round twice, arms and legs flung out, the lens ducks away beside him and looks up. The joy at every fourth golden ring (0.7 s) goes by turns too: once round, head over heels, a wave with both wings.
- **Workshop, short** (2.6 to 3 s, at every later purchase; `WorkshopFilm`), a second version each. *Size*: he looks for his new wings left and right, shrugs, sneezes, and they unfold and push the lens out of the picture. *Speed*: one take from one spot: burning tracks lead to the fence, he leans there and waves, sits on the gate already, stands nose to nose with the lens. *Glide*: he and a golden feather sink out of a small cloud, he cross-legged in the air; he blows it up once more, they touch down together. Growing to its third look is a film of its own too: he falls asleep on the old gate, it wakes under him, and he rides it.
- **Small gifts, calendar days, chests** (the box that pops up over the window, first reward 1.2 to 1.3 s after the click; `UI/PopWays`): 1 today's, it lands and swells. 2 It walks in on three hops, looks left and right and holds its breath. 3 It rolls in head over heels and nearly falls over the edge. 4 Somebody is in there: the lid lifts a crack, a small star looks out. The rewards end in the same tidy row.
- **Pet reveal** (every landing): four ways up to the cloud and four hushes before it opens (`Pets/RevealWays`), the world of the pet's rarity, eight endings (`RevealWorlds/Takes`), six last pictures (`RevealWorlds/LastPictures`): 1 from the front; 2 from the ground, he pops up behind the pet; 3 straight down, both on their backs; 4 he rides it while it grows; 5 it sits on his head; 6 they walk up to the lens. Each of the four is drawn on its own, never the same twice running.
- **After the reveal** (7.5 s at every landing: the wind 2.8 s, the greeting 3 s, the way home 1.6 s; `Pets/GreetWays`, `WakeReveal` keeps the marks, CALL THEM BACK, the numbers and the skip): it was one scene in a dark crater. Now the sun comes up behind the storm's last clouds, and three parts turn on their own, what was seen least comes next. The wind: 1 *The whirl*, he sends the clouds up like a conductor (always this one when some of them stay with him). 2 *Tumbleweeds*, he hops over the last one and it waves from the rim. 3 *The kite*, he hangs on to one and loses it. The greeting: 1 *The hug* (never after the reveal's own hug). 2 *The selfie* (only pets whose head is no bigger than his picture has room for). 3 *Copycat*. 4 *The treat* (not the biggest); each has its own moment for a new best distance. The way home: 1 *The orbit*, the old one. 2 *Your hand*, seen by the pet. 3 *The armchair* (not the tallest). Should the file fail, the old scene plays on from the same second. The Studio attribute `QAFilmWay` picks one. Not yet seen in Studio (2026-12-24): only in drawn boxes, offline.
- **Sky Tree, a group's first level** (10.3 / 4 s, three times in a life; `SetsTree`): Pens today's. Wings: he stands on the light like on a board, it shoots up the trunk with him, and the great wings open as he breaks through the crown. Pets: his pets run along the bough and hand the light on like a baton, the last one jumps into the heart with it.
- **Sky Tree, walking up to it, short** (1.9 s, at every later visit; `TreeFilm` Arrive): 1 today's. 2 A bough comes down behind him and taps his shoulder; he turns round, nobody there; the other one taps the other shoulder. 3 A leaf like a feather lands on his nose, he blows it up again, and the whole crown rises after it.
- **Training, a level bought in the air** (0.3 s through the gate and 1.75 s behind it; several in one visit, 33 in a life; `Flight/TunnelBeats` WAYS): all three upgrades had one swing round him to his front quarter. Now two of its own for each, by turns with its level (even 1, odd 2), and the words stand where the picture is free. *Size* 1: the swing round him, arms open, the wings swell. 2 *Too wide for the valley*: the lens flies backwards dead ahead of him; he draws himself small, then the wings shoot out to both edges of the picture and their tips burst a row of small clouds on either side; he looks left, looks right; the words stand under him. *Speed* 1 *Left behind*: he is gone, a dot between the rings ahead with a line of light behind it; the lens is torn after him and finds him flying backwards, beckoning it on. 2 *Flat out*: from the side, one fist ahead, the valley a streak; he creeps to the front edge of the picture. *Glide* 1 *The leaf*: straight from above, all fours stretched out, he turns once like a leaf, his shadow on the clouds under him. 2 *A hand in the cloud*: low over the cloud bed, from his front quarter (from the side he looked like *Flat out*); his hand draws a furrow of white, he looks at it and not at the way. Reduced Motion: the lens stays behind him, he only acts.
- **Training, getting in and landing** (0.7 and 0.9 s, at every visit; the long way in, 1.6 s, only on the first of a session and only if `FilmSpeed.Whole` says so; `Flight/TunnelBeats` PEN, `TrainingClient` arrive, land): three each by turns, never the same twice running, no longer than before; where the turns begin is luck, only the leap never begins (it is nearest to the long way). In: the leap; head first with both arms ahead like into a pool; backwards, he lets himself fall into the wind. Out: on his feet; on his seat, a bump and a hop; over his shoulder and up, arms in the air. He goes through the gate's ring with his wings drawn in: whole they would cut through it.
- **The clouds between two places** (closed in 0.25 to 0.55 s, open in 0.5 to 0.8 s, several times a round and in most films; `UI/CloudCover`): four ways by turns, closed they all look the same, so every film may keep its own second for the change of place. 1 *The tear*: from either side, it tears open in the middle. 2 *The deck*: the whole wall comes up from below and goes off over the top, as if one fell through it. 3 *The whirl*: halves and heaps turn in like a whirlpool and fly apart the same way. 4 *The dive*: a cloud far ahead grows until one is in it, a gust blows it off to the right. The Studio attribute `QACover` picks one.
- **A new pet goes into the Pets button** (1.4 s, after every round and gift; `UI/PetToBag`): four ways by turns: 1 it hops up from the foot of the screen; 2 it sails in on a small cloud, looks over the edge and jumps with a somersault; 3 it rolls in like a ball, shakes itself and leaps low; 4 it flies in, once round a loop, and straight in like a dart. The Studio attribute `QABag` picks one.
- **The Olympus Potion** (9 s, once for every potion of Frostfall; `PotionFilm`): one version. Its motifs belong to it alone: drinking in profile, looking into a bottle with one eye, the hiccup, a cork with wings of its own. It uses no reaction of the others.
- **Sky events** (about 9 s, one every 15 to 30 minutes; `EventFilm` chooses, event by event: they take turns, which of the two begins is luck): 1 today's (section 4). 2 (`EventWays`) *Solar, the last bit of shade*: the lawn is hot, he hops under a tree, the sun burns it away, he grows thin as a post on what is left of the shade and at last takes his wings for a parasol; his shadow stays burnt into the lawn and does not wave back. *Storm, Zeus draws*: the bolts strike always one step behind him, and from above the marks are a pair of great wings with him in the middle. *Eclipse, eyes in the dark*: he has one glowing feather, eyes open round him, his light goes out; they are pets that came to look at the ring, and he sits down among them. Where the lawn is too small or not even, or if the second fails, the first plays. Boreas, every half hour while Frostfall runs, has two of his own by turns (`EventFrost`): 1 *Frost, the snowman*: a flake on his nose, a heap with two wing tips, a snowball for the giant. 2 *Frost, the sled*: both blow at once, he rides his own wings, two beards are stroked.
