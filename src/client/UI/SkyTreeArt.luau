--!strict
-- Written by tools/art/tree_wood.py: where the Sky Tree's pieces lie on their sheets, Rect = { left, top, width, height } in pixels, and on the
-- tree, Box = { left, top, right, foot } in its units. Do not edit.
return {
	trunk = { Sheet = "tree_trunk", Rect = { 0, 0, 1020, 523 }, Box = { -11.900, -5.400, 11.900, 6.800 } },
	isle = { Sheet = "tree_trunk", Rect = { 0, 527, 480, 274 }, Box = { -5.600, -1.200, 5.600, 5.200 } },
	petal = { 484, 527, 128, 128 },
	firefly = { 616, 527, 128, 128 },
	wide = {
		Income = { Sheet = "tree_wide_1", Rect = { 0, 0, 919, 491 }, Box = { -22.126, -11.471, 0.300, 0.500 } },
		Luck = { Sheet = "tree_wide_1", Rect = { 0, 495, 933, 528 }, Box = { -0.300, -12.370, 22.448, 0.500 } },
		Training = { Sheet = "tree_wide_2", Rect = { 0, 0, 720, 529 }, Box = { -6.287, -12.401, 11.266, 0.500 } },
		Bag = { Sheet = "tree_wide_2", Rect = { 0, 533, 901, 236 }, Box = { -0.100, -3.132, 21.885, 2.623 } },
		Space = { Sheet = "tree_wide_2", Rect = { 0, 773, 713, 209 }, Box = { -17.300, -2.700, 0.100, 2.408 } },
	},
	tall = {
		Income = { Sheet = "tree_tall_1", Rect = { 0, 0, 689, 622 }, Box = { -16.105, -14.300, 0.300, 0.500 } },
		Space = { Sheet = "tree_tall_1", Rect = { 0, 626, 671, 268 }, Box = { -15.883, -3.981, 0.100, 2.400 } },
		Luck = { Sheet = "tree_tall_2", Rect = { 0, 0, 678, 691 }, Box = { -0.300, -15.949, 15.840, 0.500 } },
		Bag = { Sheet = "tree_tall_2", Rect = { 0, 695, 663, 322 }, Box = { -0.100, -5.271, 15.688, 2.400 } },
		Training = { Sheet = "tree_tall_3", Rect = { 0, 0, 593, 703 }, Box = { -5.360, -16.241, 8.765, 0.500 } },
	},
}
