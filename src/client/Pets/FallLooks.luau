--!strict
-- FallLooks (2026-12-22, owner: "Add some variation for the reveal / fight scene as the player progresses"): how the fall film looks in
-- each section. Its set and its clock are the same everywhere; these colours are not.
--   calm    the clouds before the storm, and the light on them
--   storm   its clouds;  deep = their shadow side;  pale = the same cloud in the light, behind whatever is dark
--   rift    the light that breaks through it;  bolt = its lightning
local M = {}

local RGB = Color3.fromRGB

local LOOKS: { { [string]: any } } = {
	{ -- 1 Breeze Valley: a gold evening, a sea-green thunderstorm with hail
		calm = RGB(252, 210, 164), storm = RGB(66, 112, 136), deep = RGB(34, 62, 90), pale = RGB(156, 206, 204), rift = RGB(178, 232, 216), bolt = RGB(226, 255, 244),
	},
	{ -- 2 Rainbow Cloudlands: candy clouds, a plum storm, splinters of the rainbow
		calm = RGB(255, 214, 232), storm = RGB(140, 76, 126), deep = RGB(84, 42, 88), pale = RGB(242, 164, 206), rift = RGB(255, 202, 226), bolt = RGB(255, 230, 246),
	},
	{ -- 3 Thunder Spire: slate and cyan, bolts you can touch
		calm = RGB(176, 200, 228), storm = RGB(70, 82, 112), deep = RGB(38, 46, 72), pale = RGB(120, 184, 212), rift = RGB(130, 220, 246), bolt = RGB(200, 250, 255),
	},
	{ -- 4 Starlight Orbit: lilac clouds under the stars, then night blue with the nebula's rose light in it, fallen stars that still burn
		calm = RGB(232, 184, 244), storm = RGB(52, 72, 134), deep = RGB(28, 38, 88), pale = RGB(140, 178, 244), rift = RGB(255, 168, 232), bolt = RGB(255, 224, 248),
	},
	{ -- 5 Lunar Crater: silver dust, pieces of the moon
		calm = RGB(206, 212, 236), storm = RGB(104, 110, 142), deep = RGB(60, 64, 96), pale = RGB(200, 208, 232), rift = RGB(226, 234, 255), bolt = RGB(236, 242, 255),
	},
	{ -- 6 Zodiac Nebula: magenta cloud with a gold light behind it, the broken wheel of the zodiac
		calm = RGB(232, 176, 238), storm = RGB(134, 58, 134), deep = RGB(76, 30, 92), pale = RGB(238, 150, 216), rift = RGB(255, 204, 128), bolt = RGB(255, 238, 196),
	},
	{ -- 7 Mars Magma Core: rust and ember, rock out of the fire
		calm = RGB(255, 182, 138), storm = RGB(140, 62, 48), deep = RGB(82, 32, 34), pale = RGB(250, 160, 104), rift = RGB(255, 190, 116), bolt = RGB(255, 242, 206),
	},
	{ -- 8 Saturnian Ice Rings: ice blue against the rings' gold, splinters of ice
		calm = RGB(206, 236, 255), storm = RGB(88, 134, 184), deep = RGB(44, 76, 128), pale = RGB(204, 234, 252), rift = RGB(255, 228, 168), bolt = RGB(240, 250, 255),
	},
	{ -- 9 Cyber Mothership: dark violet with green light in it, cubes out of the hull
		calm = RGB(160, 140, 236), storm = RGB(86, 78, 150), deep = RGB(44, 38, 88), pale = RGB(96, 206, 156), rift = RGB(120, 250, 178), bolt = RGB(196, 255, 218),
	},
	{ -- 10 Event Horizon: burnt black in front of the disc's fire, splinters of violet light
		calm = RGB(238, 176, 126), storm = RGB(116, 78, 90), deep = RGB(62, 40, 60), pale = RGB(238, 146, 74), rift = RGB(255, 178, 90), bolt = RGB(255, 230, 188),
	},
	{ -- 11 Mount Olympus: a white-gold storm, drums of its columns
		calm = RGB(255, 238, 208), storm = RGB(172, 148, 128), deep = RGB(108, 88, 92), pale = RGB(252, 232, 200), rift = RGB(255, 236, 178), bolt = RGB(255, 252, 230),
	},
	{ -- 12 Astral Pantheon: deep sea-green with a rose light, splinters of its glass
		calm = RGB(200, 236, 236), storm = RGB(36, 98, 116), deep = RGB(14, 50, 70), pale = RGB(255, 196, 172), rift = RGB(255, 190, 160), bolt = RGB(255, 238, 226),
	},
	{ -- 13 Chrono Sanctum: a sandstorm at dusk with turquoise light in it, blocks of sand and brass
		calm = RGB(250, 206, 166), storm = RGB(160, 108, 80), deep = RGB(90, 54, 68), pale = RGB(238, 190, 128), rift = RGB(136, 240, 220), bolt = RGB(206, 255, 242),
	},
	{ -- 14 World Tree: moss green in front of the lanterns' gold, clods of earth and moss
		calm = RGB(196, 232, 176), storm = RGB(42, 104, 78), deep = RGB(18, 56, 48), pale = RGB(226, 208, 112), rift = RGB(255, 220, 122), bolt = RGB(240, 255, 190),
	},
	{ -- 15 Starsea Lagoon: a turquoise water spout with coral light, pearls
		calm = RGB(190, 246, 238), storm = RGB(28, 134, 154), deep = RGB(16, 74, 108), pale = RGB(140, 238, 226), rift = RGB(255, 178, 160), bolt = RGB(240, 255, 250),
	},
	{ -- 16 First Light: lavender storm clouds before the sunrise, stars in the colours of the sections
		calm = RGB(255, 240, 226), storm = RGB(138, 126, 186), deep = RGB(84, 74, 136), pale = RGB(250, 226, 244), rift = RGB(255, 236, 190), bolt = RGB(255, 255, 250),
	},
}

function M.Of(zone: number): { [string]: any }
	return LOOKS[math.clamp(math.floor(zone), 1, #LOOKS)]
end

return M
