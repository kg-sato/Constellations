# The films about new wings: one template (28 December 2026)

The owner about the Sandglass film: "The remake for the sandglass wing works really well, that simple cutscene with a setting theme and look was well done. Follow that same prototype / timing scheme for the rest". Before, about the same film: "Should be 10 - 15 sec max, change the cutscene to be more basic". These two sentences go before everything older in `SET_FILMS.md`, `FILM_PLAN.md` and `FILM_LEDGER.md`.

The model is `src/client/Cine/SetsTomb.luau` (tier 13): look at its pictures first, `qa/lab/wingse_pc_16x9_13_1.jpg` and `_13_s_1.jpg`. It stays as it is. The skeleton all others share is `src/client/Cine/WingStage.luau`; its head says what a film hands over.

## What makes it work
1. **One place, one look.** The whole film stays in one place with two main colours and one accent, and they fill every picture. No second place, no journey, no weather change except the one the big thing brings.
2. **One big thing** (30 studs and more) at the end of a straight view. It is seen in five of six pictures. It sleeps, then it wakes, then he hangs before it.
3. **One small thing** he touches. A child understands without words: he touched it, so the big thing woke, so he got the wings.
4. **The wings are made of the place** (its sand, its light, its ice), on his back, while he looks at us.
5. **Six quiet pictures.** Each has one idea and can be read in half a second. The lens only pushes, pulls or rises slowly: no whip, no spin, no shot under 1.2 s, no shake apart from the skeleton's.
6. **He is seen in all six**, whole, never cut at the head, his face to us in pictures 3, 5 and 6.
7. **No stats before the end.** Then the three cards come at the left, the name low at the right, and it stands still for more than a second.

## The times (scene seconds, from WingStage; never changed in a film)
| Picture | Whole film | Short cut | What |
|---|---|---|---|
| 1 arrive | 0 to 1.5 | | he comes in by the place's own way and lands |
| 2 cross | 1.5 to 3.3 | | he small, the whole place, the big thing at its end |
| 3 touch | 3.3 to 4.6 | 0 to 0.8 | close, his face; he touches the small thing at 4.05 |
| 4 answer | 4.6 to 6.0 | 0.8 to 2.0 | low and wide: the big thing wakes and all of the place with it |
| 5 grow | 6.0 to 7.9 | 2.0 to 3.45 | he faces us; the stuff of the place becomes his wings |
| 6 hero | 7.9 to 11.4 | 3.45 to 6 | one beat, he hangs before the big thing; cards, name |

## The fourteen films
The set models are there already (`assets/models`, packs in `SET_FILMS.md`); use them again and build new ones only for a big thing that is missing. Poses: one of his own for arrive, walk, reach and mine in every film, so that no two feel alike.

