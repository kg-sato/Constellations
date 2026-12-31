--!nocheck
-- Cine/SetsBoss (30 December 2026, docs/BOSS_REVEALS.md, docs/BOSS_FILMS.md; owner: "Can you do something like this where it feels less like a monster pet anymore and more
-- like a boss"): the entrance of a creature of the highest rarities. Cine/BossStage is what all of them share, Cine/BossWays/<Id> what is each one's own; this only
-- finds the one that data.Pets asks for. Cine/BossFilm plays it in the game. Studio: python tools/film_lab.py <worker> boss_AuroraWyrm (_r, _k)
local X = { Slot = "Boss", Once = true, Must = true }

for _, name in { "Build", "Film", "Step", "Late", "Clean" } do
	X[name] = function(w, ...)
		w.Way = w.Way or require(script.Parent:WaitForChild("BossWays"):WaitForChild(w.Data.Pets[1].SpeciesId, 5)) -- looked up at every play: tools/film_lab.py puts newer ones in
		return w.Way[name](w, ...)
	end
end

return X
