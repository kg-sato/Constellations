# The owner's fourth round of notes (28 December, 18:30 to 18:40), word for word

He graded the first review page (35 cards good, 3 to change) and answered the open questions. The notes on Paper, Lunar Crystal, Galaxy, First Light, Olympian (jewels), Boreas (events on the left of the pill), three and ten eggs in his list are those of the second and third round; the page database shows no new date on them, and they were done on 27 and 28 December (looked at again today: they are).

| Point | His words | State |
|---|---|---|
| Look of the creatures | "the lions face is too fat"; "alot of the pets' faces look really fat and not as athletic as the example ones" | every head is drawn in along its own axes, most at nose and jaw (`slim` in `tools/art/beasts_voxel/_step.py`, `_kit.py`); 17 round-headed ones more than the rest |
| Look of the creatures, 20:00 | "the lions eyebrow ridge / bone structure isnt protruded enough. do the same for alot more of the menacing pets too" | first try, by eye: "The lino now loos even worse. Analyze how the facial structure is supposed to look like instead of just guessing. have a actual formula or solution instead of winging it". Second: the face measured from his picture and built from the measures (`_face.py`, docs/VOXEL_LOOK.md 8c). Faces measured from the other animals of his video: offered, WAITS for his yes |
| The lion, 20:40 | "There needs to be more mane on the forehead, see how the crown makes the back hair flat on ours? make sure it matches how it looks to the example, we can have the crown float / hover over instead if need be with animations there too" | the hair stands up from the hairline as in his picture (fitted to its outline), the crown floats, sways and flies up in the roar |
| Eyes, 20:55 | "Last issue is that they have eye socket / divots that the eyes are actually palced in while ours is just placed flately" | real sockets on all pets but the robot and lens eyes (Orbit Drone, Saucer Squid) |
| Fierce faces, 23:15 | "Yes, do them", then "actuall nevermind, just do it without right now and see how it works. recorrect afterwards if its off" | eleven cats, dogs and foxes got the lion's kind of face, shaped by eye (`LIONS` in `_step.py`). Bears, dragons, birds, sea animals not. WAITS for his look; small flaws: the stripes on the Astro Cat's cheek, a stripe tip at the Void Kitsune's nose |
| Brows, 21:45 | "Some of the eyebrow ridges are too extreme now, just make them look agressive thats it" | the heavy plates are gone: one slim slanting bar over each eye |
| Pens | "you're not doing it correctly, just look at other games and how they do it" | no rows and no homes any more: every pet wanders over the whole pen (`Pets/PenWalk`), pets a little smaller so that there is grass to walk on (`PenRoom.Roam`) |
| Winter Egg, card in the shop | "the frame rate of the animations are too low" | all six creatures move at every frame, on phones too (was 31 and 16 a second) |
| Airship | "Rework the airship to boost the minigame and how it makes money instead of making a seperate money source. So maybe add somethjng there similar to the olympus potion and add boosts." | a crate holds no money any more but a boost for one of the next flights: its landing pays x9 and more, some also bring 2x luck and more for its rescue. They wait in the pill, one flight that counts uses one. The time to the last wings stays the same (87 minutes in `tools/pace.py`) |
| Airship | "see how adding a sound looks" | wing beats and wind when it leaves and comes home, a knock for each crate; quiet, heard from the ship |
| Frostfall | "Make the frostfall event start on 30th" | `EventsConfig.Frost.StartUnix` = 30 December 2026, 0:00 in Toronto; in Studio it goes on running for tests |
| Frostfall | "also add on the bottom somewhere when it begins again, look at how other games do it and do the same for us" | a line at the lower edge of the hub: FROSTFALL IN 12:34, before the first day in days and hours, FROSTFALL IS HERE while he is there |
| Old sounds | no answer | the new ones stay |

## For the review page (tools/review_page.py shows these first)

| # | Card | His words | What was done |
|---|---|---|---|
| 32 | The new look of the creatures: All 141 creatures | the lions face is too fat; eyes placed flat; some of the eyebrow ridges are too extreme | Slimmer heads, eyes in real sockets, one slim angry brow over each eye. The lion has a tall mane and its crown floats. |
| 33 | The pens: Pens full of the new creatures | you're not doing it correctly, just look at other games and how they do it | No more rows. Every pet walks around the whole pen by itself, stops for a moment and walks on. |
| 34 | The Winter Egg: The card in the shop | the frame rate of the animations are too low | All six creatures move at the full frame rate now, on phones too. |
| 35 | Windows: Airship | Rework the airship to boost the minigame and how it makes money instead of making a seperate money source. | Crates hold no money any more. Each one makes your next flight pay much more, and some make its rescue luckier. |
| 36 | Windows: Frostfall | also add on the bottom somewhere when it begins again | It starts on the 30th. At the bottom of the hub a clock says when it begins again. |
| 37 | Wings: Paper Wings | The flying of the wings looks a little too twitchy | Done on the 27th: two or three slow beats, then a long glide. |
| 38 | Wings: Lunar Crystal Wings | It looks too circlishand too far apart. | Done on the 27th: pointed blades of crystal in place of the round fan, closer to the back and to each other. |
| 39 | Wings: Galaxy Starlight Wings | minor clipping / bugs when you walk because some parts of the wings are hitting eachother. Make the wings flap a little more | Done on the 27th: the dark fold stays behind when you walk, and the wings beat almost twice as wide. |
| 40 | Wings: First Light Wings | Make the corners / blades of the thing look better, its currently just a generic cone but add more details on it. | Done on the 27th: carved claws with a gold root, a ridge and a glowing edge in place of the cones. |
| 41 | Wings: Olympian Wings | Make the jewels on the top higher quality and dont make them clip into eachother. | Done on the 27th: three large cut stones a side, each in its own gold setting. |
| 42 | Sky events and the potion: Boreas | Make sure that the events are shone on the left side of the dynamic island if not done already | Done on the 27th: the running event stands first, on the left. |