| Tier, module | The place and its colours | The big thing | Comes in | Crosses | Touches | The answer | The wings are made of |
|---|---|---|---|---|---|---|---|
| 2 Rainbow, SetsRainbow | a round lake between waterfalls after rain; slate and soft green, then all colours | a colourless rainbow arch that stands in the lake | slides down the last piece of the slide and splashes onto a stone | hops from stone to stone | one drop of pure colour that hangs in the air | the seven colours run up the arch band by band, the valley gets its colours, sun | the bands of colour |
| 3 Thunderbolt, SetsThunder | a cliff over a black sea; night blue and white-blue | an iron tower like a crown of rods, storm clouds round its top | thrown down by a gust, on one knee, his wings before his face | leaning into the wind | a small bolt that sticks in the rock, still glowing | bolts leap from rod to rod up the tower and stay there like a burning tree | the bolts, blade by blade (at most 2 bright changes a second) |
| 4 Aero Jet, SetsJets | a round deck above evening clouds; orange, white and blue | the four robot arms round the deck, like a flower | rides up through the floor on a lift | along the lit line between the sleeping arms | one large red button | the lights run round the deck, the four arms stand up and swing over him | the parts the arms hand on, bolted on from the shoulder out |
| 5 Lunar Crystal, SetsMoon | a moon plain before a huge planet; violet-blue and ice white | a closed crystal bud as high as a house, the planet behind it | sinks down slowly, without weight | in two long slow leaps | the point of a small crystal | light runs through the cracks of the ground to the bud, it opens like a star | crystals |
| 6 Galaxy Starlight, SetsStars | pink and violet star clouds, planets; one gold accent | a drawing of wings of unlit stars, as large as the sky | floats in head down and turns over | walks on small star stones | the small star, nose to nose | the star flies along the drawing and lights it line by line | the drawing, which comes down to him and fills with galaxy |
| 7 Magma Core, SetsForge | the forge hall; black stone and lava orange, gold | the stone smith at his anvil | rides down a chain | along the edge of the anvil | a glowing piece of ore | the smith's eyes light, he lifts the hammer and strikes ONCE | sparks and lava that cools to black |
| 8 Frost Phoenix, SetsPhoenix | the ice hall; ice blue and white, one warm yellow | the egg as large as a house | slides out of an ice tunnel on his seat | small up to the egg | his warm hand on the ice, an eye behind it looks at him | the egg opens and the grown bird stands up with wide wings | feathers of ice |
| 9 Cyber Mecha, SetsArcade | the neon town at night; violet, pink and mint | a giant hexagon gate that is dark | jumps out of a pipe | from block to block, as in the game | hits the one shining hexagon from below | the town lights up row by row, the gate starts to turn | hexagon plates that click on in steps |
| 10 Void Raven, SetsRavens | a road of dead trees in ash mist; grey-violet, black, magenta | a black sun behind a broken arch | steps out of the mist | the ravens in the trees turn their heads after him | a black feather that a raven holds out to him | all ravens fly up and circle the sun, its ring begins to burn | ravens' feathers |
| 11 Olympian, SetsOlympus | the white and gold hall of the gods, red carpet | the greatest stone king with his sword | walks out of the light of the door | between the small kings, on the carpet | kneels and lays his hand on the point of the sword | the eyes of all kings light up, bowls of fire flare, the king bows | light and gold leaf |
| 12 Astral Glass, SetsGlass | the glass hall; teal, rose and violet | the round window, the largest there is | glides in on a ray of coloured light | over the glass floor between hanging panes | one loose pane; his likeness in it has wings and lays its finger to his | the window comes apart in silence, its panes hang and turn slowly | nine panes that set themselves together |
| 14 World Tree, SetsGrove | a clearing under roots at night; moss green, warm gold lights | the trunk with its closed blossom | drops from a root onto a mushroom cap and bounces | from cap to cap, each lights up | a bud as small as his hand | gold runs up the veins of the tree, the great blossom opens, a hundred lights rise | twigs and leaves |
| 15 Starsea, SetsLagoon | under water: a blue hall of coral, shafts of sun | the giant fish asleep in the reef | dives in with a ring of bubbles | swims, small, past the corals, small fish after him | the tip of its nose | one huge eye opens, then the whole reef glows and the fish spreads its fins like wings | water and small sea stars |
| 16 First Light, SetsDawn | a sea of cloud in the last night; black-violet, then rose and gold | the sun, dark and cold on the horizon | a small flame lights his face in the black | carries the flame over the clouds | sets the flame to the edge of the dark sun | the sun catches fire and rises, colour runs over the clouds | rays |

## What goes
Second places, chases, jokes between the beats, stats in the middle, the second and third blow, the ride, the doubles. Code, props, poses and sounds that nothing uses any more are deleted (look with grep first: Sets*, tools, other films borrow from each other). Every report names what is gone.

## Checks for each film
- Compile offline; `film_lab` cases `<tier>`, `<tier>_s`, `<tier>_r` on pc_16x9 and `<tier>` on phone_20x9, 0 errors.
- The sheet beside the Sandglass sheet: can a child say after one look what he touched and what woke? Is he whole in every picture? Do the wide new wings fit at the end, nothing before his face, the cards beside him and not over his wings?
- `python tools/flash_check.py`: at most 2 a second. Thunder and the forge above all.
- One line in `docs/FILM_LEDGER.md`, a short section in `docs/SET_FILMS.md` in place of the old one (like "13 Sandglass").
