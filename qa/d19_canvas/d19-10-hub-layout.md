# HUB · what changed (Day 19)

**Why:** the Wing Shop and the Daily Gift sat 76 studs behind the spawn, with a 2-stud gap against the walks and solid back walls across pens 7 and 8. The floor washed out to white and the pad's glow hid the pad and its sign.

**Now**
- Both stations are open, striped-awning pavilions beside the runway, between the spawn and the pad. No back walls.
- Walk time to either shop: 1.1 s from the spawn, 0.8 s from where a flight lands (limit 3 s).
- Each has a big two-sided sign board on its roof. The board shows the station name and its live line (next wings and price, gift timer).
- Floor is toned stud grass. Marble is for the paths only: runway, a shop street across it, cross walks, frontage walks, spine.
- Launch pad: only the centre core still glows. Rings and deck chevrons are plain colour. Holo rails, chevrons and boost rings glow half as much; pad particles emit half the light.
- The temple stays as the back landmark, on a terrace flush with the rim and both frontage walks.

**Checks** (`python tools/hub_layout_check.py`): launch lane clear, no 0.5 to 10 stud gaps, all 8 pens walk straight to the middle, shops within 3 s and in the first view, everything on the floor, training decor does not collide. All PASS. Z-fight scan: 0 new.

**Tune it:** the live card "Hub layout planner" runs the same rules. Move the sliders, then Approve the card with the values you want.

**Not verified yet:** how it looks in the game (captures follow as AFTER cards once Studio is out of Play).
