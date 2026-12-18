# HUB · what changed (Day 19, second pass)

**Your notes:** "Make the layout so the pens are all facing the launch pad and the shop and gift are on the side of the launch facing them", "Make the model for this better" (pad), "More unique and less top heavy" (both shops).

**Now: the hub is a theatre round the launch pad**
- The eight pens stand on a half ring south of the pad, each turned to face it. Every gate is the same walk from the pad: 3.1 s. A marble spoke runs from the pad to every gate.
- The Wing Shop stands east of the pad and the Daily Gift west of it, level with it, turned toward the pens and the spawn. From the spawn you see gift, pad and wings side by side. Walk: 2.5 s from the spawn, 1.9 s from where a flight lands (limit 3 s).
- The floor grew to hold the ring (307 x 188 studs). The island's hills now rise right behind the pens, so the ring sits in a bowl. The temple and its back court are gone.
- **Launch pad:** one sculpted stud model: compass deck, star ring, light dashes, an approach step toward the spawn and two feather wings on the launch side. Only the core gem glows.
- **Wing Shop "Wing Roost":** a giant pair of wings mantling over the three wings for sale. Widest at the ground, no sign board.
- **Daily Gift "Sky Gift":** a giant winged present on a cloud cushion, its lid floating open over a glow.
- Station names float over the stands like the pad's, so nothing heavy sits on top.

**Checks** (`python tools/hub_layout_check.py`, now 7 rules for turned pens, plus a self-test of 6 bad layouts): launch lane clear, no overlaps and no 0.5 to 10 stud gaps, every pen faces the pad with a clear walk, shops within 3 s and in the first view, everything on the floor, training decor does not collide, training spots clear. All PASS. gate0 PASS. Z-fight scan: 0. World parts 4349 of 5000.

**Tune it:** the live card "HUB v2 layout planner" starts on the built values and runs the same rules.

**Not checked:** a real phone, two or more players in the hub at once, the waterfalls of the rebuilt island (the worker reports they may not show from outside).
