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

## For the review page (tools/review_page.py shows these first)

| # | Card | His words | What was done |
|---|---|---|---|
| 43 | The new look of the creatures: All 141 creatures | the owl is wrong; Do the same check i just made you do for the owls on all the pets | Both owls have a real owl's face now. All 141 faces were checked and 28 were fixed: eyes free, beaks and noses in place. |
| 44 | Windows: Airship | Rework the ship to give other perks too | Crates can now also bring a perfect start, rings that pay up to 6 times, big pets or shiny pets for the next flight. |
| 45 | Sky events and the potion: Boreas | dont see it on the top bar? | He stands in the top bar with his clock for as long as his snow lies. |
| 46 | The Winter Egg: The card in the shop | make them the same framerate as the game? still looks like 4 fps | You were right. The egg and all six creatures move at the game's full frame rate now. |
