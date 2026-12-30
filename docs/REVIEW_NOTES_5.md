# The owner's fifth round of notes (29 December), word for word

He graded the pages of the night of 28 December: almost all good (the 16 wings with their films, the pets of section 1, one egg, the pens, the loading screen,
landings, reveals, sections, hub films, windows, signs). "Same as the one egg comment" (three and ten eggs) and "the lions face is too fat" were about clips from before.

| Point | His words | State |
|---|---|---|
| Owls | "the owl is wrong" | Thunder Owl and Frost Owl built anew: an owl's round face, a short hooked beak, angry eyes in their sockets, horns out of the way (`owl_face` in `tools/art/beasts_voxel/_step.py`) |
| All pets | "Do the same check i just made you do for the owls on all the pets then add them into the game." | all 141 looked at from the front, and a measuring tool for what covers an eye (`tools/eye_check.py`); 28 were changed and are in the game |
| Airship | "Rework the ship to give other perks too" | four perks for one flight beside money, luck, Wing Power and pets: a perfect start, ring money x3 to x6, big pets, shiny pets (`AirshipConfig.Perks`, test `tools/ship_perks_test.py`) |
| Boreas | "dont see it on the top bar?" | in the game he stood there; the clip only pretended his snow, so the bar did not know. A film's event now stands in the bar like a real one |
| Winter Egg, card in the shop | "make them the same framerate as the game? still looks like 4 fps" | true: 5 pictures a second each. His Studio runs at graphics level 2, where Roblox draws one ViewportFrame a frame. The egg and its creatures now share a picture (`PetVisualController.CardPet`, stage), moving parts live in a WorldModel, and clips are filmed at level 10 (`tools/studio.py`): 88 to 94 % of the clip's pictures are new, before 17 % |

| Shop items | "make sure you have the gamepasses created" | all 24 stand on the Roblox site, for sale (`tools/shop_site.py`) |
| Friendly animals | "Make some of the pets, such as ghe capybara which are considered not household but friendly / cute ones have a less menacing strucutre" | 18 of them: round eyes, soft brows, closed smiling mouths, no fangs or tusks, blunt nails, shorter snouts (`GENTLE` in `tools/art/beasts_voxel/_step.py`) |
| Capybara | "the capybaras core / body is too wide compared to its head" | head larger, body slimmer: from the front they are about as wide as each other; the Dewdrop Capybara too |
| Stats | "do % scaling based off of your other pets instead of flat numbers ... Add a special trait to the capybara ... Highest level pets from ltms should give like 300% ... something related to events too as a perk" | the nine pets that are only sold earn 100 to 400 percent of the owner's best other pet; the capybara lets all others in the pen earn 25 percent more; event pets earn double (Aurora Wyrm triple) while an event is on, the top ones bring more Snowflakes (`PetsConfig.Exclusives`, test `tools/sold_pets_test.py`) |
| Stats before buying | "let the players view the capybaras stats before purchase" | a STATS button on the Release Bundle's card; a tap on the Winter Egg's creatures and on Boreas' two pets shows theirs (`UI/PetInfo.luau`) |
| The card with the stats | "make the shop pet card that lets you view stats higher quality like the others too" | it wears the world of the card it comes from (the bundle's sky with clouds, the egg's northern lights), the pet stands in its halo, every perk is a card of the Shop with its colour and sign; the STATS button no longer lies on the wing |
| Event rarity | "scale the capybara so its a higher rating than all pets ... Make a seperate rating for event / limiteds", "just have 1, and have like a higher tier like timeless and eternal but something more creative" | Starborn, one rarity for all nine, above the others (docs/CREATURES.md); the capybara is the highest: 400 percent, 3x in events |
| Winter Eggs by saving up | "Make sure players are able ti get the winter eggs via saving up in events too" | one egg for 400 Snowflakes, beside its Robux price (docs/WINTER_EGG.md) |
| Frostfall timer | "Can you have the frostfall timer in the actual top bar instead of the bottom?" | it stands on the pill in the top bar all the time: when Boreas comes, how long he stays; the line at the foot of the screen is gone |
| The lightning he pulls (way 4 into a pet's reveal, `Pets/RevealWayRope.luau`) | "the lightning / string you pull on in the cutscenes still needs a little work" | a cord of lightning in place of the flat white strip: white core, glowing sheath in the knock's colour, arcs, forks, sparks; through both hands, a whipping end |

## For the review page (tools/review_page.py shows these first)

| # | Card | His words | What was done |
|---|---|---|---|
| 43 | The new look of the creatures: All 141 creatures | the owl is wrong; Do the same check i just made you do for the owls on all the pets | Both owls have a real owl's face now. All 141 faces were checked and 28 were fixed: eyes free, beaks and noses in place. |
| 44 | Windows: Airship | Rework the ship to give other perks too | Crates can now also bring a perfect start, rings that pay up to 6 times, big pets or shiny pets for the next flight. |
| 45 | Sky events and the potion: Boreas | dont see it on the top bar? | He stands in the top bar with his clock for as long as his snow lies. |
| 46 | The Winter Egg: The card in the shop | make them the same framerate as the game? still looks like 4 fps | You were right. The egg and all six creatures move at the game's full frame rate now. |
