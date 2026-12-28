# What of capybara A is worth taking over, whichever version the owner picks

Source: `tools/art/beasts_form/A/` (`AngelCapybara.py`, `_form.py`, `run.py`), picture `qa/beasts/form/A_AngelCapybara.jpg`. Lengths in the builder's units (creature 7.8 long).

## Eyes (`head()`, `before()`, `gear()` in `AngelCapybara.py`)
- Place `EYE_AT` = (1.10, -3.10, 4.70) (x to the side, -y to the front, z up), look `LOOK` = (.74, -.67, .05). The finished one had (1.07, -3.06, 4.71) and (.80, -.59, .06): turned further to the front, both eyes are seen from there.
- Set both in `before()` as `parts["LidL"].way = (look, place)`, mirrored for `LidR`, with `pivot = None`; `X.eyes` then puts the fine eye there. Settings: `EYE` = .95, `PUPIL` = "round", `FIERCE` = 0; iris `IRIS` = (94, 55, 30).
- Two lights: the one that `X.eyes` makes, up and to the side, and a second one of radius .045 beside the middle (`X.ring_of(6, ...)` in `gear()`).
- Around it only blocks, placed by `eye(along, out, up)` from the middle of the eye. Heights: brow +.315, upper lid +.19, lower lid -.21, cheek bone -.345. Free opening about .30 high.
- The brow (.86 long, .15 high) falls 5 degrees to the outside: that makes it kind. Level or rising looked grim.
- Four small corner blocks, turned 34 and 36 degrees (`tilt(34 * e)`, `tilt(-36 * e)`), make an almond of the square window. This did most for the face.
- Keep the block before the eye low (.42) and set back, or it hides the eye from the front.

## Fur colours (`TONES` in `AngelCapybara.py`, `Pile.shade` and `Pile.add` in `_form.py`)
- Seams (78, 46, 36), dark (122, 78, 50), coat (182, 125, 75), light (240, 190, 126), at the tones -1.2, -.6, 0 and 1.
- A face that looks up gets +.34, one that looks down -.45. Height: `rise` = .24 for each unit above or below `middle` = 2.8. Each block differs by up to .07 by chance.
- Lips `CREAMS` = (250, 230, 200), (226, 198, 162), (196, 160, 126): no pure white. The nostrils lie on `HeadFace`, where the light step leaves their dark colour alone.

## Light on partly covered blocks (`light()` in `run.py`)
- `petlight` lights a face by its corners; a corner inside a neighbour made the whole face dark (the nose looked hollow). `light()` measures each corner at 10, 35 and 60 percent of the way to the middle of the face (at most size * .09) and takes the brightest.
- Call it once before the build. It replaces `petlight.forms` in that Blender only, the shared file stays as it is. It measures three times, so the light step takes longer; it adds no triangles.
