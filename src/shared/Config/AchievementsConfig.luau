--!strict
-- The achievements (Roblox badges), built like those of hit games (owner, 2027-01-01: "make the badges higher quality and follows other games'
-- conventions"): one for joining, the first of everything, round numbers and a few places far away. AchievementServer gives them, tools/badges.py
-- draws their pictures and makes them on Roblox (five a day are free). BadgeId 0 = not made yet; whoever has earned it by then gets it later.
-- Need: Pets = different pets saved, Rarity = one of this rarity or a rarer one, Zone = the farthest zone, Wings = the best pair he owns,
-- Flights = flights so far, Index = all sections of the Index complete. Nothing = he only has to be here.
export type Achievement = { Key: string, BadgeId: number, Name: string, Desc: string, Need: { Pets: number?, Rarity: string?, Zone: number?, Wings: number?, Flights: number?, Index: boolean? } }

local AchievementsConfig: { List: { Achievement } } = { List = {
	{ Key = "Welcome", BadgeId = 3225471426988395, Name = "Welcome!", Desc = "Thanks for playing Fly & Save Pets!", Need = {} },
	{ Key = "FirstRescue", BadgeId = 1446414350461794, Name = "First Rescue!", Desc = "You saved your very first pet!", Need = { Pets = 1 } },
	{ Key = "Thunder", BadgeId = 2938007517505305, Name = "Thunder Spire", Desc = "You made it to zone 3. Watch out for the lightning!", Need = { Zone = 3 } },
	{ Key = "NewWings", BadgeId = 711680441056470, Name = "New Wings!", Desc = "Your first new pair of wings. Now fly even farther!", Need = { Wings = 2 } },
	{ Key = "Legendary", BadgeId = 849528464515402, Name = "Legendary!", Desc = "You saved a Legendary pet!", Need = { Rarity = "Legendary" } },
	{ Key = "Pets50", BadgeId = 3909588412962537, Name = "50 Pets", Desc = "You found 50 different pets!", Need = { Pets = 50 } },
	{ Key = "Flights100", BadgeId = 3609946389302285, Name = "100 Flights", Desc = "100 take-offs! The sky is your home now.", Need = { Flights = 100 } },
	{ Key = "Mythic", BadgeId = 1689491039069281, Name = "Mythic!", Desc = "You saved a Mythic pet. So rare!", Need = { Rarity = "Mythic" } },
	{ Key = "Zodiac", BadgeId = 4362281553027870, Name = "Zodiac Nebula", Desc = "You made it to zone 6, out among the stars!", Need = { Zone = 6 } },
	{ Key = "Olympus", BadgeId = 2298417332852529, Name = "Mount Olympus", Desc = "You made it to zone 11, the home of the gods!", Need = { Zone = 11 } },
	{ Key = "Pets100", BadgeId = 0, Name = "100 Pets", Desc = "You found 100 different pets!", Need = { Pets = 100 } },
	{ Key = "Secret", BadgeId = 0, Name = "Secret!", Desc = "You saved a Secret pet. Almost nobody has one!", Need = { Rarity = "Secret" } },
	{ Key = "AllWings", BadgeId = 0, Name = "Wing Master", Desc = "You own all 16 pairs of wings!", Need = { Wings = 16 } },
	{ Key = "FirstLight", BadgeId = 0, Name = "First Light", Desc = "You made it! This is the last zone of all.", Need = { Zone = 16 } },
	{ Key = "Boss", BadgeId = 0, Name = "Boss Tamer", Desc = "You saved a boss: an Ascended or Primordial pet!", Need = { Rarity = "Ascended" } },
	{ Key = "PetMaster", BadgeId = 0, Name = "Pet Master", Desc = "You completed the Index of all 16 zones!", Need = { Index = true } },
} }

return AchievementsConfig
