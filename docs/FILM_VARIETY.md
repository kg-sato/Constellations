# Making the look-alike cutscenes different (2026-12-23)

The owner, 2026-12-23: "Some of our animations / cutscenes are repetitive / isnt different enough. The forge cutscenes are basically all the
same and some of the cutscenes are too similar." The wings' films: `docs/SET_FILMS.md`. This file: all the others. Each section is one job, for one
helper, in files of its own. Older words that hold: "slow down some of the cutscenes, they go by a bit fast", "Make the cutscene for arriving in
each section a little shorter" (they stay as short as they are), "Use the salute animation less, have more human expression / visuals".

## 0. Rules for all of them

1. A film must be known by its first picture and by its last. No two films (or versions of one) share the first picture, the way the hero is shown at
   the peak, or the closing picture: another side, height, distance, lens, another thing he does.
2. Versions of a film that comes again and again (falls, reveals, take-offs, landings) take turns and never come twice in a row. A test attribute picks
   one (as `QAFallOpening` does).
3. No shared body move in more than three films. Used far too often until now: handsOnHead (17 files), mouthCovered (12), shieldFace (11), startleJump (11),
   openArms (10), gustHit (10), leanCurious (9), fistPull (8), backAway (8), jumpForJoy (7), peekFingers (7). Section 9 says who keeps which. The new moves
   are there too: use them, or build your own out of poses.
4. What must stay: every hand-over to the game (camera, stick, server clock, stamina, light), the length, what the player is told and where he can read it,
   Reduced Motion, the skip, the faster films, both budgets (PC and phone), QTEs and what they do. The look: block clouds, round-edged blocks, soft light.
5. Clouds only where they are the story (owner, 2027-01-01: "Too many cloud cutscenes that become repetitive later on"): the wall of cloud (`Cine/CloudWall`) stands in the
   whole take-off alone; the screen's clouds (`UI/CloudCover`) close over the first two falls of a session and their way home, over a landing that follows a new section, and round a
   set film seen whole. Everywhere else the same calls bring a gust of wind: `CloudCover.Wind(true)` before each `Close` or `Set`.
6. The camera rules of `docs/FILM_PLAN.md` section 1. No new text, no new UI, nothing explained.
7. Look at everything on the PC and on the phone (three pictures a shot), whole and short, and with the eyes of a child who has seen the other versions ten
   times: is this one really another film?

## 1. The falls (`Pets/FallFilm`, `FallPoses`, `FallStage`)

