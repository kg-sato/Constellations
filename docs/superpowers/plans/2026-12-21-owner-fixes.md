# Owner fixes, 2026-12-21

Every item came from the owner on 2026-12-21. "Now" items copy a reference or remove something, so they need no design
choice. "Board first" items are new looks or scenes: storyboard on the canvas, owner OK, then build.

Rule for every line of text (owner): does the player need it, is it distracting, can they read it and gain anything? If
not, it is not in the game.

| # | Owner said | Do | When | Passes when |
|---|---|---|---|---|
| 1 | Choosing a pet is impossible, the game locks | The clouds' tap boxes ride with the clouds | Now | tools/pick_probe.py: a real mouse click picks the pet and the player gets home |
| 2 | No signs or plot numbers; floating name and money / s | Plot board gone; owner's face, name and $/s float over the pen; a free plot shows nothing (TFA-21) | Now | No PlotBanner, "EMPTY PLOT" or "Plot n" in the place; capture beside TFA-21 |
| 3 | No sign at the training device | Station sign gone; the Upgrade prompt sits on the station itself (TFA-19) | Now | No TrainSign parts in the place; the prompt opens the window in Play |
| 4 | No circles in the plot, pets roam free | Neon ring under each pet gone; no "FREE SPACE" / "LOCKED" words in the pen | Now | No RarityRing in Play; capture of a full pen |
| 5 | Remove the auto-equip | A saved pet goes to the bag; the player places it | Now | gate0 row: the pen is unchanged after a save |
| 6 | Useless text after the loading screen | Title card and bars over the first flight gone | Now | Captures of the first 6 s with no text |
| 7 | Constant text in the cutscene | Every caption gone; only the two lines that ask for input stay ("Pick a pet!", "Swipe!") | Now | No caption at any other beat |
| 8 | Text: double shadow, generic font, no TSR glow | One outline, the dark band gone; TSR's fonts by role; soft coloured glow behind titles (TSR-05) | Now | Crops of ours beside TSR-05 at the same size |
| 9 | Workshop model and name | Name "Workshop" everywhere now; model on a board | Now / board | Owner OK on the board, then a hub capture beside the references |
| 10 | Cutscene after the fall: pacing, villain | New board: short, simple, a villain children read at once | Board first | Owner OK, then a real landing in Play |
| 11 | Pet reveal has no suspense | New board: a slow ramp up to the pet | Board first | Owner OK, then a real landing per rarity |
| 12 | Loading screen generic and weak | New board | Board first | Owner OK, then PC and phone captures |
| 13 | Remaining deferred items | The close-out list, only what does not belong to a part being replaced above | After | Each one checked or listed as not done |

Why these came back so often, and the guard for each:
- The pick was tested through a script seam, not a click. Every input is now tested with real mouse input.
- Removals left the thing in another file (the nests went, the ring under the pet stayed). Each removal is checked in the
  running place by name, not in one source file.
- Looks were approved from my own description. Each look is now checked as a crop beside its reference.
- Features were added without asking. Nothing outside this table goes in.