**Since 2026-12-27 without the storm giant, his fights and opening 3 (owner: "Can we remove the boss part and replace it with something
else that makes us land like asteroids with pets?"): `FallOpenings` has the two ways into the fire, `FallEndings` the three landings. The rest
of this section is how it was.**

**Since 31 December the falls are lit and filmed like the pick and the bosses (owner: "Make sure that same type of cinematography aswell as lighting is applied to the cutscenes before it,
starting from when you fall from the sky").** One weather: the pick's storm with its eye (`PickStage.NewSky`, `Light`, `Grade`, `Shade`) stands there from the first picture on. Every beat begins with
`K.air{ Storm, Eye, Sun, ... }` (`Pets/FallAir`, its head is the manual): `Storm` goes from 0 (the section's evening) to 1 (exactly the pick's light), the eye stands behind whoever is looked at, the sun
behind or beside him. The way in 3 (`dive`) is seen out of his own eyes; ending 2's dive looks back up at him. A new beat needs such a line, or it keeps the light of the one before; a lamp for his
face stands ready a beat early (`Lamp = ` in the beat). The section's own sky no longer shows in the falls, its plain and colours do.

Three fights exist; what comes before and after them is the same in all. New: three openings and three endings, put together so that no landing repeats the last
one's opening, fight or ending. The first landing of all keeps today's opening ("Evening") and ending ("Backwards"). The pets are taken in the opening; the
fight begins with the storm's hand closed round them; after the ending he, the crater and the three clouds lie where they lie today: from that picture the lens leaves him for the pick (Pets/PickStage).
Put the openings and the endings into modules of their own beside FallFights (`FallOpenings`, `FallEndings`: the same way of adding beats).

Openings (whole 5 to 6 s, short 1.9 s):
- **Evening** (today's): the glide with three pets, the eyes behind them.
- **The soft bed.** Night with a big moon. He is tired, drops onto a small fat cloud, pats it like a pillow, the three pets roll up against him. The cloud rises and sinks
  a little: it breathes. He feels it, taps it, puts his ear to it. The lens goes back, and back, and back: the cloud is the tip of the giant's nose. Under them two
  yellow eyes open and squint at him. One slow look into each other's eyes. It sneezes them off; the pets tumble down its brow into its open hand.
- **The hunt.** No calm at all: it begins in the middle of a chase. Walls of black cloud race by, he flies as hard as he can with the three pets before him, looks back
  under his arm; behind them one hand after the other shoots out of the walls and claps shut like a gate. Far ahead a round hole of evening light, their way out; it
  becomes smaller. He pushes the pets on, one, two; a wing's length before the light the hole closes, and it was the mouth of the giant. He hangs before its teeth.

Endings (whole 5.5 to 6 s, short 3 s):
- **Backwards** (today's): on his back, reaching up for what he lost; the burning pile.
- **Head first.** He shakes himself and dives after the three clouds. The lens dives with him, close over his shoulder. He gets one hand on the first cloud and sees the
  pet's eye in its hollow; lightning strikes between them. The ground fills the picture. He throws his wings open as a brake and skips over the plain like a flat stone,
  once, twice, three times, ploughs a long furrow and stays on his seat with stars round his head; the three clouds come down before, beside, behind him, and he hops at
  each one.
- **The falling star.** From the ground, a quiet meadow of the section, one flower close to the lens. A star falls, swells, breaks into four. The lens does not move
  until the blow throws it over: turning sky, earth, sky. Then smoke, embers, and a hand that comes over the crater's edge; he pulls himself up, coughs, sees the clouds.

Shorter since 2026-12-24 (owner: "Make the falling cutscene / battle shorter"): the whole film 18 s (was 38), the short one 8 s (was 13). Each story above keeps its strongest pictures and has lost
the others. Evening: the glide, the eyes, the giant and his hand. The soft bed: he falls on it, the lens goes back to the two eyes and the sneeze, down its brow into the hand. The hunt: the hands
that shut like gates, the light that was a mouth. Every fight: one picture before the ring, the ring, what comes of it, the blow. Backwards: on his back, the three strikes, the crash, the quiet.
Head first: the dive with his hand on the cloud, the flat stone, the ground that bursts under him, the quiet. The falling star: the meadow, the blow that throws the lens, the hand over the edge, he
sees them. The short film has the end of the opening, the ring, the blow and the crash. No picture is under 0.8 s.

How it is built (2026-12-23). `Pets/FallFilm` still is the frame: the stage, the cast, the clock, the skip, the pick's last state (`F.Settle`). `Pets/FallOpenings.luau` and `Pets/FallEndings.luau`
lay the beats of the others with the same helpers as `Pets/FallFights` (the table K in FallFilm; an ending gets G too, the helpers of the fall and of the plain): `K.beat(name, real seconds, shot, enter,
step, cues)`. Read FallFilm's own `crane` .. `giant` (openings) and `fall` .. `after` (endings) to see how the stage is used, and take none of their pictures.
- An opening starts under the clouds that close over the flight (they tear open in `Light`) and ends where FallFights begins: the pets closed in the storm's hand `hands[1]`, he before it; before the whole fight 2
  (Breath, `K.fight == 2`) they are still round him.
- An ending starts with him thrown out of the sky, the three clouds beside him, and ends as `after` does: the crater open (`G.crash()` does the crash itself: the ground mode of the character, the crater, the blow), he on his
  spot, the clouds on theirs, the last picture exactly `site.Pick` / `site.PickAim` / `site.Fov`, the giant walking away (`G.goAway(dt)` every frame, `G.looksBack(seconds)`), smoke on (`G.smoke(true)`, `G.smoulder(dt)`).
  A skip jumps over all of it into the same last state.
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
  the crack that looks for him. Since 2026-12-27 ("Remove the eye") Uncommon, Sacred, Divine, Celestial and Supreme have a window full of light in its place, and Common and Rare
  neither ways nor hushes: their films had to be short, each has one quick way in of its own (`World.Lead`).
- **Six last pictures**, chosen by the pet's size and by turns, name, number and card in places that fit each (nothing covers a face): today's; from the ground between the pet's front paws,
  he behind it with his chin on its back; both on their backs in the grass from straight above; he on its back (only a large one); it on his head or shoulders (only a small one);
  both come walking side by side towards the lens, which backs away.
- In the thirteen worlds the player's first move is another one in each (section 9).

## 3. A new section (`Cine/HorizonFilm`)

Until 2026-12-26 every section had a film of about six seconds. The owner: "also reduce the cutscene when you enter a new zone for the first time even more, 3 sec max, remake it instead of speeding that one up, no
need to intro the whole thing just indicate a new zone was reached." Now there is one moment of 2.6 seconds for all of them, and he never stops flying: the real character at his own speed, no double, no set.
- To 0.3 s: the gate bursts, a slow beat, a ring of the section's blocks flies out past the lens, one hit. To 1.7 s: the lens is before his face, he makes one proud move, and the section's name flies in letter by
  letter under "New Zone!" (`UI/CineUI.ZoneTitle`). To the end: the lens whips back behind him, he flies through the letters, and the controls are his.
- What makes the sections different is a table: `LANDS` has a row each (blocks, their colours, sparks, the hit), `WAYS` four ways of the lens and `MOVES` three moves of his, which take turns. A new section needs its row
  in `LANDS` (`tools/gates/section_tables.py` counts them).
- The lens stays within 20 studs of his line and passes the gate only through its opening (`OPEN`). While it is before him there are no rings (`State.FilmAlone = "Clear"`).
- Once in a save, ever: the server keeps the farthest section he ever flew into (`SeenZone`), landed or not. Two new ones in one flight: only the first gets the moment. In a section he knows the gate breaks, with its
  sound, the new sky and the name on the pill at the top; after the moment the pill does not say "new section unlocked" again.
- A tap skips it. Reduced Motion: the lens stays behind him; only the name and some of the sparks.
- Testing: `python tools/film_lab.py <worker> land7 land7_k land7_r known7` (whole, skipped, Reduced Motion, and a section he has been in before), then `dev=phone_20x9`. The line CASE says the real seconds:
  HorizonFilm warns above 3.

## 4. The sky events (`Cine/EventFilm`, `Flight/EventArrival`)

The sun keeps today's film: he flies up to it and the front throws him over. The other two get films of their own (about as long, the same arrival in the sky, the same hand-over):
- **Storm: hold on!** He stays on the ground. The wind comes: leaves, then stones, then he: he grabs the nearest thing that holds (a post, the pad's edge; if none is near, a block he drops behind) and
  flies out from it like a flag, feet to the sky, lens low and hand-held, everything rushes past it. A bolt strikes a stone's throw away. Then the eye of the storm: sudden quiet, one shaft of light on him, he hangs there a
  moment longer, looks round, and falls on his seat.
- **Eclipse: the shadow.** Nobody flies, nothing explodes. From high up: the edge of the shadow runs over the hills, over the sections' walls, over the plaza, lamp after lamp lights up. On the ground: he plays with
  his own shadow until it goes out. Dark. The ring lights up behind him; slowly, without a stroke, he and every petal round him rise from the ground; he turns once in the air with closed arms; they all come down softly.

## 5. The training's next level (`Cine/ReachFilm`), in the middle of a training visit

The owner, 2027-01-01: "The fly farther cutscene needs to be in the same section and not at home as to not make it too dramatic. Make it similar to the new section cutscene." The films at his Workshop (a
burst of his wings, the gate that grew out of the lawn) are gone. Now: 3.5 s, the same for every section and in each one's own look, sky and light. He flies up to its gate, the lens comes round his shoulder and the
land lies before him, its name flies in as it does when he gets there (`HorizonFilm`), under it "You can reach it now!", and the wind has him again. Once for each section, from the second on.

## 6. The Sky Tree's next looks: gone

The owner, 2026-12-24: "WE dont need that many cutscenes for the skill tree. Just have the opening one and nothing else". What is left is walking up to it (section 10).

## 7. Merge, Index page, gift (`Cine/SetsFusion`, `SetsHall`, `SetsGift`): the last pictures

Good films of their own up to the peak; then he always stands beside the thing, the words above. New last pictures:
- Merge: the grown pet lowers its head to him, he can lay both arms round its nose; lens low at his back, the pet fills the picture; its name low.
- Index: from over the golden statue's shoulder down on him, tiny in the great hall, and all the hall's lights go on away from him.
- Gift: pile on: he lies at the bottom, the pets on top of him, only his head and one arm look out; lens on the floor before his face. They are shapes of light: who they are is told by their reveal, which follows.

## 8. Take-off and coming home (`Cine/TakeoffFilm`, `HomecomingFilm`): seen every round

The take-off's whole one (first of a session) stays. The short cut (3.6 s) and the homecoming (2 s, the end of the 3 s from the reveal to the stick; no whole one since 2026-12-26) come back every few minutes and have three more versions each, by turns:
- Take-off: *Straight up*: the lens hangs high over the pad and looks down, the hub small as a toy; he grows out of it and shoots past. *One stroke* (2026-12-27, for the run-up): low before him, chest out; one beat
  of his wings lifts him as he stands, the lens goes half round him in the air, the second beat takes him off. *The gust*: the lens lies on the pad behind him, 8 studs off so that it is clear of the deepest pair of wings, they fold, everything trembles, and it is dragged along behind him.
- Coming home: *Too fast*: he comes in low, brakes with his heels through the grass and stops with his nose at the lens. *Express*: a small cloud carries him in, shakes him off onto his seat and trots away, the pets run up. *There he is*: from
  the grass, the pets look up, a shadow grows between them, they catch him in the air and go down with him. The pets are the new ones only (the owner, 2026-12-24): those that live in
  the pen stay in it.

## 9. Body moves: who keeps what

`python -P tools/film_alike.py --moves` prints which move (`Flight/BodyPose` REACTIONS and the films' own poses) is in which film. A move is in at most three films, never twice among films of the same kind, and what a film has him do is written in its line of `docs/FILM_LEDGER.md`: read that before giving him something to do.

## 10. Films that come again and again: versions that take turns

The owner, 2026-12-23: "Make sure that if there are alot of cutscenes, they are all unique, non repetitive so that its never boring." What a player sees every few minutes needs more than one version. Never the same twice running, a test attribute picks one, lengths, texts, presses and hand-overs stay as they are.
No two days begin alike (2026-12-24): each session used to open with the same whole films (take-off, merge, gift, walk to the
Sky Tree) and then the same order. Now a newcomer's first session has them whole, later sessions every other time (`FilmSpeed.Whole`), and
where the short ones begin is luck.
- **Merge, short** (7.3 s; the whole one, 14.6 s, only for the first merge of a session and the first into the biggest size: until 2026-12-24 each new size began it again; `SetsFusion`): 1 *The comets*, today's. 2 *The totem*: he waves the three pets up onto each other's backs, the tower tips over him, he holds against it with both hands and his shoulder; at his press it goes together like an accordion, the grown pet comes down over him, he shuts himself in his wings and then sits at its feet as in an armchair. 3 *The raising* (2026-12-27, in place of the scuffle, which the owner found too goofy): he lifts his hands as if the air were heavy, one pet after the other turns to light and runs into the ring under his feet; at his press the grown pet rises out of the ring and he stands up on it, wings wide. After the whole film, which is version 1's story, 2 comes first.
- **Gift with a pet, short** (7 to 9 s, then the reveal of its pets; the first of a session and the seventh day keep the meteor; `SetsGift`): 1 *The meteor*, today's. 2 *The runaway*: the gift has the pets' own feet under it (with a pet that has none it hops, its tail out at the back) and runs from him over the meadow; he throws himself on it, is carried along backwards, pulls at the lid (the presses), it trips. 3 *The balloons*: the gift floats away on a bunch of balloons; he flies up, hangs on its ribbon, with every pull (the presses) one balloon goes; they sink, faster and faster, and it comes down over him: dark, two eyes, then the lid.
- **Index page** (17 s; every page once; `SetsHall`): one film, the flight down the hall; the statues that wake are the pets of the page he has filled. The two others (*The ride*, *The relay*) are gone (owner, 2026-12-27: "just have the main one and nothing else").
- **Into a storm cloud** (1.2 s with the stick locked, several times a flight until the wings blow the clouds away; `Cine/MomentsFilm` TUMBLES): three ways by turns, the time and what it costs are the same. 1 *Once round* the line of flight, the lens swings out beside him. 2 *Head over heels*, twice, balled up, the lens goes up over him. 3 *The top*: whirled round twice, arms and legs flung out, the lens ducks away beside him and looks up. The joy at every fourth golden ring (0.7 s) goes by turns too: once round, head over heels, a wave with both wings.
- **The training's next level** (`ReachFilm`): one short look at the section it reaches, each in its own look: section 5.
- **Small gifts, calendar days, chests** (the box that pops up over the window, first reward 1.2 to 1.3 s after the click; `UI/PopWays`): 1 today's, it lands and swells. 2 It walks in on three hops, looks left and right and holds its breath. 3 It rolls in head over heels and nearly falls over the edge. 4 Somebody is in there: the lid lifts a crack, the first reward looks out. The rewards end in the same tidy row.
- **Pet reveal** (every landing): four ways up to the cloud and four hushes before it opens (`Pets/RevealWays`), the world of the pet's rarity, eight endings (`RevealWorlds/Takes`), six last pictures (`RevealWorlds/LastPictures`): 1 from the front; 2 from the ground, he pops up behind the pet; 3 straight down, both on their backs; 4 he rides it while it grows; 5 it sits on his head; 6 they walk up to the lens. Each of the four is drawn on its own, never the same twice running. Two pets or more: after the film of the first (at a rescue the one he picked, of a reward the rarest) comes `Pets/AllOfThem`, one version, 4 s and 0.8 a pet. Its motifs belong to it alone: rubbing his eyes, the lids over the lens, the blur in which somebody scurries, the row seen from where he sits.
- **From the reveal to the stick** (3 s at most at every landing, 2026-12-26; the time line is in `Pets/WakeReveal`'s header): two parts turn on their own, so the pair is seldom the same. How they leave the reveal's picture (0.8 s, `Pets/GreetWays`; what was seen least comes next): 1 *The arms* (small ones), 2 *The back* (those that can carry him), 3 *The lens*, 4 *The whirl* (not the widest); after a row of cards *The flock* and *The rush*. Then the clouds, then the homecoming's four (section 8). The Studio attributes `QAFilmWay` and `QAHome` pick one. The wind that took the other clouds, the greeting in the crater and the tailwind (7.5 s) are gone; CALL THEM BACK and the card of a new section wait in the hub.
- **Sky Tree, walking up to it, later visits** (1.3 s; `TreeFilm`): one very simple film since 2026-12-27 (owner: "Just have a 1 really simple short animation and the first visit one"): the wings open behind the tree. The tap on the shoulder and the leaf are gone.
- **Training, a level bought in the air** (33 in a life): a popup in the flight, name and number fly in and his wings answer; the lens stays his own. The six lens moments behind the gates went on 2026-12-24 (owner: "just a popup instead").
- **Training, getting in and landing** (0.7 and 0.9 s, at every visit; the long way in, 1.6 s, only on the first of a session and only if `FilmSpeed.Whole` says so; `Flight/TunnelBeats` PEN, `TrainingClient` arrive, land): three each by turns, never the same twice running, no longer than before; where the turns begin is luck, only the leap never begins (it is nearest to the long way). In: the leap; head first with both arms ahead like into a pool; backwards, he lets himself fall into the wind. Out: on his feet; on his seat, a bump and a hop; over his shoulder and up, arms in the air. He goes through the gate's ring with his wings drawn in: whole they would cut through it.
- **The clouds between two places** (closed in 0.25 to 0.55 s, open in 0.5 to 0.8 s, several times a round and in most films; `UI/CloudCover`): four ways by turns, closed they all look the same, so every film may keep its own second for the change of place. 1 *The tear*: from either side, it tears open in the middle. 2 *The deck*: the whole wall comes up from below and goes off over the top, as if one fell through it. 3 *The whirl*: halves and heaps turn in like a whirlpool and fly apart the same way. 4 *The dive*: a cloud far ahead grows until one is in it, a gust blows it off to the right. The Studio attribute `QACover` picks one.
- **A new pet goes into the Pets button** (1.4 s, after every round and gift; `UI/PetToBag`): four ways by turns: 1 it hops up from the foot of the screen; 2 it sails in on a small cloud, looks over the edge and jumps with a somersault; 3 it rolls in like a ball, shakes itself and leaps low; 4 it flies in, once round a loop, and straight in like a dart. The Studio attribute `QABag` picks one.
- **The Olympus Potion** (9 s, once for every potion of Frostfall; `PotionFilm`): one version. Its motifs belong to it alone: drinking in profile, looking into a bottle with one eye, the hiccup, a cork with wings of its own. It uses no reaction of the others.
- **Frostfall's opening** (8 s, once a season; `FrostIntro`): one version. Its motifs belong to it alone: the flake on his wing, the sleigh's skid and its wave of snow, a sheet pulled off in three tugs, the mammoth's sneeze, sliding on his belly.
- **Sky events** (about 9 s, the Solar Flare 6.7 and the Storm 6 since 2026-12-27; one every 15 to 30 minutes; `EventFilm` chooses, event by event: they take turns, which of the two begins is luck): 1 today's (section 4). 2 (`EventWays`) *Solar, the last bit of shade*: the lawn is hot, he hops under a tree, the sun burns it away, he grows thin as a post on what is left of the shade and at last takes his wings for a parasol; his shadow stays burnt into the lawn and does not wave back. *Storm, Zeus draws*: the bolts strike always one step behind him, and from above the marks are a pair of great wings with him in the middle. *Eclipse, eyes in the dark*: he has one glowing feather, eyes open round him, his light goes out; they are pets that came to look at the ring, and he sits down among them. Where the lawn is too small or not even, or if the second fails, the first plays. Boreas, every half hour while Frostfall runs, has two of his own by turns (`EventFrost`): 1 *Frost, the snowman*: a flake on his nose, a heap with two wing tips, a snowball on Boreas' nose. 2 *Frost, the sled*: both blow at once, he rides his own wings, Boreas throws him a scarf.
